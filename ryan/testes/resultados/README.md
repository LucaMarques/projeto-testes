# TDD da marcação de leitura de alertas

O ciclo de UC009/A2 foi executado em 1 de dezembro de 2026 no Windows, com Python 3.14.4, pytest 9.2.0, Selenium 4.53.0 e Chrome em modo headless. A aplicação didática foi iniciada pelo pytest em uma porta local isolada.

O aplicativo já permitia marcar alertas como lidos e devolvia um aviso genérico quando a requisição falhava. A mudança dá contexto ao aviso. O teste confirma que o alerta continua não lido na tela e no servidor após a falha e que uma segunda tentativa registra a leitura.

| Etapa | Resultado |
| --- | --- |
| RED | Uma falha. O navegador recebeu o aviso genérico no lugar da mensagem específica de leitura. [Saída do pytest](red-uc009-a2.txt) |
| GREEN | O teste funcional passou após a mudança na mensagem. [Saída do pytest](green-uc009-a2.txt) |
| REFACTOR | A ação de leitura foi movida para uma função junto ao código do feed. A suíte de Ryan passou. [Saída do pytest](refactor-uc009-a2.txt) |

Comando usado no RED e no GREEN, a partir da raiz do repositório.

```powershell
$target = 'ryan/testes/test_rf020_marcacao_alerta_visualizado.py::test_falha_na_leitura_explica_erro_e_permite_tentar_novamente'
uv run --no-project --python 3.14 --with-requirements requirements-test.txt python -m pytest $target --headless -q --tb=short --color=no -p no:cacheprovider
```

Comando usado após a refatoração.

```powershell
uv run --no-project --python 3.14 --with-requirements requirements-test.txt python -m pytest -m ryan --headless -q --tb=short --color=no -p no:cacheprovider
```

## Revisão de Luca

Em 02/12/2026, a suíte selecionada com `-m ryan --headless` passou com 23 testes e 4 subtestes. O arquivo do UC009 passou em cinco execuções consecutivas, com três testes em cada execução. A [rastreabilidade](../../docs/rastreabilidade.md) identifica as alternativas exercitadas e as decisões pendentes.

Na execução conjunta com `python -m pytest --headless -q --tb=short`, passaram 304 testes e 4 subtestes. O teste `mariana/testes/test_rf005_manter_ordem_servico.py::test_consultar_ordem_servico` excedeu o tempo de espera pela tabela e passou ao ser repetido isoladamente.

- [ ] Conferir a falha registrada no RED e a aprovação do mesmo teste no GREEN.
- [ ] Executar a suíte de Ryan para revisar a alteração no arquivo compartilhado `app/static/app.js`.
