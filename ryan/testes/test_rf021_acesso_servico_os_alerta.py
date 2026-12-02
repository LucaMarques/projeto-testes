# # UC010 — Acessar serviço ou OS a partir do alerta
# 
# ## Objetivo
# 
# Acessar serviço ou OS a partir do alerta e conferir o resultado previsto nos critérios relacionados.
# 
# ## Requisitos relacionados
# 
# RF03013 — Consulta e acompanhamento de alertas.
# 
# Critérios do OpenProject — #25253
# 
# ## Ator
# 
# Gestor técnico.
# 
# ## Preparação e dados
# 
# A01 vinculado ao serviço S01; A02 vinculado à OS OS02 do serviço S02. G01 é destinatário e tem acesso aos dois destinos na preparação. Os identificadores são conhecidos para impedir confusão entre registros.
# 
# Cada alternativa restaura sua própria massa. Os identificadores são fictícios. Esta especificação não relata execução de testes.
# 
# ## [FP] — Fluxo principal
# 
# 1. O gestor acessa a lista e identifica A01 pelo serviço e data prevista.
# 
# 2. O gestor procura o acesso direto ao serviço associado a A01, exigido pelo CA25253.
# 
# 3. O gestor aciona o acesso de A01; se a interface não o oferecer, registrar divergência, sem simular sucesso por navegação manual.
# 
# 4. O sistema apresenta a página de S01.
# 
# 5. O gestor confere o identificador e o nome do serviço e verifica que o destino corresponde ao vínculo do alerta.
# 
# 6. O gestor retorna à área de alertas e identifica A02.
# 
# 7. O gestor aciona o acesso à OS relacionada a A02.
# 
# 8. O sistema apresenta OS02; o gestor compara o identificador e o serviço S02 com a preparação.
# 
# 9. O responsável verifica que apenas consultar o destino não foi tratado como conclusão da manutenção; efeitos de leitura ou tratamento precisam de regra específica.
# 
# ## [A1] — Dois alertas para destinos distintos
# 
# Ponto de origem: FP.3.
# 
# 1. Preparar dois alertas de serviços diferentes com nomes semelhantes.
# 
# 2. Acionar cada acesso em uma consulta independente.
# 
# 3. Conferir os identificadores dos destinos, evitando validar apenas o nome exibido.
# 
# 4. Retomar FP.5 para cada vínculo.
# 
# ## [A2] — Destino removido ou sem acesso — pendência
# 
# Ponto de origem: FP.3.
# 
# 1. Preparar independentemente um destino removido e outro sem permissão para G01.
# 
# 2. Registrar a condição e o comportamento ao acionar o acesso.
# 
# 3. Esclarecer em D11 a resposta esperada para cada situação, sem inventar mensagem ou permissão.
# 
# 4. Encerrar esta alternativa sem considerar a abertura de outro registro como sucesso.
# 
# ## [RN1] — Regras de negócio
# 
# O alerta permite acesso direto à página do serviço ou da OS relacionada, conforme #25253.
# 
# 
# ## Resultados e critérios de verificação
# 
# - Conferir os valores, identidades e estados especificados em cada passo do fluxo; a mera ausência de erro não comprova o resultado.
# - Registrar a referência completa do passo, por exemplo UC010/FP.3, para qualquer divergência.
# - Alternativas com lacuna normativa permanecem pendentes de esclarecimento; não equivalem a testes aprovados.
# 
# ## Referências e autoria
# 
# Requisitos: [RF03011–RF03013](../requisitos/requisitos-funcionais.md). Dúvidas: [pendências](../docs/pendencias.md). Implementação consultada: [evidências](../docs/evidencias-bvapp.md).
# 
# Responsável: Ryan Monteiro Gomes.
# 

import pytest
from ryan.testes.ryan_support import abrir_feed, preparar


pytestmark = pytest.mark.ryan


@pytest.mark.parametrize("alerta,destino", [("A01", "S01"), ("A02", "OS02")])
@pytest.mark.cenario("UC010", "FP")
def test_abrir_destino_vinculado(ui, lab, alerta, destino):
    preparar(lab, "ryan_feed")
    abrir_feed(ui)
    ui.click(f"#feed [data-alert-id='{alerta}'] a")
    assert destino == ui.text("#detail-body dd")


@pytest.mark.cenario("UC010", "A1")
@pytest.mark.parametrize("alerta,destino", [("A01", "S01"), ("A02", "S02")])
def test_servicos_com_nomes_parecidos_abrem_pelo_id(ui, lab, alerta, destino):
    preparar(lab, "ryan_feed")

    def preparar_destinos(dados):
        for id_alerta, id_servico in (("A01", "S01"), ("A02", "S02")):
            nome = "Revisão da bomba " + id_servico[-1]
            dados["servicos"][id_servico]["nome"] = nome
            dados["alertas"][id_alerta].update(titulo=nome, destino_tipo="servico", destino_id=id_servico)

    lab.prepare(preparar_destinos)
    abrir_feed(ui)
    ui.click(f"#feed [data-alert-id='{alerta}'] a")
    assert destino == ui.text("#detail-body dd")
