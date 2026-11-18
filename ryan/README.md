# BVapp — Gestão de Alertas de Serviços

Autor: Ryan Monteiro Gomes. Entrega documental de dez cenários; nenhuma implementação ou execução de testes integra este pacote.

## Organização

- [Requisitos funcionais](requisitos/requisitos-funcionais.md)
- [Cenários numerados](cenarios.md)
- [Rastreabilidade](docs/rastreabilidade.md)
- [Dúvidas de requisitos](docs/pendencias.md)
- [Evidências e divergências do BVapp](docs/evidencias-bvapp.md)

## Convenções

UC identifica o cenário; FP identifica o fluxo principal; A1, A2 e A3 identificam alternativas; RN1 identifica as regras. Cada fluxo reinicia sua numeração em 1. Uma referência como UC009/FP.4 identifica uma ação específica. As alternativas indicam ponto de origem, preparação e retorno ou encerramento.

O escopo normativo é RF03011–RF03013 e seus 17 critérios de aceitação. O código foi consultado estaticamente para identificar telas, ações e diferenças; não foi executado. O CRUD genérico existente no sistema não foi incorporado como requisito aprovado de manutenção preventiva.


## Numeração neste projeto

Os dez arquivos de Ryan usam **RF017 a RF026**, continuando a numeração após Mariana. Esses números identificam os arquivos neste projeto e não substituem os requisitos originais **RF03011 a RF03013**, os critérios de aceitação ou os casos **UC001 a UC010**.

Os cenários foram convertidos em arquivos Python inteiramente comentados, com os links ajustados à estrutura atual. A automação ainda não foi implementada.

| Identificador local | Caso original | Arquivo de teste |
| --- | --- | --- |
| RF017 | UC001 | [test_rf017_verificacao_automatica_alertas.py](../functional_tests/test_rf017_verificacao_automatica_alertas.py) |
| RF018 | UC002 | [test_rf018_calculo_proxima_manutencao.py](../functional_tests/test_rf018_calculo_proxima_manutencao.py) |
| RF019 | UC003 | [test_rf019_geracao_alerta_manutencao_proxima.py](../functional_tests/test_rf019_geracao_alerta_manutencao_proxima.py) |
| RF020 | UC004 | [test_rf020_prevencao_alertas_duplicados.py](../functional_tests/test_rf020_prevencao_alertas_duplicados.py) |
| RF021 | UC005 | [test_rf021_envio_alerta_gestores_tecnicos.py](../functional_tests/test_rf021_envio_alerta_gestores_tecnicos.py) |
| RF022 | UC006 | [test_rf022_notificacao_informacoes_completas.py](../functional_tests/test_rf022_notificacao_informacoes_completas.py) |
| RF023 | UC007 | [test_rf023_registro_envio_historico.py](../functional_tests/test_rf023_registro_envio_historico.py) |
| RF024 | UC008 | [test_rf024_consulta_atualizacao_lista_alertas.py](../functional_tests/test_rf024_consulta_atualizacao_lista_alertas.py) |
| RF025 | UC009 | [test_rf025_marcacao_alerta_visualizado.py](../functional_tests/test_rf025_marcacao_alerta_visualizado.py) |
| RF026 | UC010 | [test_rf026_acesso_servico_os_alerta.py](../functional_tests/test_rf026_acesso_servico_os_alerta.py) |

Fonte: [repositório de Ryan](https://github.com/Ryann702/bvapp-alertas-github).
