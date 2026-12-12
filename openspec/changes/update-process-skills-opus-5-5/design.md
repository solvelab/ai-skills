## Context

Lido no commit `0bb83a7` em 2026-12-12. Os requisitos "Backlog item creation skill" e "Backlog execution skill" não
contratam o Explore, então não mudam.

## Goals / Non-Goals

**Goals:** as skills de processo descrevem o que o modelo deve fazer e as ferramentas que existem hoje.

**Non-Goals:** mudar esforço ou modelo na configuração pessoal; as outras correções da `claude-statusline`.

## Decisions

- **D1 — Linkar os três testes, não repeti-los.** O lar deles é a `agent-delegation`.
- **D2 — Cada skill declara o seu mínimo.** A `backlog` não usa o campo que exige o 2.73. O README cobre as duas, então
  declara o maior.
- **D3 — O nome mais específico vem primeiro na tabela de preços.** "Opus 5.5" também contém "Opus 5".
- **D4 — A tabela continua decidindo só a proporção.** O total é o que o Claude Code informa; um preço velho desloca a
  divisão entre entrada e saída, e não o total.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Quando delegar | `agent-delegation` | link |
| Preço dos modelos | skill `claude-api` do Claude Code | already canonical; espelho com data na status line |
| Receita do board | `backlog` | already canonical |

## Risks / Trade-offs

- Preço de modelo muda de novo → a skill registra a data da conferência.
- Um board com mais de 1.000 itens volta a perder cards → o `move-card.py` resolve o card pela issue e não usa essa
  lista.
