# UC003 — Visualizar Detalhes e Exportar um Tipo de Serviço
#
# ## Objetivo
#
# Visualizar os detalhes de um Tipo de Serviço e gerar o PDF individual iniciado
# no mesmo contexto.
#
# ## Requisitos relacionados
#
# - US 25914 — Visualização detalhada de Tipo de Serviço.
# - US 26980 — Exportar Tipos de Serviço.
# - Feature 25728.
#
# ## Ator
#
# Usuário autorizado a visualizar Tipos de Serviço.
#
# ## Preparação e dados
#
# Existe tipo não excluído com UUID conhecido, Nome e Descrição definidos. Uma
# variação usa UUID inexistente e outra, tipo removido logicamente.

import pytest
from functional_tests.support import assert_no_internal_error, pdf_text

pytestmark = pytest.mark.thatyane

KNOWN_UUID = "22222222-3333-4444-8555-666666666666"
OTHER_UUID = "99999999-8888-4777-8666-555555555555"
REMOVED_UUID = "44444444-5555-4666-8777-888888888888"


def tipos_state(data):
    return {k: dict(v) for k, v in data["tipos"].items()}


@pytest.fixture
def detalhe_ui(ui, lab):
    lab.reset("vazio")
    def prepare(d):
        d["tipos"][KNOWN_UUID] = dict(
            id=KNOWN_UUID,
            nome="Inspeção Fotovoltaica",
            descricao="Análise detalhada de módulos e strings",
            ativo=True,
            deletado=False,
            created_at=d["clock"],
        )
        d["tipos"][OTHER_UUID] = dict(
            id=OTHER_UUID,
            nome="Manutenção de Inversor",
            descricao="Diagnóstico de inversores centrais",
            ativo=True,
            deletado=False,
            created_at=d["clock"],
        )
        d["tipos"][REMOVED_UUID] = dict(
            id=REMOVED_UUID,
            nome="Tipo Excluído",
            descricao="Não deve ser visualizado nem exportado",
            ativo=True,
            deletado=True,
            created_at=d["clock"],
        )
        d["servicos"]["S-REC"] = dict(
            id="S-REC",
            nome="Limpeza de Arranjo Solar",
            descricao="Limpeza programada",
            tipo_servico_id=KNOWN_UUID,
            periodicidade=15,
            status="Ativo",
            data_inicio="2026-11-01",
            data_ultima_realizacao=None,
            created_at=d["clock"],
            usuario_solicitante_id="G01",
            ativos=[],
            deletado=False,
        )
        d["servicos"]["S-PONT"] = dict(
            id="S-PONT",
            nome="Calibração Pontual",
            descricao="Calibração inicial",
            tipo_servico_id=KNOWN_UUID,
            periodicidade=0,
            status="Ativo",
            data_inicio="2026-11-01",
            data_ultima_realizacao=None,
            created_at=d["clock"],
            usuario_solicitante_id="G01",
            ativos=[],
            deletado=False,
        )
        d["servicos"]["S-DEL"] = dict(
            id="S-DEL",
            nome="Serviço Removido",
            descricao="Excluído logicamente",
            tipo_servico_id=KNOWN_UUID,
            periodicidade=30,
            status="Ativo",
            data_inicio="2026-11-01",
            data_ultima_realizacao=None,
            created_at=d["clock"],
            usuario_solicitante_id="G01",
            ativos=[],
            deletado=True,
        )
        d["servicos"]["S-OUTRO"] = dict(
            id="S-OUTRO",
            nome="Serviço de Outro Tipo",
            descricao="Pertence a outro tipo",
            tipo_servico_id=OTHER_UUID,
            periodicidade=10,
            status="Ativo",
            data_inicio="2026-11-01",
            data_ultima_realizacao=None,
            created_at=d["clock"],
            usuario_solicitante_id="G01",
            ativos=[],
            deletado=False,
        )
    lab.prepare(prepare)
    ui.driver.get(ui.base_url + "/tipos-servico")
    ui.wait_list()
    return ui


# ## [FP] — Fluxo principal
#
# 1. O ator localiza o tipo de serviço na lista e seleciona visualizar.
#
# 2. O sistema carrega o registro e abre o modal de detalhes.
#
# 3. O ator confere Nome e Descrição do tipo selecionado.
#
# 4. O ator solicita a exportação individual no próprio modal.
#
# 5. O sistema gera `tipo_servico_<id>.pdf` para o UUID selecionado.
#
# 6. O ator fecha o modal e retorna à lista.

@pytest.mark.cenario("UC003", "FP")
def test_visualizar_detalhes_e_exportar_pdf_individual(detalhe_ui, lab):
    before = tipos_state(lab.state())
    ids_antes = detalhe_ui.ids()

    detalhe_ui.detail(KNOWN_UUID)
    fields = detalhe_ui.details()
    assert fields == {
        "Nome": "Inspeção Fotovoltaica",
        "Descrição": "Análise detalhada de módulos e strings",
    }

    path = detalhe_ui.download(individual=True)
    assert path.name == f"tipo_servico_{KNOWN_UUID}.pdf"
    text = " ".join(pdf_text(path).split())
    for esperado in [
        "Nome: Inspeção Fotovoltaica",
        "Descrição: Análise detalhada de módulos e strings",
        "Limpeza de Arranjo Solar",
        "15 dias",
        "Calibração Pontual",
        "Não recorrente",
    ]:
        assert esperado in text
    for excluido in [
        "Serviço Removido",
        "Serviço de Outro Tipo",
        "Manutenção de Inversor",
    ]:
        assert excluido not in text

    detalhe_ui.click('[data-action="close-detail"]')
    detalhe_ui.gone("#details[open]")
    assert detalhe_ui.ids() == ids_antes
    assert tipos_state(lab.state()) == before


# ## [A1] — Registro inexistente, removido ou falha
#
# Ponto de origem: FP.1 ou FP.4.
#
# 1. A visualização ou exportação é solicitada para UUID inexistente, removido
#    logicamente, ou ocorre falha durante a operação.
#
# 2. O sistema apresenta erro e não exibe detalhes ou arquivo como se a operação
#    tivesse sido concluída.

@pytest.mark.cenario("UC003", "A1")
@pytest.mark.parametrize("target_id", [
    "00000000-0000-4000-8000-000000000000",
    REMOVED_UUID,
])
def test_detalhe_e_exportacao_para_registro_inexistente_ou_removido(detalhe_ui, lab, target_id):
    detalhe_ui.detail(KNOWN_UUID)
    previous = detalhe_ui.download(individual=True)
    previous_bytes = previous.read_bytes()

    before = tipos_state(lab.state())
    detalhe_ui.driver.get(detalhe_ui.base_url + "/tipos-servico?detalhe=" + target_id)
    error = detalhe_ui.text("#detail-body .error")
    assert "não encontrado" in error.lower()
    assert "Inspeção Fotovoltaica" not in detalhe_ui.text("#detail-body")

    detalhe_ui.download(individual=True, error=True)
    assert list(detalhe_ui.downloads.iterdir()) == [previous]
    assert previous.read_bytes() == previous_bytes

    res = detalhe_ui.request(f"/api/v1/tipos_servico/{target_id}/export")
    assert res["status"] == 404
    assert "application/pdf" not in (res["type"] or "")
    assert tipos_state(lab.state()) == before


@pytest.mark.cenario("UC003", "A1")
def test_falha_controlada_nos_detalhes_e_exportacao_individual(detalhe_ui, lab):
    before = tipos_state(lab.state())

    lab.fault("tipos.detalhe")
    detalhe_ui.row_action(KNOWN_UUID, "detail")
    detalhe_ui.wait_visible("#details[open]")
    err = detalhe_ui.text("#detail-body .error")
    assert_no_internal_error(err)
    assert "Inspeção Fotovoltaica" not in detalhe_ui.text("#detail-body")
    detalhe_ui.click('[data-action="close-detail"]')
    detalhe_ui.gone("#details[open]")

    detalhe_ui.detail(KNOWN_UUID)
    lab.fault("tipos.exportar_individual")
    detalhe_ui.download(individual=True, error=True)
    assert_no_internal_error(detalhe_ui.text('#notice[data-error="true"]'))
    assert list(detalhe_ui.downloads.iterdir()) == []
    assert tipos_state(lab.state()) == before


# ## [RN1] — Visualização e arquivo individual
#
# O modal mostra Nome e Descrição; ID e Status não são campos visíveis. O PDF
# individual corresponde ao mesmo tipo aberto e inclui seus serviços associados
# não excluídos, quando existentes. Tipo removido não pode ser visualizado nem
# exportado.
#
# Cobertura compartilhada em test_visualizar_detalhes_e_exportar_pdf_individual e
# test_detalhe_e_exportacao_para_registro_inexistente_ou_removido.
