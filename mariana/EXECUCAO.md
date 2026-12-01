# Execução e revisão — Mariana, ordens de serviço

Data: 01/12/2026 (America/Sao_Paulo). Base combinada: `5f79935` (`main`). Branch de trabalho: `mariana-tdd-os`; a base permanece preservada.

## Estado encontrado

O projeto já continha a interface Flask/JavaScript, CRUD e validações de OS em memória, cenários UC001–UC007 em `functional_tests/test_rf005_*` a `test_rf011_*` e parte dos testes Selenium. Também continha persistência JSON **somente de serviços**, pertencente a Luca. Os arquivos de Ryan e Thatyane e a infraestrutura comum permanecem compartilhados. `app/mariana_storage.py` e `mariana/testes/test_persistencia_os.py` são específicos deste módulo; as rotas em `app/__init__.py`, o inicializador `run.py` e o README são compartilhados.

## Requisitos e cenários

| Caso | Identificador local | Escopo | Estado anterior |
| --- | --- | --- | --- |
| UC001 | RF005 | CRUD, validação e status inicial | Selenium parcial |
| UC002 | RF006 | Consulta, filtro e exportação | Cenário documental |
| UC003 | RF007 | Detalhes e conta | Cenário documental |
| UC004 | RF008 | Ativos associados | Cenário documental |
| UC005 | RF009 | Confirmação de status | Selenium parcial |
| UC006 | RF010 | PDF individual | Selenium parcial |
| UC007 | RF011 | Gestão rápida | Selenium parcial |

Os cenários originais e a autoria de Mariana seguem preservados em `mariana/cenarios.md` e `functional_tests/`. A mudança nova é persistir criação, edição e exclusão lógica de OS entre reinícios. O teste novo cobre o fluxo da API com arquivo temporário.

## Evidência real e limite do ciclo TDD

Comando tentado: `.\.venv\Scripts\python.exe -m pytest mariana/testes/test_persistencia_os.py -q`. Resultado registrado em `red.txt`: a `.venv` aponta para `C:\Users\maria\AppData\Local\Programs\Python\Python311\python.exe`, inexistente neste ambiente. `py -0p` respondeu `No installed Pythons found!`. Trata-se de **falha de infraestrutura**, não de RED funcional. Por isso, não há commits `[RED]`, `[GREEN]` ou `[REFACTOR]` comprovados, nem resultado de teste declarado como aprovado. A implementação foi preparada para revisão e execução posterior; não deve ser apresentada como TDD histórico.

Para executar com Python 3.11 ou superior instalado: `python -m pip install -r requirements-test.txt`; depois `python -m pytest mariana/testes/test_persistencia_os.py -q` e `python -m pytest -m mariana -v --headless`. Para a aplicação, `python run.py`; o arquivo `dados/ordens.json` persiste as OS. Não use dados pessoais reais. A execução Selenium também requer Chrome ou Edge e driver compatível. Verifique ainda a suíte integrada com `python -m pytest -q --headless`.

## Revisão final para Luca

- [ ] Executar o teste novo e confirmar RED funcional em uma cópia da base `5f79935`, antes da implementação, se for necessário demonstrar TDD.
- [ ] Confirmar criação, edição, status e exclusão lógica após reiniciar; testar falha de escrita e arquivo inválido.
- [ ] Executar a suíte Selenium de Mariana e a suíte integrada; revisar interface e regressões dos demais módulos.
- [ ] Rever rotas e inicialização compartilhadas, autoria, cenários e requisitos antes de integrar.
- [ ] Decidir com a equipe o tratamento de massas preparadas pelo laboratório quando `dados/ordens.json` já existe.
