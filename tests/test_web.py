"""Pruebas HTTP con el gestor real y persistencia simulada."""
import unittest
from pathlib import Path
from unittest.mock import create_autospec

from flask import Flask
from pymysql import OperationalError

from src.gestor import GestorInventario
from src.persistencia import PersistenciaMySQL
from src.rutas import registrar_rutas


class TestWeb(unittest.TestCase):
    def setUp(self):
        repo = create_autospec(PersistenciaMySQL, instance=True)
        repo.cargar_estado.return_value = {
            "medicamentos": [], "sedes": [], "lotes": [], "solicitudes": [],
            "conexiones": [], "movimientos": [], "siguiente_orden_solicitud": 1,
        }
        repo.guardar_lote.return_value = 1
        repo.bloquear_conexion.return_value = True
        self.repo = repo
        app = Flask(__name__, root_path=str(Path(__file__).resolve().parents[1]))
        registrar_rutas(app, GestorInventario(repo))
        self.web = app.test_client()

    def alta_catalogo(self):
        med = {"id_medicamento": "M1", "denominacion": "Muestra"}
        self.assertEqual(self.web.post("/api/medicamentos", json=med).status_code, 201)
        self.assertEqual(self.web.get("/api/medicamentos/M1").json, med)
        self.assertEqual(self.web.post("/api/medicamentos", json=med).status_code, 409)
        self.assertEqual(self.web.post("/api/sedes", json={"id": "A"}).status_code, 201)

    def test_catalogo_lote_stock_heap_y_alertas(self):
        self.assertEqual(self.web.get("/").status_code, 200)
        self.alta_catalogo()
        lote = dict(id_lote="L1", id_medicamento="M1", sede="A", vencimiento="2027-06-01", cantidad=5)
        respuesta = self.web.post("/api/lotes", json=lote)
        self.assertEqual(respuesta.status_code, 201)
        esperado = dict(lote, activo=True)
        self.assertEqual(respuesta.json, {"lote": esperado})
        self.assertEqual(self.web.get("/api/lotes").json, {"lotes": [esperado]})
        self.assertEqual(self.web.get("/api/lotes/proximo").json, {"lote": esperado})
        self.assertEqual(self.web.get("/api/stock?medicamento=M1&sede=A").json, {"stock": 5})
        self.assertEqual(self.web.get("/api/alertas?umbral=5").json["alertas"][0]["stock"], 5)
        self.assertEqual(self.web.patch("/api/lotes/L1/estado", json={"activo": False}).status_code, 200)
        self.assertIsNone(self.web.get("/api/lotes/proximo").json["lote"])

    def test_red_y_atencion_fifo(self):
        self.alta_catalogo()
        self.web.post("/api/sedes", json={"id": "B"})
        enlace = {"origen": "A", "destino": "B"}
        self.assertTrue(self.web.post("/api/red/conectar", json=enlace).json["conectado"])
        for recorrido in ("bfs", "dfs"):
            self.assertEqual(self.web.get(f"/api/red/{recorrido}/A").json["recorrido"], ["A", "B"])
        self.assertTrue(self.web.post("/api/red/bloquear", json=enlace).json["bloqueado"])
        self.assertCountEqual(self.web.get("/api/red/aisladas").json["aisladas"], ["A", "B"])
        for identificador in ("S1", "S2"):
            datos = dict(id=identificador, sede="A", medicamento="M1", cantidad=2)
            self.assertEqual(self.web.post("/api/solicitudes", json=datos).status_code, 201)
        for identificador in ("S1", "S2"):
            self.assertEqual(self.web.post("/api/solicitudes/atender").json["solicitud"]["id"], identificador)
        self.assertIsNone(self.web.post("/api/solicitudes/atender").json["solicitud"])

    def test_errores_http(self):
        self.assertEqual(self.web.post("/api/lotes", json={}).status_code, 400)
        self.assertEqual(self.web.get("/api/medicamentos/ausente").status_code, 404)
        self.repo.guardar_medicamento.side_effect = OperationalError(2003, "detalle interno")
        with self.assertLogs(level="ERROR"):
            res = self.web.post("/api/medicamentos", json={"id_medicamento": "M1", "denominacion": "Demo"})
        self.assertEqual(res.status_code, 500)
        self.assertNotIn("detalle interno", res.json["error"])
