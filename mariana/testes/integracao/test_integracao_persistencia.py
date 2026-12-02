"""A aplicação integrada preserva os vínculos entre serviços e ordens."""
import pytest

from app import create_app

pytestmark = pytest.mark.mariana


def cliente():
    app = create_app()
    client = app.test_client()
    assert client.post('/api/session', json={'user_id': 'G01'}).status_code == 200
    return client


def test_servico_e_ordem_persistem_com_vinculo_apos_reinicio(tmp_path, monkeypatch):
    monkeypatch.setenv('BVAPP_SERVICOS_JSON', str(tmp_path / 'servicos.json'))
    monkeypatch.setenv('BVAPP_ORDENS_JSON', str(tmp_path / 'ordens.json'))
    primeira = cliente()
    resposta = primeira.post('/api/v1/servicos/', json={
        'nome': 'Serviço integrado', 'descricao': 'Verificar equipamento',
        'tipo_servico_id': 'T01', 'periodicidade': 7, 'ativos': [],
    })
    assert resposta.status_code == 201
    servico_id = resposta.json['id']
    resposta = primeira.post('/api/v1/ordens_servico/', json={
        'descricao': 'Ordem integrada para revisão', 'servico_id': servico_id,
        'prestador_id': 'P01', 'custo': '150.00',
        'data_abertura': '2026-11-02', 'data_prevista': '2026-11-05',
    })
    assert resposta.status_code == 201
    ordem_id = resposta.json['id']

    segunda = cliente()
    resposta = segunda.get('/api/v1/ordens_servico/' + ordem_id)
    assert resposta.status_code == 200
    assert resposta.json['servico_id'] == servico_id
    assert resposta.json['servico_nome'] == 'Serviço integrado'
    resposta = segunda.patch('/api/v1/ordens_servico/' + ordem_id + '/status',
                            json={'status': 'Em andamento'})
    assert resposta.status_code == 200

    terceira = cliente()
    assert terceira.get('/api/v1/ordens_servico/' + ordem_id).json['status'] == 'Em andamento'
    assert terceira.delete('/api/v1/ordens_servico/' + ordem_id, json={}).status_code == 200
    assert cliente().get('/api/v1/ordens_servico/' + ordem_id).status_code == 404
    assert (tmp_path / 'ordens.json').is_file()


def test_falha_ao_gravar_ordem_nao_confirma_alteracao(tmp_path, monkeypatch):
    monkeypatch.setenv('BVAPP_ORDENS_JSON', str(tmp_path / 'ordens.json'))
    app_client = cliente()
    antes = app_client.get('/api/v1/ordens_servico/').json

    def falhar(*args):
        raise OSError('falha simulada de gravação')

    monkeypatch.setattr('mariana.projeto_os.storage.OrderFile.save', falhar)
    resposta = app_client.post('/api/v1/ordens_servico/', json={
        'descricao': 'Ordem que não deve ser salva', 'servico_id': 'S01',
        'prestador_id': 'P01', 'custo': '150.00',
        'data_abertura': '2026-11-02', 'data_prevista': '2026-11-05',
    })
    assert resposta.status_code == 500
    assert app_client.get('/api/v1/ordens_servico/').json == antes
    assert not (tmp_path / 'ordens.json').exists()
