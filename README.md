# Projeto de testes

Os testes de Luca ficam em [luca/testes](luca/testes/), os de Mariana em [mariana/testes](mariana/testes/) e os de Thatyane em [thatyane/testes](thatyane/testes/); os cenários de Ryan permanecem em [functional_tests](functional_tests/).

## Aplicação para a atividade

O projeto inclui uma versão didática integrada do BVapp, com **Flask e dados fictícios**. A mesma aplicação apresenta Serviços, Tipos de Serviço, Ordens de Serviço e Alertas. Ao iniciar por `run.py`, serviços, ordens e tipos de serviço são persistidos em arquivos JSON; os demais dados permanecem em memória. Não precisa de Docker nem banco de dados. Os testes de Luca, Mariana e Thatyane estão automatizados com Selenium e pytest; os cenários de Ryan permanecem documentais.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

Abra <http://127.0.0.1:5000> e escolha uma identidade fictícia. Em **Preparar ambiente**, restaure a massa do cenário, ajuste o relógio e as permissões ou prepare falhas controladas. Os arquivos `dados/servicos.json`, `dados/ordens.json` e `dados/tipos_servico.json` mantêm serviços, ordens e tipos entre reinícios; os demais dados voltam à massa inicial. Preparar outra massa altera os dados em memória, e uma operação posterior de escrita salva a massa corrente do respectivo módulo no arquivo. Use esse laboratório apenas com dados descartáveis.

As regras de manutenção de serviços ficam em [luca_services.py](app/luca_services.py) e a persistência em [luca_storage.py](app/luca_storage.py). As regras de manutenção de ordens usadas pela aplicação integrada ficam em [mariana_orders.py](app/mariana_orders.py) e a persistência reutiliza [storage.py](mariana/projeto_os/storage.py), da aplicação independente de Mariana. As rotas, a interface, os dados de apoio e parte das regras continuam compartilhados em [app/](app/); essa organização identifica responsabilidades e não atribui automaticamente toda a autoria de um arquivo a uma pessoa.

O mini projeto em [mariana/projeto_os/](mariana/projeto_os/) permanece disponível para reproduzir os testes e o histórico de TDD de Mariana. Para a demonstração conjunta, use a aplicação integrada iniciada por `run.py`.

A aplicação inclui serviços, ordens de serviço, contas/ativos de apoio, exportações PDF/CSV, alertas automáticos, leitura por destinatário e evidências de auditoria e envio.

Consulte o [guia do ambiente](docs/ambiente.md) para a correspondência entre cenários e massas, as rotas, os recursos de preparação e as decisões provisórias dos requisitos ainda pendentes.

## Responsabilidade de Luca

Os testes dos casos **UC001 a UC006** são de **Luca Lopes Marques**, no módulo de Gestão de Serviços. Eles cobrem os requisitos originais **RF001 a RF009**.

| Caso original | Requisitos | Arquivo de teste |
| --- | --- | --- |
| UC001 | RF001, RF005, RF006 | [Inclusão, edição e exclusão de serviços](luca/testes/test_rf001_inclusao_edicao_exclusao_servicos.py) |
| UC002 | RF002, RF003 | [Consulta e ordenação de serviços](luca/testes/test_rf001_inclusao_edicao_exclusao_servicos.py) |
| UC003 | RF007 | [Busca e filtros de serviços](luca/testes/test_rf001_inclusao_edicao_exclusao_servicos.py) |
| UC004 | RF004 | [Visualização de detalhes e relações](luca/testes/test_rf002_visualizacao_detalhes_relacoes.py) |
| UC005 | RF008 | [Exportação da lista de serviços](luca/testes/test_rf003_exportacao_lista_servicos.py) |
| UC006 | RF009 | [Exportação de serviço individual](luca/testes/test_rf004_exportacao_servico_individual.py) |

Os nomes seguem `test_rfxxx_operacao.py`, com numeração sequencial de **001 a 025**: Luca **001–004**, Mariana **005–011**, Ryan **012–021** e Thatyane **022–025**. O número no nome organiza o arquivo; os requisitos originais permanecem nos cenários e nas tabelas de cobertura.

Os quatro arquivos de Luca contêm testes executáveis e preservam os cenários originais como comentários. O pacote inclui [__init__.py](functional_tests/__init__.py).

### Executar os testes de Luca

Com Python e Chrome instalados:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\.venv\Scripts\python.exe -m pytest -m luca -v
```

O comando **abre o Chrome visível**, inicia uma instância isolada da aplicação em porta livre e prepara os dados de cada caso. Não é necessário executar a aplicação manualmente. O laboratório em `localhost:5000` fica preservado. Na primeira execução, o Selenium Manager pode precisar de internet para obter o driver.

Consulte [execução e cobertura Selenium](docs/selenium-luca.md) para executar um caso, usar Edge, conferir downloads e interpretar evidências de falhas.

O [plano TDD](luca/PLANO_TDD.md) identifica o histórico anterior, as etapas e os resultados da nova persistência. Os [prompts para os integrantes](colaboradores/ORIENTACOES.md) preservam a responsabilidade de cada pessoa pelo próprio módulo.

## Documentação de Luca

- [README original](luca/README.md)
- [Documentação](luca/docs/)
- [Requisitos funcionais](luca/requisitos/requisitos-funcionais.md)

O README de Luca aponta para os arquivos atuais; os documentos de apoio ainda podem conter referências aos caminhos antigos dos cenários. A tabela acima indica os arquivos atuais. 

## Responsabilidade de Mariana

Os testes **RF005 a RF011**, correspondentes aos casos originais **UC001 a UC007**, são de **Mariana Farias de Brito**, no módulo de Gestão de Ordens de Serviço. Essa numeração continua a de Luca e serve para organizar os arquivos; os critérios de aceitação originais permanecem no conteúdo.

| Identificador local | Caso original | Arquivo de teste |
| --- | --- | --- |
| RF005 | UC001 | [test_rf005_manter_ordem_servico.py](mariana/testes/test_rf005_manter_ordem_servico.py) |
| RF006 | UC002 | [test_rf006_consultar_filtrar_exportar.py](mariana/testes/test_rf006_consultar_filtrar_exportar.py) |
| RF007 | UC003 | [test_rf007_detalhes_conta.py](mariana/testes/test_rf007_detalhes_conta.py) |
| RF008 | UC004 | [test_rf008_ativos_associados.py](mariana/testes/test_rf008_ativos_associados.py) |
| RF009 | UC005 | [test_rf009_confirmacao_status.py](mariana/testes/test_rf009_confirmacao_status.py) |
| RF010 | UC006 | [test_rf010_exportacao_individual.py](mariana/testes/test_rf010_exportacao_individual.py) |
| RF011 | UC007 | [test_rf011_gestao_rapida.py](mariana/testes/test_rf011_gestao_rapida.py) |

## Documentação de Mariana

- [Apresentação e responsabilidade](mariana/README.md)
- [Documentação dos cenários funcionais](mariana/cenarios.md)
- [Repositório de origem](https://github.com/fariassmari/bvapp-cenarios-gestao-ordens-servico)

## Responsabilidade de Ryan

Os testes **RF012 a RF021**, correspondentes aos casos originais **UC001 a UC010**, são de **Ryan Monteiro Gomes**, no módulo de Gestão de Alertas de Serviços. Essa numeração continua a de Mariana e organiza os arquivos; os requisitos originais **RF03011 a RF03013** e os critérios de aceitação permanecem no conteúdo.

| Identificador local | Caso original | Arquivo de teste |
| --- | --- | --- |
| RF012 | UC001 | [test_rf012_verificacao_automatica_alertas.py](functional_tests/test_rf012_verificacao_automatica_alertas.py) |
| RF013 | UC002 | [test_rf013_calculo_proxima_manutencao.py](functional_tests/test_rf013_calculo_proxima_manutencao.py) |
| RF014 | UC003 | [test_rf014_geracao_alerta_manutencao_proxima.py](functional_tests/test_rf014_geracao_alerta_manutencao_proxima.py) |
| RF015 | UC004 | [test_rf015_prevencao_alertas_duplicados.py](functional_tests/test_rf015_prevencao_alertas_duplicados.py) |
| RF016 | UC005 | [test_rf016_envio_alerta_gestores_tecnicos.py](functional_tests/test_rf016_envio_alerta_gestores_tecnicos.py) |
| RF017 | UC006 | [test_rf017_notificacao_informacoes_completas.py](functional_tests/test_rf017_notificacao_informacoes_completas.py) |
| RF018 | UC007 | [test_rf018_registro_envio_historico.py](functional_tests/test_rf018_registro_envio_historico.py) |
| RF019 | UC008 | [test_rf019_consulta_atualizacao_lista_alertas.py](functional_tests/test_rf019_consulta_atualizacao_lista_alertas.py) |
| RF020 | UC009 | [test_rf020_marcacao_alerta_visualizado.py](functional_tests/test_rf020_marcacao_alerta_visualizado.py) |
| RF021 | UC010 | [test_rf021_acesso_servico_os_alerta.py](functional_tests/test_rf021_acesso_servico_os_alerta.py) |

## Documentação de Ryan

- [Apresentação e responsabilidade](ryan/README.md)
- [Cenários funcionais](ryan/cenarios.md)
- [Requisitos funcionais](ryan/requisitos/requisitos-funcionais.md)
- [Rastreabilidade](ryan/docs/rastreabilidade.md)
- [Pendências de requisitos](ryan/docs/pendencias.md)
- [Evidências do BVapp](ryan/docs/evidencias-bvapp.md)
- [Repositório de origem](https://github.com/Ryann702/bvapp-alertas-github)

## Responsabilidade de Thatyane

Os testes **RF022 a RF025**, correspondentes aos casos originais **UC001 a
UC004**, são de **Thatyane Iasmyn Andrade Alves**, no módulo de Gestão de Tipos
de Serviço. Essa numeração continua a sequência geral do projeto; os requisitos
originais **RF03001 a RF03009** permanecem registrados na documentação do módulo.

| Identificador local | Caso original | Arquivo de teste |
| --- | --- | --- |
| RF022 | UC001 | [Manter Tipo de Serviço](thatyane/testes/test_rf022_manter_tipo_servico.py) |
| RF023 | UC002 | [Consultar, pesquisar e exportar Tipos de Serviço](thatyane/testes/test_rf023_consultar_pesquisar_exportar_tipos_servico.py) |
| RF024 | UC003 | [Visualizar e exportar Tipo de Serviço](thatyane/testes/test_rf024_visualizar_exportar_tipo_servico.py) |
| RF025 | UC004 | [Alterar status de Tipo de Serviço](thatyane/testes/test_rf025_alterar_status_tipo_servico.py) |

### Executar os testes de Thatyane

```powershell
.\.venv\Scripts\python.exe -m pytest -m thatyane -v
```

## Documentação de Thatyane

- [Apresentação e responsabilidade](thatyane/README.md)
- [Plano TDD](thatyane/PLANO_TDD.md)
- [Cenários funcionais](thatyane/cenarios.md)
- [Requisitos funcionais](thatyane/requisitos/requisitos-funcionais.md)
- [Rastreabilidade](thatyane/docs/rastreabilidade.md)
