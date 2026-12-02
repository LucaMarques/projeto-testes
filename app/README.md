# Organização da aplicação integrada

Execute `python run.py` na raiz e acesse `http://127.0.0.1:5000`. A mesma aplicação contém Serviços, Tipos de Serviço, Ordens de Serviço e Alertas; os registros de serviços e de ordens ficam vinculados pelos IDs.

| Área | Código principal | Testes e cenários |
| --- | --- | --- |
| Serviços — Luca | [luca_services.py](luca_services.py) e [luca_storage.py](luca_storage.py) | [luca/testes/](../luca/testes/) |
| Ordens de Serviço — Mariana | [mariana_orders.py](mariana_orders.py) e [armazenamento JSON](../mariana/projeto_os/storage.py), compartilhado com o mini projeto | [mariana/testes/](../mariana/testes/) |
| Alertas — cenários de Ryan | Agendamento e regras em [domain.py](domain.py), janela de manutenção em [janela.py](../ryan/janela.py) e rotas em [ryan_alerts.py](ryan_alerts.py) | [cenários de Ryan](../ryan/cenarios.md) |
| Tipos de Serviço — Thatyane | [thatyane_tipos.py](thatyane_tipos.py) e [thatyane_storage.py](thatyane_storage.py) | [thatyane/testes/](../thatyane/testes/) |

[__init__.py](__init__.py) reúne rotas, autenticação, tratamento de erros e laboratório. [domain.py](domain.py) contém recursos e regras compartilhadas, incluindo consultas e relações entre módulos. [static/app.js](static/app.js), [templates/index.html](templates/index.html) e [static/style.css](static/style.css) formam uma interface compartilhada. [exports.py](exports.py) reúne exportações. Nem todo o código de uma área está isolado em um único arquivo; os nomes acima indicam responsabilidades, não atribuição automática de autoria.

O [mini projeto independente de Mariana](../mariana/projeto_os/README.md) é preservado para consultar seu histórico e executar seus testes específicos. Sua implementação de armazenamento é reutilizada pela aplicação integrada; suas rotas e sua interface independentes não são as rotas e a interface da aplicação integrada.
