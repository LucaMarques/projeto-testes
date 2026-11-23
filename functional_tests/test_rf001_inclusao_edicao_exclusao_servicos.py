# # UC001 - Manter serviços
# 
# Objetivo: Permitir cadastrar, editar, ativar, inativar e remover logicamente serviços, preservando seus dados e vínculos.
# 
# Requisitos:
# 
# - RF001 - Cadastrar serviço
# - RF005 - Editar serviço e status
# - RF006 - Remover serviço
# 
# Ator:
# 
# - Usuário responsável pela gestão de serviços, autenticado com as permissões das operações utilizadas.
# 
# Preparação: Usar ambiente isolado e dados fictícios. T01 = Preventiva e T02 = Corretiva são tipos ativos, existentes e não excluídos. A01 = Motor e A02 = Bancada são ativos existentes não excluídos; A02 está inativo. Não existe serviço não excluído com o nome do fluxo principal. Cada alternativa parte de uma cópia independente do estado indicado. As negativas de acesso estão somente no UC007.
#

# Infraestrutura e preparação compartilhadas pelos fluxos abaixo.
from copy import deepcopy
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from functional_tests.support import business_state, assert_no_internal_error

pytestmark = pytest.mark.luca
API = "/api/v1/servicos/"


@pytest.fixture
def cadastro(ui, lab):
    lab.reset("luca_cadastro")
    ui.open()
    return ui


def new_service(lab, before):
    current = lab.state()
    ids = set(current["servicos"]) - set(before["servicos"])
    assert len(ids) == 1
    assert current["ordens"] == before["ordens"]
    return current["servicos"][ids.pop()]


def assert_audit(lab, before, id="S01"):
    after = lab.state()
    old, new = before["servicos"][id], after["servicos"][id]
    expected = {k:{"anterior":v,"novo":new[k]} for k,v in old.items() if v != new[k]}
    events = after["auditoria"][len(before["auditoria"]):]
    assert events == ([{"servico_id":id,"usuario_id":"G01","instante":before["clock"],"campos":expected}] if expected else [])


# ## 🟢 [FP] - FLUXO PRINCIPAL
# 
# 1. O ator acessa Serviços, em `/servicos`, e seleciona a opção de adicionar serviço.
# 
# 2. O sistema apresenta o formulário de cadastro, com os campos:
# 
#    - Nome;
#    - Descrição;
#    - Tipo de serviço;
#    - Periodicidade: pontual ou recorrente e, quando recorrente, quantidade e unidade;
#    - Ativos relacionados, permitindo nenhuma, uma ou várias associações;
#    - Data de início;
#    - Última realização;
#    - Opções Salvar e Cancelar.
# 
# 3. O ator preenche Nome com `  Inspeção do motor  `, Descrição com `  Conferir proteção  `, Tipo com T01, recorrência de 1 semana e Ativos com A01. Informa 01/11/2026 como data de início e deixa última realização vazia. O identificador, o solicitante e o instante de criação não são exigidos do ator. [A1] [A2] [A3] [A4]
# 
# 4. O ator seleciona Salvar.
# 
# 5. O sistema valida os campos [RN1], os vínculos [RN2] e a periodicidade [RN3]. Depois da confirmação do cadastro pelo backend, informa o sucesso. O nome salvo é `Inspeção do motor`, a descrição é `Conferir proteção`, a periodicidade é 7 dias e o solicitante é o usuário autenticado.
# 
# 6. O sistema gera um identificador único, anotado como S, e registra a criação em UTC, separadamente do início. [A5]
# 
# 7. O ator acessa a consulta e identifica S. Essa passagem serve para continuar a manutenção; a conferência da listagem pertence ao UC002. Ele pode editar [A6], alterar o status [A9] ou remover S [A11]. Ao final do cadastro, S permanece persistido, sem OS criada por este fluxo.
#

@pytest.mark.cenario("UC001", "FP")
def test_cadastro_principal_com_identidade_datas_e_sem_os(cadastro, lab):
    ui = cadastro
    lab.clock("2026-11-05T01:00:00+00:00")
    before = lab.state()
    ui.edit()
    assert not ui.driver.find_elements(By.CSS_SELECTOR,'#record-form [name="id"], #record-form [name="created_at"], #record-form [name="usuario_solicitante_id"]')
    ui.valid_form()
    ui.save()
    row = new_service(lab, before)
    assert {k:row[k] for k in ("nome","descricao","tipo_servico_id","periodicidade","ativos","data_inicio","data_ultima_realizacao","usuario_solicitante_id","created_at","status","deletado")} == dict(nome="Inspeção do motor",descricao="Conferir proteção",tipo_servico_id="T01",periodicidade=7,ativos=["A01"],data_inicio="2026-11-01",data_ultima_realizacao=None,usuario_solicitante_id="G01",created_at="2026-11-05T01:00:00+00:00",status="Ativo",deletado=False)
    assert row["id"]
    assert row["id"] in ui.ids()
    assert ui.wait_visible('#notice[data-error="false"]').text


# ## 🟠 [A1] - CANCELAR CADASTRO
# 
# 1. Antes de enviar o formulário, o ator seleciona Cancelar.
# 
# 2. O sistema fecha ou abandona o cadastro e nenhum novo serviço é persistido. A alternativa termina sem executar Salvar.
#

# Teste parametrizado compartilhado: [A1], [A10].
@pytest.mark.cenario("UC001", "A1/A10")
@pytest.mark.parametrize("id", [None,"S01"], ids=["cadastro","edicao"])
def test_cancelar_formulario_preserva_estado(cadastro, lab, id):
    before = business_state(lab.state())
    cadastro.edit(id)
    cadastro.valid_form()
    cadastro.click('[data-action="close-editor"]')
    cadastro.gone("#editor[open]")
    assert business_state(lab.state()) == before


# ## 🟠 [A2] - REJEITAR CAMPOS OU VÍNCULOS INVÁLIDOS
# 
# 1. No cadastro, o ator repete tentativas independentes, alterando apenas uma entrada por vez: omite nome, descrição, tipo ou periodicidade; informa nome ou descrição só com espaços; usa nome com 151 caracteres; usa periodicidade negativa ou fracionária; seleciona recorrente com zero; envia tipo inexistente, excluído ou inativo; envia ativo inexistente ou excluído; ou repete A01 na lista de ativos.
# 
# 2. O sistema identifica o campo e a restrição não atendida e rejeita cada tentativa antes da persistência, sem criar serviço nem vínculos parciais. Valores nulos para nome, descrição ou tipo também não satisfazem a obrigatoriedade. A regra não obriga data de início, última realização ou associação de ativos.
#

INVALID_UI = [
    ({"nome":""}, "Nome"), ({"nome":"   "}, "Nome"),
    ({"descricao":""}, "Descrição"), ({"descricao":"   "}, "Descrição"),
    ({"tipo_servico_id":""}, "Tipo"), ({"nome":"x"*151}, "150"),
    ({"quantidade":""}, "Periodicidade"), ({"quantidade":-1,"unidade":"1"}, "Periodicidade"),
    ({"quantidade":"1.5","unidade":"1"}, "Periodicidade"),
    ({"quantidade":0}, "recorrente"), ({"nome":"  Nome ocupado  "}, "nome"),
]


# Teste parametrizado compartilhado: [A2], [A3], [A6].
@pytest.mark.cenario("UC001", "A2/A3/A6")
@pytest.mark.parametrize("id", [None,"S01"], ids=["cadastro","edicao"])
@pytest.mark.parametrize("fields,message", INVALID_UI)
def test_validacoes_do_formulario_sem_persistencia_parcial(cadastro, lab, id, fields, message):
    before = business_state(lab.state())
    cadastro.edit(id)
    cadastro.valid_form(**fields)
    cadastro.save(error=True)
    error = cadastro.text("#record-form .inline-error")
    assert message.casefold() in error.casefold()
    assert_no_internal_error(error)
    assert business_state(lab.state()) == before


INVALID_TECHNICAL = [
    {"nome":None}, {"descricao":None}, {"tipo_servico_id":None},
    {"tipo_servico_id":"T99"}, {"tipo_servico_id":"T04"}, {"tipo_servico_id":"T03"},
    {"ativos":["A99"]}, {"ativos":["A03"]}, {"ativos":["A01","A01"]},
]


# Teste parametrizado compartilhado: [A2], [A6].
@pytest.mark.cenario("UC001", "A2/A6")
@pytest.mark.parametrize("id", [None,"S01"], ids=["cadastro","edicao"])
@pytest.mark.parametrize("invalid", INVALID_TECHNICAL)
def test_payloads_nulos_ou_vinculos_que_formulario_nao_oferece(cadastro, lab, id, invalid):
    lab.prepare(lambda d:d["ativos"]["A03"].update(deletado=True))
    before = business_state(lab.state())
    payload = dict(nome="Novo serviço válido",descricao="Conferir proteção",tipo_servico_id="T01",periodicidade=7,ativos=["A01"]) | invalid
    response = cadastro.request(API+(id or ""), "PUT" if id else "POST", payload)
    assert response["status"] == 400
    label = {"nome":"Nome","descricao":"Descrição","tipo_servico_id":"Tipo","ativos":"Ativo"}[next(iter(invalid))]
    assert label.casefold() in response["json"]["error"].casefold()
    assert_no_internal_error(response["body"])
    assert business_state(lab.state()) == before


@pytest.mark.cenario("UC001", "A2")
@pytest.mark.parametrize("field", ["nome","descricao","tipo_servico_id","periodicidade"])
def test_obrigatorio_omitido_no_payload_de_cadastro(cadastro, lab, field):
    before = business_state(lab.state())
    payload = dict(nome="Novo",descricao="Descrição válida",tipo_servico_id="T01",periodicidade=7)
    del payload[field]
    response = cadastro.request(API,"POST",payload)
    assert response["status"] == 400
    label = {"nome":"Nome","descricao":"Descrição","tipo_servico_id":"Tipo","periodicidade":"Periodicidade"}[field]
    assert label.casefold() in response["json"]["error"].casefold()
    assert business_state(lab.state()) == before


# ## 🟠 [A3] - VERIFICAR NOME DUPLICADO E LIMITES VÁLIDOS
# 
# 1. Existe outro serviço não excluído chamado `Nome ocupado`. Ao tentar cadastrar `  Nome ocupado  `, o sistema remove os espaços externos, detecta a duplicidade e rejeita a inclusão, preservando o registro anterior.
# 
# 2. Em tentativas válidas separadas, o ator usa um nome com exatamente 150 caracteres, outro nome que difere de um existente apenas por maiúsculas/minúsculas e o nome de um serviço já excluído. Cada nome é aceito se não houver outra restrição, pois a unicidade distingue caixa e considera somente serviços não excluídos. O estado final de cada tentativa válida é um novo cadastro confirmado.
#

# Cobertura compartilhada: test_validacoes_do_formulario_sem_persistencia_parcial (implementado em [A2]).

@pytest.mark.cenario("UC001", "A3")
@pytest.mark.parametrize("id", [None,"S01"], ids=["cadastro","edicao"])
@pytest.mark.parametrize("name", ["x"*150,"nome ocupado","Nome reutilizável"], ids=["limite150","caixa_distinta","nome_excluido"])
def test_nomes_validos_no_limite_caixa_e_exclusao(cadastro, lab, name, id):
    before = lab.state()
    cadastro.edit(id)
    if id:
        cadastro.form(nome=name)
    else:
        cadastro.valid_form(nome=name)
    cadastro.save()
    if id:
        assert lab.state()["servicos"][id] == before["servicos"][id] | {"nome":name}
        assert_audit(lab,before)
    else:
        assert new_service(lab,before)["nome"] == name


# ## 🟠 [A4] - CADASTRAR SEM ATIVOS, COM VÁRIOS ATIVOS E OUTRAS PERIODICIDADES
# 
# 1. O ator cadastra serviços com nomes distintos, variando uma condição por tentativa. Com ativos omitidos ou lista vazia, o serviço fica sem vínculos; com A01, fica com um vínculo; com A01 e A02, fica com dois, mesmo A02 estando inativo.
# 
# 2. Para serviço pontual, informa zero; para recorrente, informa separadamente 2 dias, 2 semanas, 2 meses e 2 anos.
# 
# 3. O sistema confirma, respectivamente, 0, 2, 14, 60 e 720 dias, sem interpretar mês e ano como intervalos do calendário. A apresentação da próxima execução é conferida somente no UC004. Cada alternativa termina após seu cadastro confirmado.
#

# Cobertura compartilhada: test_datas_automaticas_utc_e_ativos_omitidos (implementado em [A5]).

@pytest.mark.cenario("UC001", "A4")
@pytest.mark.parametrize("assets", [[],["A01"],["A01","A02"]])
def test_cadastro_quantidade_de_vinculos_inclui_ativo_inativo(cadastro, lab, assets):
    before = lab.state()
    cadastro.edit()
    cadastro.valid_form(ativos=assets)
    cadastro.save()
    assert new_service(lab,before)["ativos"] == assets


@pytest.mark.cenario("UC001", "A4")
@pytest.mark.parametrize("kind,unit,days", [("pontual","1",0),("recorrente","1",2),("recorrente","7",14),("recorrente","30",60),("recorrente","360",720)])
def test_conversoes_da_periodicidade(cadastro, lab, kind, unit, days):
    before = lab.state()
    cadastro.edit()
    cadastro.valid_form(recorrencia=kind,quantidade=0 if kind=="pontual" else 2,unidade=unit)
    cadastro.save()
    assert new_service(lab,before)["periodicidade"] == days


# ## 🟠 [A5] - DATAS AUTOMÁTICAS E FALHA DE CADASTRO
# 
# 1. Em duas tentativas válidas independentes, o ator omite a data de início e a informa como nula. Com o relógio de verificação em 05/11/2026 01:00:00 UTC, o sistema usa 05/11/2026 como início e registra o instante completo em UTC como criação. Se informada, uma última realização válida é mantida no cadastro; se omitida ou nula, permanece ausente.
# 
# 2. Em outra tentativa, o ambiente provoca uma falha interna no salvamento.
# 
# 3. O sistema informa que o cadastro não foi confirmado, sem mensagem de sucesso nem detalhes internos.
# 
# 4. O ator consulta o estado antes de repetir uma solicitação cujo resultado ficou incerto. Essa tentativa não é registrada como cadastro concluído.
#

# Teste parametrizado compartilhado: [A4], [A5].
@pytest.mark.cenario("UC001", "A4/A5")
@pytest.mark.parametrize("start", ["omitido",None])
@pytest.mark.parametrize("last", ["omitido",None,"2026-11-03"])
def test_datas_automaticas_utc_e_ativos_omitidos(cadastro, lab, start, last):
    lab.clock("2026-11-05T01:00:00+00:00")
    before = lab.state()
    payload = dict(nome="Data automática",descricao="Descrição válida",tipo_servico_id="T01",periodicidade=7)
    if start != "omitido": payload["data_inicio"] = start
    if last != "omitido": payload["data_ultima_realizacao"] = last
    response = cadastro.request(API,"POST",payload)
    assert response["status"] == 201
    row = new_service(lab,before)
    assert row["data_inicio"] == "2026-11-05"
    assert row["created_at"] == "2026-11-05T01:00:00+00:00"
    assert row["data_ultima_realizacao"] == (None if last=="omitido" else last)
    assert row["ativos"] == []


# Teste parametrizado compartilhado: [A5], [A10], [A13].
@pytest.mark.cenario("UC001", "A5/A10/A13")
@pytest.mark.parametrize("operation", ["criar","editar","status","excluir"])
def test_falhas_de_escrita_nao_confirmam_sucesso(cadastro, lab, operation):
    before = business_state(lab.state())
    lab.fault("servicos."+operation)
    if operation in ("criar","editar"):
        cadastro.edit(None if operation=="criar" else "S01")
        cadastro.valid_form()
        cadastro.save(error=True)
        error = cadastro.text("#record-form .inline-error")
    else:
        cadastro.row_action("S01","service-status" if operation=="status" else "delete")
        cadastro.confirm(error=True)
        error = cadastro.text("#confirmation .inline-error")
    assert_no_internal_error(error)
    assert business_state(lab.state()) == before
    assert not cadastro.driver.find_elements(By.CSS_SELECTOR,'#notice[data-error="false"]:not([hidden])')


# ## 🟠 [A6] - EDITAR DADOS E PRESERVAR CAMPOS OMITIDOS
# 
# 1. Com S existente e não excluído, o ator seleciona Editar.
# 
# 2. O sistema carrega os campos com os dados de S.
# 
# 3. O ator muda o nome para `Inspeção do motor revisada`, a descrição para `Conferir proteção e fixações` e a periodicidade para 14 dias; mantém os demais campos sem alteração.
# 
# 4. Ao salvar, o sistema aplica as mesmas validações de nome, descrição, tipo, ativos e periodicidade de [A2] e [A3], agora ao pedido de edição, e confirma a gravação antes de informar sucesso. Para cada entrada inválida dessas alternativas, a edição é rejeitada e o serviço anterior permanece intacto. Manter o próprio nome não causa conflito consigo mesmo.
# 
# 5. O ator reabre S e verifica nome, descrição e 14 dias atualizados, com o mesmo identificador, tipo, ativos, status, solicitante, criação e datas anteriores. Em uma edição parcial independente, envia apenas descrição `Revisão parcial`: os campos omitidos conservam seus valores.
# 
# 6. O sistema registra auditoria somente das mudanças efetivas. [RN4] [A7] [A8] [A10]
#

# Cobertura compartilhada: test_validacoes_do_formulario_sem_persistencia_parcial (implementado em [A2]).
# Cobertura compartilhada: test_payloads_nulos_ou_vinculos_que_formulario_nao_oferece (implementado em [A2]).
# Cobertura compartilhada: test_manter_nome_e_status_nao_cria_auditoria_ficticia (implementado em [A9]).

@pytest.mark.cenario("UC001", "A6")
def test_editar_campos_preservar_demais_e_auditar(cadastro, lab):
    ui = cadastro
    before = lab.state()
    ui.edit("S01")
    assert ui.driver.find_element(By.CSS_SELECTOR,'#record-form [name="nome"]').get_attribute("value") == "Revisão de painéis"
    ui.form(nome="Inspeção do motor revisada",descricao="Conferir proteção e fixações",quantidade=14,unidade="1")
    ui.save()
    after = lab.state()
    expected = before["servicos"]["S01"] | dict(nome="Inspeção do motor revisada",descricao="Conferir proteção e fixações",periodicidade=14)
    assert after["servicos"]["S01"] == expected
    assert after["ordens"] == before["ordens"]
    assert_audit(lab,before)
    ui.edit("S01")
    for field in ("nome","descricao","quantidade"):
        assert ui.driver.find_element(By.CSS_SELECTOR,f'#record-form [name="{field}"]').get_attribute("value") == str(expected["periodicidade" if field=="quantidade" else field])


# Teste parametrizado compartilhado: [A6], [A7].
@pytest.mark.cenario("UC001", "A6/A7")
def test_edicao_parcial_preserva_omitidos_e_tipo_inativado(cadastro, lab):
    lab.prepare(lambda d:d["tipos"]["T01"].update(ativo=False))
    before = lab.state()
    response = cadastro.request(API+"S01","PUT",{"descricao":"Revisão parcial"})
    assert response["status"] == 200
    assert lab.state()["servicos"]["S01"] == before["servicos"]["S01"] | {"descricao":"Revisão parcial"}
    assert_audit(lab,before)
    unchanged = business_state(lab.state())
    assert cadastro.request(API+"S01","PUT",{"tipo_servico_id":"T03"})["status"] == 400
    assert business_state(lab.state()) == unchanged
    assert cadastro.request(API+"S01","PUT",{"tipo_servico_id":"T02"})["status"] == 200
    assert lab.state()["servicos"]["S01"]["tipo_servico_id"] == "T02"


# ## 🟠 [A7] - SUBSTITUIR VÍNCULOS E TRATAR DATAS NULAS
# 
# 1. Em cópias de S com A01 e última realização 05/11/2026, o ator realiza edições independentes: envia ativos A02; envia A01 e A02; envia lista vazia; e omite a lista. O sistema, respectivamente, substitui por A02, mantém os dois vínculos, remove todos e preserva A01. Ao manter os ativos no formulário, a interface usa seus IDs; se não os tiver, deve consultá-los antes do envio, sem reconstruir vínculos por nome.
# 
# 2. Em outra cópia, o ator altera a data de início para 03/11/2026 e a última realização para 06/11/2026 e salva; ambas são atualizadas. Depois envia início nulo e última realização nula: o início permanece 03/11/2026 e a última realização é limpa. Omitir qualquer um desses campos preserva seu valor anterior.
# 
# 3. Se T01 foi inativado após o cadastro, uma edição que omite tipo mantém T01. Uma troca de tipo exige um novo tipo ativo e não excluído. Cada tentativa aceita encerra com valores persistidos e auditoria das mudanças reais.
#

# Cobertura compartilhada: test_edicao_parcial_preserva_omitidos_e_tipo_inativado (implementado em [A6]).

@pytest.mark.cenario("UC001", "A7")
@pytest.mark.parametrize("assets", [["A02"],["A01","A02"],[]])
def test_substituir_vinculos_por_ids(cadastro, lab, assets):
    lab.prepare(lambda d:d["servicos"]["S01"].update(ativos=["A01"],data_ultima_realizacao="2026-11-05"))
    before = lab.state()
    cadastro.edit("S01")
    cadastro.form(ativos=assets)
    cadastro.save()
    assert lab.state()["servicos"]["S01"] == before["servicos"]["S01"] | {"ativos":assets}
    assert_audit(lab,before)


@pytest.mark.cenario("UC001", "A7")
def test_omitir_vinculos_e_datas_preserva_valores_preenchidos(cadastro, lab):
    lab.prepare(lambda d:d["servicos"]["S01"].update(ativos=["A01"],data_ultima_realizacao="2026-11-05"))
    before = lab.state()
    response = cadastro.request(API+"S01","PUT",{"descricao":"Revisão parcial"})
    assert response["status"] == 200
    assert lab.state()["servicos"]["S01"] == before["servicos"]["S01"] | {"descricao":"Revisão parcial"}
    assert_audit(lab,before)


@pytest.mark.cenario("UC001", "A7")
def test_edicao_datas_preenchidas_nulas_e_omitidas(cadastro, lab):
    lab.prepare(lambda d:d["servicos"]["S01"].update(ativos=["A01"],data_ultima_realizacao="2026-11-05"))
    before = lab.state()
    cadastro.edit("S01")
    cadastro.form(data_inicio="2026-11-03",data_ultima_realizacao="2026-11-06")
    cadastro.save()
    assert lab.state()["servicos"]["S01"] == before["servicos"]["S01"] | dict(data_inicio="2026-11-03",data_ultima_realizacao="2026-11-06")
    assert_audit(lab,before)
    before = lab.state()
    assert cadastro.request(API+"S01","PUT",{"data_inicio":None,"data_ultima_realizacao":None})["status"] == 200
    assert lab.state()["servicos"]["S01"] == before["servicos"]["S01"] | {"data_ultima_realizacao":None}
    assert_audit(lab,before)
    before = lab.state()
    assert cadastro.request(API+"S01","PUT",{"descricao":"Somente descrição"})["status"] == 200
    assert lab.state()["servicos"]["S01"] == before["servicos"]["S01"] | {"descricao":"Somente descrição"}
    assert_audit(lab,before)


# ## 🟠 [A8] - REFLETIR OS ATIVOS ATUAIS NAS OS VINCULADAS
# 
# 1. Usar uma cópia de S com uma OS O01 já vinculada. Anotar os ativos atuais e os valores de identificador, custo, datas e status de O01, sem criar ou editar OS.
# 
# 2. O ator edita somente os vínculos de S, trocando A01 por A02, e confirma. Ao consultar os ativos associados a O01, verifica A02 conforme os vínculos atuais de S. Identificador, custo, datas e status de O01 permanecem iguais aos valores anotados. A alteração não cria uma cópia histórica dos ativos nem modifica automaticamente os demais campos da OS. A alternativa termina com o vínculo de S alterado e a OS preservada.
#

@pytest.mark.cenario("UC001", "A8")
def test_os_reflete_vinculos_atuais_sem_modificar_os(cadastro, lab):
    def prepare(d):
        d["servicos"]["S01"]["ativos"] = ["A01"]
        d["ordens"]["O01"] = deepcopy(d["ordens"]["VINCULO1"]) | dict(id="O01",servico_id="S01")
    lab.prepare(prepare)
    before = lab.state()
    cadastro.edit("S01")
    cadastro.form(ativos=["A02"])
    cadastro.save()
    cadastro.detail("S01")
    cadastro.detail_tab("orders")
    cadastro.click('[data-action="linked-order"][data-id="O01"]')
    cadastro.wait_detail()
    assert cadastro.details()["Identificador"] == "O01"
    cadastro.detail_tab("assets")
    cadastro.expand_assets()
    assert "A02" in cadastro.text("#detail-body")
    assert "A01" not in cadastro.text("#detail-body")
    assert lab.state()["ordens"] == before["ordens"]
    assert_audit(lab,before)


# ## 🟠 [A9] - ATIVAR OU INATIVAR SERVIÇO
# 
# 1. O ator solicita a mudança de S para Inativo e confirma.
# 
# 2. O sistema persiste Inativo, atualiza a apresentação e registra usuário, instante UTC e valores anterior/novo na auditoria. Em uma cópia inicialmente Inativa, confirma Ativo e observa o resultado inverso.
# 
# 3. Em tentativa separada, cancela a confirmação: o status anterior e os demais campos são preservados, sem auditoria de alteração concluída. Salvar o mesmo status já existente não gera uma mudança fictícia. A atualização pelo formulário e a rota específica de status observam essas mesmas condições.
#

# Teste parametrizado compartilhado: [A6], [A9].
@pytest.mark.cenario("UC001", "A6/A9")
def test_manter_nome_e_status_nao_cria_auditoria_ficticia(cadastro, lab):
    before = business_state(lab.state())
    cadastro.edit("S01")
    cadastro.save()
    assert business_state(lab.state()) == before
    assert cadastro.request(API+"S01/status","PATCH",{"status":"Ativo"})["status"] == 200
    assert business_state(lab.state()) == before


@pytest.mark.cenario("UC001", "A9")
@pytest.mark.parametrize("initial,target", [("Ativo","Inativo"),("Inativo","Ativo")])
@pytest.mark.parametrize("via", ["acao","formulario"])
def test_confirmar_alteracao_status_nas_duas_interfaces(cadastro, lab, initial, target, via):
    lab.prepare(lambda d:d["servicos"]["S01"].update(status=initial))
    cadastro.open()
    before = lab.state()
    if via == "formulario":
        cadastro.edit("S01")
        cadastro.form(status=target)
        cadastro.click('#record-form button[type=submit]')
    else:
        cadastro.row_action("S01","service-status")
    cadastro.confirm()
    assert lab.state()["servicos"]["S01"] == before["servicos"]["S01"] | {"status":target}
    assert target in cadastro.row("S01").text
    assert_audit(lab,before)


# Teste parametrizado compartilhado: [A9], [A12].
@pytest.mark.cenario("UC001", "A9/A12")
@pytest.mark.parametrize("action", ["service-status","status-form","delete"])
@pytest.mark.parametrize("cancel", ["botao","escape"])
def test_cancelar_confirmacao_sem_auditoria(cadastro, lab, action, cancel):
    before = business_state(lab.state())
    if action == "status-form":
        cadastro.edit("S01")
        cadastro.form(status="Inativo")
        cadastro.click('#record-form button[type=submit]')
    else:
        cadastro.row_action("S01",action)
    cadastro.wait_visible("#confirmation[open]")
    if cancel == "botao": cadastro.click('[data-action="cancel-confirm"]')
    else: cadastro.driver.switch_to.active_element.send_keys(Keys.ESCAPE)
    cadastro.gone("#confirmation[open]")
    assert business_state(lab.state()) == before
    if action == "status-form":
        cadastro.click('[data-action="close-editor"]')
    assert "S01" in cadastro.ids()


# ## 🟠 [A10] - CANCELAR EDIÇÃO, TRATAR FALHA OU SERVIÇO INDISPONÍVEL
# 
# 1. Antes de enviar a edição, o ator modifica o formulário e seleciona Cancelar.
# 
# 2. O sistema descarta as mudanças locais, preserva S e não registra edição concluída.
# 
# 3. Em tentativas independentes de edição e de mudança de status, o ambiente provoca falha interna.
# 
# 4. O sistema informa que as alterações não foram salvas ou confirmadas, sem sucesso nem detalhes internos.
# 
# 5. O ator verifica o estado antes de repetir. Rejeição de validação preserva os dados anteriores; uma resposta incerta não é tratada como confirmação.
# 
# 6. Se o serviço foi excluído ou o identificador não existe, abrir a edição, enviar a atualização ou alterar status resulta em indicação de não encontrado, sem recriar o registro nem atualizar outro serviço.
#

# Cobertura compartilhada: test_cancelar_formulario_preserva_estado (implementado em [A1]).
# Cobertura compartilhada: test_falhas_de_escrita_nao_confirmam_sucesso (implementado em [A5]).

# Teste parametrizado compartilhado: [A10], [A13].
@pytest.mark.cenario("UC001", "A10/A13")
@pytest.mark.parametrize("id", ["INEXISTENTE","EXCLUIDO"])
@pytest.mark.parametrize("method,suffix,payload", [("PUT","",{"descricao":"Alteração"}),("PATCH","/status",{"status":"Inativo"}),("DELETE","",None)])
def test_escrita_em_servico_indisponivel(cadastro, lab, id, method, suffix, payload):
    before = business_state(lab.state())
    response = cadastro.request(API+id+suffix,method,payload)
    assert response["status"] == 404
    assert "não encontrado" in response["json"]["error"].lower()
    assert business_state(lab.state()) == before


@pytest.mark.cenario("UC001", "A10")
@pytest.mark.parametrize("deleted", [False,True], ids=["inexistente","excluido"])
def test_abrir_edicao_de_servico_que_ficou_indisponivel(cadastro, lab, deleted):
    def prepare(d):
        if deleted: d["servicos"]["S01"]["deletado"] = True
        else: del d["servicos"]["S01"]
    lab.prepare(prepare)
    before = business_state(lab.state())
    cadastro.row_action("S01","edit")
    assert "não encontrado" in cadastro.text('#notice[data-error="true"]').lower()
    assert not cadastro.driver.find_elements(By.CSS_SELECTOR,"#editor[open]")
    assert business_state(lab.state()) == before


# ## 🟠 [A11] - REMOVER SERVIÇO COM CONFIRMAÇÃO
# 
# 1. O ator localiza S e seleciona Remover.
# 
# 2. O sistema apresenta a identificação de S e as opções Confirmar e Cancelar.
# 
# 3. O ator confirma. Não havendo nenhuma OS vinculada, o sistema marca S como excluído e preserva seu registro. Somente após a confirmação do backend, informa o sucesso e consulta novamente a lista com os filtros vigentes. S deixa de aparecer nesse resultado. O ator não precisa limpar os filtros nem perder o contexto da consulta. [A12] [A13]
#

@pytest.mark.cenario("UC001", "A11")
def test_remocao_logica_confirmada_preserva_filtro(cadastro, lab):
    cadastro.filters(status="Ativo")
    before = lab.state()
    cadastro.row_action("S01","delete")
    assert "S01" in cadastro.text("#confirm-text")
    cadastro.confirm()
    after = lab.state()
    assert after["servicos"]["S01"] == before["servicos"]["S01"] | {"deletado":True}
    assert {k:v for k,v in after["servicos"].items() if k != "S01"} == {k:v for k,v in before["servicos"].items() if k != "S01"}
    assert after["ordens"] == before["ordens"]
    assert "S01" not in cadastro.ids()
    assert cadastro.driver.find_element(By.CSS_SELECTOR,'#filter-form [name="status"]').get_attribute("value") == "Ativo"
    assert "status=Ativo" in cadastro.driver.current_url


# ## 🟠 [A12] - CANCELAR OU BLOQUEAR A REMOÇÃO
# 
# 1. Se o ator seleciona Cancelar na confirmação, S permanece sem qualquer alteração e continua disponível na consulta.
# 
# 2. Para verificar o impedimento, usar três serviços já preparados, cada um com uma OS vinculada: Aberta, Cancelada e excluída logicamente.
# 
# 3. O ator confirma a remoção de cada serviço em tentativa independente.
# 
# 4. O sistema bloqueia todas, informa que o vínculo impede a exclusão e mantém serviços e relações intactos. A ocultação de OS excluída nas consultas não remove esse impedimento.
#

# Cobertura compartilhada: test_cancelar_confirmacao_sem_auditoria (implementado em [A9]).

@pytest.mark.cenario("UC001", "A12")
@pytest.mark.parametrize("id", ["B1","B2","B3"], ids=["os_aberta","os_cancelada","os_excluida"])
def test_bloquear_remocao_com_qualquer_os_vinculada(cadastro, lab, id):
    before = business_state(lab.state())
    cadastro.row_action(id,"delete")
    cadastro.confirm(error=True)
    assert "vincul" in cadastro.text("#confirmation .inline-error").lower()
    assert business_state(lab.state()) == before


# ## 🟠 [A13] - FALHA DE REMOÇÃO OU SERVIÇO NÃO ENCONTRADO
# 
# 1. Se ocorrer falha interna ao remover, o sistema informa que a operação não foi confirmada, não exibe sucesso e não apresenta a lista como se uma exclusão tivesse sido concluída.
# 
# 2. O ator consulta o estado antes de repetir.
# 
# 3. Se o identificador solicitado não existe ou já está excluído, o sistema indica não encontrado e não remove outro registro. As alternativas terminam sem afirmar exclusão bem-sucedida.
#

# Cobertura compartilhada: test_falhas_de_escrita_nao_confirmam_sucesso (implementado em [A5]).
# Cobertura compartilhada: test_escrita_em_servico_indisponivel (implementado em [A10]).

# ## 🟣 [RN1] - NOME E DESCRIÇÃO
# 
# Nome, descrição, tipo e periodicidade são obrigatórios. Nome e descrição devem ter espaços externos removidos antes da validação e gravação e não podem ficar vazios. O nome aceita até 150 caracteres. A verificação de duplicidade distingue maiúsculas/minúsculas, ignora serviços excluídos e desconsidera o próprio serviço na edição.
#

# ## 🟣 [RN2] - TIPOS E ATIVOS
# 
# Novo vínculo de tipo exige tipo existente, ativo e não excluído. Tipo já associado e depois inativado pode ser mantido quando omitido na edição. Ativos são opcionais, vinculados por IDs existentes e não excluídos, sem repetição. Inatividade do ativo não equivale a exclusão.
#

# ## 🟣 [RN3] - PERIODICIDADE E DATAS DE CADASTRO
# 
# Periodicidade é inteira e não negativa, armazenada em dias: pontual = 0 e recorrente > 0. Conversões: dia = 1, semana = 7, mês = 30 e ano = 360. Data de início omitida ou nula usa a data atual UTC. Última realização é opcional. Criação é um instante UTC independente do início.
#

# ## 🟣 [RN4] - EDIÇÃO E AUDITORIA
# 
# Campo omitido mantém o anterior; início nulo mantém o anterior; última realização nula limpa o campo; lista de ativos informada substitui os vínculos e lista vazia remove todos. Para cada edição confirmada, a auditoria contém serviço, usuário, instante UTC e campos alterados com valores anterior/novo, incluindo status e IDs dos vínculos. Rejeição, cancelamento ou ausência de mudança efetiva não produz registro de alteração concluída. A auditoria é verificada por evidência autorizada, sem exigir uma tela não definida.
#

# ## 🟣 [RN5] - CONFIRMAÇÃO E REMOÇÃO LÓGICA
# 
# Sucesso depende da confirmação da operação. Falhas não expõem detalhes internos; rejeições preservam o estado anterior. Remoção é lógica e qualquer OS vinculada a impede. 
#
