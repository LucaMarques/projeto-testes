# Requisitos funcionais — Gestão de Tipos de Serviço

**Responsável:** Thatyane Iasmyn Andrade Alves.

## Fonte e escopo

Esta especificação organiza os requisitos RF03001 a RF03009 do Submódulo 03 —
Tipos de Ordens de Serviço. A redação preserva os comportamentos funcionais
utilizados pelos cenários; a autorização é transversal e não é detalhada aqui.

## Requisitos

- **[RF03001] — Cadastrar tipo de serviço.** O formulário contém Nome e
  Descrição obrigatórios, impede nomes duplicados, informa erros de validação,
  permite cancelar, mostra carregamento e informa sucesso após cadastro válido.

- **[RF03002] — Consultar tipos de serviço.** A lista apresenta Nome,
  Descrição e Status dos tipos não excluídos logicamente, inclusive inativos.
  A consulta é paginada, informa página atual, total de páginas e registros, e
  distingue carregamento, ausência de registros e falha.

- **[RF03003] — Ordenar tipos de serviço.** A listagem pode ser ordenada por
  Nome ou Descrição, em ordem crescente ou decrescente. Mudar a quantidade de
  itens por página reposiciona a consulta na primeira página.

- **[RF03004] — Visualizar detalhes de tipo de serviço.** A visualização em
  modal apresenta Nome e Descrição do registro selecionado, informa o
  carregamento e trata falha ao obter os dados.

- **[RF03005] — Editar tipo de serviço e status.** A edição abre em modal com
  os dados atuais; Nome e Descrição permanecem obrigatórios e nomes já usados
  são bloqueados. O status é alterado pelo controle da lista após confirmação,
  com retorno de sucesso ou erro.

- **[RF03006] — Remover tipo de serviço.** A remoção exige confirmação, é
  lógica e oculta o tipo das consultas comuns. É bloqueada quando existem
  Serviços associados não excluídos logicamente, com mensagem explicativa.

- **[RF03007] — Pesquisar tipos de serviço.** A pesquisa utiliza
  correspondência parcial por Nome, Descrição e ID e respeita paginação e
  ordenação. Para limpar a busca, o conteúdo é apagado e submetido novamente.

- **[RF03008] — Exportar lista de tipos de serviço.** A consulta pode ser
  exportada em CSV e PDF com a busca e a ordenação atuais, abrangendo todos os
  resultados e não apenas a página aberta. O CSV separa Nome e Descrição por
  ponto e vírgula; a interface informa andamento e conclusão.

- **[RF03009] — Exportar tipo de serviço individual.** A visualização detalhada
  permite gerar PDF com Nome, Descrição e serviços associados não excluídos,
  incluindo suas periodicidades, com indicação de andamento.
