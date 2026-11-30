# UC002 — Consultar, Pesquisar, Ordenar, Paginar e Exportar Tipos de Serviço
#
# ## Objetivo
#
# Consultar os tipos de serviço e verificar busca, ordenação, paginação e
# exportação como controles de uma única consulta.
#
# ## Requisitos relacionados
#
# - US 25730 — Listagem de tipos de serviços.
# - US 25913 — Consulta de Tipos de Serviço.
# - US 26980 — Exportar Tipos de Serviço.
# - US 28369 — Pesquisar e Filtrar Tipos de Serviço.
# - Feature 25728.
#
# ## Ator
#
# Usuário autorizado a consultar Tipos de Serviço.
#
# ## Preparação e dados
#
# Existem 25 tipos não excluídos, com nomes e descrições distintos; pelo menos
# 12 correspondem ao termo “Preventiva”. Há UUID conhecido para um dos registros
# e há registros de controle fora da busca. Os dados são planejados para
# documentação, sem execução de testes.
#
# ## [FP] — Fluxo principal
#
# 1. O ator acessa a lista de Tipos de Serviço.
#
# 2. O sistema apresenta Nome, Descrição, Status e Ações, ordenados por Nome
#    crescente, com dez itens por página e o indicador da paginação.
#
# 3. O ator busca “Preventiva” e aplica a consulta.
#
# 4. O sistema retorna à primeira página e apresenta somente os tipos
#    correspondentes ao termo.
#
# 5. O ator ordena o resultado por Descrição e alterna a direção.
#
# 6. O sistema ordena todos os resultados filtrados antes de dividi-los em páginas.
#
# 7. O ator navega para a segunda página e altera a quantidade para 20 itens.
#
# 8. O sistema retorna à primeira página, preservando busca e ordenação.
#
# 9. O ator exporta a consulta em PDF e CSV.
#
# 10. O sistema gera cada arquivo com todos os resultados filtrados e ordenados,
#     inclusive os que não estavam na página visível.
#
# ## [A1] — Busca por campos e sem correspondência
#
# Ponto de origem: FP.3.
#
# 1. O ator busca trecho de Nome, trecho de Descrição ou UUID conhecido.
#
# 2. O sistema considera correspondência parcial sem diferenciar caixa; embora o
#    texto da tela cite Nome e Descrição, a API também pesquisa o ID.
#
# 3. Para termo inexistente, o sistema apresenta “Nenhum tipo de serviço
#    encontrado.” sem confundir a condição com falha de carregamento.
#
# ## [A2] — Limpar ou normalizar a busca
#
# Ponto de origem: FP.3.
#
# 1. O ator informa termo com espaços externos, somente espaços ou limpa o campo.
#
# 2. O sistema desconsidera espaços externos; termo vazio remove a restrição e
#    reapresenta os registros disponíveis na primeira página.
#
# ## [A3] — Limites da paginação
#
# Ponto de origem: FP.7.
#
# 1. O ator consulta menos registros que o tamanho de página ou navega até os
#    limites inicial e final.
#
# 2. O sistema mostra somente registros existentes e desabilita anterior ou
#    próximo no limite adequado.
#
# 3. Os tamanhos disponíveis são 10, 20, 30 e 40; alterá-los retorna à primeira
#    página, mantendo a consulta.
#
# ## [A4] — Falha de consulta, ordenação ou exportação
#
# Ponto de origem: FP.5 ou FP.9.
#
# 1. A consulta falha, recebe diretamente ordenação inválida, ou a geração do
#    arquivo falha.
#
# 2. O sistema apresenta erro, não lista vazia nem sucesso; formato diferente de
#    PDF ou CSV não gera arquivo.
#
# ## [RN1] — Consulta integrada
#
# Busca, ordenação e paginação são parâmetros da mesma consulta. A busca usa
# Nome, Descrição e ID dos tipos não excluídos. A ordenação aceita Nome ou
# Descrição, em ordem crescente ou decrescente.
#
# ## [RN2] — Exportação
#
# PDF e CSV usam a busca e ordenação vigentes, sem se limitar à página aberta,
# e incluem Nome e Descrição. A data exibida no PDF não é critério de UTC: a
# implementação atual não a produz em UTC.
#
# ## Resultados e critérios de verificação
#
# - Busca, ordenação, paginação e exportação preservam o mesmo conjunto lógico.
# - A exportação não omite resultados de outras páginas.
# - Consulta vazia e falha são apresentadas de formas distintas.
#
# ## Referências e autoria
#
# Fonte: requisitos revisados do módulo Tipos de Serviço e implementação local
# do BVApp. Responsável: Thatyane Iasmyn Andrade Alves.
