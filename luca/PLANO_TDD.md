# Plano da entrega — Luca

Responsável: Luca Lopes Marques. Escopo: Gestão de Serviços, UC001 a UC006 e requisitos RF001 a RF009.

1. `[BASE]` Registrar organização, requisitos, referências e plano.
2. `[TESTES]` Reorganizar e executar os testes funcionais já existentes de Luca; registrar os resultados sem modificá-los para provocar falhas.
3. `[RED]` Adicionar teste funcional para persistência em JSON e registrar a falha real antes da implementação.
4. `[GREEN]` Implementar persistência necessária e executar os testes.
5. `[REFACTOR]` Ajustar a organização e validar novamente sem mudar comportamento.

Os resultados registram comando, ambiente e saída efetiva; um teste com erro de infraestrutura não comprova uma falha funcional. Os cenários permanecem nos testes e nos documentos de [requisitos](requisitos/requisitos-funcionais.md). O professor pede commits distintos por etapa; os rótulos acima servem para localizá-los em `git log --oneline`.

As evidências estão em [resultados](testes/resultados/README.md). Os testes unitários foram adicionados depois da implementação e, portanto, não comprovam um ciclo TDD próprio. A aplicação compartilha rotas e infraestrutura com os demais módulos; as regras de manutenção e a persistência específicas de Luca ficam em `app/luca_services.py` e `app/luca_storage.py`.

## Revisão final de Luca

- [x] Conferir os cenários dos quatro módulos na versão integrada (02/12/2026).

| Módulo | Cenários da atividade | Arquivos funcionais | Testes coletados no módulo |
| --- | --- | --- | ---: |
| [Luca — Serviços](testes/) | UC001–UC006 (UC001–UC003 compartilham o fluxo de CRUD) | RF001–RF004 | 172 |
| [Mariana — Ordens de Serviço](../mariana/cenarios.md) | UC001–UC007 | RF005–RF011 | 110 |
| [Ryan — Alertas](../ryan/cenarios.md) | UC001–UC010 | RF012–RF021 | 23 |
| [Thatyane — Tipos de Serviço](../thatyane/cenarios.md) | UC001–UC004 | RF022–RF025 | 33 |

Na validação os 338 testes passaram, além de 4 subtestes. A contagem inclui, além dos cenários funcionais, os demais testes existentes em cada módulo.
