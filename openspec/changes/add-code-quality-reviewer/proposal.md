# Change: Revisão da qualidade do código, com nota e prova

## Why

Cada revisor do catálogo olha um lado da mudança: `bug-hunter-analyst` procura como ela quebra e `devils-advocate` pergunta se
ela responde ao pedido. Nenhum olha a qualidade do código que fica: função escrita de novo quando o projeto já a tinha, peça
compartilhada mudada sem adaptar quem a usa, camada que ninguém pediu, padrão que não é o do projeto. `lean-code` traz a regra,
mas guia quem escreve; nada confere depois (issue #475).

## What Changes

- `skills/code-quality/`: a lista de checagens em cinco grupos, os pontos, a lista fechada de problemas graves e quando usar.
- `skills/code-quality/references/score.py`: calcula a nota a partir das respostas, com selftest no pipeline.
- `agents/code-quality-reviewer.md`: agente só de leitura que aplica a skill a uma mudança.
- `generate.sh`: o agente vai para o grupo `workflow`, o mesmo da skill.
- `docs/en/ARCHITECTURE.md`, `docs/en/SKILLS.md` e as listas de skills: as entradas novas e a razão da admissão.
- `lean-code` e `bug-hunter`: um ponteiro para onde a qualidade é revisada.
- `research/code-quality/`: protocolo e resultado da prova em mudanças reais.
- `skills-catalog` e `agents-catalog`: um requisito ADDED em cada.

## Deliberately not done

- Chamar o revisor em alguma etapa do fluxo: é a #476, que espera a prova desta.
- Um agente por linguagem: a prova compara, e o resultado vira proposta.
- Corrigir código, dar nota a um projeto inteiro ou caçar ataques a fundo.

## Impact

- Affected specs: `skills-catalog` (ADDED), `agents-catalog` (ADDED).
- Affected skills: `code-quality` (nova); `lean-code` e `bug-hunter` (ponteiro).
- Affected code: `generate.sh`, `.github/workflows/ci.yml` (selftest), `plugins/` e as demais cópias geradas.
