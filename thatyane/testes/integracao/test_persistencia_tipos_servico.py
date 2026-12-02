"""Comportamento do CRUD de tipos de serviço e vínculos com serviços ao reiniciar a aplicação."""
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


def test_tipo_e_servico_persistem_com_vinculo_apos_reinicio(tmp_path, monkeypatch):
    monkeypatch.setenv('BVAPP_TIPOS_JSON', str(tmp_path / 'tipos_servico.json'))
    monkeypatch.setenv('BVAPP_SERVICOS_JSON', str(tmp_path / 'servicos.json'))
    primeira = session(create_app())
    tipo_resp = primeira.post('/api/v1/tipos_servico/', json={
        'nome': 'Tipo Integrado Persistente',
        'descricao': 'Categoria vinculada a serviços',
    })
    assert tipo_resp.status_code == 201
    tipo_id = tipo_resp.get_json()['id']

    serv_resp = primeira.post('/api/v1/servicos/', json={
        'nome': 'Serviço com Tipo Persistente',
        'descricao': 'Conferir painel',
        'tipo_servico_id': tipo_id,
        'periodicidade': 7,
        'ativos': [],
    })
    assert serv_resp.status_code == 201
    serv_id = serv_resp.get_json()['id']

    segunda = session(create_app())
    assert segunda.get('/api/v1/servicos/' + serv_id).get_json()['tipo_servico'] == 'Tipo Integrado Persistente'
    assert segunda.delete('/api/v1/tipos_servico/' + tipo_id, json={}).status_code == 409

    assert segunda.delete('/api/v1/servicos/' + serv_id, json={}).status_code == 200
    terceira = session(create_app())
    assert terceira.delete('/api/v1/tipos_servico/' + tipo_id, json={}).status_code == 200
    assert (tmp_path / 'tipos_servico.json').is_file()
    assert (tmp_path / 'servicos.json').is_file()


def test_falha_ao_gravar_tipo_nao_confirma_alteracao(tmp_path, monkeypatch):
    monkeypatch.setenv('BVAPP_TIPOS_JSON', str(tmp_path / 'tipos_servico.json'))
    client = session(create_app())
    antes = client.get('/api/v1/tipos_servico/').get_json()

    def falhar(*args):
        raise OSError('falha simulada de gravação')

    monkeypatch.setattr('app.thatyane_storage.ServiceTypeFile.save', falhar)
    resp = client.post('/api/v1/tipos_servico/', json={
        'nome': 'Tipo Não Confirmado',
        'descricao': 'Não deve persistir em memória',
    })
    assert resp.status_code == 500
    assert client.get('/api/v1/tipos_servico/').get_json() == antes
    assert not (tmp_path / 'tipos_servico.json').exists()
