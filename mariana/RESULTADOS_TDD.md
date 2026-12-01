# Mariana — persistência de ordens de serviço

Data: 01/12/2026 (America/Sao_Paulo). Branch: `mariana-tdd-os-refeito`, criada da integração `5f79935`. As branches anteriores foram preservadas. Autoria desta mudança: Mariana, módulo de ordens de serviço.

O CRUD, a interface e os cenários UC001–UC007 já existiam. Antes deste ciclo, as OS ficavam apenas em memória. O ciclo novo cobre a persistência de criação, edição e exclusão lógica de OS em JSON após reiniciar a aplicação. Os cenários originais seguem em `mariana/cenarios.md` e `functional_tests/test_rf005_*` a `test_rf011_*`. O teste do ciclo é **de integração da API com o armazenamento**, usando `Flask.test_client()`, novas instâncias da aplicação e um arquivo temporário real. Ele não exercita o navegador.

## Execuções reais

Ambiente: Windows, Python 3.13.14 da instalação local do pgAdmin, Flask 3.1.3, pacotes de teste e `reportlab` da `.venv` do projeto adicionados ao caminho de módulos. A `.venv` não tem interpretador utilizável nesta máquina. O comando usado para o teste de integração foi:

```powershell
& 'C:\Program Files\PostgreSQL\18\pgAdmin 4\python\python.exe' -c "import sys,unittest; sys.path.append(r'C:\Users\maria\Projetos\Testes\projeto-testes\projeto-testes\.venv\Lib\site-packages'); suite=unittest.defaultTestLoader.discover('mariana/testes',pattern='test_persistencia_os_unittest.py'); result=unittest.TextTestRunner(verbosity=2).run(suite); sys.exit(not result.wasSuccessful())"
```

| Etapa | Evidência | Resultado |
| --- | --- | --- |
| `[RED]` | `red-funcional.txt` | Falha ao abrir `ordens.json` após criar a OS na base, pois o arquivo não existia. |
| `[GREEN]` | `green-funcional.txt` | 1 teste de integração da API passou: criação, edição e exclusão lógica persistiram após reinícios. |
| `[REFACTOR]` | `refactor-funcional.txt` | Extraído o cliente autenticado como auxiliar do teste; o mesmo teste passou. |
| Componente adicional | `unitario-final.txt` | 1 teste de `OrderFile` com arquivo temporário real passou; foi adicionado depois da implementação e não comprova TDD próprio. Não é unitário isolado, pois atravessa o sistema de arquivos. |

Regressão limitada: `luca/testes/test_armazenamento_unitario.py` teve 3 testes aprovados com pytest no mesmo Python e pacotes da `.venv`. Apesar do nome do arquivo, eles também exercitam `ServiceFile` com arquivos reais e são melhor descritos como testes de componente do armazenamento. A suíte de Luca completa depende do navegador e não foi validada.

Os testes Selenium de Mariana foram tentados. No Chrome, a aba caiu na preparação dos casos; a tentativa isolada está em `selenium-chrome.txt` e a execução completa teve 61 erros de preparação. Uma tentativa isolada com Edge falhou por falta de driver (`selenium-edge.txt`). Nenhum desses erros comprova falha funcional. O frontend e a suíte integrada ainda precisam de execução em ambiente com navegador e driver funcionais.

Após esse registro, Mariana forneceu os testes executáveis de UC002 (consultar, filtrar e exportar) e a saída de outra execução da suíte: 58 aprovados e 3 falhas em UC007. Esse resultado foi fornecido pela usuária; não é uma execução local desta branch. Os testes de UC002 foram incorporados preservando o cenário documental, sem atribuir a eles um ciclo TDD anterior. As três falhas de UC007 mostravam referência Selenium obsoleta ou leitura de “Carregando registros…” durante atualização. As esperas específicas de UC007 foram ajustadas; ainda precisam ser reexecutadas no ambiente em que o navegador funciona. UC003 e UC004 receberam verificações iniciais Selenium para os fluxos principais; também aguardam execução em navegador. Os fluxos alternativos desses dois casos continuam documentados, sem cobertura automatizada integral.

Verificações locais desta atualização: `pytest -m mariana --collect-only -q` coletou 98 casos parametrizados de Mariana; o teste de integração de persistência e três testes do armazenamento de Luca passaram (`4 passed`). A tentativa de executar UC002 no Chrome parou na preparação do navegador com `InvalidSessionIdException`; não é resultado do comportamento de consulta. Antes da apresentação, executar `python -m pytest -m mariana -v` com navegador funcional e guardar a saída, especialmente para UC002, UC003, UC004 e os três casos de UC007 corrigidos.

Em ambiente Python funcional, instale `requirements-test.txt`, execute `python -m unittest discover -s mariana/testes -v`, `python -m pytest -m mariana -v --headless` e `python -m pytest -q --headless`. `python run.py` usa `dados/ordens.json` para OS e `dados/servicos.json` para serviços. Não use dados pessoais reais.

## Arquivos e revisão de Luca

`app/mariana_storage.py` e `mariana/testes/` são específicos de Mariana. `app/__init__.py`, `run.py` e o README raiz são compartilhados; arquivos de Luca, Ryan e Thatyane não foram alterados.

- [ ] Executar Selenium de Mariana e a suíte integrada com driver estável.
- [ ] Revisar alterações compartilhadas em rotas e inicialização antes de integrar.
- [ ] Conferir como a preparação de massas do laboratório interage com o JSON persistido.
- [ ] Revisar autoria, cenários, evidências e limitações antes da apresentação.
