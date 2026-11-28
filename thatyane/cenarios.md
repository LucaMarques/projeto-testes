# Cenários de testes funcionais

Os quatro cenários do módulo Gestão de Tipos de Serviço estão documentados em
`functional_tests/`. A numeração RF022 a RF025 continua a sequência geral do
projeto; os requisitos de origem permanecem identificados como RF03001 a
RF03009.

| Caso de uso | Descrição | Arquivo |
| --- | --- | --- |
| UC001 | Manter Tipo de Serviço | [test_rf022_manter_tipo_servico.py](../functional_tests/test_rf022_manter_tipo_servico.py) |
| UC002 | Consultar, pesquisar, ordenar, paginar e exportar Tipos de Serviço | [test_rf023_consultar_pesquisar_exportar_tipos_servico.py](../functional_tests/test_rf023_consultar_pesquisar_exportar_tipos_servico.py) |
| UC003 | Visualizar detalhes e exportar um Tipo de Serviço | [test_rf024_visualizar_exportar_tipo_servico.py](../functional_tests/test_rf024_visualizar_exportar_tipo_servico.py) |
| UC004 | Alterar status de Tipo de Serviço | [test_rf025_alterar_status_tipo_servico.py](../functional_tests/test_rf025_alterar_status_tipo_servico.py) |

Cada arquivo apresenta preparação, fluxo principal, alternativas relevantes,
regras de negócio e resultados de verificação. A documentação não duplica
cenários de autorização: esse assunto é transversal ao sistema.

Volte ao [README do módulo](README.md) para a visão geral.
