"""Ciclo novo de Mariana: CRUD de OS sobre arquivo JSON, pela API local."""
import json

from app import create_app


def cliente(monkeypatch, path):
    monkeypatch.setenv("BVAPP_ORDENS_JSON", str(path))
    app = create_app()
    client = app.test_client()
    assert client.post("/api/session", json={"user_id": "G01"}).status_code == 200
    return app, client


def test_crud_ordem_persiste_apos_reinicio(monkeypatch, tmp_path):
    path = tmp_path / "ordens.json"
    app, client = cliente(monkeypatch, path)
    initial = app.extensions["lab_store"].data
    service_id = next(iter(initial["servicos"]))
    provider_id = next(iter(initial["prestadores"]))
    payload = {"descricao": "Manutencao preventiva do painel", "servico_id": service_id,
               "prestador_id": provider_id, "custo": "100.00", "data_abertura": "2026-11-01",
               "data_prevista": "2026-11-05", "data_conclusao": None}
    created = client.post("/api/v1/ordens_servico/", json=payload)
    assert created.status_code == 201
    order_id = created.json["id"]
    assert json.loads(path.read_text(encoding="utf-8"))[order_id]["descricao"] == payload["descricao"]

    _, client = cliente(monkeypatch, path)
    assert client.get(f"/api/v1/ordens_servico/{order_id}").status_code == 200
    changed = client.put(f"/api/v1/ordens_servico/{order_id}", json={"descricao": "Manutencao corrigida do painel"})
    assert changed.status_code == 200
    _, client = cliente(monkeypatch, path)
    assert client.get(f"/api/v1/ordens_servico/{order_id}").json["descricao"] == "Manutencao corrigida do painel"
    assert client.delete(f"/api/v1/ordens_servico/{order_id}").status_code == 200
    _, client = cliente(monkeypatch, path)
    assert client.get(f"/api/v1/ordens_servico/{order_id}").status_code == 404
    assert json.loads(path.read_text(encoding="utf-8"))[order_id]["deletado"] is True
