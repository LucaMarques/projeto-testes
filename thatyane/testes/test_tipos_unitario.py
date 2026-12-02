"""Verificações unitárias de armazenamento e regras de Tipos de Serviço de Thatyane."""
import json

import pytest

from app.domain import DomainError
from app.seeds import seed
from app.thatyane_storage import ServiceTypeFile
from app.thatyane_tipos import remove_type, save_type

pytestmark = pytest.mark.thatyane


def test_arquivo_ausente_e_gravacao_com_unicode(tmp_path):
    arquivo = ServiceTypeFile(tmp_path / 'dados' / 'tipos_servico.json')
    assert arquivo.load() is None
    esperado = {'T1': {'nome': 'Inspeção Elétrica', 'descricao': 'Revisão geral'}}
    arquivo.save(esperado)
    assert arquivo.load() == esperado
    assert json.loads(arquivo.path.read_text(encoding='utf-8')) == esperado


def test_gravacao_interrompida_preserva_arquivo_anterior(tmp_path, monkeypatch):
    arquivo = ServiceTypeFile(tmp_path / 'tipos_servico.json')
    arquivo.save({'T1': {'nome': 'Anterior'}})

    def falhar(*args):
        raise OSError('falha simulada')

    monkeypatch.setattr('app.thatyane_storage.os.replace', falhar)
    with pytest.raises(OSError, match='falha simulada'):
        arquivo.save({'T1': {'nome': 'Novo'}})
    assert arquivo.load() == {'T1': {'nome': 'Anterior'}}
    assert list(tmp_path.glob('*.tmp')) == []


def test_arquivo_com_estrutura_invalida_nao_e_ignorado(tmp_path):
    path = tmp_path / 'tipos_servico.json'
    path.write_text('[]', encoding='utf-8')
    with pytest.raises(ValueError, match='objeto JSON'):
        ServiceTypeFile(path).load()


def test_duplicidade_insensivel_a_caixa_acento_e_reutilizacao_apos_exclusao():
    data = seed('vazio')
    save_type(data, {'nome': 'Inspeção Térmica', 'descricao': 'Câmera termográfica'})
    with pytest.raises(DomainError, match='Já existe um tipo de serviço'):
        save_type(data, {'nome': 'inspecao termica', 'descricao': 'Outro texto'})

    criado = save_type(data, {'nome': 'Calibração', 'descricao': 'Ajuste inicial'})
    remove_type(data, criado['id'])
    recriado = save_type(data, {'nome': 'Calibração', 'descricao': 'Novo ciclo'})
    assert recriado['id'] != criado['id']


def test_remocao_bloqueada_apenas_por_servico_nao_excluido():
    data = seed('vazio')
    tipo = save_type(data, {'nome': 'Auditoria', 'descricao': 'Auditoria anual'})
    data['servicos']['S-DEL'] = dict(
        id='S-DEL', nome='Serviço excluído', descricao='Removido',
        tipo_servico_id=tipo['id'], periodicidade=0, status='Ativo',
        data_inicio='2026-11-01', data_ultima_realizacao=None,
        created_at=data['clock'], usuario_solicitante_id='G01',
        ativos=[], deletado=True,
    )
    assert remove_type(data, tipo['id']) == {'ok': True}
