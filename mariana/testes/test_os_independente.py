"""UC001/UC002 de Mariana: teste funcional da aplicação independente."""
import csv
import io
import tempfile
import unittest
from pathlib import Path

from mariana.projeto_os.app import create_app


class OrdensServicoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "ordens.json"
        self.client = create_app(self.path).test_client()
        self.payload = {"descricao": "Limpeza programada dos paineis", "servico_id": "S01",
                        "prestador_id": "P01", "custo": "150.00", "data_abertura": "2026-11-02",
                        "data_prevista": "2026-11-05"}

    def criar(self, **changes):
        response = self.client.post("/api/ordens", json=self.payload | changes)
        self.assertEqual(response.status_code, 201, response.json)
        return response.json["id"]

    def test_uc001_crud_persistente(self):
        id = self.criar()
        self.assertTrue(self.path.exists())
        self.assertEqual(create_app(self.path).test_client().get(f"/api/ordens/{id}").json["descricao"], self.payload["descricao"])
        updated = self.client.put(f"/api/ordens/{id}", json={"descricao": "Limpeza revisada dos paineis"})
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(create_app(self.path).test_client().get(f"/api/ordens/{id}").json["descricao"], "Limpeza revisada dos paineis")
        self.assertEqual(self.client.delete(f"/api/ordens/{id}").status_code, 200)
        self.assertEqual(create_app(self.path).test_client().get(f"/api/ordens/{id}").status_code, 404)

    def test_uc002_consultar_filtrar_e_exportar_csv(self):
        id = self.criar()
        self.criar(descricao="Inspecao preventiva no inversor", prestador_id="P02")
        response = self.client.get("/api/ordens?busca=" + id + "&status=Aberta&prestador_id=P01")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([row["id"] for row in response.json], [id])
        exported = self.client.get("/api/ordens/exportar/csv?prestador_id=P01")
        self.assertEqual(exported.status_code, 200)
        rows = list(csv.DictReader(io.StringIO(exported.text)))
        self.assertEqual([row["ID"] for row in rows], [id])

    def test_interface_apresenta_formulario_e_listagem(self):
        page = self.client.get("/")
        self.assertEqual(page.status_code, 200)
        self.assertIn(b'id="ordens"', page.data)
        self.assertIn(b'id="form-ordem"', page.data)

    def test_uc002_filtros_paginacao_e_pdf(self):
        primeiro = self.criar()
        self.criar(prestador_id="P02", data_prevista="2026-11-06")
        self.criar(servico_id="S02", data_abertura="2026-11-03", data_prevista="2026-11-07")
        query = "servico_id=S01&prestador_id=P01&data_abertura_inicio=2026-11-02&data_prevista_fim=2026-11-05&page=1&page_size=1"
        response = self.client.get("/api/ordens?" + query)
        self.assertEqual([row["id"] for row in response.json], [primeiro])
        self.assertEqual(self.client.get("/api/ordens?" + query.replace("page=1", "page=2")).json, [])
        pdf = self.client.get("/api/ordens/exportar/pdf?" + query)
        self.assertEqual(pdf.status_code, 200)
        self.assertTrue(pdf.data.startswith(b"%PDF"))
