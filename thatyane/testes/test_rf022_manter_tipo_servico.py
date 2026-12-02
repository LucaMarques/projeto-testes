# UC001 — Manter Tipo de Serviço
#
# ## Objetivo
#
# Cadastrar, validar, editar e remover logicamente um Tipo de Serviço durante
# seu ciclo de manutenção.
#
# ## Requisitos relacionados
#
# - US 25724 — Cadastro básico de tipo de serviço.
# - US 25917 — Inclusão visual de tipo de serviço.
# - US 25918 — Editar dados de Tipo de Serviço.
# - US 26979 — Edição visual de Tipo de Serviço.
# - US 25919 — Remoção de Tipo de Serviço.
# - Features 25715, 25911 e 25912.
#
# ## Ator
#
# Usuário autorizado a manter Tipos de Serviço.
#
# ## Preparação e dados
#
# Não existe registro com o nome “Manutenção Preventiva de Painéis”. Para a
# remoção principal, o tipo não possui serviço associado não excluído. Para A5,
# há outro tipo com serviço associado ativo. Cada alternativa usa massa própria.
#
# O identificador é UUID gerado pelo sistema e o instante de criação é mantido
# em UTC. Ambos são dados de persistência: não são preenchidos nem exibidos na
# tela deste módulo.

from uuid import UUID
import pytest
from selenium.webdriver.common.by import By

from functional_tests.support import assert_no_internal_error

pytestmark = pytest.mark.thatyane


def tipos_state(data):
    return {k: dict(v) for k, v in data["tipos"].items()}


@pytest.fixture
def tipos_ui(ui, lab):
    lab.reset("demonstracao")
    def prepare(d):
        d["tipos"]["T_LIVRE"] = dict(
            id="T_LIVRE", nome="Tipo Livre", descricao="Sem serviços vinculados",
            ativo=True, deletado=False, created_at=d["clock"],
        )
        d["tipos"]["T02"]["nome"] = "Manutenção Corretiva"
    lab.prepare(prepare)
    return ui


def open_tipos(ui):
    ui.driver.get(ui.base_url + "/tipos-servico")
    assert ui.driver.find_elements(By.CSS_SELECTOR, '[data-nav="tipos"]'), "Menu Tipos de Serviço ausente"
    ui.wait_list()
    assert ui.text(".page-heading h1") == "Tipos de Serviço"


# ## [FP] — Fluxo principal
#
# 1. O ator acessa Tipos de Serviço e seleciona “Adicionar”.
#
# 2. O sistema abre o formulário com Nome e Descrição, ambos obrigatórios.
#
# 3. O ator informa “Manutenção Preventiva de Painéis” e “Inspeção e manutenção
#    preventiva de painéis solares”, então seleciona “Salvar”.
#
# 4. O sistema valida os dados, gera o identificador, grava o registro ativo e
#    apresenta “Tipo de serviço criado com sucesso!”.
#
# 5. O ator localiza o tipo na lista, seleciona “Editar” e altera o nome para
#    “Manutenção Preventiva de Sistemas Solares”, atualizando a descrição.
#
# 6. O ator salva a edição. O sistema valida os valores, preserva o mesmo ID e
#    apresenta “Tipo de serviço atualizado com sucesso!”.
#
# 7. O ator seleciona “Remover” para o registro atualizado e confirma a ação.
#
# 8. O sistema realiza a exclusão lógica, atualiza a lista e apresenta “Tipo de
#    serviço removido com sucesso!”.
#
# 9. O ator verifica que o tipo removido não aparece nas consultas usuais.

@pytest.mark.cenario("UC001", "FP")
def test_ciclo_completo_cadastrar_editar_e_remover_tipo_servico(tipos_ui, lab):
    open_tipos(tipos_ui)
    tipos_ui.edit()
    tipos_ui.form(
        nome="Manutenção Preventiva de Painéis",
        descricao="Inspeção e manutenção preventiva de painéis solares",
    )
    tipos_ui.save()
    assert "Tipo de serviço criado com sucesso!" in tipos_ui.text('#notice[data-error="false"]')

    state = lab.state()
    created = next(
        t for t in state["tipos"].values()
        if t["nome"] == "Manutenção Preventiva de Painéis" and not t["deletado"]
    )
    type_id = created["id"]
    UUID(type_id)
    assert created["ativo"] is True
    assert created["created_at"] == state["clock"]
    assert type_id in tipos_ui.ids()

    tipos_ui.edit(type_id)
    tipos_ui.form(
        nome="Manutenção Preventiva de Sistemas Solares",
        descricao="Inspeção periódica completa de módulos e inversores solares",
    )
    tipos_ui.save()
    assert "Tipo de serviço atualizado com sucesso!" in tipos_ui.text('#notice[data-error="false"]')

    updated = lab.state()["tipos"][type_id]
    assert updated["id"] == type_id
    assert updated["nome"] == "Manutenção Preventiva de Sistemas Solares"
    assert updated["descricao"] == "Inspeção periódica completa de módulos e inversores solares"

    tipos_ui.row_action(type_id, "delete")
    tipos_ui.confirm()
    assert "Tipo de serviço removido com sucesso!" in tipos_ui.text('#notice[data-error="false"]')
    assert type_id not in tipos_ui.ids()
    assert lab.state()["tipos"][type_id]["deletado"] is True


# ## [A1] — Campo obrigatório ausente
#
# Ponto de origem: FP.3 ou FP.6.
#
# 1. O ator deixa Nome ou Descrição vazio e solicita o salvamento.
#
# 2. O sistema impede o envio e apresenta “Nome é obrigatório” ou “Descrição é
#    obrigatória”, conforme o campo.
#
# 3. Nenhum registro é criado ou alterado.

@pytest.mark.cenario("UC001", "A1")
@pytest.mark.parametrize("edit_id,nome,descricao,esperado", [
    (None, "", "Descrição válida", "Nome é obrigatório"),
    (None, "Nome válido", "", "Descrição é obrigatória"),
    ("T01", "", "Descrição válida", "Nome é obrigatório"),
    ("T01", "Preventiva", "", "Descrição é obrigatória"),
])
def test_campo_obrigatorio_ausente_impede_salvamento(tipos_ui, lab, edit_id, nome, descricao, esperado):
    open_tipos(tipos_ui)
    before = tipos_state(lab.state())
    tipos_ui.edit(edit_id)
    tipos_ui.form(nome=nome, descricao=descricao)
    tipos_ui.save(error=True)
    assert esperado in tipos_ui.text("#record-form .inline-error")
    assert tipos_state(lab.state()) == before


# ## [A2] — Nome duplicado
#
# Ponto de origem: FP.3 ou FP.6.
#
# 1. O ator informa o nome de outro tipo de serviço, inclusive com variação de
#    caixa ou acentuação.
#
# 2. A interface identifica a duplicidade e apresenta “Já existe um tipo de
#    serviço com esse nome”.
#
# 3. O registro em edição não é comparado consigo mesmo; a API também rejeita o
#    nome exatamente repetido.

@pytest.mark.cenario("UC001", "A2")
@pytest.mark.parametrize("edit_id,nome_duplicado", [
    (None, "Preventiva"),
    (None, "preventiva"),
    (None, "Manutencao Corretiva"),
    ("T01", "Manutenção Corretiva"),
])
def test_nome_duplicado_bloqueado_no_cadastro_e_edicao(tipos_ui, lab, edit_id, nome_duplicado):
    open_tipos(tipos_ui)
    before = tipos_state(lab.state())
    tipos_ui.edit(edit_id)
    tipos_ui.form(nome=nome_duplicado, descricao="Outra descrição válida")
    tipos_ui.save(error=True)
    assert "Já existe um tipo de serviço com esse nome" in tipos_ui.text("#record-form .inline-error")
    assert tipos_state(lab.state()) == before


@pytest.mark.cenario("UC001", "A2")
def test_edicao_mantendo_proprio_nome_e_permitida(tipos_ui, lab):
    open_tipos(tipos_ui)
    tipos_ui.edit("T01")
    tipos_ui.form(nome="Preventiva", descricao="Descrição revisada mantendo o próprio nome")
    tipos_ui.save()
    assert lab.state()["tipos"]["T01"]["descricao"] == "Descrição revisada mantendo o próprio nome"


# ## [A3] — Espaços e normalização
#
# Ponto de origem: FP.3 ou FP.6.
#
# 1. No cadastro, o ator informa somente espaços em Nome ou Descrição.
#
# 2. A implementação atual não remove os espaços antes da validação de vazio;
#    sem duplicidade, o cadastro pode ser aceito. Registrar essa limitação.
#
# 3. Na edição, o ator informa espaços externos em valores válidos.
#
# 4. O sistema remove os espaços das extremidades antes de validar e salvar.

@pytest.mark.cenario("UC001", "A3")
def test_espacos_no_cadastro_e_normalizacao_na_edicao(tipos_ui, lab):
    open_tipos(tipos_ui)
    tipos_ui.edit()
    tipos_ui.form(nome="   ", descricao="   ")
    tipos_ui.save()
    criado = next(t for t in lab.state()["tipos"].values() if t["nome"] == "   " and not t["deletado"])

    tipos_ui.edit(criado["id"])
    tipos_ui.form(nome="  Inspeção Elétrica  ", descricao="  Revisão de cabos e conectores  ")
    tipos_ui.save()
    atualizado = lab.state()["tipos"][criado["id"]]
    assert atualizado["nome"] == "Inspeção Elétrica"
    assert atualizado["descricao"] == "Revisão de cabos e conectores"


# ## [A4] — Cancelar operação
#
# Ponto de origem: antes de FP.3, FP.6 ou FP.7.
#
# 1. O ator fecha ou cancela o modal antes de confirmar cadastro, edição ou
#    remoção.
#
# 2. O sistema não envia a operação e preserva o último estado gravado.

@pytest.mark.cenario("UC001", "A4")
def test_cancelar_cadastro_edicao_ou_remocao_preserva_estado(tipos_ui, lab):
    open_tipos(tipos_ui)
    before = tipos_state(lab.state())

    tipos_ui.edit()
    tipos_ui.form(nome="Novo Tipo Cancelado", descricao="Não deve salvar")
    tipos_ui.click('[data-action="close-editor"]')
    tipos_ui.gone("#editor[open]")

    tipos_ui.edit("T01")
    tipos_ui.form(nome="Preventiva Alterada", descricao="Não deve alterar")
    tipos_ui.click('[data-action="close-editor"]')
    tipos_ui.gone("#editor[open]")

    tipos_ui.row_action("T_LIVRE", "delete")
    tipos_ui.wait_visible("#confirmation")
    tipos_ui.click('[data-action="cancel-confirm"]')
    tipos_ui.gone("#confirmation[open]")

    assert tipos_state(lab.state()) == before


# ## [A5] — Remoção impedida por serviço associado
#
# Ponto de origem: FP.7.
#
# 1. O ator confirma a remoção de tipo que possui Serviço associado não excluído.
#
# 2. O sistema bloqueia a remoção, informa o impedimento e mantém o tipo na lista.

@pytest.mark.cenario("UC001", "A5")
def test_remocao_impedida_quando_possui_servico_associado_nao_excluido(tipos_ui, lab):
    open_tipos(tipos_ui)
    before = tipos_state(lab.state())
    tipos_ui.row_action("T01", "delete")
    tipos_ui.confirm(error=True)
    error = tipos_ui.text("#confirmation .inline-error")
    assert "serviço" in error.lower()
    tipos_ui.click('[data-action="cancel-confirm"]')
    tipos_ui.gone("#confirmation[open]")
    assert "T01" in tipos_ui.ids()
    assert tipos_state(lab.state()) == before


# ## [A6] — Registro indisponível ou falha
#
# Ponto de origem: FP.5 ou FP.7.
#
# 1. A edição ou remoção alcança registro inexistente, já removido ou sofre falha.
#
# 2. O sistema apresenta erro, sem mensagem de sucesso, e mantém somente o
#    estado confirmado anteriormente.

@pytest.mark.cenario("UC001", "A6")
def test_falha_controlada_ou_registro_indisponivel_na_edicao_e_remocao(tipos_ui, lab):
    open_tipos(tipos_ui)
    before = tipos_state(lab.state())
    lab.fault("tipos.editar")
    tipos_ui.edit("T_LIVRE")
    tipos_ui.form(nome="Tipo Livre Editado", descricao="Tentativa com falha")
    tipos_ui.save(error=True)
    error = tipos_ui.text("#record-form .inline-error")
    assert_no_internal_error(error)
    tipos_ui.click('[data-action="close-editor"]')
    tipos_ui.gone("#editor[open]")

    lab.fault("tipos.excluir")
    tipos_ui.row_action("T_LIVRE", "delete")
    tipos_ui.confirm(error=True)
    assert_no_internal_error(tipos_ui.text("#confirmation .inline-error"))
    tipos_ui.click('[data-action="cancel-confirm"]')
    tipos_ui.gone("#confirmation[open]")

    assert tipos_state(lab.state()) == before

    for missing_id in ("INEXISTENTE", "T04"):
        res_put = tipos_ui.request(f"/api/v1/tipos_servico/{missing_id}", "PUT", {"nome": "X", "descricao": "Y"})
        res_del = tipos_ui.request(f"/api/v1/tipos_servico/{missing_id}", "DELETE", {})
        assert res_put["status"] == 404
        assert res_del["status"] == 404


# ## [RN1] — Dados e identificação
#
# Nome e Descrição são obrigatórios. O ID é UUID automático; a criação registra
# a data/hora em UTC. Um tipo novo inicia ativo. Esses metadados não devem ser
# substituídos por valores informados pelo ator.
#
# ## [RN2] — Exclusão lógica
#
# A remoção não apaga fisicamente o registro. Tipos excluídos não aparecem em
# listagem, busca ou detalhes. Serviço associado com `deletado=False` impede a
# operação; vínculo isolado de prestador não é impeditivo na implementação atual.

@pytest.mark.cenario("UC001", "RN1")
def test_metadados_uuid_utc_e_ativo_nao_sao_sobrescritos_pelo_cliente(tipos_ui, lab):
    open_tipos(tipos_ui)
    res = tipos_ui.request("/api/v1/tipos_servico/", "POST", {
        "id": "ID-FORJADO",
        "nome": "Limpeza Técnica de Módulos",
        "descricao": "Remoção de sujidade acumulada",
        "ativo": False,
        "deletado": True,
        "created_at": "1999-01-01T00:00:00+00:00",
    })
    assert res["status"] == 201
    created = res["json"]
    assert created["id"] != "ID-FORJADO"
    UUID(created["id"])
    assert created["ativo"] is True
    assert created["deletado"] is False
    assert created["created_at"] == lab.state()["clock"]
    assert not tipos_ui.driver.find_elements(By.CSS_SELECTOR, '#record-form [name="id"], #record-form [name="created_at"]')
