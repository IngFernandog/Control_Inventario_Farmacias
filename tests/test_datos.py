import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import Mock

from src.datos import cargar, generar_muestra, leer_datos
from src.gestor import GestorInventario
from src.persistencia import PersistenciaMySQL


class TestDatos(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.carpeta = Path(temporal.name) / "datos"
        generar_muestra(self.carpeta)

    def anexar(self, nombre, linea):
        with (self.carpeta / nombre).open("a", encoding="utf-8") as archivo:
            archivo.write(linea + "\n")

    def test_muestra_reproducible_y_sede_aislada(self):
        otra = self.carpeta.parent / "otra"
        generar_muestra(otra)
        for archivo in self.carpeta.iterdir():
            self.assertEqual(archivo.read_bytes(), (otra / archivo.name).read_bytes())
        datos = leer_datos(self.carpeta)
        self.assertEqual(datos.sedes(), ["A", "B", "C", "D"])
        self.assertEqual(datos.conexiones, [("A", "B"), ("B", "C")])
        self.assertEqual([l.id_lote for l in datos.lotes], [f"L{i}" for i in range(1, 13)])
        with self.assertRaises(FileExistsError):
            generar_muestra(self.carpeta)

    def test_entrada_invalida_no_llega_al_gestor(self):
        casos = [
            ("lotes.csv", "LX,M0,A,2027-01-01,1", "Medicamento desconocido"),
            ("lotes.csv", "LX,M1,A,2027-02-29,1", "fila"),
            ("lotes.csv", "LX,M1,A,2027-01-01,-1", "cantidad"),
            ("solicitudes.csv", "SX,A,M1,1,1", "Orden repetido"),
            ("conexiones.csv", "B,A", "Enlace repetido"),
            ("medicamentos.csv", "M1,Otro", "ID repetido"),
        ]
        gestor = Mock(spec=GestorInventario)
        for nombre, linea, motivo in casos:
            with self.subTest(nombre=nombre, linea=linea):
                ruta = self.carpeta / nombre
                original = ruta.read_bytes()
                self.anexar(nombre, linea)
                with self.assertRaisesRegex(ValueError, motivo) as error:
                    cargar(self.carpeta, gestor)
                self.assertIn(nombre, str(error.exception))
                ruta.write_bytes(original)
        gestor.importar_datos.assert_not_called()

    def test_solicitudes_desordenadas_y_encabezado_incorrecto(self):
        ruta = self.carpeta / "solicitudes.csv"
        ruta.write_text("id,sede,medicamento,cantidad,orden\nS9,A,M1,1,9\nS4,B,M2,2,4\n",
                        encoding="utf-8-sig")
        self.assertEqual([s.id for s in leer_datos(self.carpeta).solicitudes], ["S4", "S9"])
        ruta.write_text("id,sede\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "solicitudes.csv, fila 1"):
            leer_datos(self.carpeta)

    def test_cp18_importar_dos_veces_conserva_cambios(self):
        # Aísla las operaciones SQL de la conexión real; conserva claves entre cargas.
        repo = PersistenciaMySQL()
        cursor = Mock()
        registros = {}
        def ejecutar(sql, valores):
            tabla = sql.split()[3] if sql.startswith("SELECT") else sql.split()[2]
            n = 2 if tabla == "conexiones" else 1
            clave = (tabla, valores[:n])
            if sql.startswith("SELECT"):
                cursor.fetchone.return_value = (1,) if clave in registros else None
            else:
                registros[clave] = valores
        cursor.execute.side_effect = ejecutar
        @contextmanager
        def sesion(escritura):
            self.assertTrue(escritura)
            yield cursor
        repo._sesion = sesion
        datos = leer_datos(self.carpeta)
        self.assertEqual(repo.importar_datos(datos), {"medicamentos": 4, "sedes": 4, "lotes": 12,
                                                      "solicitudes": 4, "conexiones": 2})
        cambios = {("lotes", ("L1",)): "agotado", ("solicitudes", ("S1",)): "atendida",
                   ("conexiones", ("A", "B")): "bloqueada"}
        registros.update(cambios)
        self.assertEqual(sum(repo.importar_datos(datos).values()), 0)
        for clave, estado in cambios.items():
            self.assertEqual(registros[clave], estado)
