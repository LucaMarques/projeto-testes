"""Verificações unitárias do arquivo de serviços de Luca."""
import json

import pytest

from app.luca_storage import ServiceFile

pytestmark = pytest.mark.luca


def test_arquivo_ausente_e_gravacao_com_unicode(tmp_path):
    arquivo = ServiceFile(tmp_path / 'dados' / 'servicos.json')
    assert arquivo.load() is None
    esperado = {'S1': {'nome': 'Inspeção'}}
    arquivo.save(esperado)
    assert arquivo.load() == esperado
    assert json.loads(arquivo.path.read_text(encoding='utf-8')) == esperado


def test_gravacao_interrompida_preserva_arquivo_anterior(tmp_path, monkeypatch):
    arquivo = ServiceFile(tmp_path / 'servicos.json')
    arquivo.save({'S1': {'nome': 'Anterior'}})

    def falhar(*args):
        raise OSError('falha simulada')

    monkeypatch.setattr('app.luca_storage.os.replace', falhar)
    with pytest.raises(OSError, match='falha simulada'):
        arquivo.save({'S1': {'nome': 'Novo'}})
    assert arquivo.load() == {'S1': {'nome': 'Anterior'}}
    assert list(tmp_path.glob('*.tmp')) == []


def test_arquivo_com_estrutura_invalida_nao_e_ignorado(tmp_path):
    path = tmp_path / 'servicos.json'
    path.write_text('[]', encoding='utf-8')
    with pytest.raises(ValueError, match='objeto JSON'):
        ServiceFile(path).load()
