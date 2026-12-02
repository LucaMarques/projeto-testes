# Evidências de execução — Módulo de Tipos de Serviço (Thatyane)

Execuções em Windows, em 30/11/2026 e 02/12/2026, com Python 3.14.7, pytest 9.2.0 e ambiente virtual `.venv` do projeto. Os resultados abaixo foram gerados com os comandos reais executados nesta branch (`tdd-thatyane`).

| Etapa | Comando na raiz | Resultado |
| --- | --- | --- |
| RED persistência JSON | `.\.venv\Scripts\python.exe -m pytest thatyane/testes/test_persistencia_tipos_servico.py -q -p no:cacheprovider --basetemp=.cache/pytest-tdd-thatyane --tb=short` | [1 falha](red-persistencia-tipos.txt): rota `/api/v1/tipos_servico/` retornou 404 antes da implementação. |
| RED UC001 (Manter) | `.\.venv\Scripts\python.exe -m pytest thatyane/testes/test_rf022_manter_tipo_servico.py -k test_ciclo_completo --headless -q -p no:cacheprovider --basetemp=.cache/pytest-tdd-thatyane --tb=short` | [1 falha](red-uc001-manter.txt): menu e rota `/tipos-servico` ausentes. |
| GREEN persistência JSON | `.\.venv\Scripts\python.exe -m pytest thatyane/testes/test_persistencia_tipos_servico.py -q -p no:cacheprovider --basetemp=.cache/pytest-tdd-thatyane --tb=short` | [1 passou](green-persistencia-tipos.txt): CRUD completo sobrevive ao reinício via `BVAPP_TIPOS_JSON`. |
| GREEN UC001 (Manter) | `.\.venv\Scripts\python.exe -m pytest thatyane/testes/test_rf022_manter_tipo_servico.py --headless -q -p no:cacheprovider --basetemp=.cache/pytest-tdd-thatyane --tb=short` | [15 passaram](green-uc001-manter.txt). |
| RED UC002 (Consulta/Export) | `.\.venv\Scripts\python.exe -m pytest thatyane/testes/test_rf023_consultar_pesquisar_exportar_tipos_servico.py --headless -q -x -p no:cacheprovider --basetemp=.cache/pytest-tdd-thatyane --tb=short` | [1 falha](red-uc002-consulta-exportacao.txt): busca não filtrava os 25 registros para 12 correspondentes. |
| GREEN UC002 (Consulta/Export) | `.\.venv\Scripts\python.exe -m pytest thatyane/testes/test_rf023_consultar_pesquisar_exportar_tipos_servico.py --headless -q -p no:cacheprovider --basetemp=.cache/pytest-tdd-thatyane --tb=short` | [8 passaram](green-uc002-consulta-exportacao.txt). |
| RED UC003 (Detalhes/PDF) | `.\.venv\Scripts\python.exe -m pytest thatyane/testes/test_rf024_visualizar_exportar_tipo_servico.py --headless -q -x -p no:cacheprovider --basetemp=.cache/pytest-tdd-thatyane --tb=short` | [1 falha](red-uc003-detalhes-pdf.txt): modal de detalhes de tipos ainda não renderizava campos `dl`. |
| RED UC004 (Status) | `.\.venv\Scripts\python.exe -m pytest thatyane/testes/test_rf025_alterar_status_tipo_servico.py --headless -q -x -p no:cacheprovider --basetemp=.cache/pytest-tdd-thatyane --tb=short` | [1 falha](red-uc004-status.txt): confirmação de status não abria ao clicar no controle. |
| GREEN UC003 e UC004 | `.\.venv\Scripts\python.exe -m pytest thatyane/testes/test_rf024_visualizar_exportar_tipo_servico.py thatyane/testes/test_rf025_alterar_status_tipo_servico.py --headless -q -p no:cacheprovider --basetemp=.cache/pytest-tdd-thatyane --tb=short` | [7 passaram](green-uc003-uc004.txt). |
| Validação final (`REFACTOR`) | `.\.venv\Scripts\python.exe -m pytest -m thatyane --headless -q -p no:cacheprovider --basetemp=.cache/pytest-tdd-thatyane --junitxml=thatyane/testes/resultados/refatoracao.xml` | 36 passaram; ver [relatório JUnit](refatoracao.xml). |

Os testes unitários em `thatyane/testes/test_tipos_unitario.py` (5 testes) foram adicionados na etapa `[REFACTOR]` para reforçar a validação do armazenamento atômico em JSON e das regras de negócio sem dependência de navegador.
