# Cenários de teste — Gestão de Ordens de Serviço do BVApp

Para a demonstração conjunta, use a aplicação integrada iniciada por `run.py` na raiz, na porta 5000. O [mini projeto de OS](projeto_os/README.md) permanece disponível separadamente na porta 5001 para reproduzir os ciclos de TDD e os testes próprios de Mariana. A aplicação integrada reutiliza seu armazenamento JSON de ordens; as interfaces e rotas são distintas.

Consulte também o [plano TDD](PLANO_TDD.md), os [requisitos](requisitos/requisitos-funcionais.md), a [rastreabilidade](docs/rastreabilidade.md) e os [resultados reais](testes/resultados/README.md). Os testes Selenium de UC002 fornecidos por Mariana estão em [test_rf006_consultar_filtrar_exportar.py](testes/test_rf006_consultar_filtrar_exportar.py), com 22 casos aprovados após a reorganização.

## Apresentação

Este repositório contém a documentação dos cenários de teste do módulo de Gestão de Ordens de Serviço do BVApp, elaborada para a disciplina de Verificação, Validação e Testes de Software.

O módulo integra a gestão de serviços de uma cooperativa de energia solar. Os cenários descrevem o comportamento esperado nas operações com Ordens de Serviço (OS), incluindo consultas, alterações, exportações e controle de acesso.

A documentação foi organizada a partir dos requisitos e critérios de aceitação relacionados em cada cenário. Os arquivos registram os fluxos principais, as situações alternativas e as regras de negócio consideradas na especificação.

## Objetivo

Documentar cenários que permitam verificar os principais comportamentos da Gestão de Ordens de Serviço, contemplando:

- Cadastro, consulta, edição e remoção de OS;
- Pesquisa, filtros, ordenação e paginação da listagem;
- Exportação da consulta em PDF e CSV;
- Visualização dos detalhes da OS, da conta associada e dos pagamentos;
- Consulta dos ativos associados ao serviço da OS;
- Confirmação ou cancelamento da alteração de status;
- Exportação individual de uma OS em PDF;
- Indicadores por status e acesso às listagens pela Gestão rápida;
- Permissões de acesso, falhas e restrições das operações.

Cada cenário apresenta ações do ator e respostas esperadas do sistema. Quando uma regra depende de esclarecimento, a pendência é registrada no próprio cenário, sem presumir um comportamento não confirmado.

## Organização dos cenários

Os cenários estão em arquivos individuais, identificados de UC001 a UC007. O UC001 reúne as operações de cadastro, consulta, edição e remoção; os demais detalham funcionalidades e situações complementares.

```text
mariana/
  README.md
  cenarios.md
  PLANO_TDD.md
  requisitos/
  docs/
  projeto_os/
  testes/
    resultados/
    test_rf005_manter_ordem_servico.py
    test_rf006_consultar_filtrar_exportar.py
    test_rf007_detalhes_conta.py
    test_rf008_ativos_associados.py
    test_rf009_confirmacao_status.py
    test_rf010_exportacao_individual.py
    test_rf011_gestao_rapida.py
```

| Caso de uso | Funcionalidade | Arquivo |
| --- | --- | --- |
| UC001 | Manter Ordem de Serviço | [test_rf005_manter_ordem_servico.py](testes/test_rf005_manter_ordem_servico.py) |
| UC002 | Consultar, filtrar e exportar Ordens de Serviço | [test_rf006_consultar_filtrar_exportar.py](testes/test_rf006_consultar_filtrar_exportar.py) |
| UC003 | Visualizar detalhes da OS e consultar a conta associada | [test_rf007_detalhes_conta.py](testes/test_rf007_detalhes_conta.py) |
| UC004 | Visualizar ativos associados à Ordem de Serviço | [test_rf008_ativos_associados.py](testes/test_rf008_ativos_associados.py) |
| UC005 | Confirmar ou cancelar a alteração de status da OS | [test_rf009_confirmacao_status.py](testes/test_rf009_confirmacao_status.py) |
| UC006 | Exportar o PDF individual de uma Ordem de Serviço | [test_rf010_exportacao_individual.py](testes/test_rf010_exportacao_individual.py) |
| UC007 | Consultar indicadores e acessar listagens pela Gestão rápida | [test_rf011_gestao_rapida.py](testes/test_rf011_gestao_rapida.py) |

Consulte também o [README dos cenários funcionais](cenarios.md).

## Estrutura de cada cenário

Sempre que aplicável, cada arquivo apresenta:

- **Identificador e título:** identificação do caso de uso.
- **Autoria e objetivo:** responsável e finalidade do cenário.
- **Requisitos relacionados:** critérios de aceitação associados.
- **Ator e pré-condições:** papel do usuário e condições necessárias para iniciar o fluxo.
- **Dados planejados:** informações usadas para descrever as verificações.
- **Fluxo principal `[FP]`:** sequência esperada de ações e respostas.
- **Fluxos alternativos `[A1]`, `[A2]` etc.:** variações, erros, cancelamentos e restrições.
- **Regras de negócio `[RN1]`, `[RN2]` etc.:** condições que orientam o comportamento esperado.
- **Pendências:** pontos que ainda exigem esclarecimento, quando houver.

Os passos do fluxo principal e de cada fluxo alternativo são numerados separadamente, a partir de 1. Referências entre colchetes relacionam os passos às variações, regras ou pendências descritas no arquivo.

## Situações alternativas contempladas

Além dos fluxos principais, os cenários incluem, conforme a funcionalidade:

- Dados obrigatórios ausentes, valores inválidos e datas inconsistentes;
- Pesquisa ou filtros sem resultados;
- Falha no carregamento de consultas ou na geração de arquivos;
- Usuário sem autenticação ou sem a permissão necessária;
- Cancelamento de cadastro, edição, remoção ou alteração de status;
- Restrição de remoção de OS com conta vinculada;
- Ausência de conta, pagamentos ou ativos associados;
- Tentativa de transição a partir de um status final.

## Rastreabilidade e ferramentas

Os arquivos listam os critérios de aceitação relacionados a cada caso de uso. Essa identificação permite localizar os requisitos contemplados e revisar os cenários quando as regras forem esclarecidas ou alteradas.

- **Python e pytest:** implementação e execução dos testes; Selenium automatiza os fluxos no navegador.
- **Git e GitHub:** versionamento e disponibilização do projeto.

Os sete arquivos UC001 a UC007 combinam cenários comentados com testes Selenium executáveis para a aplicação integrada. A existência dos testes não implica que todos os fluxos e critérios estejam cobertos.

Para executar os testes automatizados, use `python -m pytest -m mariana -v` após instalar `requirements-test.txt`.

## Escopo da entrega

Esta entrega inclui a especificação e testes Selenium dos sete cenários para a aplicação integrada, testes da aplicação independente e testes de persistência entre serviços e ordens. A execução completa depende de Python, das dependências do projeto e de um navegador compatível.

## Responsável

- **Autora:** Mariana Farias de Brito
- **Instituição:** Instituto Federal da Paraíba (IFPB)
- **Disciplina:** Verificação, Validação e Testes de Software
- **Atividade:** Mini projeto individual — N3
- **Entrega:** 06/11/2026

## Numeração neste projeto

Os sete arquivos de Mariana usam RF005 a RF011 na nomenclatura, continuando a numeração dos arquivos de Luca (001 a 004). Esses números são identificadores locais de organização dos testes; não substituem os IDs dos critérios de aceitação da fonte. Os casos originais UC001 a UC007 e seu conteúdo foram preservados como comentários.

| Identificador local | Caso original | Arquivo |
| --- | --- | --- |
| RF005 | UC001 | [test_rf005_manter_ordem_servico.py](testes/test_rf005_manter_ordem_servico.py) |
| RF006 | UC002 | [test_rf006_consultar_filtrar_exportar.py](testes/test_rf006_consultar_filtrar_exportar.py) |
| RF007 | UC003 | [test_rf007_detalhes_conta.py](testes/test_rf007_detalhes_conta.py) |
| RF008 | UC004 | [test_rf008_ativos_associados.py](testes/test_rf008_ativos_associados.py) |
| RF009 | UC005 | [test_rf009_confirmacao_status.py](testes/test_rf009_confirmacao_status.py) |
| RF010 | UC006 | [test_rf010_exportacao_individual.py](testes/test_rf010_exportacao_individual.py) |
| RF011 | UC007 | [test_rf011_gestao_rapida.py](testes/test_rf011_gestao_rapida.py) |

Fonte: [repositório de Mariana](https://github.com/fariassmari/bvapp-cenarios-gestao-ordens-servico).
