# Change: Impedir que o execute-backlog pule a coluna Ready

## Why

A skill `execute-backlog` já manda mover o card um passo por vez, mas a instrução não se sustenta
sozinha (issue #270). Medido em 2026-12-12 pela timeline das issues de 8 boards
(`ProjectV2ItemStatusChangedEvent`): 2096 de 2626 cards trabalhados (80%) não têm evento de Ready; no
board AI-SKILLS, 45 de 92. A contagem inclui movimentos manuais e automações do board, e exclui os
cards sem nenhum evento de status.

Quatro causas, lidas no texto e em transcrições:

- A ordem de mover para Ready é a última frase do passo 3 e a de In progress, a última do passo 7;
  nenhuma das 10 safety rails trata do card.
- Cada movimento exige resolver quatro IDs à mão, e nada lê o status de volta.
- Com a skill carregada, uma execução montou o plano sem passo de Ready e só moveu o card ao criar o
  branch. Na segunda issue da mesma sessão, o salto aconteceu sem novo `/execute-backlog`.
- O requisito "Backlog execution skill" só contrata a coluna de review, então o salto não viola a spec.

## What Changes

- `execute-backlog` ganha dois passos numerados próprios, um para Ready (antes da re-análise e do
  plano) e um para In progress (antes do branch), e uma safety rail sobre o card, válida para cada
  issue da sessão.
- Novo `skills/execute-backlog/references/move-card.py`: move o card uma coluna, recusa salto e
  retrocesso nomeando a coluna que falta, relê o status depois de gravar e espelha em
  `extra_projects`.
- Novo hook `claude/global/hooks/board-rite.py` (`PreToolUse`, `Bash`): nega criar o branch
  `backlog/<n>-*` enquanto o card da issue está antes de Ready. Sem rede, config ou card, avisa e
  deixa seguir. Dispensa: `BOARD_RITE_MODE=inform`.
- CI roda os dois selftests; README descreve o quinto hook e a fiação.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: o requisito "Backlog execution skill" passa a contratar a sequência inteira de
  colunas; entra o requisito "The board transition is enforced outside the model's discretion".

## Impact

- Skills afetadas: `execute-backlog` (1.10.0 → 1.11.0). Composição do catálogo inalterada.
- `claude/global/hooks/board-rite.py`, `.github/workflows/ci.yml`, `README.md`.
- Quem quiser o hook acrescenta uma entrada em `~/.claude/settings.json`; sem ela nada muda.
