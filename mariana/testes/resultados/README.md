# Resultados reais — Mariana

Data: 01/12/2026 (America/Sao_Paulo). Ambiente local: Windows, Python 3.13.14 da instalação pgAdmin, dependências da `.venv` do projeto, Chrome/ChromeDriver 158. Os arquivos nesta pasta guardam saídas de execução sem credenciais ou dados reais.

## Aplicação integrada: UC002 enviado por Mariana

Após organizar os testes junto dos fluxos, a execução local retornou **22 passed in 46.27s** em `uc002-reorganizado.txt`. Em um ambiente Python normal com as dependências instaladas, o comando equivalente é:

```powershell
python -m pytest mariana/testes/test_rf006_consultar_filtrar_exportar.py -q --headless --driver-path .cache/selenium/chromedriver/win64/158.0.8127.88/chromedriver.exe
```

A primeira tentativa (`uc002-execucao.txt`) teve erro de infraestrutura na sessão Chrome. Um fixture de navegador específico de Mariana corrigiu a preparação sem mudar o fixture compartilhado de Luca; `uc002-apos-fixture.txt` registra o primeiro caso aprovado e `uc002-final.txt`, a suíte antes da reorganização, com 22 aprovados. Nenhuma dessas execuções é apresentada como RED funcional de UC002, pois o comportamento já existia.

Após mover os cenários para `mariana/testes/`, a suíte integrada de Mariana foi executada com o mesmo ChromeDriver e retornou **96 passed, 183 deselected in 211.48s**. A saída está em `suite-integrada.txt`. O comando de reprodução é `python -m pytest -m mariana -q --headless --driver-path .cache/selenium/chromedriver/win64/158.0.8127.88/chromedriver.exe`; neste computador o pytest foi chamado pelo Python 3.13 do pgAdmin com os pacotes da `.venv` adicionados ao caminho de módulos.

Na revisão da documentação, os testes de UC003 e UC004 foram executados novamente com Python 3.15.2 e ChromeDriver 158: **13 passaram em 34,15 segundos**. Comando na raiz, usando o driver compatível desta máquina:

```powershell
python -m pytest mariana/testes/test_rf007_detalhes_conta.py mariana/testes/test_rf008_ativos_associados.py --headless -q -p no:cacheprovider --driver-path .cache/selenium/chromedriver/win64/158.0.8127.88/chromedriver.exe --basetemp=.cache/pytest-revisao-documentacao
```

As verificações de [persistência integrada](../integracao/test_integracao_persistencia.py) exercitam a ligação entre serviço e OS após reinicialização e a falha ao gravar a ordem. Elas fazem parte do trabalho de integração posterior aos registros TDD da aplicação independente.

## Aplicação independente

Os arquivos `red-*.txt`, `green-*.txt` e `refactor-*.txt` guardam as falhas funcionais e as reexecuções de cada ciclo descrito em [PLANO_TDD](../../PLANO_TDD.md). A execução registrada em `refactor-edicao.txt` teve **11 testes aprovados**, incluindo dois Selenium; posteriormente foi acrescentado um teste de PDF com múltiplas páginas.

Com Python e dependências instaladas, execute na raiz:

```powershell
python -m unittest discover -s mariana/testes -p 'test_os_*.py' -v
python -m pytest -m mariana -v --headless
```

O segundo comando cobre a aplicação integrada e depende do navegador e driver. O primeiro cobre a aplicação independente. A saída fornecida pela usuária de uma execução anterior da suíte integrada tinha 58 aprovados e três falhas em UC007; essa saída não é uma execução desta branch.
