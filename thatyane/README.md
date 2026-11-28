# Cenários de teste — Gestão de Tipos de Serviço do BVApp

Este diretório reúne a documentação dos cenários funcionais do módulo de
Gestão de Tipos de Serviço do BVApp. Os cenários foram organizados a partir dos
requisitos RF03001 a RF03009 e da implementação local examinada.

Os arquivos em `functional_tests/` têm extensão `.py`, mas nesta etapa são
documentais: descrevem fluxos, alternativas e regras de negócio; não executam
testes automatizados.

## Organização dos cenários

| Identificador local | Caso original | Funcionalidade | Arquivo |
| --- | --- | --- | --- |
| RF022 | UC001 | Manter Tipo de Serviço | [test_rf022_manter_tipo_servico.py](../functional_tests/test_rf022_manter_tipo_servico.py) |
| RF023 | UC002 | Consultar, pesquisar, ordenar, paginar e exportar Tipos de Serviço | [test_rf023_consultar_pesquisar_exportar_tipos_servico.py](../functional_tests/test_rf023_consultar_pesquisar_exportar_tipos_servico.py) |
| RF024 | UC003 | Visualizar detalhes e exportar um Tipo de Serviço | [test_rf024_visualizar_exportar_tipo_servico.py](../functional_tests/test_rf024_visualizar_exportar_tipo_servico.py) |
| RF025 | UC004 | Alterar status de Tipo de Serviço | [test_rf025_alterar_status_tipo_servico.py](../functional_tests/test_rf025_alterar_status_tipo_servico.py) |

O UC001 concentra cadastro, validações, edição e remoção por comporem o mesmo
ciclo de manutenção. O UC002 reúne listagem, busca, ordenação, paginação e
exportação, pois esses controles incidem sobre a mesma consulta. A exportação
individual pertence ao UC003, porque é iniciada na visualização detalhada. O
UC004 mantém a alteração de status separada por possuir confirmação própria.

## Critérios de organização

Cancelamentos de cadastro, edição e remoção são tratados como uma alternativa
comum do UC001, sem repetição de três casos equivalentes. Autenticação e
permissões são regras transversais do sistema e ficaram fora da documentação
funcional específica deste módulo.

O identificador do tipo é gerado automaticamente como UUID e a criação é
registrada em UTC. Esses dados não são preenchidos nem exibidos nos fluxos da
interface de Tipos de Serviço.

Consulte os [requisitos funcionais](requisitos/requisitos-funcionais.md), a
[rastreabilidade](docs/rastreabilidade.md) e a visão resumida dos
[cenários](cenarios.md).

## Responsável

- **Autora:** Thatyane Iasmyn Andrade Alves
- **Instituição:** Instituto Federal da Paraíba — IFPB
- **Disciplina:** Verificação, Validação e Testes de Software
- **Módulo:** Gestão de Tipos de Serviço
