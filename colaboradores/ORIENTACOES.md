# Trabalho dos integrantes

Os cenários já entregues de Mariana, Ryan e Thatyane permanecem em `functional_tests/` e em suas respectivas pastas de documentação. Mariana também adicionou testes automatizados. A [cópia de referência](referencia/README.md) preserva a versão remota integrada, e a versão anterior às mudanças de Luca permanece no commit `3e36328`. A existência desses arquivos não comprova um ciclo TDD nem uma execução bem-sucedida.

Cada integrante deve criar sua própria branch, revisar suas especificações e usar os prompts abaixo como ponto de partida. Não atribua a outra pessoa commits criados por você nem registre falhas artificiais como se fossem desenvolvimento original. Revise o trabalho gerado e os requisitos da disciplina antes da entrega.

## Prompt para Mariana, Ryan ou Thatyane

> Trabalhe somente no meu módulo, preservando o trabalho de Luca e dos demais. Meu nome e módulo são: [PREENCHER]. Consulte minha pasta de documentação, meus cenários em `functional_tests/`, o `README.md`, `luca/PLANO_TDD.md` e o material da Aula 06B. Confirme o estado real do código e explique o que já existia. Crie uma branch própria a partir da versão combinada e preserve a original. Separe os arquivos que forem realmente específicos do meu módulo, mantendo explícito o que é compartilhado.
>
> Organize os cenários e requisitos e crie uma base para meus testes. Use o fluxo TDD verdadeiro para cada comportamento novo: escreva um teste funcional, execute-o e guarde a saída e o comando que mostram falha funcional; faça um commit `[RED]`; implemente apenas o necessário, execute de novo e faça `[GREEN]`; refatore, volte a executar e faça `[REFACTOR]`. Use commits de base quando necessário. Registre data, ambiente e resultados em minha pasta, sem credenciais nem dados pessoais e sem adulterar resultados. Se algo já estiver implementado, informe isso e não apresente sua execução como TDD histórico; identifique uma mudança nova e real se precisar demonstrar o ciclo. Inclua testes unitários relevantes quando possível, seguindo o mesmo ciclo.
>
> Garanta que as operações CRUD persistam em JSON ou arquivo semelhante, sem banco de dados. Valide frontend e backend sem quebrar os demais módulos. Mantenha os cenários, indique autoria, atualize instruções de execução e acrescente uma lista de revisão final para Luca. Não publique, force push ou altere a branch principal sem combinar com a equipe. Ao final informe os commits, resultados reais, limitações e o que preciso revisar.

## Prompt para integrante que ainda não criou cenários

> Sou [NOME], responsável pelo módulo [MÓDULO]. Antes de programar, leia os requisitos e as orientações fornecidas para meu módulo, crie cenários de fluxo principal, alternativas, regras de negócio e rastreabilidade, e identifique minha autoria. Se faltar especificação, peça os dados necessários em vez de inventar requisitos. Depois siga integralmente o prompt acima, adaptando caminhos ao meu módulo e mantendo o trabalho dos demais intacto.

## Revisão de Luca

- [ ] Comparar cada contribuição com os requisitos e cenários originais.
- [ ] Examinar commits RED/GREEN/REFACTOR e evidências reais.
- [ ] Executar as suítes integradas e conferir persistência, isolamento e conflitos de arquivos compartilhados.
- [ ] Revisar atribuição de autoria e preparar a apresentação.
