## Context

`.releaserc.json` foi lido no commit `0bb83a7` em 2026-12-12. O analisador aplica as `releaseRules` próprias a cada
commit e só recorre às regras padrão quando nenhuma casa, por isso uma regra por tipo esconde o major.

## Goals / Non-Goals

**Goals:** incompatível gera major com ou sem emoji, com `!` ou com rodapé, em qualquer tipo.

**Non-Goals:** renumerar versões publicadas; atualizar semantic-release ou o preset.

## Decisions

- **D1 — Regra explícita em vez de remover as regras por tipo.** `docs: false`, `refactor: patch` e `skill: minor` são
  decisões do catálogo e continuam valendo para o que não é incompatível.
- **D2 — `breakingHeaderPattern` igual ao `headerPattern`, com `!` obrigatório.** Os dois precisam aceitar o mesmo
  prefixo; divergência entre eles é o defeito.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Tipo de commit e nível de release | `conventional-commit` | already canonical |

## Risks / Trade-offs

- A próxima mudança incompatível salta para a próxima major. É o efeito pedido.
