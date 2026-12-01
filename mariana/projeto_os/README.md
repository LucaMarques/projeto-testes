# Mini projeto de Mariana — ordens de serviço

Aplicação **separada** mantida como referência e para reproduzir os ciclos de TDD e testes de Mariana. Para a demonstração conjunta, a aplicação integrada é iniciada por `run.py` na raiz e oferece Serviços, Ordens de Serviço e Alertas na mesma interface. Ela reutiliza o armazenamento JSON deste mini projeto e mantém suas regras de OS em `app/mariana_orders.py`; as rotas e a interface integradas são compartilhadas. Os testes independentes ficam em `mariana/testes/test_os_independente.py` e `test_os_navegador.py`.

## Executar no laboratório

Na raiz do repositório, com Python 3.11+ e Chrome instalado:

```powershell
python -m venv mariana/.venv
.\mariana\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\mariana\.venv\Scripts\python.exe -m mariana.projeto_os.app
```

Abra <http://127.0.0.1:5001>. Cadastre uma OS, pesquise por ID, combine filtros, exporte CSV/PDF, abra detalhes, altere o status, edite e exclua. O arquivo `mariana/projeto_os/dados/ordens.json` guarda as alterações entre reinícios. A exclusão é lógica. O relógio de demonstração está fixado em 01/11/2026 para reproduzir os cenários; use somente dados fictícios.

Em outro terminal:

```powershell
.\mariana\.venv\Scripts\python.exe -m unittest discover -s mariana/testes -p 'test_os_*.py' -v
```

O teste Selenium pode usar o ChromeDriver em cache desta máquina; em outro computador, o Selenium Manager deve obter um driver compatível. Se a rede do laboratório impedir isso, informe `webdriver.Chrome` de um driver local compatível antes da apresentação.

## Rastreabilidade e cobertura

| Cenário de Mariana | Comportamento automatizado na aplicação independente |
| --- | --- |
| UC001 | Criar, consultar, editar e excluir OS em JSON; bloqueio de alteração de ID/status por edição comum |
| UC002 | Busca por ID, filtros, paginação, exportação CSV e resposta PDF na API; a API também aceita ordenação por ID ou previsão |
| UC003 | Detalhe da OS e ausência de conta associada |
| UC004 | Ativos associados ao serviço S01 |
| UC005 | Transição permitida e bloqueio de retorno ao status anterior |
| UC006 | PDF individual |
| UC007 | Indicadores por status |

Os testes no navegador executam cadastro, busca, filtro, exportação PDF, edição, exclusão, detalhes, ativos e alteração de status. A interface independente oferece apenas alguns limites de data e não oferece controles de ordenação ou paginação, embora a API os aceite. **Não há cobertura integral de todos os fluxos alternativos dos sete cenários originais.** Em particular, esta aplicação independente não implementa autenticação, pagamentos nem contas com dados financeiros; a consulta de conta retorna ausência. Esses itens devem ser revisados com o professor antes de afirmar cobertura completa.

## Histórico TDD e evidências

A branch `mariana-os-tdd-independente` nasceu do commit integrado `5f79935`. O projeto de OS independente começou com respostas 501. Cada novo comportamento foi testado e teve falha real registrada antes da implementação. Os arquivos `red-*.txt`, `green-*.txt` e `refactor-*.txt` na pasta `mariana/` guardam as saídas. O teste de navegador inicial foi acrescentado depois do primeiro CRUD; o ciclo de detalhes e status **no navegador** tem RED e GREEN próprios. Não apresentar os testes antigos da aplicação compartilhada como se fossem TDD desta branch.

Ambiente da execução registrada: Windows, Python 3.13.14 da instalação local do pgAdmin com os pacotes da `.venv` no caminho de módulos, Chrome 158 e ChromeDriver 158 em cache. Em 01/12/2026, essa execução teve **11 testes aprovados**, incluindo **2 Selenium**. Posteriormente foi acrescentado um teste de exportação de PDF com múltiplas páginas, acompanhado de commits RED e GREEN na revisão do PR; a contagem anterior descreve a execução histórica, não a quantidade atual de testes. A aplicação também respondeu HTTP 200 para página, JavaScript e listagem. A primeira tentativa Selenium de exportação falhou por formato de data digitado conforme a localidade; o teste foi corrigido para atribuir datas ISO ao controle e a execução posterior passou. Ambos os resultados permanecem registrados.

## Revisão de Luca

- [ ] Conferir a rastreabilidade dos testes com os cenários UC001–UC007 originais.
- [ ] Executar os testes atuais e a demonstração no computador do laboratório.
- [ ] Conferir a versão do ChromeDriver e o download de PDF/CSV.
- [ ] Decidir com a equipe como apresentar a aplicação independente e a aplicação integrada, sem atribuir a Mariana o código anterior de Luca.
- [ ] Revisar os fluxos alternativos ainda fora desta versão antes de afirmar cobertura total.
- [ ] Confirmar que a branch publicada e o link entregues ao professor contêm esta versão.
