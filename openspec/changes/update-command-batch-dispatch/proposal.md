# Change: Os comandos da execução vão em lote para o degrau barato

## Why

Com a distribuição ligada, a escrita sai da conversa, mas commits, push, PR, quadro, issue e a validação final ficam nela. Nas 34
execuções iniciadas desde 2026-12-12, operações e validações são 45% do gasto da conversa, e outros 20% são chamadas que operam e
gravam arquivo juntas; só escrever código é 8% (issue #329). A #325 desligou a distribuição por custo, e o mantenedor pediu que ela volte com os comandos no modelo mais barato.

## What Changes

- `agent-delegation`: o *command batch*, um lote de comandos já decididos, que roda no degrau `light`. A conversa decide e escreve
  os textos; o agente executa. Traz também o que nunca entra num lote e quando um lote não vale o despacho.
- `execute-backlog`: com a ligação escrita, as validações da árvore final e as etapas de commit, push, PR, quadro e issue viram
  lotes.
- `claude/global/personal-rules.md` e `.github/backlog.yml`: a ligação volta, igual à anterior.
- `research/execution-routing/`: `measure.py --by-work`, a leitura nova e o custo do primeiro lote real.
- README: o que mudou para quem liga a distribuição.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: "Delegation and the artifact boundary have a canonical home" e "Backlog execution skill".

## Impact

- Skills afetadas: `agent-delegation` e `execute-backlog`. Nenhuma entra, sai ou muda de nome.
- Quem não liga degraus a modelos não muda.
- Merge, deploy, migração e comandos destrutivos continuam na conversa.
