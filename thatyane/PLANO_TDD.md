# Plano da entrega — Thatyane

Responsável: Thatyane Iasmyn Andrade Alves. Escopo: Gestão de Tipos de Serviço, UC001 a UC004 e requisitos RF03001 a RF03009 (arquivos RF022 a RF025).

## Situação inicial verificada

Os cenários documentais (`test_rf022` a `test_rf025`) e a documentação em `thatyane/` já existiam antes desta sequência (preservados no commit `5f79935` e em `colaboradores/referencia/`). Porém, conforme aponta `thatyane/TODO.md`, a aplicação didática ainda **não possuía** o módulo de Gestão de Tipos de Serviço:
- Apenas 4 tipos fixos (`T01` a `T04`) existiam em `app/seeds.py` como dados de apoio para o cadastro de serviços de Luca, sem os campos `descricao` e `created_at`.
- Não existia menu ou página `/tipos-servico`, nem rotas de API `/api/v1/tipos_servico/`, nem persistência em JSON para tipos de serviço, nem exportação PDF/CSV de tipos de serviço.
- Os quatro arquivos de teste continham apenas comentários dos cenários, sem funções `test_` executáveis.

Portanto, diferente do módulo de Serviços (que já estava implementado antes da formalização do TDD), o módulo de Tipos de Serviço é inteiramente desenvolvido nesta branch seguindo o ciclo **TDD verdadeiro** (`[RED]` → `[GREEN]` → `[REFACTOR]`).

## Decisões de alinhamento do TODO.md

Para atender aos pontos levantados em `thatyane/TODO.md` sem quebrar os módulos de Luca, Mariana e Ryan:
1. **Compatibilidade com `T01`–`T04`:** Os tipos de apoio atuais (`T01` a `T04`) permanecem nas massas compartilhadas e ganham `descricao` e `created_at` padrão. Novos tipos criados na interface recebem UUID v4 automático e `created_at` com o relógio UTC do ambiente.
2. **Espaços e normalização (UC001/A3):** O cenário UC001/A3 documenta o comportamento observado na origem (cadastro não faz `strip` prévio de espaços na validação de vazio, mas a edição remove espaços das extremidades antes de validar e salvar) e testa explicitamente essa regra documentada.
3. **Duplicidade (UC001/A2):** Comparação insensível a caixa e acentuação entre tipos não excluídos logicamente (`deletado=False`), ignorando o próprio registro durante a edição.
4. **Vínculo impeditivo de exclusão (UC001/A5 e RN2):** Qualquer serviço associado não excluído logicamente (`deletado=False`) impede a remoção lógica do tipo de serviço (HTTP 409).
5. **Persistência em JSON:** Operações CRUD e alteração de status de tipos de serviço persistem em arquivo JSON configurável via `BVAPP_TIPOS_JSON` (padrão `dados/tipos_servico.json` em `run.py`), usando escrita atômica em arquivo temporário.

## Etapas e Commits TDD

1. `[BASE]` Organizar estrutura em `thatyane/testes/`, declarar marker `thatyane` em `pytest.ini`, registrar plano TDD e atualizar documentação do módulo.
2. `[RED]` Escrever os testes funcionais e de persistência em JSON do **UC001 (Manter Tipo de Serviço)** (`test_rf022_manter_tipo_servico.py` e `test_persistencia_tipos_servico.py`), executar e registrar a falha real (módulo e persistência ausentes).
3. `[GREEN]` Implementar persistência (`app/thatyane_storage.py`), regras de manutenção (`app/thatyane_tipos.py`), rotas de CRUD e interface `/tipos-servico` para o UC001 passar.
4. `[RED]` Escrever os testes funcionais do **UC002 (Consultar, pesquisar, ordenar, paginar e exportar)** (`test_rf023_consultar_pesquisar_exportar_tipos_servico.py`), executar e registrar a falha real.
5. `[GREEN]` Implementar busca por Nome/Descrição/ID, ordenação por Nome/Descrição, paginação (10, 20, 30, 40), massas de consulta (`thatyane_consulta`) e exportação da lista em PDF e CSV.
6. `[RED]` Escrever os testes funcionais do **UC003 (Visualizar detalhes e exportar PDF individual)** (`test_rf024_visualizar_exportar_tipo_servico.py`) e **UC004 (Alterar status)** (`test_rf025_alterar_status_tipo_servico.py`), executar e registrar a falha real.
7. `[GREEN]` Implementar modal de detalhes, exportação individual `tipo_servico_<id>.pdf` com serviços vinculados e alteração de status com confirmação.
8. `[REFACTOR]` Adicionar testes unitários de armazenamento e regras (`test_tipos_unitario.py`), refatorar organização mantendo isolamento dos demais módulos e validar a suíte completa.

As saídas reais de cada etapa estão registradas em [thatyane/testes/resultados/README.md](testes/resultados/README.md).

## Lista de revisão final para Luca

- [ ] Comparar cenários UC001–UC004 com os requisitos RF03001–RF03009 e os testes implementados em `thatyane/testes/`.
- [ ] Verificar commits `[BASE]`, `[RED]`, `[GREEN]` e `[REFACTOR]` e as evidências reais em `thatyane/testes/resultados/`.
- [ ] Executar `pytest -m thatyane` e `pytest -m luca` para confirmar que ambos passam e que a compatibilidade com `T01`–`T04` foi preservada.
- [ ] Conferir persistência em `dados/tipos_servico.json` ao iniciar por `run.py`.
