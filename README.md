# Projeto de testes

Os testes funcionais ficam em [functional_tests](functional_tests/).

## Responsabilidade de Luca

Os testes de **RF001 a RF009**, correspondentes aos casos **UC001 a UC006**, são de **Luca Lopes Marques**, no módulo de Gestão de Serviços.

| Caso original | Requisitos | Arquivo de teste |
| --- | --- | --- |
| UC001 | RF001, RF005, RF006 | [Inclusão, edição e exclusão de serviços](functional_tests/test_rf001_inclusao_edicao_exclusao_servicos.py) |
| UC002 | RF002, RF003 | [Consulta e ordenação de serviços](functional_tests/test_rf002_consulta_ordenacao_servicos.py) |
| UC003 | RF007 | [Busca e filtros de serviços](functional_tests/test_rf007_busca_filtros_servicos.py) |
| UC004 | RF004 | [Visualização de detalhes e relações](functional_tests/test_rf004_visualizacao_detalhes_relacoes.py) |
| UC005 | RF008 | [Exportação da lista de serviços](functional_tests/test_rf008_exportacao_lista_servicos.py) |
| UC006 | RF009 | [Exportação de serviço individual](functional_tests/test_rf009_exportacao_servico_individual.py) |

Os nomes seguem `test_rfxxx_operacao.py`. Quando um arquivo reúne mais de um requisito, o nome usa o primeiro RF; a tabela acima identifica todos os requisitos associados.

Os arquivos contêm os cenários originais inteiramente comentados em Python, aguardando implementação dos testes automatizados. O pacote inclui [__init__.py](functional_tests/__init__.py).

## Documentação de Luca

- [README original](luca/README.md)
- [Documentação](luca/docs/)
- [Requisitos funcionais](luca/requisitos/requisitos-funcionais.md)

A documentação original foi preservada e ainda contém referências aos caminhos antigos dos cenários. A tabela acima indica os arquivos atuais. O UC007, mencionado nessa documentação, não estava presente na pasta de origem.
