# Change: O rito do backlog chama o `devils-advocate`

## Why

O agente `devils-advocate` (#451) compara uma entrega com o pedido, mas nada o chama. Um revisor que depende de ser
lembrado aparece nos dias em que tudo já vai bem. A issue #452 pede que quem aprova veja a entrega junto com as
perguntas que ela recebeu e o que foi feito com cada uma.

## What Changes

- `skills/execute-backlog/references/devils-advocate.md`, novo: o protocolo, escrito uma vez. Quando chamar, o que
  mandar, o que fazer com cada pergunta, a linha que o relatório mostra, como desligar e o que fazer sem o agente.
- `backlog`: uma chamada sobre o rascunho, antes da prévia.
- `execute-backlog`: uma chamada sobre o plano, antes da aprovação, e uma sobre o resultado, depois das validações.
  Só nos níveis `area` e `full`.
- `claude/global/personal-rules.md`: uma regra para a análise ou recomendação que a pessoa pediu profunda.
- `docs/en/SETUP.md`: a chamada na descrição dos dois comandos.
- `skills-catalog`: ADDED **The backlog rite has each delivery of some size questioned**.

## Deliberately not done

- Um script que conta os usos: cortado na aprovação do plano. A linha fixa traz as contagens e o tempo, e no
  `execute-backlog` fica no PR e no comentário da issue. Esse é o registro dos dez usos.
- Mudar o texto do agente: ele foi medido como está. Os dois pontos fracos que afetam o rito são tratados por quem chama.
- Hook ou checagem que bloqueie: o julgamento pode errar, então ele aconselha.
- Uma chave de configuração para desligar de vez: a issue pede desligar por execução.

## Impact

- Affected specs: `skills-catalog` (ADDED).
- Affected skills: `backlog` e `execute-backlog`, com versão nova. O catálogo continua com 41 skills.
- Affected code: só as cópias geradas em `plugins/workflow/`.
