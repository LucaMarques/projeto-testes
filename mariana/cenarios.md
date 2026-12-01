# Cenários de testes funcionais

Este diretório documenta os sete cenários do módulo de Gestão de Ordens de Serviço do BVapp. Os arquivos UC001, UC002, UC005, UC006 e UC007 em `mariana/testes/` têm testes Selenium; UC003 e UC004 permanecem como especificação comentada para a aplicação integrada. A aplicação independente tem testes próprios em `test_os_independente.py` e `test_os_navegador.py`.

## Casos contemplados

| Caso de uso | Descrição | Arquivo |
| --- | --- | --- |
| UC001 | Manter Ordem de Serviço | [test_rf005_manter_ordem_servico.py](testes/test_rf005_manter_ordem_servico.py) |
| UC002 | Consultar, filtrar e exportar Ordens de Serviço | [test_rf006_consultar_filtrar_exportar.py](testes/test_rf006_consultar_filtrar_exportar.py) |
| UC003 | Visualizar detalhes da OS e consultar a conta associada | [test_rf007_detalhes_conta.py](testes/test_rf007_detalhes_conta.py) |
| UC004 | Visualizar ativos associados à Ordem de Serviço | [test_rf008_ativos_associados.py](testes/test_rf008_ativos_associados.py) |
| UC005 | Confirmar ou cancelar a alteração de status da OS | [test_rf009_confirmacao_status.py](testes/test_rf009_confirmacao_status.py) |
| UC006 | Exportar o PDF individual de uma Ordem de Serviço | [test_rf010_exportacao_individual.py](testes/test_rf010_exportacao_individual.py) |
| UC007 | Consultar indicadores e acessar listagens pela Gestão rápida | [test_rf011_gestao_rapida.py](testes/test_rf011_gestao_rapida.py) |

## Como ler os cenários

Cada cenário apresenta contexto e pré-condições, seguidos por um fluxo principal `[FP]`, fluxos alternativos `[A1]`, `[A2]` etc. e regras de negócio `[RN1]`, `[RN2]` etc. A numeração dos passos recomeça em 1 em cada fluxo. As referências entre colchetes nos passos apontam para variações ou regras descritas no mesmo arquivo.

Volte ao [README principal](README.md) para a visão geral do repositório.
