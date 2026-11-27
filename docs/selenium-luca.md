# Testes Selenium de Luca

Automação dos UC001–UC006 / RF001–RF009 para a aplicação didática deste repositório. Os testes navegam, preenchem formulários, confirmam/cancelam ações, percorrem páginas, abrem relações e baixam arquivos reais. Os cenários originais permanecem comentados nos arquivos de testes.

Os comentários de cada fluxo precedem os testes correspondentes. A preparação comum fica no início, após a apresentação do cenário; testes compartilhados entre alternativas têm referências nas demais seções, sem duplicar sua execução.

## Instalar e executar

Na raiz do projeto, com Python 3.11+ e Google Chrome instalado:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\.venv\Scripts\python.exe -m pytest -m luca -v
```

O Chrome abre **visível por padrão** e fecha ao terminar. A suíte inicia a aplicação Flask em porta livre no endereço local; não precisa executar [run.py](../run.py) nem usar Docker. Cada teste restaura sua própria massa, sem depender do resultado de outro teste. O agendador fica desligado. A aplicação já aberta em 5000 não é usada.

O Selenium Manager obtém o driver compatível e mantém o cache em `.cache/selenium`. A primeira execução pode exigir internet. Para um driver previamente instalado, acrescente `--driver-path C:\caminho\chromedriver.exe`. [Documentação do Selenium Manager](https://www.selenium.dev/documentation/selenium_manager/).

Outras opções:

```powershell
# Mostrar todos os casos e suas variações, sem abrir o navegador
.\.venv\Scripts\python.exe -m pytest -m luca --collect-only -q

# Executar somente cadastro, edição, status e remoção
.\.venv\Scripts\python.exe -m pytest functional_tests/test_rf001_inclusao_edicao_exclusao_servicos.py -v

# Executar apenas o fluxo principal de cadastro
.\.venv\Scripts\python.exe -m pytest functional_tests/test_rf001_inclusao_edicao_exclusao_servicos.py::test_cadastro_principal_com_identidade_datas_e_sem_os -v

# Usar Microsoft Edge instalado
.\.venv\Scripts\python.exe -m pytest -m luca --browser edge -v

# Opcional: execução sem janela
.\.venv\Scripts\python.exe -m pytest -m luca --headless -q

# Relatório JUnit para ferramentas que aceitam XML
.\.venv\Scripts\python.exe -m pytest -m luca --junitxml=test-results/luca.xml -v
```

`--base-url http://127.0.0.1:5000` usa uma instância existente **e substitui os dados dela a cada caso**. Use apenas com o laboratório didático descartável. O padrão sem essa opção preserva a instância manual. Não execute testes concorrentes contra uma mesma instância externa.

## Cobertura

As funções têm marcadores `luca` e `cenario(UC, fluxo)`. Cada linha parametrizada é uma verificação independente da alternativa, não um requisito novo. A suíte cobre fluxos principais e todas as alternativas A dos seis casos:

| Caso / arquivo | Fluxos e verificações |
| --- | --- |
| [UC001 — manutenção](../functional_tests/test_rf001_inclusao_edicao_exclusao_servicos.py) | FP e A1–A13: cadastro, trim, obrigatoriedade, nulidade, limites e unicidade, vínculos inválidos, conversão de unidades, datas UTC, edição completa/parcial, auditoria, ativos atuais da OS, status, cancelamentos, exclusão lógica, bloqueios por OS e falhas |
| [UC002 — consulta](../functional_tests/test_rf001_inclusao_edicao_exclusao_servicos.py) | FP e A1–A4: colunas e dados atuais, cinco ordenações em ambos os sentidos antes de paginar, grupos sem impor desempate, vazio, falha, consulta sem paginação e parâmetros inválidos |
| [UC003 — filtros](../functional_tests/test_rf001_inclusao_edicao_exclusao_servicos.py) | FP e A1–A4: busca parcial sem diferença de caixa, interseção, igualdade, datas inclusivas com um/dois limites, ausência de última realização, intervalo invertido, limpeza e falha |
| [UC004 — detalhes](../functional_tests/test_rf002_visualizacao_detalhes_relacoes.py) | FP e A1–A4: identidade e campos, próxima execução, ativos elegíveis, ordem das OS, abertura pelo ID selecionado, ausência de relações, registro indisponível e falhas independentes |
| [UC005 — lista PDF/CSV](../functional_tests/test_rf003_exportacao_lista_servicos.py) | FP e A1–A4: download a partir da segunda página, conteúdo do conjunto completo, campos, ordem, filtros, nome UTC, dados opcionais, vazio, falha e formato inválido |
| [UC006 — PDF individual](../functional_tests/test_rf004_exportacao_servico_individual.py) | FP e A1–A3, RN1: conteúdo exclusivo do ID, relações elegíveis, pontual sem relações, inexistente/excluído, ausência de reaproveitamento de arquivo anterior, falha e independência de SERVICO_LISTAR |

O UC007 de negativas de acesso é referenciado pelos documentos, mas não há arquivo correspondente entre os seis casos de Luca. Esta entrega não inventa essa suíte; verifica as autorizações positivas exigidas nos fluxos de abertura de OS pelo serviço e exportação individual.

## Preparação e evidências

- [conftest.py](../functional_tests/conftest.py) inicia a aplicação e o navegador, cria uma pasta por caso, faz login pela interface e coleta evidências de falha.
- [support.py](../functional_tests/support.py) contém operações de tela, esperas explícitas, preparação via laboratório e leitura de PDF/CSV. As expectativas ficam nos testes; não são calculadas usando as regras da aplicação.
- O laboratório prepara massas e falhas e permite conferir dados persistidos/auditoria sem inventar uma tela de negócio. Alterações testadas normalmente são feitas pela interface.
- Casos que exigem campos **omitidos ou nulos**, IDs que a interface não oferece, atualização parcial ou parâmetros técnicos inválidos usam `fetch` pelo WebDriver com a sessão real do navegador. Isso é separado dos fluxos de formulário, que usam cliques e preenchimento Selenium.
- Inputs de data recebem o valor ISO e eventos `input`/`change` via WebDriver JavaScript para evitar diferenças do controle nativo entre idiomas; aplicar e salvar continuam sendo cliques reais.
- A suíte aguarda estados da interface e conclusão dos downloads, sem pausas fixas. [Esperas explícitas no Selenium](https://www.selenium.dev/documentation/webdriver/waits/).
- Downloads ficam em `test-results/downloads/case-.../`. CSVs são lidos com delimitador `;`; PDFs são abertos com pypdf e seu texto é conferido, incluindo campos, relações e exclusões. A validação é de conteúdo; não avalia diagramação visual do PDF.
- Em falha, `test-results/failures/` recebe screenshot, HTML e contexto com URL/nome do caso. Os artefatos e o cache são ignorados pelo Git. A saída do pytest é a referência para o resultado da execução atual.

No UC004, a preparação textual menciona V02 sem vínculos e também atribui A04/O14 a ele. O fluxo principal prepara explicitamente esses vínculos de controle; A2 usa uma cópia independente de V02 sem relações, conforme a própria alternativa.

Os resultados se referem à aplicação didática. O frontend original do BVapp tem outro DOM, autenticação e infraestrutura; executar a mesma suíte nele exigiria adaptação dos seletores e da preparação.

## Execução verificada

Em 22/11/2026, a suíte completa executou com Chrome visível: **168 verificações aprovadas em 280,96 segundos**, sem falhas. O comando usado foi `python -m pytest -m luca -q --tb=short --junitxml=test-results/luca.xml`, com o Python do ambiente virtual. O relatório local fica em `test-results/luca.xml`; uma execução posterior substitui esse relatório.

A validação encontrou e corrigiu duas questões da aplicação: o roteador interceptava links de download como navegação, impedindo salvar os arquivos, e a mensagem de intervalo invertido não identificava o filtro de data afetado. Os testes verificam esses comportamentos. A opção Edge está disponível, mas esta execução foi validada com Chrome.
