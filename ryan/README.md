# BVapp — Gestão de Alertas de Serviços

Autor: Ryan Monteiro Gomes. Gestão de alertas preventivos, com janela de sete dias corridos.

## Organização

- [Requisitos funcionais](requisitos/requisitos-funcionais.md)
- [Cenários numerados](cenarios.md)
- [Rastreabilidade](docs/rastreabilidade.md)
- [Dúvidas de requisitos](docs/pendencias.md)
- [Evidências e divergências do BVapp](docs/evidencias-bvapp.md)

## Convenções

UC identifica o cenário; FP identifica o fluxo principal; A1, A2 e A3 identificam alternativas; RN1 identifica as regras. Cada fluxo reinicia sua numeração em 1. Uma referência como UC009/FP.4 identifica uma ação específica. As alternativas indicam ponto de origem, preparação e retorno ou encerramento.

O escopo normativo é RF03011–RF03013 e seus 17 critérios de aceitação. A análise original do BVapp está em docs/evidencias-bvapp.md. Os testes desta entrega exercitam a aplicação didática do grupo. O CRUD genérico existente no sistema não foi incorporado como requisito aprovado de manutenção preventiva.


## Numeração neste projeto

Os dez arquivos de Ryan usam **RF012 a RF021**, continuando a numeração após Mariana. Esses números identificam os arquivos neste projeto e não substituem os requisitos originais **RF03011 a RF03013**, os critérios de aceitação ou os casos **UC001 a UC010**.

## Execução pelo terminal do VS Code

Na pasta que contém run.py, com o ambiente Python ativo e Chrome instalado:

```sh
python -m pip install -r requirements-test.txt
python -m pytest -m ryan --headless
python run.py
```

Abra http://127.0.0.1:5000, entre como Gestora Ana e selecione a massa de Ryan no laboratório. O relógio da demonstração fica em 18/11/2026. A pasta ryan/testes contém os dez arquivos funcionais, com os roteiros originais e verificações executáveis. UC010 roda para dois destinos. As alternativas que dependem de decisão continuam identificadas nos roteiros.

A janela inclui o sétimo dia. No laboratório, vencimentos de hoje entram e vencidos seguem a opção “Incluir vencidos”. O intervalo de um segundo usado no teste do agendador é exclusivo da massa de teste. O estado de alertas desta aplicação didática fica em memória.

O marcador `ryan` seleciona também os testes unitários. O [relatório JUnit](testes/resultados/execucao.xml) registra a execução anterior ao ciclo de TDD do UC009/A2. Os comandos e as saídas desse ciclo estão no [registro de TDD](testes/resultados/README.md).
