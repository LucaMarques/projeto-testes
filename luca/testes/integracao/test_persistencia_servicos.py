"""Comportamento do CRUD de serviços ao reiniciar a aplicação."""
import pytest

from app import create_app

pytestmark = pytest.mark.luca


def session(app):
    client = app.test_client()
    assert client.post('/api/session', json={'user_id': 'G01'}).status_code == 200
    return client


def test_crud_de_servicos_sobrevive_ao_reinicio(tmp_path, monkeypatch):
    monkeypatch.setenv('BVAPP_SERVICOS_JSON', str(tmp_path / 'servicos.json'))
    primeira = session(create_app())
    criado = primeira.post('/api/v1/servicos/', json={
        'nome': 'Inspeção persistente', 'descricao': 'Verificar conexões',
        'tipo_servico_id': 'T01', 'periodicidade': 7, 'ativos': [],
    })
    assert criado.status_code == 201
    ident = criado.get_json()['id']

    segunda = session(create_app())
    consultado = segunda.get('/api/v1/servicos/' + ident)
    assert consultado.status_code == 200
    assert consultado.get_json()['nome'] == 'Inspeção persistente'
    assert segunda.put('/api/v1/servicos/' + ident, json={'descricao': 'Revisão atualizada'}).status_code == 200

    terceira = session(create_app())
    assert terceira.get('/api/v1/servicos/' + ident).get_json()['descricao'] == 'Revisão atualizada'
    assert terceira.delete('/api/v1/servicos/' + ident, json={}).status_code == 200

    quarta = session(create_app())
    assert quarta.get('/api/v1/servicos/' + ident).status_code == 404
    assert (tmp_path / 'servicos.json').is_file()
