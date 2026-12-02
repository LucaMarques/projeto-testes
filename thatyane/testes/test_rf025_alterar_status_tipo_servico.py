# UC004 — Alterar Status de Tipo de Serviço
#
# ## Objetivo
#
# Alterar o status de um Tipo de Serviço mediante confirmação e conferir a
# persistência do novo valor na listagem.
#
# ## Requisitos relacionados
#
# - US 29533 — Alterar status de Tipo de Serviço.
# - US 25730 — Listagem de tipos de serviços.
# - Feature 25911.
#
# ## Ator
#
# Usuário autorizado a alterar Tipos de Serviço.
#
# ## Preparação e dados
#
# Existe tipo não excluído, inicialmente ativo, com UUID conhecido. As variações
# usam registros independentes.

import pytest
from functional_tests.support import assert_no_internal_error

pytestmark = pytest.mark.thatyane

KNOWN_UUID = "33333333-4444-4555-8666-777777777777"
REMOVED_UUID = "44444444-5555-4666-8777-888888888888"


def tipos_state(data):
    return {k: dict(v) for k, v in data["tipos"].items()}


@pytest.fixture
def status_ui(ui, lab):
    lab.reset("vazio")
    def prepare(d):
        d["tipos"][KNOWN_UUID] = dict(
            id=KNOWN_UUID,
            nome="Monitoramento Remoto",
            descricao="Acompanhamento de telemetria dos inversores",
            ativo=True,
            deletado=False,
            created_at=d["clock"],
        )
        d["tipos"][REMOVED_UUID] = dict(
            id=REMOVED_UUID,
            nome="Tipo Excluído",
            descricao="Não pode ser alterado",
            ativo=True,
            deletado=True,
            created_at=d["clock"],
        )
    lab.prepare(prepare)
    ui.driver.get(ui.base_url + "/tipos-servico")
    ui.wait_list()
    return ui


# ## [FP] — Fluxo principal
#
# 1. O ator localiza o tipo preparado e aciona seu controle de Status.
#
# 2. O sistema apresenta a confirmação, identificando o tipo e o novo estado.
#
# 3. O ator confirma a alteração.
#
# 4. O sistema grava o novo status, fecha a confirmação e informa sucesso.
#
# 5. A lista é atualizada e o ator confere o novo estado no controle do registro.

@pytest.mark.cenario("UC004", "FP")
def test_alterar_status_ativo_para_inativo_e_reativar(status_ui, lab):
    status_ui.row_action(KNOWN_UUID, "type-status")
    status_ui.wait_visible("#confirmation")
    confirm_msg = status_ui.text("#confirm-text")
    assert "Monitoramento Remoto" in confirm_msg
    assert "Inativo" in confirm_msg

    status_ui.confirm()
    assert "sucesso" in status_ui.text('#notice[data-error="false"]').lower()
    row_text = status_ui.row(KNOWN_UUID).text
    assert "Inativo" in row_text
    assert "Ativar" in row_text

    saved = lab.state()["tipos"][KNOWN_UUID]
    assert saved["ativo"] is False
    assert saved["deletado"] is False
    assert saved["nome"] == "Monitoramento Remoto"
    assert saved["descricao"] == "Acompanhamento de telemetria dos inversores"

    # Reativa o mesmo tipo para confirmar alternância booleana nos dois sentidos
    status_ui.row_action(KNOWN_UUID, "type-status")
    status_ui.wait_visible("#confirmation")
    assert "Ativo" in status_ui.text("#confirm-text")
    status_ui.confirm()
    assert lab.state()["tipos"][KNOWN_UUID]["ativo"] is True
    assert "Inativar" in status_ui.row(KNOWN_UUID).text


# ## [A1] — Cancelar ou fechar a confirmação
#
# Ponto de origem: FP.2.
#
# 1. O ator cancela ou fecha o modal antes de confirmar.
#
# 2. O sistema não envia a atualização e mantém o status previamente gravado.

@pytest.mark.cenario("UC004", "A1")
def test_cancelar_confirmacao_preserva_status_anterior(status_ui, lab):
    before = tipos_state(lab.state())
    status_ui.row_action(KNOWN_UUID, "type-status")
    status_ui.wait_visible("#confirmation")
    status_ui.click('[data-action="cancel-confirm"]')
    status_ui.gone("#confirmation[open]")

    assert "Ativo" in status_ui.row(KNOWN_UUID).text
    assert tipos_state(lab.state()) == before


# ## [A2] — Registro indisponível ou falha
#
# Ponto de origem: FP.3.
#
# 1. A atualização alcança tipo inexistente, removido logicamente, ou falha.
#
# 2. O sistema informa o erro sem mensagem de sucesso.
#
# 3. A lista mantém o último status confirmado.

@pytest.mark.cenario("UC004", "A2")
def test_falha_ou_registro_indisponivel_preserva_ultimo_status(status_ui, lab):
    before = tipos_state(lab.state())
    lab.fault("tipos.status")
    status_ui.row_action(KNOWN_UUID, "type-status")
    status_ui.confirm(error=True)
    err = status_ui.text("#confirmation .inline-error")
    assert_no_internal_error(err)
    status_ui.click('[data-action="cancel-confirm"]')
    status_ui.gone("#confirmation[open]")

    assert "Ativo" in status_ui.row(KNOWN_UUID).text
    assert tipos_state(lab.state()) == before

    for missing_id in ("00000000-0000-4000-8000-000000000000", REMOVED_UUID):
        res = status_ui.request(f"/api/v1/tipos_servico/{missing_id}/status", "PATCH", {"ativo": False})
        assert res["status"] == 404
        assert tipos_state(lab.state()) == before


# ## [RN1] — Status
#
# Status é booleano: ativo ou inativo. O cadastro inicia ativo. Alterar status
# não remove o registro, nem altera Nome ou Descrição; tipos ativos e inativos
# continuam na consulta enquanto não forem excluídos logicamente.
#
# Cobertura compartilhada em test_alterar_status_ativo_para_inativo_e_reativar.
