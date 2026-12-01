"""Teste de componente do arquivo JSON com sistema de arquivos real; Mariana."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

source = Path(__file__).resolve().parents[2] / "app" / "mariana_storage.py"
spec = importlib.util.spec_from_file_location("mariana_storage", source)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
OrderFile = module.OrderFile


class ArquivoOSTest(unittest.TestCase):
    def test_salvar_e_carregar(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "ordens.json"
            storage = OrderFile(path)
            self.assertIsNone(storage.load())
            orders = {"OS-1": {"descricao": "Inspecao", "deletado": False}}
            storage.save(orders)
            self.assertEqual(storage.load(), orders)
