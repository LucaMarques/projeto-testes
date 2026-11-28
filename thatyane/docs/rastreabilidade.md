# Rastreabilidade — Gestão de Tipos de Serviço

**Responsável:** Thatyane Iasmyn Andrade Alves. **Situação:** cenários
documentais, não executados.

## Responsabilidade dos casos de uso

| UC | Verificação concentrada | Requisitos de origem |
| --- | --- | --- |
| UC001 | Cadastro, validações, edição e remoção lógica | RF03001, RF03005, RF03006 |
| UC002 | Lista, busca, ordenação, paginação e exportação em lote | RF03002, RF03003, RF03007, RF03008 |
| UC003 | Detalhes e PDF individual | RF03004, RF03009 |
| UC004 | Confirmação e persistência de status | RF03005 |

## Critérios transversais

- O UUID e o instante de criação em UTC são gerados pelo sistema; não são
  campos da interface de Tipos de Serviço.
- A exclusão lógica é verificada no UC001 e refletida nos demais casos, sem
  repetir o mesmo teste de indisponibilidade em cada fluxo.
- Busca, ordenação, paginação e exportação compartilham a mesma consulta; a
  exportação deve considerar o conjunto completo, não somente a página visível.
- Autenticação e permissões não possuem caso local próprio nesta documentação,
  pois pertencem à regra transversal do projeto.

## Limites identificados na implementação

- O cadastro atual aceita valores formados somente por espaços; o UC001 registra
  essa limitação sem tratá-la como comportamento desejável.
- A edição remove espaços externos, mas o cadastro não faz a mesma normalização.
- A data exibida na exportação em PDF não é produzida em UTC na implementação
  atual; por isso não é tratada como critério de UTC para esse fluxo.
