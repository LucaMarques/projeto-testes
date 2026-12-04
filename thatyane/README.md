# Cenários de teste — Gestão de Tipos de Serviço do BVApp

Este diretório reúne a documentação e os testes automatizados dos cenários
funcionais do módulo de Gestão de Tipos de Serviço do BVApp, organizados a
partir dos requisitos RF03001 a RF03009.

Os testes executáveis ficam em [thatyane/testes](testes/), preservando os
cenários comentados junto às verificações funcionais, além
das evidências do ciclo TDD em [thatyane/testes/resultados](testes/resultados/README.md).

## Organização dos cenários e testes

| Identificador local | Caso original | Funcionalidade | Arquivo |
| --- | --- | --- | --- |
| RF022 | UC001 | Manter Tipo de Serviço | [test_rf022_manter_tipo_servico.py](testes/test_rf022_manter_tipo_servico.py) |
| RF023 | UC002 | Consultar, pesquisar, ordenar, paginar e exportar Tipos de Serviço | [test_rf023_consultar_pesquisar_exportar_tipos_servico.py](testes/test_rf023_consultar_pesquisar_exportar_tipos_servico.py) |
| RF024 | UC003 | Visualizar detalhes e exportar um Tipo de Serviço | [test_rf024_visualizar_exportar_tipo_servico.py](testes/test_rf024_visualizar_exportar_tipo_servico.py) |
| RF025 | UC004 | Alterar status de Tipo de Serviço | [test_rf025_alterar_status_tipo_servico.py](testes/test_rf025_alterar_status_tipo_servico.py) |

## Como executar os testes de Thatyane

Na raiz do projeto, com o ambiente virtual configurado:

```powershell
# Executar toda a suíte de Thatyane (abre navegador visível por padrão)
.\.venv\Scripts\python.exe -m pytest -m thatyane -v

# Executar em modo headless (sem abrir janela do navegador)
.\.venv\Scripts\python.exe -m pytest -m thatyane --headless -q

# Listar todos os 30 testes sem abrir o navegador
.\.venv\Scripts\python.exe -m pytest -m thatyane --collect-only -q

# Rodar cada arquivo individualmente:
# UC001 — Manter Tipo de Serviço (15 testes)
.\.venv\Scripts\python.exe -m pytest thatyane/testes/test_rf022_manter_tipo_servico.py -v

# UC002 — Consultar, buscar, ordenar, paginar e exportar CSV/PDF (8 testes)
.\.venv\Scripts\python.exe -m pytest thatyane/testes/test_rf023_consultar_pesquisar_exportar_tipos_servico.py -v

# UC003 — Visualizar detalhes e exportar PDF individual (4 testes)
.\.venv\Scripts\python.exe -m pytest thatyane/testes/test_rf024_visualizar_exportar_tipo_servico.py -v

# UC004 — Alterar status com confirmação (3 testes)
.\.venv\Scripts\python.exe -m pytest thatyane/testes/test_rf025_alterar_status_tipo_servico.py -v
```

### Executar manualmente pela interface

1. Suba o sistema:
   ```powershell
   .\.venv\Scripts\python.exe run.py
   ```
2. Abra `http://127.0.0.1:5000` no navegador e selecione **Gestora Ana (`G01`)**.
3. Acesse **Tipos de Serviço** no menu lateral:
   - **Cadastrar (`UC001`):** clique em **+ Adicionar**, preencha Nome e Descrição e clique em **Salvar**.
   - **Persistência em JSON:** o arquivo `dados/tipos_servico.json` é gerado/atualizado na pasta `dados/`. Ao encerrar (`Ctrl+C`), subir novamente com `.\.venv\Scripts\python.exe run.py` e atualizar a página, o registro permanece salvo.
   - **Visualizar / Exportar / Status (`UC002`–`UC004`):** clique em **Visualizar** → **Exportar PDF** para gerar o PDF individual, ou clique em **Inativar** → **Confirmar**.
   - *(Opcional)* Clique em **⚙ Preparar ambiente** no canto inferior esquerdo e selecione as massas **`Thatyane · UC001`**, **`Thatyane · UC002`** ou **`Thatyane · UC003–UC004`**.

Consulte o [plano TDD](PLANO_TDD.md), os [resultados de execução](testes/resultados/README.md),
os [requisitos funcionais](requisitos/requisitos-funcionais.md), a
[rastreabilidade](docs/rastreabilidade.md) e a visão resumida dos
[cenários](cenarios.md).

## Responsável

- **Autora:** Thatyane Iasmyn Andrade Alves
- **Instituição:** Instituto Federal da Paraíba — IFPB
- **Disciplina:** Verificação, Validação e Testes de Software
- **Módulo:** Gestão de Tipos de Serviço
