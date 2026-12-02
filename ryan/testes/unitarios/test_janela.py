import unittest

import pytest

pytestmark = pytest.mark.ryan

from ryan.janela import manutencao_na_janela


class TestJanela(unittest.TestCase):
    def test_limites_em_dias_corridos(self):
        for dias, esperado in [(0, True), (5, True), (7, True), (8, False)]:
            with self.subTest(dias=dias):
                self.assertEqual(manutencao_na_janela(dias, 7, False), esperado)

    def test_vencidos_seguem_configuracao_do_laboratorio(self):
        self.assertFalse(manutencao_na_janela(-1, 7, False))
        self.assertTrue(manutencao_na_janela(-1, 7, True))
