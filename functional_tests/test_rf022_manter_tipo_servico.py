# UC001 — Manter Tipo de Serviço
#
# ## Objetivo
#
# Cadastrar, validar, editar e remover logicamente um Tipo de Serviço durante
# seu ciclo de manutenção.
#
# ## Requisitos relacionados
#
# - US 25724 — Cadastro básico de tipo de serviço.
# - US 25917 — Inclusão visual de tipo de serviço.
# - US 25918 — Editar dados de Tipo de Serviço.
# - US 26979 — Edição visual de Tipo de Serviço.
# - US 25919 — Remoção de Tipo de Serviço.
# - Features 25715, 25911 e 25912.
#
# ## Ator
#
# Usuário autorizado a manter Tipos de Serviço.
#
# ## Preparação e dados
#
# Não existe registro com o nome “Manutenção Preventiva de Painéis”. Para a
# remoção principal, o tipo não possui serviço associado não excluído. Para A5,
# há outro tipo com serviço associado ativo. Cada alternativa usa massa própria.
#
# O identificador é UUID gerado pelo sistema e o instante de criação é mantido
# em UTC. Ambos são dados de persistência: não são preenchidos nem exibidos na
# tela deste módulo. Esta especificação não relata execução de testes.
#
# ## [FP] — Fluxo principal
#
# 1. O ator acessa Tipos de Serviço e seleciona “Adicionar”.
#
# 2. O sistema abre o formulário com Nome e Descrição, ambos obrigatórios.
#
# 3. O ator informa “Manutenção Preventiva de Painéis” e “Inspeção e manutenção
#    preventiva de painéis solares”, então seleciona “Salvar”.
#
# 4. O sistema valida os dados, gera o identificador, grava o registro ativo e
#    apresenta “Tipo de serviço criado com sucesso!”.
#
# 5. O ator localiza o tipo na lista, seleciona “Editar” e altera o nome para
#    “Manutenção Preventiva de Sistemas Solares”, atualizando a descrição.
#
# 6. O ator salva a edição. O sistema valida os valores, preserva o mesmo ID e
#    apresenta “Tipo de serviço atualizado com sucesso!”.
#
# 7. O ator seleciona “Remover” para o registro atualizado e confirma a ação.
#
# 8. O sistema realiza a exclusão lógica, atualiza a lista e apresenta “Tipo de
#    serviço removido com sucesso!”.
#
# 9. O ator verifica que o tipo removido não aparece nas consultas usuais.
#
# ## [A1] — Campo obrigatório ausente
#
# Ponto de origem: FP.3 ou FP.6.
#
# 1. O ator deixa Nome ou Descrição vazio e solicita o salvamento.
#
# 2. O sistema impede o envio e apresenta “Nome é obrigatório” ou “Descrição é
#    obrigatória”, conforme o campo.
#
# 3. Nenhum registro é criado ou alterado.
#
# ## [A2] — Nome duplicado
#
# Ponto de origem: FP.3 ou FP.6.
#
# 1. O ator informa o nome de outro tipo de serviço, inclusive com variação de
#    caixa ou acentuação.
#
# 2. A interface identifica a duplicidade e apresenta “Já existe um tipo de
#    serviço com esse nome”.
#
# 3. O registro em edição não é comparado consigo mesmo; a API também rejeita o
#    nome exatamente repetido.
#
# ## [A3] — Espaços e normalização
#
# Ponto de origem: FP.3 ou FP.6.
#
# 1. No cadastro, o ator informa somente espaços em Nome ou Descrição.
#
# 2. A implementação atual não remove os espaços antes da validação de vazio;
#    sem duplicidade, o cadastro pode ser aceito. Registrar essa limitação.
#
# 3. Na edição, o ator informa espaços externos em valores válidos.
#
# 4. O sistema remove os espaços das extremidades antes de validar e salvar.
#
# ## [A4] — Cancelar operação
#
# Ponto de origem: antes de FP.3, FP.6 ou FP.7.
#
# 1. O ator fecha ou cancela o modal antes de confirmar cadastro, edição ou
#    remoção.
#
# 2. O sistema não envia a operação e preserva o último estado gravado.
#
# ## [A5] — Remoção impedida por serviço associado
#
# Ponto de origem: FP.7.
#
# 1. O ator confirma a remoção de tipo que possui Serviço associado não excluído.
#
# 2. O sistema bloqueia a remoção, informa o impedimento e mantém o tipo na lista.
#
# ## [A6] — Registro indisponível ou falha
#
# Ponto de origem: FP.5 ou FP.7.
#
# 1. A edição ou remoção alcança registro inexistente, já removido ou sofre falha.
#
# 2. O sistema apresenta erro, sem mensagem de sucesso, e mantém somente o
#    estado confirmado anteriormente.
#
# ## [RN1] — Dados e identificação
#
# Nome e Descrição são obrigatórios. O ID é UUID automático; a criação registra
# a data/hora em UTC. Um tipo novo inicia ativo. Esses metadados não devem ser
# substituídos por valores informados pelo ator.
#
# ## [RN2] — Exclusão lógica
#
# A remoção não apaga fisicamente o registro. Tipos excluídos não aparecem em
# listagem, busca ou detalhes. Serviço associado com `deletado=False` impede a
# operação; vínculo isolado de prestador não é impeditivo na implementação atual.
#
# ## Resultados e critérios de verificação
#
# - Cadastro, edição e remoção atuam sobre o mesmo tipo identificado pelo UUID.
# - Dados inválidos, duplicados ou operações canceladas não alteram a massa.
# - Tipo com Serviço ativo associado não é removido.
# - ID e UTC são responsabilidades do sistema, não campos da interface.
#
# ## Referências e autoria
#
# Fonte: requisitos revisados do módulo Tipos de Serviço e implementação local
# do BVApp. Responsável: Thatyane Iasmyn Andrade Alves.
