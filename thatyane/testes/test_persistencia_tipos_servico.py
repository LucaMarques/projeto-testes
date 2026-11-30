"""Comportamento do CRUD de tipos de serviço ao reiniciar a aplicação."""
import pytest

from app import create_app

pytestmark = pytest.mark.thatyane


def session(app):
    client = app.test_client()
    assert client.post('/api/session', json={'user_id': 'G01'}).status_code == 200
    return client


def test_crud_de_tipos_servico_sobrevive_ao_reinicio(tmp_path, monkeypatch):
    monkeypatch.setenv('BVAPP_TIPOS_JSON', str(tmp_path / 'tipos_servico.json'))
    primeira = session(create_app())
    criado = primeira.post('/api/v1/tipos_servico/', json={
        'nome': 'Inspeção Termográfica',
        'descricao': 'Verificação de pontos quentes nos painéis',
    })
    assert criado.status_code == 201
    ident = criado.get_json()['id']

    segunda = session(create_app())
    consultado = segunda.get('/api/v1/tipos_servico/' + ident)
    assert consultado.status_code == 200
    assert consultado.get_json()['nome'] == 'Inspeção Termográfica'
    assert segunda.put('/api/v1/tipos_servico/' + ident, json={
        'nome': 'Inspeção Termográfica Solar',
        'descricao': 'Verificação atualizada de pontos quentes',
    }).status_code == 200

    terceira = session(create_app())
    assert terceira.get('/api/v1/tipos_servico/' + ident).get_json()['nome'] == 'Inspeção Termográfica Solar'
    assert terceira.delete('/api/v1/tipos_servico/' + ident, json={}).status_code == 200

    quarta = session(create_app())
    assert quarta.get('/api/v1/tipos_servico/' + ident).status_code == 404
    assert (tmp_path / 'tipos_servico.json').is_file()
