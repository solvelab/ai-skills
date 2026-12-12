## Context

Lido em 2026-12-12 no commit `0c0875f`. Os dois painéis do decision-hub (antes e depois do PR 30 de lá) foram
compilados e medidos com uma API simulada.

## Goals / Non-Goals

**Goals:** quem usa entende a tela sem ajuda, e isso é provado antes da entrega.

**Non-Goals:** biblioteca de componentes, tokens prontos, página de marketing e animação.

## Decisions

- **D1 — O caso real abre a skill.** A régua é a frase do dono, e não gosto.
- **D2 — Medir e entender são duas provas.** O painel rejeitado tinha 1 texto com contraste baixo; o aprovado, 3. Uma
  prova só deixaria passar um dos dois.
- **D3 — O trecho de medição mora em `floor.md`, como texto.** A issue pede uma skill sem scripts. O trecho tem 30
  linhas, sem dependência, e diz o que não enxerga.
- **D4 — Os padrões recusados ficam sem detector.** A maioria depende do contexto, e a skill diz que nenhum rascunho foi
  tentado.
- **D5 — Texto próprio.** As fontes Apache-2.0 só são citadas, para a `license: MIT` ser verdadeira.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Qualidade visual e de texto de uma tela | `ui-design` | new canonical home |
| Idioma dos identificadores | `code-locale` | link |
| Cliente de API | `react-api-client` | link |
| Animação | `svg-animation`, `sprite-animation` | link |

## Risks / Trade-offs

- Gosto virar regra → cada linha diz o defeito por trás dela, e os valores sem medição estão marcados.
- Disputa com o `frontend-design` da Anthropic → a descrição separa tela de trabalho de página de marketing.
