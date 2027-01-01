# Change: Conferir se uma pessoa consegue ler o código que a mudança deixa

## Why

Uma mudança pode tirar 90 ou mais na revisão de qualidade e ainda ser um código que ninguém acompanha. Nenhuma das onze checagens de
`code-quality` pergunta se alguém entende o resultado, e quem a aplica recebe o pedido junto, então já sabe o que o código deveria fazer.
No dia em que não houver assistente, o mantenedor abre o código e mexe sozinho (issue #479).

## What Changes

- `agents/code-readability-reviewer.md`: agente só de leitura que não conhece o pedido. Numa primeira mensagem escreve o que espera dos
  nomes e dos lugares; liberado o código, na segunda, lê, explica o que o código faz e responde `READABLE: yes`, `no` ou `none`.
- `skills/code-quality/references/readability.md`: a lista fechada de sete obstáculos, com exemplos, o que torna um obstáculo impeditivo e
  quem compara a explicação com o pedido.
- `skills/code-quality/SKILL.md`: um `no` provado reprova a mudança com qualquer nota, e um `yes` não aumenta a nota.
- `skills/lean-code/SKILL.md` e o bloco *Lean Code* de `claude/global/personal-rules.md`: a versão mais curta que uma pessoa não acompanha não
  é a mais simples. `lean-code` aponta para a lista em vez de repeti-la.
- `generate.sh`, `docs/en/ARCHITECTURE.md`, `docs/en/SKILLS.md` e as cópias geradas: as entradas novas.
- `research/code-readability/`: protocolo e resultado das duas provas, contra casos inventados e contra três modelos. Nenhuma pessoa mediu o agente.

## Deliberately not done

- Tornar a resposta obrigatória no fluxo: é a #476, que espera esta.
- Mudar as onze checagens, os pontos, o mínimo, a lista de problemas graves, `score.py` ou o texto dos outros agentes.
- Limite por número, reescrita de código e formatação.
- Medir se a condição nova de `lean-code` muda o código escrito. Nenhum número é publicado sobre isso.

## Impact

- Affected specs: `agents-catalog` (ADDED), `skills-catalog` (ADDED e MODIFIED).
- Affected skills: `code-quality`, `lean-code`.
- Affected code: `generate.sh`, `plugins/` e as demais cópias geradas.
