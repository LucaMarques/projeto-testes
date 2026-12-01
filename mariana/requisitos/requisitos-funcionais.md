# Requisitos funcionais — Gestão de Ordens de Serviço

Autoria dos cenários: Mariana. A numeração RF005–RF011 organiza os arquivos após os de Luca; cada UC conserva seus critérios de aceitação originais no próprio cenário.

| ID local | Caso | Requisito resumido | Cenário |
| --- | --- | --- | --- |
| RF005 | UC001 | Criar, consultar, editar e excluir OS, com validações, estados e impedimentos | [Manter OS](../testes/test_rf005_manter_ordem_servico.py) |
| RF006 | UC002 | Pesquisar, filtrar, ordenar, paginar e exportar a consulta em CSV/PDF | [Consultar, filtrar e exportar](../testes/test_rf006_consultar_filtrar_exportar.py) |
| RF007 | UC003 | Exibir detalhes da OS, conta vinculada e pagamentos quando existirem | [Detalhes e conta](../testes/test_rf007_detalhes_conta.py) |
| RF008 | UC004 | Exibir ativos associados ao serviço da OS | [Ativos](../testes/test_rf008_ativos_associados.py) |
| RF009 | UC005 | Confirmar ou cancelar transições de status permitidas | [Status](../testes/test_rf009_confirmacao_status.py) |
| RF010 | UC006 | Exportar PDF individual da OS conforme permissões e dados associados | [PDF individual](../testes/test_rf010_exportacao_individual.py) |
| RF011 | UC007 | Exibir indicadores por status e abrir as listagens correspondentes | [Gestão rápida](../testes/test_rf011_gestao_rapida.py) |

Os requisitos da aplicação independente foram selecionados desses casos para demonstrar TDD. Ela não implementa integralmente todos os fluxos alternativos de autenticação e contas financeiras da aplicação integrada.
