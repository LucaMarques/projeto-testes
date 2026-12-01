# Rastreabilidade dos cenários de Mariana

| Caso | Arquivo próprio | Automação da aplicação integrada | Aplicação independente |
| --- | --- | --- | --- |
| UC001 | [RF005](../testes/test_rf005_manter_ordem_servico.py) | Selenium | CRUD JSON, API e navegador |
| UC002 | [RF006](../testes/test_rf006_consultar_filtrar_exportar.py) | Selenium fornecido por Mariana: 22 casos parametrizados aprovados localmente | Busca, filtros, ordenação, paginação e exportações |
| UC003 | [RF007](../testes/test_rf007_detalhes_conta.py) | Selenium: detalhes, conta e pagamentos, ausência, permissão e falhas | Detalhes e ausência de conta |
| UC004 | [RF008](../testes/test_rf008_ativos_associados.py) | Selenium: ativos, ausência, permissões e falha de consulta | Ativos de S01 |
| UC005 | [RF009](../testes/test_rf009_confirmacao_status.py) | Selenium | Transição de status na API e no navegador |
| UC006 | [RF010](../testes/test_rf010_exportacao_individual.py) | Selenium | PDF individual na API |
| UC007 | [RF011](../testes/test_rf011_gestao_rapida.py) | Selenium | Indicadores na API e na página |

Os critérios de aceitação originais constam do cabeçalho de cada cenário. A tabela distingue especificação, automação antiga e implementação independente; a existência de teste não significa cobertura integral do caso nem prova TDD anterior.
