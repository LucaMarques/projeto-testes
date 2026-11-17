# # UC003 - Buscar e filtrar serviços
# 
# Objetivo: Permitir localizar serviços por nome e combinar filtros de tipo, status, ativo, periodicidade e datas.
# 
# Requisitos:
# 
# - RF007 - Buscar e filtrar serviços
# 
# Ator:
# 
# - Usuário autenticado com SERVICO_LISTAR.
# 
# Preparação: Serviços fictícios já cadastrados e não excluídos. F01 = Revisão motor, T01, Ativo, A01, 7 dias; F02 = REVISÃO bomba, T02, Ativo, A01, 7 dias; F03 = Revisão painel, T01, Inativo, A01, 7 dias; F04 = Revisão bancada, T01, Ativo, A02, 7 dias; F05 = Revisão filtro, T01, Ativo, A01, 14 dias; F06 = Limpeza motor, T01, Ativo, A01, 7 dias; F07 = Revisão eixo, T01, Ativo, A01, 7 dias. Nenhuma manutenção é executada. As alternativas de datas usam outra massa independente, descrita em [A2].
# 
# ## 🟢 [FP] - FLUXO PRINCIPAL
# 
# 1. O ator acessa a consulta de Serviços e observa um campo de busca por nome e os filtros:
# 
#    - Tipo de serviço;
#    - Status;
#    - Ativo vinculado;
#    - Periodicidade em dias;
#    - Data de início, com limite inicial e final;
#    - Última realização, com limite inicial e final;
#    - Opções Aplicar filtros e Limpar.
# 
# 2. O ator pesquisa `  rEvIsÃo  `.
# 
# 3. O sistema remove os espaços externos e encontra correspondência parcial sem diferenciar caixa: F01, F02, F03, F04, F05 e F07.
# 
# 4. O ator mantém a busca e combina tipo T01, status Ativo, ativo A01 e periodicidade igual a 7 dias. Ao aplicar, o sistema apresenta somente F01 e F07. Nenhum registro que satisfaça apenas parte das condições entra no resultado. [A1] [A2] [A3]
# 
# 5. O ator muda apenas periodicidade para 99 dias.
# 
# 6. O sistema confirma uma consulta sem resultados e informa essa ausência, sem manter F01 e F07 como resultado dos novos parâmetros.
# 
# 7. O ator seleciona Limpar.
# 
# 8. O sistema remove busca e filtros, consulta novamente todos os sete serviços não excluídos e volta à primeira página. Com duas linhas por página e Nome crescente já selecionado, essa página contém F06 e F04. [A4]
# 
# ## 🟠 [A1] - APLICAR CADA FILTRO POR IGUALDADE
# 
# 1. O ator limpa as demais condições antes de cada tentativa. Tipo T01 retorna F01, F03, F04, F05, F06 e F07; status Ativo retorna F01, F02, F04, F05, F06 e F07; ativo A01 retorna F01, F02, F03, F05, F06 e F07; periodicidade 7 retorna F01, F02, F03, F04, F06 e F07.
# 
# 2. Ao substituir T01 por T02 na combinação completa do fluxo principal, o resultado passa a ser somente F02. A seleção do tipo usa seu ID, sem reconstruí-lo pelo nome. Cada tentativa termina com o conjunto correspondente, sem alterar serviços.
# 
# ## 🟠 [A2] - FILTRAR DATAS COM DOIS LIMITES OU APENAS UM
# 
# 1. Preparar D01 com início 01/11/2026 e última realização 04/11/2026; D02 com 03/11 e 01/11; D03 com 05/11 e 05/11; D04 com 06/11 e última realização ausente; D05 com 31/10 e 06/11. Todos foram criados em 01/10/2026 10:00:00 UTC. Cada tentativa começa sem outros filtros.
# 
# 2. O ator aplica início de 01/11 a 05/11: recebe D01, D02 e D03, incluindo os limites. Ao usar início de 03/11 a 05/11, recebe D02 e D03. Somente início a partir de 05/11 retorna D03 e D04; somente início até 01/11 retorna D01 e D05.
# 
# 3. O ator muda para última realização de 01/11 a 05/11: recebe D01, D02 e D03. De 03/11 a 05/11 recebe D01 e D03, distinguindo esse campo de início. Somente última realização a partir de 05/11 retorna D03 e D05; somente até 01/11 retorna D02.
# 
# 4. Ao combinar início de 03/11 a 06/11 e última realização de 01/11 a 05/11, recebe D02 e D03. D04 não atende ao filtro de última realização porque não tem essa data. A criação em outubro não substitui nenhum dos dois campos. Sem limites e sem outros filtros, a consulta inclui D01 a D05.
# 
# ## 🟠 [A3] - REJEITAR INTERVALOS INVERTIDOS
# 
# 1. O ator preenche início de 05/11/2026 até 01/11/2026 e aplica. Em outra tentativa, faz o mesmo no filtro de última realização.
# 
# 2. O sistema identifica o campo inválido e rejeita o intervalo, sem trocar as datas ou executar a consulta com limites diferentes. Dados anteriores não são apresentados como resultado válido da entrada rejeitada.
# 
# ## 🟠 [A4] - FALHA NA CONSULTA FILTRADA
# 
# 1. O ator aplica uma combinação válida e o ambiente provoca falha na resposta.
# 
# 2. O sistema informa erro de consulta e não ausência de resultados. Os parâmetros permanecem identificáveis e os serviços não são alterados. A alternativa termina sem resultado novo confirmado.
# 
# ## 🟣 [RN1] - COMBINAÇÃO E UNIDADES
# 
# Todos os filtros preenchidos e a busca são combinados por interseção lógica. Nome usa correspondência parcial sem diferença de caixa e trim do termo. Tipo usa ID; status, ativo e periodicidade usam igualdade. Periodicidade é o total em dias, sem multiplicação silenciosa por mês. As regras de unicidade do cadastro são independentes da busca.
# 
# ## 🟣 [RN2] - LIMITES TEMPORAIS
# 
# Data de início e última realização têm filtros independentes, com limites inclusivos. Aceitar início, fim ou ambos; com ambos, início não pode superar fim. Um serviço sem última realização não atende a filtro desse campo. Limpar as condições provoca nova consulta e retorno à primeira página. As negativas de acesso ficam no UC007.
# 