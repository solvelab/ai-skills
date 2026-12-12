## Context

Lido no commit `fbe7acb` em 2026-12-12, com a documentação oficial da status line baixada no mesmo dia.

## Goals / Non-Goals

**Goals:** o que essas skills afirmam vale nas versões atuais.

**Non-Goals:** novos segmentos na status line; refazer os custos em milissegundos da `svg-animation`.

## Decisions

- **D1 — Sem `EPOCHSECONDS`, usar `date +%s`.** O bash do macOS é o 3.2. Com zero fixo, a idade do cache é sempre zero.
- **D2 — Não afirmar o padrão do Chromium headless.** Ele variou entre duas medições. Definir sempre é a regra que não
  depende disso.
- **D3 — `shadows="percentage"`.** Dá o mesmo resultado que o booleano, sem o aviso de sombra descontinuada.
- **D4 — Purpose editado direto na spec viva.** Não é requisito, e o delta não tem seção para ele.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Campos da status line | `claude-statusline` | already canonical |
| Animação de sprites | `sprite-animation` | already canonical |
| Sombras no R3F | `r3f-lighting` | already canonical |

## Risks / Trade-offs

- Os campos dependem da versão do Claude Code → cada um cita a versão mínima.
