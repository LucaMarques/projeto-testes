# # UC006 - Exportar serviço individual em PDF
# 
# Objetivo: Permitir baixar um PDF referente exclusivamente ao serviço selecionado e às suas relações não excluídas.
# 
# Requisitos:
# 
# - RF009 - Exportar serviço individual
# 
# Ator:
# 
# - Usuário autenticado com SERVICO_VISUALIZAR.
# 
# Preparação: 901 = Revisão motor, descrição Conferir proteção, tipo Preventiva, 7 dias, Ativo, início 01/11/2026 e última realização 05/11/2026. 902 é outro serviço com dados diferentes. 903 está excluído e 999 não existe. A01 não excluído e A03 excluído pertencem a 901; A02 pertence somente a 902. O91 = Aberta, abertura 03/11/2026, e O92 = Cancelada, abertura 04/11/2026, pertencem a 901 e não estão excluídas. O93 de 901 está excluída; O94 pertence somente a 902.
# 
# ## 🟢 [FP] - FLUXO PRINCIPAL
# 
# 1. Com 901 selecionado, o ator solicita a exportação individual.
# 
# 2. O sistema usa o ID 901, gera o PDF e disponibiliza o arquivo completo `servico_901.pdf` somente após sucesso da geração.
# 
# 3. O ator abre o PDF e verifica nome, descrição, tipo, periodicidade de 7 dias, status Ativo, início 01/11/2026, última realização 05/11/2026 e próxima execução 12/11/2026. O documento inclui A01 e as OS O91/O92, cada uma com identificador, status e data de abertura preparados.
# 
# 4. O ator verifica que A03 e O93 excluídos não entram, assim como nenhum dado exclusivo de 902, A02 ou O94. A OS Cancelada O92 continua presente por não estar excluída. Não se exige a ordem das OS no PDF individual, pois a revisão só define a ordenação da consulta em tela. [A1] [A2] [A3]
# 
# ## 🟠 [A1] - EXPORTAR SERVIÇO PONTUAL OU SEM RELAÇÕES
# 
# 1. Em uma massa independente, 902 é pontual, tem periodicidade zero, última realização nula e nenhuma relação de ativos ou OS. Ao exportá-lo, o ator recebe somente `servico_902.pdf`, com periodicidade apresentada como Não recorrente, próxima execução Não se aplica e última realização Não informado. Não são inventadas relações ou datas. Os campos válidos de 902 são mantidos.
# 
# ## 🟠 [A2] - SERVIÇO NÃO ENCONTRADO
# 
# 1. O ator solicita o PDF para 999 inexistente e, em outra tentativa, para 903 excluído.
# 
# 2. O sistema informa não encontrado e não gera PDF para nenhum dos dois. Não substitui o ID por 901 ou 902 e não oferece o arquivo de uma solicitação anterior como resultado.
# 
# ## 🟠 [A3] - FALHA NA GERAÇÃO DO PDF
# 
# 1. Ao exportar 901, o ambiente provoca uma falha de geração.
# 
# 2. O sistema informa a falha sem expor detalhes internos e impede download de arquivo incompleto. Essa resposta é diferenciada de serviço não encontrado e de geração confirmada.
# 
# ## 🟣 [RN1] - CONTRATO DO PDF INDIVIDUAL
# 
# Exportar somente o serviço solicitado, omitindo relações excluídas e preservando dados válidos. O arquivo usa servico_ID.pdf. Datas presentes seguem DD/MM/AAAA; ausências seguem Não informado e a regra específica de próxima execução do UC004. Periodicidade zero é identificada como Não recorrente. A autorização é verificada no UC007; ela não depende de SERVICO_LISTAR.
# 