# UC003 — Visualizar Detalhes e Exportar um Tipo de Serviço
#
# ## Objetivo
#
# Visualizar os detalhes de um Tipo de Serviço e gerar o PDF individual iniciado
# no mesmo contexto.
#
# ## Requisitos relacionados
#
# - US 25914 — Visualização detalhada de Tipo de Serviço.
# - US 26980 — Exportar Tipos de Serviço.
# - Feature 25728.
#
# ## Ator
#
# Usuário autorizado a visualizar Tipos de Serviço.
#
# ## Preparação e dados
#
# Existe tipo não excluído com UUID conhecido, Nome e Descrição definidos. Uma
# variação usa UUID inexistente e outra, tipo removido logicamente. Esta
# especificação não relata execução de testes.
#
# ## [FP] — Fluxo principal
#
# 1. O ator localiza o tipo de serviço na lista e seleciona visualizar.
#
# 2. O sistema carrega o registro e abre o modal de detalhes.
#
# 3. O ator confere Nome e Descrição do tipo selecionado.
#
# 4. O ator solicita a exportação individual no próprio modal.
#
# 5. O sistema gera `tipo_servico_<id>.pdf` para o UUID selecionado.
#
# 6. O ator fecha o modal e retorna à lista.
#
# ## [A1] — Registro inexistente, removido ou falha
#
# Ponto de origem: FP.1 ou FP.4.
#
# 1. A visualização ou exportação é solicitada para UUID inexistente, removido
#    logicamente, ou ocorre falha durante a operação.
#
# 2. O sistema apresenta erro e não exibe detalhes ou arquivo como se a operação
#    tivesse sido concluída.
#
# ## [RN1] — Visualização e arquivo individual
#
# O modal mostra Nome e Descrição; ID e Status não são campos visíveis. O PDF
# individual corresponde ao mesmo tipo aberto e inclui seus serviços associados
# não excluídos, quando existentes. Tipo removido não pode ser visualizado nem
# exportado.
#
# ## Resultados e critérios de verificação
#
# - Modal e PDF referem-se ao mesmo UUID selecionado.
# - Dados de outro tipo não podem aparecer no detalhe ou arquivo.
# - Erro não produz visualização parcial nem download de sucesso.
#
# ## Referências e autoria
#
# Fonte: requisitos revisados do módulo Tipos de Serviço e implementação local
# do BVApp. Responsável: Thatyane Iasmyn Andrade Alves.
