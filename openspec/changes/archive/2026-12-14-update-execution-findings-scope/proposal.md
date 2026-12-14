# Change: Terminar na mesma execução o que pertence à issue

## Why

Uma execução termina e deixa outra issue para trás, que pede uma sessão nova, que deixa outra. As regras empurram para isso: qualquer desvio
para e pede aprovação, melhorias viram "follow-ups", e o pull request pode abrir com uma lacuna escrita. Nenhuma regra diz quais achados
pertencem ao item. Medido na #361 em 922 issues de 60 dias: 91 dizem que nasceram de outra, 37 delas de uma que também nasceu de outra, e a
maior corrente tem sete.

## What Changes

- `execute-backlog`: cada achado recebe um destino assim que aparece. `belongs` é feito na mesma issue, sem perguntar; `unrelated` vai para uma
  lista única no fim, com uma pergunta só; `dropped` é uma linha no relatório. Na dúvida entre os dois primeiros, pertence.
- Uma lista fechada de casos ainda para e pergunta, sempre com recomendação e numa pergunta só.
- Antes do pull request, a execução confere que nada que pertence ficou de fora. Uma lacuna só fica quando depende de algo que a execução não
  tem.
- O que foi incluído aparece no pull request e em um comentário da issue. A mesma regra vale até o merge.
- Um achado que a pessoa prefere separar vira um item pelo `backlog`, e a execução oferece seguir com ele na mesma sessão.
- `verify-before-claiming`, o item E.4 do schema `skills-rite` e as regras globais passam a dizer o mesmo.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: requisito novo, "Findings of an execution have a destination", e "Claim verification has a canonical home" passa a separar o
  que pertence ao item combinado do que ninguém pediu. "The development rite is enforced outside the model's discretion" ganha a exceção do
  achado que pertence a um item em execução; um pedido por outro resultado continua a ser um item novo.

## Impact

- Skill `execute-backlog`: `SKILL.md`, `references/execution-flow.md`, `references/acceptance-tracking.md`, `references/split-sets.md`,
  `references/board-sync.md`, `references/validation-matrix.md`.
- Skill `verify-before-claiming`: `SKILL.md`.
- `openspec/schemas/skills-rite/schema.yaml` e `templates/tasks.md`, item E.4.
- `claude/global/personal-rules.md`, uma linha em *Grounding*.
- Três arquivos que a #361 não listava e que contradiriam a regra nova. Muda uma frase em cada um, e quando os hooks disparam não muda:
  - `claude/global/hooks/verify-rite.py`: o lembrete manda fazer só o que foi pedido;
  - `claude/global/hooks/backlog-rite.py`: o lembrete manda todo pedido de código virar item novo, até a correção de uma revisão em andamento;
  - `skills/execute-backlog/references/board-sync.md`: descreve o comentário final pela regra antiga.
- As cópias geradas das duas skills. Nenhuma skill entra, sai ou muda de nome.
