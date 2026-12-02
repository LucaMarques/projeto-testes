# TODO — Gestão de Tipos de Serviço no ambiente didático

Esta lista compara os cenários UC001–UC004 de Thatyane com a aplicação deste repositório.

## Situação atual (concluída na branch `tdd-thatyane`)

O módulo de Gestão de Tipos de Serviço foi implementado no ambiente didático seguindo o ciclo TDD (`[RED]` → `[GREEN]` → `[REFACTOR]`), preservando integralmente os módulos de Luca, Mariana e Ryan:

- [x] **Estrutura dos dados:** tipos de apoio (`T01`–`T04`) mantidos compatíveis e ampliados com `descricao` e `created_at`; novos registros recebem UUID v4 automático, `created_at` em UTC e iniciam ativos.
- [x] **Persistência em JSON:** implementada em [app/thatyane_storage.py](../app/thatyane_storage.py) (`ServiceTypeFile`) e configurada em `run.py` com `dados/tipos_servico.json` (ou variável `BVAPP_TIPOS_JSON`), usando escrita atômica sem banco de dados.
- [x] **UC001 — manutenção:** página `/tipos-servico`, menu lateral, cadastro, edição, exclusão lógica e bloqueio quando existe serviço associado não excluído (`deletado=False`) implementados e testados em [test_rf022_manter_tipo_servico.py](testes/test_rf022_manter_tipo_servico.py).
- [x] **UC002 — consulta e exportação em lote:** busca parcial por Nome, Descrição e ID, ordenação por Nome/Descrição, paginação (10, 20, 30, 40) e exportação CSV (`;`) e PDF de todo o conjunto filtrado implementados e testados em [test_rf023_consultar_pesquisar_exportar_tipos_servico.py](testes/test_rf023_consultar_pesquisar_exportar_tipos_servico.py).
- [x] **UC003 — detalhes e PDF individual:** modal exibindo Nome e Descrição (sem ID/Status), geração de `tipo_servico_<id>.pdf` com serviços vinculados não excluídos e tratamento de inexistente/excluído/falha implementados e testados em [test_rf024_visualizar_exportar_tipo_servico.py](testes/test_rf024_visualizar_exportar_tipo_servico.py).
- [x] **UC004 — status:** alternância Ativo/Inativo com modal de confirmação, persistência e preservação de Nome/Descrição implementados e testados em [test_rf025_alterar_status_tipo_servico.py](testes/test_rf025_alterar_status_tipo_servico.py).
- [x] **Ambiente de preparação:** adicionados os presets `thatyane_manter`, `thatyane_consulta` e `thatyane_detalhes` em [app/seeds.py](../app/seeds.py) e as operações de falha `tipos.*` no laboratório.

## Decisões adotadas

- **Espaços em branco (UC001/A3):** mantida na API a distinção documentada no cenário (edição faz `strip`, cadastro valida apenas vazio sem `strip`), enquanto duplicidade compara forma normalizada sem caixa/acentos.
- **Vínculo impeditivo de exclusão (UC001/A5 e RN2):** qualquer serviço associado com `deletado=False` bloqueia a remoção lógica do tipo.
- **Autorização:** reutilizadas as permissões transversais existentes de serviços (`SERVICO_LISTAR`, `SERVICO_VISUALIZAR`, `SERVICO_ADICIONAR`, `SERVICO_EDITAR`, `SERVICO_EXCLUIR`).
