# # UC001 - Manter serviços
# 
# Objetivo: Permitir cadastrar, editar, ativar, inativar e remover logicamente serviços, preservando seus dados e vínculos.
# 
# Requisitos:
# 
# - RF001 - Cadastrar serviço
# - RF005 - Editar serviço e status
# - RF006 - Remover serviço
# 
# Ator:
# 
# - Usuário responsável pela gestão de serviços, autenticado com as permissões das operações utilizadas.
# 
# Preparação: Usar ambiente isolado e dados fictícios. T01 = Preventiva e T02 = Corretiva são tipos ativos, existentes e não excluídos. A01 = Motor e A02 = Bancada são ativos existentes não excluídos; A02 está inativo. Não existe serviço não excluído com o nome do fluxo principal. Cada alternativa parte de uma cópia independente do estado indicado. As negativas de acesso estão somente no UC007.
# 
# ## 🟢 [FP] - FLUXO PRINCIPAL
# 
# 1. O ator acessa Serviços, em `/servicos`, e seleciona a opção de adicionar serviço.
# 
# 2. O sistema apresenta o formulário de cadastro, com os campos:
# 
#    - Nome;
#    - Descrição;
#    - Tipo de serviço;
#    - Periodicidade: pontual ou recorrente e, quando recorrente, quantidade e unidade;
#    - Ativos relacionados, permitindo nenhuma, uma ou várias associações;
#    - Data de início;
#    - Última realização;
#    - Opções Salvar e Cancelar.
# 
# 3. O ator preenche Nome com `  Inspeção do motor  `, Descrição com `  Conferir proteção  `, Tipo com T01, recorrência de 1 semana e Ativos com A01. Informa 01/11/2026 como data de início e deixa última realização vazia. O identificador, o solicitante e o instante de criação não são exigidos do ator. [A1] [A2] [A3] [A4]
# 
# 4. O ator seleciona Salvar.
# 
# 5. O sistema valida os campos [RN1], os vínculos [RN2] e a periodicidade [RN3]. Depois da confirmação do cadastro pelo backend, informa o sucesso. O nome salvo é `Inspeção do motor`, a descrição é `Conferir proteção`, a periodicidade é 7 dias e o solicitante é o usuário autenticado.
# 
# 6. O sistema gera um identificador único, anotado como S, e registra a criação em UTC, separadamente do início. [A5]
# 
# 7. O ator acessa a consulta e identifica S. Essa passagem serve para continuar a manutenção; a conferência da listagem pertence ao UC002. Ele pode editar [A6], alterar o status [A9] ou remover S [A11]. Ao final do cadastro, S permanece persistido, sem OS criada por este fluxo.
# 
# ## 🟠 [A1] - CANCELAR CADASTRO
# 
# 1. Antes de enviar o formulário, o ator seleciona Cancelar.
# 
# 2. O sistema fecha ou abandona o cadastro e nenhum novo serviço é persistido. A alternativa termina sem executar Salvar.
# 
# ## 🟠 [A2] - REJEITAR CAMPOS OU VÍNCULOS INVÁLIDOS
# 
# 1. No cadastro, o ator repete tentativas independentes, alterando apenas uma entrada por vez: omite nome, descrição, tipo ou periodicidade; informa nome ou descrição só com espaços; usa nome com 151 caracteres; usa periodicidade negativa ou fracionária; seleciona recorrente com zero; envia tipo inexistente, excluído ou inativo; envia ativo inexistente ou excluído; ou repete A01 na lista de ativos.
# 
# 2. O sistema identifica o campo e a restrição não atendida e rejeita cada tentativa antes da persistência, sem criar serviço nem vínculos parciais. Valores nulos para nome, descrição ou tipo também não satisfazem a obrigatoriedade. A regra não obriga data de início, última realização ou associação de ativos.
# 
# ## 🟠 [A3] - VERIFICAR NOME DUPLICADO E LIMITES VÁLIDOS
# 
# 1. Existe outro serviço não excluído chamado `Nome ocupado`. Ao tentar cadastrar `  Nome ocupado  `, o sistema remove os espaços externos, detecta a duplicidade e rejeita a inclusão, preservando o registro anterior.
# 
# 2. Em tentativas válidas separadas, o ator usa um nome com exatamente 150 caracteres, outro nome que difere de um existente apenas por maiúsculas/minúsculas e o nome de um serviço já excluído. Cada nome é aceito se não houver outra restrição, pois a unicidade distingue caixa e considera somente serviços não excluídos. O estado final de cada tentativa válida é um novo cadastro confirmado.
# 
# ## 🟠 [A4] - CADASTRAR SEM ATIVOS, COM VÁRIOS ATIVOS E OUTRAS PERIODICIDADES
# 
# 1. O ator cadastra serviços com nomes distintos, variando uma condição por tentativa. Com ativos omitidos ou lista vazia, o serviço fica sem vínculos; com A01, fica com um vínculo; com A01 e A02, fica com dois, mesmo A02 estando inativo.
# 
# 2. Para serviço pontual, informa zero; para recorrente, informa separadamente 2 dias, 2 semanas, 2 meses e 2 anos.
# 
# 3. O sistema confirma, respectivamente, 0, 2, 14, 60 e 720 dias, sem interpretar mês e ano como intervalos do calendário. A apresentação da próxima execução é conferida somente no UC004. Cada alternativa termina após seu cadastro confirmado.
# 
# ## 🟠 [A5] - DATAS AUTOMÁTICAS E FALHA DE CADASTRO
# 
# 1. Em duas tentativas válidas independentes, o ator omite a data de início e a informa como nula. Com o relógio de verificação em 05/11/2026 01:00:00 UTC, o sistema usa 05/11/2026 como início e registra o instante completo em UTC como criação. Se informada, uma última realização válida é mantida no cadastro; se omitida ou nula, permanece ausente.
# 
# 2. Em outra tentativa, o ambiente provoca uma falha interna no salvamento.
# 
# 3. O sistema informa que o cadastro não foi confirmado, sem mensagem de sucesso nem detalhes internos.
# 
# 4. O ator consulta o estado antes de repetir uma solicitação cujo resultado ficou incerto. Essa tentativa não é registrada como cadastro concluído.
# 
# ## 🟠 [A6] - EDITAR DADOS E PRESERVAR CAMPOS OMITIDOS
# 
# 1. Com S existente e não excluído, o ator seleciona Editar.
# 
# 2. O sistema carrega os campos com os dados de S.
# 
# 3. O ator muda o nome para `Inspeção do motor revisada`, a descrição para `Conferir proteção e fixações` e a periodicidade para 14 dias; mantém os demais campos sem alteração.
# 
# 4. Ao salvar, o sistema aplica as mesmas validações de nome, descrição, tipo, ativos e periodicidade de [A2] e [A3], agora ao pedido de edição, e confirma a gravação antes de informar sucesso. Para cada entrada inválida dessas alternativas, a edição é rejeitada e o serviço anterior permanece intacto. Manter o próprio nome não causa conflito consigo mesmo.
# 
# 5. O ator reabre S e verifica nome, descrição e 14 dias atualizados, com o mesmo identificador, tipo, ativos, status, solicitante, criação e datas anteriores. Em uma edição parcial independente, envia apenas descrição `Revisão parcial`: os campos omitidos conservam seus valores.
# 
# 6. O sistema registra auditoria somente das mudanças efetivas. [RN4] [A7] [A8] [A10]
# 
# ## 🟠 [A7] - SUBSTITUIR VÍNCULOS E TRATAR DATAS NULAS
# 
# 1. Em cópias de S com A01 e última realização 05/11/2026, o ator realiza edições independentes: envia ativos A02; envia A01 e A02; envia lista vazia; e omite a lista. O sistema, respectivamente, substitui por A02, mantém os dois vínculos, remove todos e preserva A01. Ao manter os ativos no formulário, a interface usa seus IDs; se não os tiver, deve consultá-los antes do envio, sem reconstruir vínculos por nome.
# 
# 2. Em outra cópia, o ator altera a data de início para 03/11/2026 e a última realização para 06/11/2026 e salva; ambas são atualizadas. Depois envia início nulo e última realização nula: o início permanece 03/11/2026 e a última realização é limpa. Omitir qualquer um desses campos preserva seu valor anterior.
# 
# 3. Se T01 foi inativado após o cadastro, uma edição que omite tipo mantém T01. Uma troca de tipo exige um novo tipo ativo e não excluído. Cada tentativa aceita encerra com valores persistidos e auditoria das mudanças reais.
# 
# ## 🟠 [A8] - REFLETIR OS ATIVOS ATUAIS NAS OS VINCULADAS
# 
# 1. Usar uma cópia de S com uma OS O01 já vinculada. Anotar os ativos atuais e os valores de identificador, custo, datas e status de O01, sem criar ou editar OS.
# 
# 2. O ator edita somente os vínculos de S, trocando A01 por A02, e confirma. Ao consultar os ativos associados a O01, verifica A02 conforme os vínculos atuais de S. Identificador, custo, datas e status de O01 permanecem iguais aos valores anotados. A alteração não cria uma cópia histórica dos ativos nem modifica automaticamente os demais campos da OS. A alternativa termina com o vínculo de S alterado e a OS preservada.
# 
# ## 🟠 [A9] - ATIVAR OU INATIVAR SERVIÇO
# 
# 1. O ator solicita a mudança de S para Inativo e confirma.
# 
# 2. O sistema persiste Inativo, atualiza a apresentação e registra usuário, instante UTC e valores anterior/novo na auditoria. Em uma cópia inicialmente Inativa, confirma Ativo e observa o resultado inverso.
# 
# 3. Em tentativa separada, cancela a confirmação: o status anterior e os demais campos são preservados, sem auditoria de alteração concluída. Salvar o mesmo status já existente não gera uma mudança fictícia. A atualização pelo formulário e a rota específica de status observam essas mesmas condições.
# 
# ## 🟠 [A10] - CANCELAR EDIÇÃO, TRATAR FALHA OU SERVIÇO INDISPONÍVEL
# 
# 1. Antes de enviar a edição, o ator modifica o formulário e seleciona Cancelar.
# 
# 2. O sistema descarta as mudanças locais, preserva S e não registra edição concluída.
# 
# 3. Em tentativas independentes de edição e de mudança de status, o ambiente provoca falha interna.
# 
# 4. O sistema informa que as alterações não foram salvas ou confirmadas, sem sucesso nem detalhes internos.
# 
# 5. O ator verifica o estado antes de repetir. Rejeição de validação preserva os dados anteriores; uma resposta incerta não é tratada como confirmação.
# 
# 6. Se o serviço foi excluído ou o identificador não existe, abrir a edição, enviar a atualização ou alterar status resulta em indicação de não encontrado, sem recriar o registro nem atualizar outro serviço.
# 
# ## 🟠 [A11] - REMOVER SERVIÇO COM CONFIRMAÇÃO
# 
# 1. O ator localiza S e seleciona Remover.
# 
# 2. O sistema apresenta a identificação de S e as opções Confirmar e Cancelar.
# 
# 3. O ator confirma. Não havendo nenhuma OS vinculada, o sistema marca S como excluído e preserva seu registro. Somente após a confirmação do backend, informa o sucesso e consulta novamente a lista com os filtros vigentes. S deixa de aparecer nesse resultado. O ator não precisa limpar os filtros nem perder o contexto da consulta. [A12] [A13]
# 
# ## 🟠 [A12] - CANCELAR OU BLOQUEAR A REMOÇÃO
# 
# 1. Se o ator seleciona Cancelar na confirmação, S permanece sem qualquer alteração e continua disponível na consulta.
# 
# 2. Para verificar o impedimento, usar três serviços já preparados, cada um com uma OS vinculada: Aberta, Cancelada e excluída logicamente.
# 
# 3. O ator confirma a remoção de cada serviço em tentativa independente.
# 
# 4. O sistema bloqueia todas, informa que o vínculo impede a exclusão e mantém serviços e relações intactos. A ocultação de OS excluída nas consultas não remove esse impedimento.
# 
# ## 🟠 [A13] - FALHA DE REMOÇÃO OU SERVIÇO NÃO ENCONTRADO
# 
# 1. Se ocorrer falha interna ao remover, o sistema informa que a operação não foi confirmada, não exibe sucesso e não apresenta a lista como se uma exclusão tivesse sido concluída.
# 
# 2. O ator consulta o estado antes de repetir.
# 
# 3. Se o identificador solicitado não existe ou já está excluído, o sistema indica não encontrado e não remove outro registro. As alternativas terminam sem afirmar exclusão bem-sucedida.
# 
# ## 🟣 [RN1] - NOME E DESCRIÇÃO
# 
# Nome, descrição, tipo e periodicidade são obrigatórios. Nome e descrição devem ter espaços externos removidos antes da validação e gravação e não podem ficar vazios. O nome aceita até 150 caracteres. A verificação de duplicidade distingue maiúsculas/minúsculas, ignora serviços excluídos e desconsidera o próprio serviço na edição.
# 
# ## 🟣 [RN2] - TIPOS E ATIVOS
# 
# Novo vínculo de tipo exige tipo existente, ativo e não excluído. Tipo já associado e depois inativado pode ser mantido quando omitido na edição. Ativos são opcionais, vinculados por IDs existentes e não excluídos, sem repetição. Inatividade do ativo não equivale a exclusão.
# 
# ## 🟣 [RN3] - PERIODICIDADE E DATAS DE CADASTRO
# 
# Periodicidade é inteira e não negativa, armazenada em dias: pontual = 0 e recorrente > 0. Conversões: dia = 1, semana = 7, mês = 30 e ano = 360. Data de início omitida ou nula usa a data atual UTC. Última realização é opcional. Criação é um instante UTC independente do início.
# 
# ## 🟣 [RN4] - EDIÇÃO E AUDITORIA
# 
# Campo omitido mantém o anterior; início nulo mantém o anterior; última realização nula limpa o campo; lista de ativos informada substitui os vínculos e lista vazia remove todos. Para cada edição confirmada, a auditoria contém serviço, usuário, instante UTC e campos alterados com valores anterior/novo, incluindo status e IDs dos vínculos. Rejeição, cancelamento ou ausência de mudança efetiva não produz registro de alteração concluída. A auditoria é verificada por evidência autorizada, sem exigir uma tela não definida.
# 
# ## 🟣 [RN5] - CONFIRMAÇÃO E REMOÇÃO LÓGICA
# 
# Sucesso depende da confirmação da operação. Falhas não expõem detalhes internos; rejeições preservam o estado anterior. Remoção é lógica e qualquer OS vinculada a impede. 
# 