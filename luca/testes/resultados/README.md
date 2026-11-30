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

Após a integração dos commits remotos de Mariana, a infraestrutura de testes foi movida para a raiz do projeto. A coleta com `pytest -m mariana --collect-only -q -p no:cacheprovider` identificou 61 testes dela, sem executá-los; os quatro testes de persistência e armazenamento de Luca passaram novamente. A execução Selenium completa de 172 testes ocorreu antes dessa integração e da mudança de localização da infraestrutura.
