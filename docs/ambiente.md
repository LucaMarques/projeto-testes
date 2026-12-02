# Ambiente didático do BVapp

Aplicação local destinada aos cenários de Luca, Mariana, Ryan e Thatyane. Usa Flask e HTML/CSS/JavaScript. Ao iniciar por `run.py`, serviços, ordens e tipos são persistidos em `dados/servicos.json`, `dados/ordens.json` e `dados/tipos_servico.json`; os demais dados ficam em memória e voltam à demonstração ao reiniciar. Não exige Docker, PostgreSQL, Redis, Celery, Next.js ou serviços externos. O PDF é gerado pelo ReportLab, e o CSV usa UTF-8 com BOM e delimitador `;`.

O laboratório altera a massa em memória: uma operação de escrita posterior em serviços, ordens ou tipos grava a massa corrente do respectivo módulo no JSON. Configurações, auditoria e dados dos demais módulos não são persistidos. Use massas descartáveis: restaurações diferentes das massas padrão podem criar vínculos com dados de apoio que voltam ao padrão após o reinício. As suítes criam instâncias isoladas sem arquivo persistente, exceto nos testes específicos que usam arquivos temporários.

Esta aplicação é uma adaptação para a atividade, não uma execução do BVapp de produção. Os quatro arquivos de Luca em [luca/testes](../luca/testes/) possuem testes Selenium executáveis, preservando os cenários comentados. Mariana também possui testes executáveis; Ryan possui testes executáveis em [ryan/testes](../ryan/testes/). Os testes de Thatyane ficam em [thatyane/testes](../thatyane/testes/). Veja [execução e cobertura dos testes de Luca](selenium-luca.md).

## Executar

Python 3.11 ou superior. Ambiente preparado localmente com Python 3.15.2.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

Abrir <http://127.0.0.1:5000>. A tarefa **BVapp didático: iniciar aplicação**, em [tasks.json](../.vscode/tasks.json), executa o mesmo comando após instalar as dependências. Em Linux/macOS, usar `.venv/bin/python` no lugar do caminho Windows.

O servidor deve usar **um único processo**, sem reloader. Todos os navegadores compartilham a massa em memória; as sessões são independentes por cookie. Para G01 e G02 simultaneamente, use perfis de navegador separados. Duas abas do mesmo perfil compartilham a identidade. A porta é 5000; encerre com Ctrl+C. Se já houver uma instância em execução, encerre-a antes de iniciar outra.

## Acessos

| Página | Finalidade |
| --- | --- |
| `/login` | Escolher identidade fictícia, sem senha de produção |
| `/servicos` | Manutenção, consulta, detalhes e exportações de serviços |
| `/ordens-servico` | Manutenção de OS, indicadores, filtros, detalhes e exportações |
| `/ordens-servico/abertas`, `/em-andamento`, `/concluidas`, `/atrasadas` | Páginas específicas de cada status, sempre sob `/ordens-servico/` |
| `/area-cooperado/feed-alertas` | Alertas do destinatário, leitura e acesso ao serviço/OS |
| `/laboratorio` | Preparação da massa, relógio, falhas, permissões e evidências |

As páginas de serviços e OS aceitam `?detalhe=ID` para abrir o registro escolhido. Os parâmetros da listagem ficam na URL. Fechar um painel de detalhes preserva a consulta. O sino mostra o mesmo conteúdo e estado de leitura do feed.

### Identidades

G01 (Gestora Ana) e G02 (Gestor Bruno) possuem perfil Gestor Técnico. U01 (Solicitante Carlos) e U02 (Técnica Diana) não possuem esse perfil. Os quatro começam com as permissões funcionais do laboratório; o perfil determina os destinatários de alertas. O painel permite retirar permissões individualmente e alterar a participação no perfil Gestor Técnico. Depois de restaurar uma massa, as permissões voltam aos valores iniciais.

O servidor verifica autenticação e permissões de cada operação. Consultar uma OS não concede acesso à conta ou aos ativos. A exportação individual omite essas seções sem a permissão adicional. O acesso à OS a partir do histórico de um serviço usa a autorização de visualização do serviço, conforme os cenários de Luca.

O laboratório é uma ferramenta de preparação propositalmente acessível sem a identidade do usuário testado. Só aceita acesso local (loopback); não deve ser publicado. Não representa uma funcionalidade de produção.

## Preparar cada cenário

1. Acesse **Preparar ambiente** e restaure a massa adequada.
2. Confira o relógio UTC e as permissões. As massas de rotina de Ryan ligam o agendador automaticamente; as demais o deixam desligado.
3. Para uma alternativa, ajuste a massa no editor JSON ou prepare uma falha. Restaure antes da alternativa seguinte.
4. Volte à aplicação e faça a operação pelo navegador. O painel de preparação não substitui a interação que o teste Selenium deve verificar.
5. Consulte as evidências do laboratório quando o cenário exige auditoria, histórico, valores persistidos ou execuções do agendador.

O relógio de negócio é fixo para que datas e nomes dos downloads sejam reproduzíveis. Ele não avança com o relógio do computador. O agendador usa segundos reais e registra tanto o instante de negócio quanto os horários reais de início e término. O atraso configurável das respostas permite observar os estados de carregamento.

### Massas e cobertura implementada

| Arquivos/casos | Massa inicial | Recursos disponíveis |
| --- | --- | --- |
| Luca arquivo 001 (UC001; RF001, RF005 e RF006) | `luca_cadastro` | Cadastro, edição completa/parcial, unicidade, conversão de períodos, datas UTC, substituição de ativos, auditoria, status e exclusão lógica impedida por qualquer OS |
| Luca arquivo 001 (UC002; RF002 e RF003) | `luca_ordenacao` | R01–R05; cinco colunas ordenáveis nos dois sentidos, exclusão de removidos e paginação; escolher 2 itens por página |
| Luca arquivo 001 (UC003; RF007) | `luca_filtros`, `luca_datas` | F01–F07 e D01–D05 em massas separadas; busca, interseção de filtros, limites inclusivos e rejeição de intervalos invertidos |
| Luca arquivo 002 (UC004; RF004) | `luca_detalhes` | V01, V02, V03, P01–P03, O11–O14; próxima execução, ativos elegíveis, OS por previsão decrescente e abertura do ID selecionado |
| Luca arquivo 003 (UC005; RF008) | `luca_exportacao` | E01–E07; exportação do conjunto filtrado/ordenado completo; relógio 05/11/2026 14:30:45 UTC |
| Luca arquivo 004 (UC006; RF009) | `luca_individual` | Serviços 901–903 e O91–O94; PDF individual e omissão de relações removidas |
| Mariana RF005 (UC001) | `mariana_detalhes` | Cadastro, edição, custo e datas, status inicial calculado, cancelamentos, exclusão lógica e impedimento por conta elegível |
| Mariana RF006 (UC002) | `mariana_consulta` | 12 OS correspondentes (incluindo OS_REFERENCIA), controle e removida; pesquisa por ID, filtros, ordenação, paginação e PDF/CSV |
| Mariana RF007 (UC003) | `mariana_detalhes` | Detalhes, OS_CONTA, OS_SEM_PAGAMENTOS e OS_RECORRENTE; contas, parcelas em ordem de vencimento/parcela e comprovante aprovado |
| Mariana RF008 (UC004) | `mariana_detalhes` | Ativos do serviço atual, grupos expansíveis Painel/Inversor, datas opcionais e bloqueio por permissão |
| Mariana RF009 (UC005) | `mariana_detalhes` | OS_REFERENCIA, OS_ANDAMENTO, OS_CONCLUIDA e OS_CANCELADA; confirmação e matriz de transições documentadas |
| Mariana RF010 (UC006) | `mariana_detalhes` | PDF por OS, conta e ativos condicionados às permissões, ausência de relações e falha de geração |
| Mariana RF011 (UC007) | `mariana_indicadores` | 11 OS em cada um dos quatro status; indicadores gerais e páginas de destino independentes dos filtros |
| Ryan RF012 (UC001) | `ryan_rotina` | Agendador real em thread; início/término, disparos automáticos e evidência de falha |
| Ryan RF013 (UC002) | `ryan_calculo` | S01 em 23/11 e S02 em 25/11; última OS concluída, periodicidade e fallback documentado |
| Ryan RF014 (UC003) | `ryan_rotina` | S01 +5 dias, S02 +8, S03 +7, S04 hoje e S05 vencido; relógio ajustável |
| Ryan RF015 (UC004) | `ryan_duplicidade` | Dois serviços previstos para 23/11; prevenção de repetição na janela configurada |
| Ryan RF016–RF018 (UC005–UC007) | `ryan_rotina`, `ryan_feed` | Destinatários Gestor Técnico, notificações completas e histórico de envios gerados pela rotina |
| Ryan RF019–RF021 (UC008–UC010) | `ryan_feed` | A01/A02, leitura por destinatário, atualização automática e links para S01/OS02 |

`demonstracao` permite explorar os três módulos a partir de dados básicos. `vazio` remove os registros operacionais e mantém usuários, tipos, ativos e prestadores de apoio.

As massas cobrem as preparações principais. Alternativas independentes usam o editor JSON: por exemplo, retirar os vínculos de 902, marcar O11 como removida entre consulta e abertura, inativar T01, esvaziar pagamentos, remover um status dos indicadores, preparar A03 após abrir o feed ou retirar todos os gestores. Desligue o agendador enquanto edita um snapshot para não substituir mudanças concorrentes. O editor preserva IDs e valida estrutura e vínculos básicos; ele permite preparar registros removidos e estados de negócio que não poderiam ser criados pelo formulário comum.

### Falhas

As chaves de falha aparecem no seletor do laboratório e correspondem às operações, por exemplo `servicos.criar`, `servicos.editar`, `servicos.detalhe`, `servicos.exportar`, `ordens.ativos`, `ordens.conta`, `ordens.indicadores`, `alertas.leitura`, `rotina` e `envio`.

Falhas comuns consomem a quantidade configurada de requisições autorizadas, devolvem HTTP 503 e acontecem antes de alterar os dados. Uma geração de arquivo com falha não envia bytes parciais. O laboratório diferencia falha, falta de permissão, registro inexistente e conjunto vazio. Falhas `rotina` e `envio` são de uma execução, revertem suas alterações e registram o erro nas execuções; não são envios bem-sucedidos no histórico.

O painel **Requisição técnica** permite usar a sessão atual para enviar atualizações parciais, IDs inválidos e formatos não suportados. A suíte de Luca usa `fetch` no contexto do navegador para essas alternativas técnicas. Os fluxos normais usam os controles da interface.

## API para preparação dos testes

As requisições de escrita usam `Content-Type: application/json`. Todas as APIs ficam no mesmo endereço da aplicação.

| Método e rota | Uso |
| --- | --- |
| `GET /api/lab` | Massas disponíveis, estado completo, permissões e tempo até o próximo disparo |
| `POST /api/lab/reset` | `{"preset":"luca_ordenacao"}` restaura uma massa independente |
| `PUT /api/lab/state` | Substitui o estado por um objeto completo obtido de `GET /api/lab`, na chave `state` |
| `POST /api/lab/config` | Altera `clock`, `scheduler_enabled`, `interval_seconds`, `window_days`, `dedupe_days`, `include_overdue`, `block_open_orders` e/ou `delay_ms` |
| `POST /api/lab/fault` | `{"operation":"servicos.criar","count":1}` |
| `PUT /api/lab/users/G01` | Define listas `permissoes` e/ou `perfis` |
| `POST /api/lab/run` | Dispara uma verificação manual, identificada como manual na evidência |
| `POST /api/session` | `{"user_id":"G01"}` inicia a sessão fictícia |
| `DELETE /api/session` | Encerra a sessão |

A infraestrutura Selenium prepara cada caso antes da interação, usa esperas explícitas e pastas de downloads independentes. Por padrão, inicia outra instância Flask em porta livre, sem agendador, sem alterar a aplicação aberta em 5000. Nenhum Selenium é necessário para iniciar manualmente este ambiente.

### API funcional

- Serviços: `GET/POST /api/v1/servicos/`, `GET /api/v1/servicos/paginacao`, `GET/PUT/DELETE /api/v1/servicos/ID`, `PATCH /api/v1/servicos/ID/status`, `GET /api/v1/servicos/ID/ativos` e `GET /api/v1/servicos/ID/ordens-servico`.
- OS: rotas equivalentes sob `/api/v1/ordens_servico/`, com `/paginacao`, `/indicadores`, `/ID/ativos` e `/ID/conta`.
- Abertura de OS pelo serviço: `GET /api/v1/servicos/ordem-servico/ID` e `/ID/ativos`, com `SERVICO_VISUALIZAR`.
- Exportações: `GET /api/v1/servicos/exportar/pdf`, `/csv` e `/ID/export`; equivalentes em `/api/v1/ordens_servico/`.
- Alertas: `GET /api/v1/alertas` e `PATCH /api/v1/alertas/ID/leitura`.

Serviços usam `busca`, `tipo_servico_id`, `status`, `ativo_id`, `periodicidade`, `data_inicio_inicio/fim` e `data_ultima_realizacao_inicio/fim`. OS usam `busca`, `status`, `servico_id`, `prestador_id`, `ativo_id`, `data_abertura_inicio/fim` e `data_prevista_inicio/fim`. Ambos aceitam `order_by`, `order_dir`, `page` e `page_size` (máximo 200). `data_criacao` é aceito como alias técnico da ordenação por início dos serviços, como no BVapp.

Os controles possuem rótulos e atributos estáveis: `#record-form`, campos `#form-nome`, `#form-descricao`, `#form-servico_id` etc.; filtros sem o prefixo `form-`; linhas `data-record-id`; alertas `data-alert-id`; `#confirmation`, `#details`, `#busy`; evidências `data-testid="auditoria"`, `"historico"` e `"execucoes"`. Não localizar linhas pela posição quando o cenário exige um ID específico.

## Decisões provisórias e limites

O ambiente possibilita observar as alternativas pendentes, mas não resolve a aprovação dos requisitos. As [pendências de Ryan](../ryan/docs/pendencias.md) e as observações dos cenários de Mariana continuam válidas.

| Tema pendente | Comportamento desta aplicação |
| --- | --- |
| D01: frequência e interrupções | Intervalo padrão de 10 segundos reais, configurável. Reiniciar não recupera memória. Falha reverte uma execução inteira; o próximo disparo normal continua, sem política adicional de tentativas |
| D02: referência do cálculo | Nos alertas, usa a conclusão da última OS concluída não removida; sem ela, usa última realização do serviço ou início. Nos detalhes de serviços, mantém o cálculo especificado por Luca: última realização ou início + dias |
| D03/D04: janela | Serviço com previsão até 7 dias inclusive; inclui hoje e vencidos por padrão. Janela e inclusão de vencidos são configuráveis. Não executa a rotina separada de início de OS |
| D05: duplicidade | Mesmo serviço em janela móvel inclusiva de 7 dias; duração configurável. Não altera alertas antigos quando a previsão muda |
| D06: destinatários | Somente usuários ativos com perfil Gestor Técnico, mesmo com outros perfis. Sem gestores, não gera/envia e registra o motivo na execução; solicitante não é substituto |
| D07: ativos | Mostra todos os ativos elegíveis; ausência explícita, sem selecionar arbitrariamente um ativo |
| D08: histórico | Uma entrada por alerta enviado com lista de destinatários e instante UTC. Falha registrada nas execuções, sem entrada de sucesso |
| D09: atualização | Feed e sino aberto consultam a cada 2 segundos enquanto a página está visível; não depende de marcar leitura |
| D10: leitura/tratamento | Leitura idempotente por destinatário, independente do status geral. Não conclui OS nem caracteriza tratamento da manutenção |
| D11: destino indisponível | Retorna 404 para inexistente/removido e 403 para falta de permissão, sem substituir o registro |
| D14: OS não finalizada | Não bloqueia alerta por padrão; opção permite observar também o comportamento do BVapp original |
| Mariana: elegibilidade da conta | Única conta não removida e não cancelada; massa preparada sem múltiplas contas elegíveis |
| Mariana: efeito da transição em datas | Alteração manual muda somente status. Não inventa conclusão nem modifica datas; matriz limitada às quatro transições documentadas |
| Mariana: exportações | Usa UTC; arquivo individual `ordem_servico_ID_AAAAMMDD_HHMMSS.pdf`. A lista também preserva busca e ordenação, além dos filtros exigidos |

Não há envio de e-mail, manutenção de usuários/ativos/prestadores/contas, upload de comprovantes, faturamento, CRUD manual de alertas, geração automática de OS ou integração externa. Esses registros existem como preparação ou consultas auxiliares. O estilo visual, os componentes e alguns caminhos são adaptados; o DOM não é o mesmo do frontend original.

## Base consultada e organização

Foram consultados os projetos locais `bvapp-backend` e `bvapp-frontend`, em especial:

- Backend: `src/bvapp/scheduler/servico_job.py`, schemas de OS e mapa documental de rotas de serviços.
- Frontend: `src/components/features/servicos/servicos-section.tsx` e organização dos componentes de OS e alertas, complementados pelas evidências documentais de Ryan.
- Regras revisadas: os cenários de [Luca](../luca/testes/), [Mariana](../mariana/testes/) e [Ryan](../ryan/testes/). As expectativas dos cenários prevalecem quando divergem do código observado; lacunas permanecem identificadas acima.

Implementação: [seeds.py](../app/seeds.py) contém as massas; [domain.py](../app/domain.py), regras e agendador; [__init__.py](../app/__init__.py), rotas e permissões; [exports.py](../app/exports.py), arquivos; [app.js](../app/static/app.js), interação das telas.

Os testes de Luca verificam os fluxos e alternativas dos UC001–UC006 neste ambiente. Comandos, cobertura e limites estão no [guia Selenium](selenium-luca.md). Os demais módulos ainda precisam de suas respectivas suítes.
