import unittest
from datetime import date

from src.heap import HeapVencimientos
from src.modelos import Lote


def crear_lote(id_lote, dia):
    return Lote(id_lote, "M1", "A", date(2027, 1, dia), 5)


class TestHeapVencimientos(unittest.TestCase):
    def setUp(self):
        self.heap = HeapVencimientos()

    def test_cp05_fecha_y_consulta_repetida(self):
        lotes = [crear_lote(str(dia), dia) for dia in (9, 3, 7, 4, 1, 6, 2)]
        for secuencia, lote in enumerate(lotes):
            self.heap.agregar(lote, secuencia)
        for esperado in sorted(lotes, key=lambda lote: lote.vencimiento):
            self.assertIs(self.heap.proximo(), esperado)
            self.assertIs(self.heap.proximo(), esperado)
            esperado.cantidad = 0
        self.assertIsNone(self.heap.proximo())

    def test_cp06_inactivos_agotados_y_vacio(self):
        self.assertIsNone(self.heap.proximo())
        temprano = crear_lote("L1", 1)
        tarde = crear_lote("L2", 2)
        self.heap.agregar(temprano, 1)
        self.heap.agregar(tarde, 2)
        temprano.activo = False
        self.assertIs(self.heap.proximo(), tarde)
        tarde.cantidad = 0
        self.assertIsNone(self.heap.proximo())
        temprano.activo = True
        self.heap.asegurar_presencia(temprano, 1)
        self.assertIs(self.heap.proximo(), temprano)

    def test_cp07_cp19_desempate_al_reconstruir(self):
        primero = crear_lote("L2", 1)
        segundo = crear_lote("L1", 1)
        self.heap.agregar(segundo, 20)
        self.heap.agregar(primero, 10)
        self.assertIs(self.heap.proximo(), primero)

    def test_cp15_reponer_antes_y_despues_del_descarte(self):
        lote = crear_lote("L2", 1)
        otro = crear_lote("L1", 1)
        self.heap.agregar(lote, 1)
        self.heap.agregar(otro, 2)
        lote.cantidad = 0
        lote.cantidad = 2
        self.heap.asegurar_presencia(lote, 1)
        self.assertEqual(len(self.heap._datos), 2)
        lote.cantidad = 0
        self.assertIs(self.heap.proximo(), otro)
        lote.cantidad = 2
        self.heap.asegurar_presencia(lote, 1)
        self.assertIs(self.heap.proximo(), lote)
        self.assertEqual(len(self.heap._datos), 2)

    def test_alta_no_elegible_y_posterior_incorporacion(self):
        for cantidad, activo in [(0, True), (5, False)]:
            with self.subTest(cantidad=cantidad, activo=activo):
                heap = HeapVencimientos()
                lote = Lote("L1", "M1", "A", date(2027, 1, 1), cantidad, activo)
                heap.agregar(lote, 1)
                self.assertEqual(len(heap._datos), 0)
                self.assertIsNone(heap.proximo())
                lote.cantidad = 5
                lote.activo = True
                heap.asegurar_presencia(lote, 1)
                self.assertIs(heap.proximo(), lote)

    if __name__ == "__main__":
        unittest.main(verbosity=2)