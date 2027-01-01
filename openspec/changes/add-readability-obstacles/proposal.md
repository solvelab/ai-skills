# Change: Lista do que atrapalha uma pessoa a ler o código

## Why

Uma mudança pode tirar 90 ou mais na revisão de qualidade e ainda ser um código que ninguém acompanha. No dia em que não houver assistente, o mantenedor abre o
código e mexe sozinho (issue #479). A issue pedia um agente que respondesse sim ou não. Ele foi escrito, reprovou nas duas provas, e por isso não entra. O que fica é a lista
que ele usava e a condição para quem escreve.

## What Changes

- `skills/code-quality/references/readability.md`: a lista fechada de sete obstáculos, com exemplos, qual corrigir primeiro e o que nunca é obstáculo.
- `skills/code-quality/SKILL.md`: aponta para a lista e diz que a nota não responde se uma pessoa consegue ler o código.
- `skills/lean-code/SKILL.md` e o bloco *Lean Code* de `claude/global/personal-rules.md`: a versão mais curta que uma pessoa não acompanha não
  é a mais simples. `lean-code` aponta para a lista em vez de repeti-la.
- `docs/en/SKILLS.md` e as cópias geradas.
- `research/code-readability/`: protocolo, casos e resultado das duas provas, contra casos inventados e contra três modelos. Nenhuma pessoa mediu o agente.

## Deliberately not done

- Publicar o agente `code-readability-reviewer`: reprovou, e não foi ajustado aos resultados.
- Fazer a lista reprovar uma mudança ou tirar pontos: quem daria a resposta é o agente que reprovou.
- Mudar as onze checagens, os pontos, o mínimo, a lista de problemas graves, `score.py` ou o texto dos outros agentes.
- Limite por número, reescrita de código e formatação.
- Medir se a lista ou a condição nova de `lean-code` mudam o código escrito. Nenhum número é publicado sobre isso.

## Impact

- Affected specs: `skills-catalog` (ADDED e MODIFIED).
- Affected skills: `code-quality`, `lean-code`.
- Affected code: cópias geradas.
