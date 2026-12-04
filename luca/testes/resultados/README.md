# Evidências de execução

Execuções em Windows, em 30/11/2026, com Python 3.15.2, pytest 9.2.0 e ambiente virtual do projeto. As durações e detalhes constam nos arquivos gerados; eles são resultados reais, não uma prova retroativa de TDD para funcionalidades já existentes.

| Etapa | Comando na raiz | Resultado |
| --- | --- | --- |
| Suíte preexistente | `.\.venv\Scripts\python.exe -m pytest luca/testes --headless -q -x -p no:cacheprovider --junitxml=luca/testes/resultados/funcionais-existentes.xml` | 168 passaram; [JUnit](funcionais-existentes.xml). A aplicação já existia. |
| RED de persistência | `.\.venv\Scripts\python.exe -m pytest luca/testes/test_persistencia_servicos.py -q -p no:cacheprovider --tb=short` | [Uma falha](red-persistencia.txt): o serviço criado não foi encontrado após reinicialização. |
| Tentativa intermediária | Mesmo comando do RED após implementar persistência | [Uma falha](intermediario-delete-sem-json.txt): DELETE sem JSON foi recusado pela regra existente; a chamada foi corrigida no teste. |
| GREEN de persistência | Mesmo comando do RED após corrigir a chamada | [Um teste passou](green-persistencia.txt). |
| Infraestrutura | Comando da validação completa sem `--basetemp` | [Erro de permissão na pasta temporária](infra-temporario.xml), antes de executar testes. Não é falha funcional. |
| Validação após refatoração | `.\.venv\Scripts\python.exe -m pytest luca/testes --headless -q -x -p no:cacheprovider --basetemp=.cache/pytest-tdd-luca --junitxml=luca/testes/resultados/refatoracao.xml` | 172 passaram; ver [relatório JUnit](refatoracao.xml). |

Os testes unitários do armazenamento foram acrescentados após a implementação, como validação adicional. Não representam um ciclo RED anterior e não devem ser apresentados como tal.

## Testes unitários de Luca

Execute na raiz: `python -m pytest luca/testes/unitarios -q`. O [relatório JUnit](unitarios-servicos.xml) registra 62 casos aprovados em 04/12/2026:

- [Armazenamento](../unitarios/test_armazenamento_unitario.py): leitura, gravação e preservação do arquivo em caso de falha.
- [Manutenção de serviços](../unitarios/test_regras_servicos.py): regras de criação e edição, validações, auditoria, exclusão lógica e bloqueio por OS.
- [Consulta, detalhe e exportação](../unitarios/test_consulta_exportacao.py): filtros, ordenação, campos derivados, conteúdo CSV e PDF com múltiplas páginas.

As verificações usam funções de domínio e de exportação diretamente. Permissões HTTP, controles de paginação da interface e downloads no navegador continuam nos testes funcionais.
