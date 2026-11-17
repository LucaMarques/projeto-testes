# # UC005 - Exportar a lista de serviços
# 
# Objetivo: Permitir baixar em PDF ou CSV todos os serviços da consulta, mantendo filtros e ordenação independentemente da página.
# 
# Requisitos:
# 
# - RF008 - Exportar lista de serviços
# 
# Ator:
# 
# - Usuário autenticado com SERVICO_LISTAR.
# 
# Preparação: Consulta já preparada com status Ativo, periodicidade 7 dias e Nome crescente. E02 = Alfa, E04 = Bravo, E03 = Charlie e E01 = Delta são elegíveis; E05 é Inativo, E06 tem 14 dias e E07 está excluído. Com duas linhas por página, a primeira contém E02/E04 e a segunda E03/E01. Os quatro elegíveis têm tipo Preventiva. E02 tem descrição Revisar bancada, início 02/11/2026, última realização 05/11/2026 e A02; E04 tem Conferir apoio, início 04/11/2026, última realização ausente e A01; E03 tem Conferir conjunto, início 03/11/2026, última realização ausente e nenhum ativo; E01 tem Revisar motor, início 01/11/2026, última realização ausente e A01. A verificação de busca e ordenação pertence aos UC002 e UC003; aqui se verifica sua preservação no arquivo.
# 
# ## 🟢 [FP] - FLUXO PRINCIPAL
# 
# 1. O ator navega até a segunda página da consulta preparada e seleciona Exportar.
# 
# 2. O sistema oferece PDF e CSV antes de gerar o arquivo.
# 
# 3. O ator escolhe CSV.
# 
# 4. Depois de a geração ser confirmada, o sistema informa sucesso e disponibiliza o download completo. Com o relógio controlado em 05/11/2026 14:30:45 UTC, o arquivo recebe o nome `exportacao_servicos_20261105_143045.csv`.
# 
# 5. O ator abre o arquivo e verifica o delimitador ponto e vírgula e os campos:
# 
#    - Nome e descrição;
#    - Tipo de serviço;
#    - Periodicidade em dias;
#    - Status;
#    - Data de início;
#    - Última realização;
#    - Próxima execução;
#    - Ativos vinculados.
# 
# 6. As linhas são E02, E04, E03 e E01, exatamente nessa sequência, com os valores da consulta preparada. As próximas execuções nessas linhas são, respectivamente, 12/11/2026, 11/11/2026, 10/11/2026 e 08/11/2026; as últimas realizações ausentes aparecem como Não informado e E03 permanece sem ativos. E05, E06 e E07 não entram. As linhas da primeira página também são exportadas, embora não estivessem visíveis. O arquivo não exige coluna adicional de ID; os IDs identificam a massa.
# 
# 7. Em uma tentativa independente com o mesmo estado e relógio controlado, o ator escolhe PDF. Recebe `exportacao_servicos_20261105_143045.pdf` com as mesmas quatro linhas, sequência e campos. Os formatos não são cenários duplicados: são escolhas alternativas da mesma exportação. [A1] [A2] [A3] [A4]
# 
# ## 🟠 [A1] - PRESERVAR OUTRA CONSULTA E OUTRA ORDENAÇÃO
# 
# 1. Na consulta preparada com Nome decrescente, o ator solicita cada formato em tentativa independente. Os arquivos contêm E01, E03, E04 e E02, sem perder os filtros.
# 
# 2. Em outra preparação, acrescentar filtro de data de início e usar uma das demais colunas permitidas com sentido definido.
# 
# 3. O ator exporta PDF e CSV e compara a sequência completa e os valores ao resultado preparado antes da paginação. Somente os registros que atendem a todas as condições entram. Não é necessário repetir os testes dos controles de filtro ou ordenação.
# 
# ## 🟠 [A2] - EXPORTAR DADOS OPCIONAIS E PERIODICIDADE ZERO
# 
# 1. Usar uma consulta independente com um serviço pontual e outro recorrente sem última realização, sem ativos e com tipo e descrição conhecidos.
# 
# 2. O ator exporta em cada formato. O arquivo mostra a periodicidade com unidade em dias, não inventa ativos ou datas ausentes e usa o cálculo de próxima execução definido no UC004: Não se aplica para pontual e início mais dias para recorrente sem última realização. Datas presentes usam DD/MM/AAAA; datas opcionais ausentes usam Não informado.
# 
# ## 🟠 [A3] - CONSULTA SEM DADOS
# 
# 1. O ator solicita exportação de uma consulta válida sem serviços elegíveis.
# 
# 2. O sistema informa que não há dados para exportar, não informa sucesso de geração e não disponibiliza arquivo de dados. Os filtros e registros permanecem intactos.
# 
# ## 🟠 [A4] - FALHA DE GERAÇÃO OU FORMATO INVÁLIDO
# 
# 1. O ambiente provoca uma falha de geração, separadamente para PDF e CSV.
# 
# 2. O sistema informa a falha, sem sucesso nem detalhes internos, e impede download incompleto.
# 
# 3. Em uma solicitação técnica à rota de exportação com formato diferente de PDF ou CSV, o sistema rejeita o formato, sem disponibilizar um arquivo como se fosse um formato suportado. Cada tentativa termina sem arquivo válido dessa solicitação.
# 
# ## 🟣 [RN1] - CONJUNTO, CAMPOS E ARQUIVO
# 
# Exportar todos os registros filtrados, na ordenação selecionada, antes de paginar. PDF e CSV têm os mesmos campos exigidos para a lista; não incluir OS como obrigação desse arquivo. Nome: exportacao_servicos_AAAAMMDD_HHMMSS.ext, usando o instante UTC efetivo e a extensão correspondente. O relógio da massa apenas torna o exemplo verificável. Cada tentativa real usa seu próprio instante. A autorização é verificada no UC007.
# 