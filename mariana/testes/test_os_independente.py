"""UC001/UC002 de Mariana: teste funcional da aplicação independente."""
import csv
import io
import tempfile
import unittest
from pathlib import Path

from pypdf import PdfReader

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

    def test_uc001_edicao_nao_altera_id_ou_status_por_payload(self):
        id = self.criar()
        response = self.client.put(f"/api/ordens/{id}", json={"id": "OS-9999", "status": "Concluída",
                                                            "descricao": "Limpeza revisada dos paineis"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["id"], id)
        self.assertEqual(response.json["status"], "Aberta")
        self.assertEqual(self.client.get(f"/api/ordens/{id}").json["id"], id)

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

    def test_uc002_pdf_com_muitas_ordens_tem_paginas_visiveis(self):
        for _ in range(45):
            self.criar()
        response = self.client.get('/api/ordens/exportar/pdf')
        self.assertEqual(response.status_code, 200)
        pages = PdfReader(io.BytesIO(response.data)).pages
        self.assertGreater(len(pages), 1)
        self.assertIn('OS-0001', pages[0].extract_text())
        self.assertIn('OS-0045', pages[-1].extract_text())

    def test_uc003_uc004_detalhes_conta_e_ativos(self):
        id = self.criar()
        self.assertIsNone(self.client.get(f"/api/ordens/{id}/conta").json)
        ativos = self.client.get(f"/api/ordens/{id}/ativos")
        self.assertEqual(ativos.status_code, 200)
        self.assertEqual([a["id"] for a in ativos.json], ["A01", "A02", "A03"])

    def test_uc005_uc006_status_e_pdf_individual(self):
        id = self.criar()
        changed = self.client.patch(f"/api/ordens/{id}/status", json={"status": "Em andamento"})
        self.assertEqual(changed.status_code, 200)
        self.assertEqual(create_app(self.path).test_client().get(f"/api/ordens/{id}").json["status"], "Em andamento")
        self.assertEqual(self.client.patch(f"/api/ordens/{id}/status", json={"status": "Aberta"}).status_code, 409)
        pdf = self.client.get(f"/api/ordens/{id}/export")
        self.assertEqual(pdf.status_code, 200)
        self.assertTrue(pdf.data.startswith(b"%PDF"))

    def test_uc007_indicadores(self):
        self.criar()
        self.criar(data_abertura="2026-10-30", data_prevista="2026-11-05")
        indicators = self.client.get("/api/ordens/indicadores")
        self.assertEqual(indicators.status_code, 200)
        self.assertEqual(indicators.json["Aberta"], 1)
        self.assertEqual(indicators.json["Em andamento"], 1)

    def test_interface_oferece_filtros_pdf_e_indicadores(self):
        page = self.client.get("/")
        for control in (b'id="servico_id"', b'id="prestador_id"',
                        b'id="data_abertura_inicio"', b'id="data_prevista_fim"',
                        b'id="exportar-pdf"', b'id="indicadores"'):
            self.assertIn(control, page.data)
