# Cenários de teste — Gestão de Tipos de Serviço do BVApp

Este diretório reúne a documentação e os testes automatizados dos cenários
funcionais do módulo de Gestão de Tipos de Serviço do BVApp, organizados a
partir dos requisitos RF03001 a RF03009.

Os testes executáveis ficam em [thatyane/testes](testes/), preservando os
cenários comentados junto às verificações Selenium e de API/persistência, além
das evidências do ciclo TDD em [thatyane/testes/resultados](testes/resultados/README.md).

## Organização dos cenários e testes

| Identificador local | Caso original | Funcionalidade | Arquivo |
| --- | --- | --- | --- |
| RF022 | UC001 | Manter Tipo de Serviço | [test_rf022_manter_tipo_servico.py](testes/test_rf022_manter_tipo_servico.py) |
| RF023 | UC002 | Consultar, pesquisar, ordenar, paginar e exportar Tipos de Serviço | [test_rf023_consultar_pesquisar_exportar_tipos_servico.py](testes/test_rf023_consultar_pesquisar_exportar_tipos_servico.py) |
| RF024 | UC003 | Visualizar detalhes e exportar um Tipo de Serviço | [test_rf024_visualizar_exportar_tipo_servico.py](testes/test_rf024_visualizar_exportar_tipo_servico.py) |
| RF025 | UC004 | Alterar status de Tipo de Serviço | [test_rf025_alterar_status_tipo_servico.py](testes/test_rf025_alterar_status_tipo_servico.py) |
| Persistência | CRUD JSON | Sobrevivência do CRUD ao reinício da aplicação | [test_persistencia_tipos_servico.py](testes/test_persistencia_tipos_servico.py) |
| Unitários | Regras e JSON | Testes unitários de armazenamento e validação | [test_tipos_unitario.py](testes/test_tipos_unitario.py) |

## Como executar os testes de Thatyane

Na raiz do projeto, com o ambiente virtual configurado:

```powershell
# Executar toda a suíte de Thatyane (abre navegador visível por padrão)
.\.venv\Scripts\python.exe -m pytest -m thatyane -v

# Executar em modo headless (sem abrir janela do navegador)
.\.venv\Scripts\python.exe -m pytest -m thatyane --headless -q
```

Consulte o [plano TDD](PLANO_TDD.md), os [resultados de execução](testes/resultados/README.md),
os [requisitos funcionais](requisitos/requisitos-funcionais.md), a
[rastreabilidade](docs/rastreabilidade.md) e a visão resumida dos
[cenários](cenarios.md).

## Responsável

- **Autora:** Thatyane Iasmyn Andrade Alves
- **Instituição:** Instituto Federal da Paraíba — IFPB
- **Disciplina:** Verificação, Validação e Testes de Software
- **Módulo:** Gestão de Tipos de Serviço
