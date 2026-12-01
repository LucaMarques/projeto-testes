# Plano e histórico TDD — Mariana

Responsável: Mariana. Módulo: Gestão de Ordens de Serviço. Branch: `mariana-os-tdd-independente`, criada da integração `5f79935` sem alterar o código de Luca.

## Estado antes desta branch

A aplicação integrada já tinha backend, frontend e operações de OS. Os cenários UC001–UC007 já estavam documentados em `functional_tests/`; UC001, UC005, UC006 e UC007 tinham testes Selenium anteriores. Esses comportamentos não são apresentados como resultado de TDD novo. O arquivo UC002 enviado por Mariana foi incorporado e reorganizado com os fluxos correspondentes; também não é apresentado como TDD histórico desta branch.

## Ciclos novos na aplicação independente

1. `[BASE]` Aplicação de OS separada com rotas 501 e página vazia.
2. `[RED]` Testes de CRUD, consulta, CSV e interface falharam antes da implementação.
3. `[GREEN]` CRUD JSON, consulta, CSV e interface simples passaram.
4. `[RED]` Filtros, paginação e PDF falharam; `[GREEN]` passaram após implementação.
5. `[RED]` Detalhes, ativos, status, PDF individual e indicadores falharam; `[GREEN]` passaram.
6. `[RED]` Controles de filtro, PDF e indicadores ausentes na interface; `[GREEN]` passou após inclusão.
7. `[REFACTOR]` Armazenamento JSON separado das rotas; testes passaram novamente.
8. `[RED]` Selenium não encontrou detalhes/status na interface; `[GREEN]` os dois testes Selenium passaram; `[REFACTOR]` rotas JS reutilizadas e dez testes passaram.
9. `[RED]` Edição aceitava ID/status controlados pelo sistema; `[GREEN]` bloqueou alteração; `[REFACTOR]` campos permitidos centralizados e onze testes passaram.

As saídas integrais e comandos de execução ficam em [resultados](testes/resultados/README.md). O teste de navegador inicial foi acrescentado após o primeiro CRUD; apenas o ciclo posterior de detalhes/status no navegador possui RED e GREEN próprios. Os testes Selenium da aplicação integrada e os testes da aplicação independente têm finalidades diferentes e não devem ser confundidos.

## Revisão final para Luca

- [ ] Conferir a autoria e a separação entre aplicação integrada, infraestrutura compartilhada e mini projeto de Mariana.
- [ ] Reexecutar UC002 e a suíte de Mariana no computador da apresentação; localmente passaram 22 e 96 casos, respectivamente.
- [ ] Revisar cenários e requisitos com as orientações da última revisão do professor.
- [ ] Confirmar o arquivo JSON, o download de PDF/CSV e o ChromeDriver no laboratório.
- [ ] Decidir com a equipe a integração e publicação; não alterar `main` automaticamente.
