"""Teste funcional da API de OS com reinicializações reais da aplicação."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from app import create_app


class PersistenciaOrdensTest(unittest.TestCase):
    def test_criar_editar_excluir_persistem_apos_reinicio(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "ordens.json"
            with patch.dict(os.environ, {"BVAPP_ORDENS_JSON": str(path)}):
                def cliente():
                    app = create_app()
                    client = app.test_client()
                    self.assertEqual(client.post("/api/session", json={"user_id": "G01"}).status_code, 200)
                    return app, client

                app, client = cliente()
                data = app.extensions["lab_store"].data
                payload = {"descricao": "Manutencao preventiva do painel",
                           "servico_id": next(iter(data["servicos"])),
                           "prestador_id": next(iter(data["prestadores"])),
                           "custo": "100", "data_abertura": "2026-11-01",
                           "data_prevista": "2026-11-05"}
                response = client.post("/api/v1/ordens_servico/", json=payload)
                self.assertEqual(response.status_code, 201, response.json)
                order_id = response.json["id"]
                self.assertIn(order_id, json.loads(path.read_text(encoding="utf-8")))
                _, client = cliente()
                self.assertEqual(client.get(f"/api/v1/ordens_servico/{order_id}").status_code, 200)
                response = client.put(f"/api/v1/ordens_servico/{order_id}", json={"descricao": "Manutencao corrigida do painel"})
                self.assertEqual(response.status_code, 200, response.json)
                _, client = cliente()
                self.assertEqual(client.get(f"/api/v1/ordens_servico/{order_id}").json["descricao"], "Manutencao corrigida do painel")
                self.assertEqual(client.delete(f"/api/v1/ordens_servico/{order_id}", json={}).status_code, 200)
                _, client = cliente()
                self.assertEqual(client.get(f"/api/v1/ordens_servico/{order_id}").status_code, 404)
                self.assertTrue(json.loads(path.read_text(encoding="utf-8"))[order_id]["deletado"])
