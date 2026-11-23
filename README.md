# Projeto de testes

Os testes funcionais ficam em [functional_tests](functional_tests/).

## Aplicação para a atividade

O projeto inclui uma versão didática local do BVapp, com **Flask e dados fictícios em memória**, preparada para a futura automação com Selenium. Não precisa de Docker nem banco de dados. Os arquivos de testes continuam comentados; a automação ainda não foi implementada.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

Abra <http://127.0.0.1:5000> e escolha uma identidade fictícia. Em **Preparar ambiente**, restaure a massa do cenário, ajuste o relógio e as permissões ou prepare falhas controladas. Reiniciar a aplicação restaura os dados iniciais.

A aplicação inclui serviços, ordens de serviço, contas/ativos de apoio, exportações PDF/CSV, alertas automáticos, leitura por destinatário e evidências de auditoria e envio.

Consulte o [guia do ambiente](docs/ambiente.md) para a correspondência entre cenários e massas, as rotas, os recursos de preparação e as decisões provisórias dos requisitos ainda pendentes.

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

O README de Luca aponta para os arquivos atuais; os documentos de apoio ainda podem conter referências aos caminhos antigos dos cenários. A tabela acima indica os arquivos atuais. 

## Responsabilidade de Mariana

Os testes **RF010 a RF016**, correspondentes aos casos originais **UC001 a UC007**, são de **Mariana Farias de Brito**, no módulo de Gestão de Ordens de Serviço. Essa numeração continua a de Luca e serve para organizar os arquivos; os critérios de aceitação originais permanecem no conteúdo.

| Identificador local | Caso original | Arquivo de teste |
| --- | --- | --- |
| RF010 | UC001 | [test_rf010_manter_ordem_servico.py](functional_tests/test_rf010_manter_ordem_servico.py) |
| RF011 | UC002 | [test_rf011_consultar_filtrar_exportar.py](functional_tests/test_rf011_consultar_filtrar_exportar.py) |
| RF012 | UC003 | [test_rf012_detalhes_conta.py](functional_tests/test_rf012_detalhes_conta.py) |
| RF013 | UC004 | [test_rf013_ativos_associados.py](functional_tests/test_rf013_ativos_associados.py) |
| RF014 | UC005 | [test_rf014_confirmacao_status.py](functional_tests/test_rf014_confirmacao_status.py) |
| RF015 | UC006 | [test_rf015_exportacao_individual.py](functional_tests/test_rf015_exportacao_individual.py) |
| RF016 | UC007 | [test_rf016_gestao_rapida.py](functional_tests/test_rf016_gestao_rapida.py) |

## Documentação de Mariana

- [Apresentação e responsabilidade](mariana/README.md)
- [Documentação dos cenários funcionais](mariana/cenarios.md)
- [Repositório de origem](https://github.com/fariassmari/bvapp-cenarios-gestao-ordens-servico)

## Responsabilidade de Ryan

Os testes **RF017 a RF026**, correspondentes aos casos originais **UC001 a UC010**, são de **Ryan Monteiro Gomes**, no módulo de Gestão de Alertas de Serviços. Essa numeração continua a de Mariana e organiza os arquivos; os requisitos originais **RF03011 a RF03013** e os critérios de aceitação permanecem no conteúdo.

| Identificador local | Caso original | Arquivo de teste |
| --- | --- | --- |
| RF017 | UC001 | [test_rf017_verificacao_automatica_alertas.py](functional_tests/test_rf017_verificacao_automatica_alertas.py) |
| RF018 | UC002 | [test_rf018_calculo_proxima_manutencao.py](functional_tests/test_rf018_calculo_proxima_manutencao.py) |
| RF019 | UC003 | [test_rf019_geracao_alerta_manutencao_proxima.py](functional_tests/test_rf019_geracao_alerta_manutencao_proxima.py) |
| RF020 | UC004 | [test_rf020_prevencao_alertas_duplicados.py](functional_tests/test_rf020_prevencao_alertas_duplicados.py) |
| RF021 | UC005 | [test_rf021_envio_alerta_gestores_tecnicos.py](functional_tests/test_rf021_envio_alerta_gestores_tecnicos.py) |
| RF022 | UC006 | [test_rf022_notificacao_informacoes_completas.py](functional_tests/test_rf022_notificacao_informacoes_completas.py) |
| RF023 | UC007 | [test_rf023_registro_envio_historico.py](functional_tests/test_rf023_registro_envio_historico.py) |
| RF024 | UC008 | [test_rf024_consulta_atualizacao_lista_alertas.py](functional_tests/test_rf024_consulta_atualizacao_lista_alertas.py) |
| RF025 | UC009 | [test_rf025_marcacao_alerta_visualizado.py](functional_tests/test_rf025_marcacao_alerta_visualizado.py) |
| RF026 | UC010 | [test_rf026_acesso_servico_os_alerta.py](functional_tests/test_rf026_acesso_servico_os_alerta.py) |

## Documentação de Ryan

- [Apresentação e responsabilidade](ryan/README.md)
- [Cenários funcionais](ryan/cenarios.md)
- [Requisitos funcionais](ryan/requisitos/requisitos-funcionais.md)
- [Rastreabilidade](ryan/docs/rastreabilidade.md)
- [Pendências de requisitos](ryan/docs/pendencias.md)
- [Evidências do BVapp](ryan/docs/evidencias-bvapp.md)
- [Repositório de origem](https://github.com/Ryann702/bvapp-alertas-github)
