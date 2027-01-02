# Change: O rito do backlog exige a nota de qualidade antes de enviar

## Why

O `code-quality-reviewer` (#475) lê uma mudança e dá uma nota calculada, mas nada o chama. Uma mudança que repete uma função que o
projeto já tinha passa em todas as checagens do rito e chega ao GitHub. A issue #476 pede que nenhuma mudança de código do rite
seja enviada sem nota, que o que não passa seja corrigido na mesma execução, e que só a pessoa aceite uma nota abaixo do mínimo.

## What Changes

- `skills/execute-backlog/references/quality-gate.md`, novo: o protocolo, escrito uma vez. Quando chamar, o que mandar, o que fazer
  com a resposta, quando parar e perguntar, e a linha `Quality:`.
- `skills/execute-backlog/references/quality-gate.py`, novo: lê o mínimo da configuração, decide se passa e escreve a linha. Com
  selftest no pipeline. Não está na lista de arquivos da issue; a razão está em D2 do `design.md`.
- `skills/execute-backlog/SKILL.md` (passos 7, 11, 12, 13, 14 e 15) e as referências `validation-matrix.md`, `execution-flow.md` e
  `spec-rite.md` (o pull request do arquivamento também sai de um branch `backlog/`).
- `skills/backlog/references/backlog-config.md`: a chave opcional `quality.minimum_score`.
- `claude/global/hooks/quality-rite.py`, novo: nega `gh pr create` num branch `backlog/` sem a linha. Selftest no pipeline.
- `skills/execute-backlog/SKILL.md`, regra 4: o que uma revisão aprovada deixou é listado, não corrigido.
- `.github/workflows/ci.yml`, `docs/en/SETUP.md`, `docs/en/OPERATIONS.md` e a descrição do comando em `docs/en/SKILLS.md`.
- `skills-catalog`: ADDED **The backlog rite requires a quality score before a change is sent** e **The quality line is enforced
  outside the model's discretion**; MODIFIED **Findings of an execution have a destination**, que mandaria corrigir o que uma
  revisão aprovada deixou.

## Deliberately not done

- Conferir que a nota é da versão final por um código da árvore dentro da linha: exigiria separar por máquina o que é código. Entra
  quando uma execução real enviar uma nota velha.
- Negar `git push` sozinho: a issue diz que o hook deixa passar qualquer outro comando.
- Mudar o agente, as checagens, os pontos ou o `score.py`.
- Ligar o hook nas configurações do mantenedor: é dele.

## Impact

- Affected specs: `skills-catalog` (ADDED, MODIFIED).
- Affected skills: `execute-backlog` e `backlog`, com versão nova. Nenhuma skill entra ou sai do catálogo.
- Affected code: um script e um hook novos, e as cópias geradas em `plugins/workflow/`.
- Quem usa: toda execução com código ganha uma revisão, perto de US$ 0,66 e 86 segundos numa mudança real
  (`research/code-quality/results.md`). Onde o revisor não existe, a execução passa a fazer uma pergunta.
