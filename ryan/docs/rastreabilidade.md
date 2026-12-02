# Rastreabilidade dos requisitos e cenários

Os três requisitos de Gestão de Alertas de Serviços pertencem ao Módulo 03 — Gestão de Manutenção de Ativos.

| Requisito | Cenário | Critérios do OpenProject |
| --- | --- | --- |
| RF03011 | [UC001](../testes/test_rf012_verificacao_automatica_alertas.py) | #25081, #25085 |
| RF03011 | [UC002](../testes/test_rf013_calculo_proxima_manutencao.py) | #25082 |
| RF03011, RF03012 | [UC003](../testes/test_rf014_geracao_alerta_manutencao_proxima.py) | #25083, #25084, #25228 |
| RF03011 | [UC004](../testes/test_rf015_prevencao_alertas_duplicados.py) | #25086 |
| RF03012 | [UC005](../testes/test_rf016_envio_alerta_gestores_tecnicos.py) | #25229 |
| RF03012 | [UC006](../testes/test_rf017_notificacao_informacoes_completas.py) | #25230, #25233 |
| RF03012 | [UC007](../testes/test_rf018_registro_envio_historico.py) | #25232 |
| RF03013 | [UC008](../testes/test_rf019_consulta_atualizacao_lista_alertas.py) | #25249, #25250, #25254 |
| RF03012, RF03013 | [UC009](../testes/test_rf020_marcacao_alerta_visualizado.py) | #25234, #25251 |
| RF03013 | [UC010](../testes/test_rf021_acesso_servico_os_alerta.py) | #25253 |

A US #25236 descreve geração, envio e histórico. A US #25259 descreve consulta de alertas. As tasks #27114 e #27213 estão vinculadas a essas histórias, respectivamente. A hierarquia está em [hierarquia.md](hierarquia.md).

## Cobertura executável dos cenários

Cada linha corresponde ao arquivo de teste ligado na tabela acima. A última coluna remete às [decisões em aberto](pendencias.md).

| Caso | Verificações automatizadas | Decisão pendente |
| --- | --- | --- |
| UC001 | Dois disparos automáticos e execução com base vazia (A1). | Recuperação após interrupção (A2, D01). |
| UC002 | Previsão pela última OS e recálculo ao mudar a periodicidade para 20 dias (A1). | Data de referência sem OS anterior (A2, D02). |
| UC003 | Inclusão no sétimo dia, exclusão no oitavo e geração ao avançar o relógio (A1). Os testes unitários exercitam hoje e as duas configurações de vencidos. | Política definitiva para vencidos (parte de A2, D03). |
| UC004 | Segunda execução preserva alertas e histórico. Uma massa com alerta preexistente conserva seu ID (A1). | Chave de duplicidade quando muda a previsão ou período (A2, D05). |
| UC005 | Recebimento pelos dois gestores, exclusão dos demais usuários e gestor com perfil adicional (A1). | Destino do alerta quando não há gestor (A2, D06). |
| UC006 | Serviço, ativo, previsão e periodicidade no cartão. Nome longo e informações completas na notificação do sino (A1). | Apresentação com zero ou vários ativos (A2, D07). |
| UC007 | Histórico do envio com dois destinatários. Falha controlada e envio posterior exercitam a política atual do laboratório. | Granularidade do histórico, registro de tentativas e política de repetição (A1/A2, D08). |
| UC008 | Campos e status do cartão, chegada de alerta sem recarregar e feed vazio para o gestor (A1). | Prazo máximo de atualização (A2, D09). |
| UC009 | Marcação, leitura após recarga e no sino, consulta sem marcar (A1), falha na marcação e nova tentativa (A2). | Efeito para outro destinatário e significado de tratar a manutenção (A3, D10). |
| UC010 | Abertura pelo ID correto de serviço e OS. Dois serviços com nomes parecidos abrem destinos distintos (A1). | Resposta para destino removido ou sem permissão (A2, D11). |
