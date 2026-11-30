# UC004 — Alterar Status de Tipo de Serviço
#
# ## Objetivo
#
# Alterar o status de um Tipo de Serviço mediante confirmação e conferir a
# persistência do novo valor na listagem.
#
# ## Requisitos relacionados
#
# - US 29533 — Alterar status de Tipo de Serviço.
# - US 25730 — Listagem de tipos de serviços.
# - Feature 25911.
#
# ## Ator
#
# Usuário autorizado a alterar Tipos de Serviço.
#
# ## Preparação e dados
#
# Existe tipo não excluído, inicialmente ativo, com UUID conhecido. As variações
# usam registros independentes. Esta especificação não relata execução de testes.
#
# ## [FP] — Fluxo principal
#
# 1. O ator localiza o tipo preparado e aciona seu controle de Status.
#
# 2. O sistema apresenta a confirmação, identificando o tipo e o novo estado.
#
# 3. O ator confirma a alteração.
#
# 4. O sistema grava o novo status, fecha a confirmação e informa sucesso.
#
# 5. A lista é atualizada e o ator confere o novo estado no controle do registro.
#
# ## [A1] — Cancelar ou fechar a confirmação
#
# Ponto de origem: FP.2.
#
# 1. O ator cancela ou fecha o modal antes de confirmar.
#
# 2. O sistema não envia a atualização e mantém o status previamente gravado.
#
# ## [A2] — Registro indisponível ou falha
#
# Ponto de origem: FP.3.
#
# 1. A atualização alcança tipo inexistente, removido logicamente, ou falha.
#
# 2. O sistema informa o erro sem mensagem de sucesso.
#
# 3. A lista mantém o último status confirmado.
#
# ## [RN1] — Status
#
# Status é booleano: ativo ou inativo. O cadastro inicia ativo. Alterar status
# não remove o registro, nem altera Nome ou Descrição; tipos ativos e inativos
# continuam na consulta enquanto não forem excluídos logicamente.
#
# ## Resultados e critérios de verificação
#
# - A alteração confirmada persiste e atualiza a lista.
# - Cancelamento e falha preservam o estado confirmado.
# - Alterar status não equivale a remover o tipo de serviço.
#
# ## Referências e autoria
#
# Fonte: requisitos revisados do módulo Tipos de Serviço e implementação local
# do BVApp. Responsável: Thatyane Iasmyn Andrade Alves.
