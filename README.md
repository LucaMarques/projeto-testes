# Projeto de testes

Os testes funcionais ficam em [functional_tests](functional_tests/).

## Aplicação para a atividade

O projeto inclui uma versão didática local do BVapp, com **Flask e dados fictícios em memória**. Não precisa de Docker nem banco de dados. Os testes de Luca estão automatizados com Selenium e pytest; os de Mariana e Ryan continuam documentais.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

Abra <http://127.0.0.1:5000> e escolha uma identidade fictícia. Em **Preparar ambiente**, restaure a massa do cenário, ajuste o relógio e as permissões ou prepare falhas controladas. Reiniciar a aplicação restaura os dados iniciais.

A aplicação inclui serviços, ordens de serviço, contas/ativos de apoio, exportações PDF/CSV, alertas automáticos, leitura por destinatário e evidências de auditoria e envio.

Consulte o [guia do ambiente](docs/ambiente.md) para a correspondência entre cenários e massas, as rotas, os recursos de preparação e as decisões provisórias dos requisitos ainda pendentes.

## Responsabilidade de Luca

Os arquivos de teste **001 a 006**, correspondentes aos casos **UC001 a UC006**, são de **Luca Lopes Marques**, no módulo de Gestão de Serviços. Eles cobrem os requisitos originais **RF001 a RF009**.

| Caso original | Requisitos | Arquivo de teste |
| --- | --- | --- |
| UC001 | RF001, RF005, RF006 | [Inclusão, edição e exclusão de serviços](functional_tests/test_rf001_inclusao_edicao_exclusao_servicos.py) |
| UC002 | RF002, RF003 | [Consulta e ordenação de serviços](functional_tests/test_rf002_consulta_ordenacao_servicos.py) |
| UC003 | RF007 | [Busca e filtros de serviços](functional_tests/test_rf003_busca_filtros_servicos.py) |
| UC004 | RF004 | [Visualização de detalhes e relações](functional_tests/test_rf004_visualizacao_detalhes_relacoes.py) |
| UC005 | RF008 | [Exportação da lista de serviços](functional_tests/test_rf005_exportacao_lista_servicos.py) |
| UC006 | RF009 | [Exportação de serviço individual](functional_tests/test_rf006_exportacao_servico_individual.py) |

Os nomes seguem `test_rfxxx_operacao.py`, com numeração sequencial de **001 a 023**: Luca **001–006**, Mariana **007–013** e Ryan **014–023**. O número no nome organiza o arquivo; os requisitos originais permanecem nos cenários e nas tabelas de cobertura.

Os seis arquivos de Luca contêm testes executáveis e preservam os cenários originais como comentários. O pacote inclui [__init__.py](functional_tests/__init__.py).

### Executar os testes de Luca

Com Python e Chrome instalados:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\.venv\Scripts\python.exe -m pytest -m luca -v
```

O comando **abre o Chrome visível**, inicia uma instância isolada da aplicação em porta livre e prepara os dados de cada caso. Não é necessário executar a aplicação manualmente. O laboratório em `localhost:5000` fica preservado. Na primeira execução, o Selenium Manager pode precisar de internet para obter o driver.

Consulte [execução e cobertura Selenium](docs/selenium-luca.md) para executar um caso, usar Edge, conferir downloads e interpretar evidências de falhas.

## Documentação de Luca

- [README original](luca/README.md)
- [Documentação](luca/docs/)
- [Requisitos funcionais](luca/requisitos/requisitos-funcionais.md)

O README de Luca aponta para os arquivos atuais; os documentos de apoio ainda podem conter referências aos caminhos antigos dos cenários. A tabela acima indica os arquivos atuais. 

## Responsabilidade de Mariana

Os testes **RF007 a RF013**, correspondentes aos casos originais **UC001 a UC007**, são de **Mariana Farias de Brito**, no módulo de Gestão de Ordens de Serviço. Essa numeração continua a de Luca e serve para organizar os arquivos; os critérios de aceitação originais permanecem no conteúdo.

| Identificador local | Caso original | Arquivo de teste |
| --- | --- | --- |
| RF007 | UC001 | [test_rf007_manter_ordem_servico.py](functional_tests/test_rf007_manter_ordem_servico.py) |
| RF008 | UC002 | [test_rf008_consultar_filtrar_exportar.py](functional_tests/test_rf008_consultar_filtrar_exportar.py) |
| RF009 | UC003 | [test_rf009_detalhes_conta.py](functional_tests/test_rf009_detalhes_conta.py) |
| RF010 | UC004 | [test_rf010_ativos_associados.py](functional_tests/test_rf010_ativos_associados.py) |
| RF011 | UC005 | [test_rf011_confirmacao_status.py](functional_tests/test_rf011_confirmacao_status.py) |
| RF012 | UC006 | [test_rf012_exportacao_individual.py](functional_tests/test_rf012_exportacao_individual.py) |
| RF013 | UC007 | [test_rf013_gestao_rapida.py](functional_tests/test_rf013_gestao_rapida.py) |

## Documentação de Mariana

- [Apresentação e responsabilidade](mariana/README.md)
- [Documentação dos cenários funcionais](mariana/cenarios.md)
- [Repositório de origem](https://github.com/fariassmari/bvapp-cenarios-gestao-ordens-servico)

## Responsabilidade de Ryan

Os testes **RF014 a RF023**, correspondentes aos casos originais **UC001 a UC010**, são de **Ryan Monteiro Gomes**, no módulo de Gestão de Alertas de Serviços. Essa numeração continua a de Mariana e organiza os arquivos; os requisitos originais **RF03011 a RF03013** e os critérios de aceitação permanecem no conteúdo.

| Identificador local | Caso original | Arquivo de teste |
| --- | --- | --- |
| RF014 | UC001 | [test_rf014_verificacao_automatica_alertas.py](functional_tests/test_rf014_verificacao_automatica_alertas.py) |
| RF015 | UC002 | [test_rf015_calculo_proxima_manutencao.py](functional_tests/test_rf015_calculo_proxima_manutencao.py) |
| RF016 | UC003 | [test_rf016_geracao_alerta_manutencao_proxima.py](functional_tests/test_rf016_geracao_alerta_manutencao_proxima.py) |
| RF017 | UC004 | [test_rf017_prevencao_alertas_duplicados.py](functional_tests/test_rf017_prevencao_alertas_duplicados.py) |
| RF018 | UC005 | [test_rf018_envio_alerta_gestores_tecnicos.py](functional_tests/test_rf018_envio_alerta_gestores_tecnicos.py) |
| RF019 | UC006 | [test_rf019_notificacao_informacoes_completas.py](functional_tests/test_rf019_notificacao_informacoes_completas.py) |
| RF020 | UC007 | [test_rf020_registro_envio_historico.py](functional_tests/test_rf020_registro_envio_historico.py) |
| RF021 | UC008 | [test_rf021_consulta_atualizacao_lista_alertas.py](functional_tests/test_rf021_consulta_atualizacao_lista_alertas.py) |
| RF022 | UC009 | [test_rf022_marcacao_alerta_visualizado.py](functional_tests/test_rf022_marcacao_alerta_visualizado.py) |
| RF023 | UC010 | [test_rf023_acesso_servico_os_alerta.py](functional_tests/test_rf023_acesso_servico_os_alerta.py) |

## Documentação de Ryan

- [Apresentação e responsabilidade](ryan/README.md)
- [Cenários funcionais](ryan/cenarios.md)
- [Requisitos funcionais](ryan/requisitos/requisitos-funcionais.md)
- [Rastreabilidade](ryan/docs/rastreabilidade.md)
- [Pendências de requisitos](ryan/docs/pendencias.md)
- [Evidências do BVapp](ryan/docs/evidencias-bvapp.md)
- [Repositório de origem](https://github.com/Ryann702/bvapp-alertas-github)
