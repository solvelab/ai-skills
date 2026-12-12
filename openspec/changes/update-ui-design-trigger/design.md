## Context

Lido em 2026-12-12 no commit `386d752`. A descrição da v3.8.0 abria dizendo o que a skill é, e só depois quando usar.

## Goals / Non-Goals

**Goals:** a skill entra antes de a tela ser escrita.

**Non-Goals:** mudar o corpo da skill; forçar o carregamento com um hook.

## Decisions

- **D1 — Começar por "Load BEFORE".** O pedido de construir costuma nomear a funcionalidade, e não a aparência. A
  descrição diz que isso basta, mas o teste mostrou que só o texto não garante (E.3).
- **D2 — Manter todas as frases anteriores.** Elas dispararam 2 de 2.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Qualidade visual e de texto de uma tela | `ui-design` | already canonical |

## Risks / Trade-offs

- Disparo em mudança que não toca a tela → medido com uma landing page e uma correção só de API: nenhuma carregou a skill.
