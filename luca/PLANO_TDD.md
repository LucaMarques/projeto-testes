# Plano da entrega — Luca

Responsável: Luca Lopes Marques. Escopo: Gestão de Serviços, UC001 a UC006 e requisitos RF001 a RF009.

O projeto e os cenários já existiam antes desta sequência. O histórico anterior está preservado na branch `backup-antes-tdd` e no commit `3e36328`. As etapas abaixo registram trabalho novo e verificações reais; não representam a criação original da aplicação nem provam um ciclo TDD anterior que não foi registrado.

1. `[BASE]` Registrar organização, requisitos, referências e plano.
2. `[TESTES]` Reorganizar e executar os testes funcionais já existentes de Luca; registrar os resultados sem modificá-los para provocar falhas.
3. `[RED]` Adicionar teste funcional para persistência em JSON e registrar a falha real antes da implementação.
4. `[GREEN]` Implementar persistência necessária e executar os testes.
5. `[REFACTOR]` Ajustar a organização e validar novamente sem mudar comportamento.

Os resultados registram comando, ambiente e saída efetiva; um teste com erro de infraestrutura não comprova uma falha funcional. Os cenários permanecem nos testes e nos documentos de [requisitos](requisitos/requisitos-funcionais.md). O professor pede commits distintos por etapa; os rótulos acima servem para localizá-los em `git log --oneline`.

As evidências estão em [resultados](testes/resultados/README.md). Os testes unitários foram adicionados depois da implementação e, portanto, não comprovam um ciclo TDD próprio. A aplicação compartilha rotas e infraestrutura com os demais módulos; as regras de manutenção e a persistência específicas de Luca ficam em `app/luca_services.py` e `app/luca_storage.py`.

## Revisão final de Luca

- [ ] Revisar código, evidências, autoria e demonstração com o professor antes de apresentar.
- [ ] Verificar os prompts e contribuições dos demais integrantes antes de integrá-las.
- [ ] Conferir acesso ao repositório remoto e que a branch principal publicada está correta.

Referências fornecidas: [aula 06B](https://maxwellamaral.github.io/aula-eng-testes/docs/06b-automacao-testes-funcionais/), [laboratório](https://maxwellamaral.github.io/aula-eng-testes/docs/06b-automacao-testes-funcionais/laboratorio.html), [slides](https://maxwellamaral.github.io/aula-eng-testes/docs/06b-automacao-testes-funcionais/slides.html#/title-slide) e [exemplos](https://github.com/maxwellamaral/maxwellamaral.github.io/tree/main/specs). Parte do material da aula não pôde ser acessada durante esta preparação; conferir seu conteúdo antes da apresentação.
