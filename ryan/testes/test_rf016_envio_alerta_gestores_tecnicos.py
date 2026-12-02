# # UC005 — Enviar alerta aos gestores técnicos
# 
# ## Objetivo
# 
# Enviar alerta aos gestores técnicos e conferir o resultado previsto nos critérios relacionados.
# 
# ## Requisitos relacionados
# 
# RF03012 — Envio de alertas de manutenção preventiva.
# 
# Critérios do OpenProject — #25229
# 
# ## Ator
# 
# Sistema e gestores técnicos.
# 
# ## Preparação e dados
# 
# G01 e G02 possuem perfil Gestor Técnico. U01 não possui esse perfil e é solicitante de S01. U02 também não possui esse perfil. A01 foi gerado para S01; todos os usuários da massa estão ativos.
# 
# Cada alternativa restaura sua própria massa. Os identificadores são fictícios. Esta especificação não relata execução de testes.
# 
# ## [FP] — Fluxo principal
# 
# 1. O sistema recebe A01 após a geração do alerta de manutenção.
# 
# 2. O sistema identifica os usuários com perfil Gestor Técnico na massa: G01 e G02.
# 
# 3. O sistema define G01 e G02 como destinatários de A01.
# 
# 4. O sistema disponibiliza a notificação interna para G01.
# 
# 5. O responsável acessa a área de notificações com G01 e localiza A01 pelo serviço e data.
# 
# 6. O responsável repete a consulta em sessão independente de G02 e localiza o mesmo alerta destinado a esse gestor.
# 
# 7. O responsável consulta as notificações de U01, solicitante sem perfil Gestor Técnico.
# 
# 8. O responsável verifica que A01 não foi enviado a U01 nem a U02 por esta regra.
# 
# 9. O responsável compara destinatários esperados e observados: todos os gestores da massa recebem; nenhum usuário exclusivamente de outro perfil recebe.
# 
# ## [A1] — Gestor com outro perfil adicional
# 
# Ponto de origem: FP.2.
# 
# 1. Preparar G01 com Gestor Técnico e um segundo perfil.
# 
# 2. Gerar novo alerta elegível em base independente.
# 
# 3. Conferir que G01 continua incluído entre os destinatários por possuir Gestor Técnico.
# 
# 4. Retomar FP.4 com esse usuário.
# 
# ## [A2] — Sem gestores — pendência
# 
# Ponto de origem: FP.2.
# 
# 1. Preparar base sem usuário com perfil Gestor Técnico.
# 
# 2. Identificar que o conjunto permitido de destinatários está vazio.
# 
# 3. Esclarecer em D06 se o sistema mantém o alerta sem destinatário, registra impedimento ou adota outra ação.
# 
# 4. Não enviar ao solicitante como substituição presumida; encerrar a alternativa.
# 
# ## [RN1] — Regras de negócio
# 
# O envio é exclusivo para perfil Gestor Técnico pelo #25229. A US #25236 explicita todos os usuários desse perfil.
# 
# 
# ## Resultados e critérios de verificação
# 
# - Conferir os valores, identidades e estados especificados em cada passo do fluxo; a mera ausência de erro não comprova o resultado.
# - Registrar a referência completa do passo, por exemplo UC005/FP.3, para qualquer divergência.
# - Alternativas com lacuna normativa permanecem pendentes de esclarecimento; não equivalem a testes aprovados.
# 
# ## Referências e autoria
# 
# Requisitos: [RF03011–RF03013](../requisitos/requisitos-funcionais.md). Dúvidas: [pendências](../docs/pendencias.md). Implementação consultada: [evidências](../docs/evidencias-bvapp.md).
# 
# Responsável: Ryan Monteiro Gomes.
# 

import json
from http.cookiejar import CookieJar
from urllib.request import HTTPCookieProcessor, Request, build_opener

import pytest
from ryan.testes.ryan_support import executar, preparar


pytestmark = pytest.mark.ryan


@pytest.mark.cenario("UC005", "A1")
def test_gestor_com_segundo_perfil_recebe(lab):
    preparar(lab, "ryan_calculo")
    lab.prepare(lambda dados: dados["users"]["G01"]["perfis"].append("Solicitante"))
    executar(lab)
    alertas = lab.state()["alertas"]
    assert alertas
    assert all("G01" in a["destinatarios"] for a in alertas.values())


@pytest.mark.cenario("UC005", "FP")
def test_somente_gestores_ativos_recebem(lab, base_url):
    preparar(lab, "ryan_calculo")
    executar(lab)
    alertas = lab.state()["alertas"]
    assert len(alertas) == 2
    for alerta in alertas.values():
        assert sorted(alerta["destinatarios"]) == ["G01", "G02"]
    for usuario in ("G01", "G02", "U01", "U02"):
        sessao = build_opener(HTTPCookieProcessor(CookieJar()))
        login = Request(base_url + "/api/session",
                        data=json.dumps({"user_id": usuario}).encode(),
                        headers={"Content-Type": "application/json"})
        with sessao.open(login, timeout=5) as resposta:
            assert json.load(resposta)["user"]["id"] == usuario
        with sessao.open(base_url + "/api/v1/alertas", timeout=5) as resposta:
            recebidos = {item["id"] for item in json.load(resposta)}
        assert recebidos == (set(alertas) if usuario in {"G01", "G02"} else set())
