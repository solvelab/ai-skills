## Context

Lido no commit `0bb83a7` em 2026-12-12. Os blocos `tsx` foram extraídos, completados com os imports e nomes que omitem,
verificados com TypeScript 7.0.2 e montados no Chrome.

## Goals / Non-Goals

**Goals:** os exemplos funcionam nas versões declaradas, e as skills afirmam só o que foi verificado.

**Non-Goals:** checagem no CI (issue #279); `sprite-animation`, `react-api-client` e `fivem-nui-react`.

## Decisions

- **D1 — Corrigir a afirmação, e não completar os imports de todos os blocos.** É o escopo da issue. 105 blocos
  continuam sem algum import ou nome vizinho, e o texto agora diz isso.
- **D2 — As três skills fora do grupo `r3f-*` ficam fora.** São fatos independentes, e incluí-las misturaria dois
  assuntos no mesmo PR.
- **D3 — A exceção do `@react-spring/three` é declarada, não contornada.** A mola de vetor em `position` anima certo e
  falha só no tipo. O texto mostra a conversão para projetos estritos.
- **D4 — A versão verificada sobe.** A correção foi executada nas versões atuais; manter as antigas no texto afirmaria
  uma verificação que não é a deste PR.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Blocos completos ou marcados | capability `skills-authoring` | already canonical; a checagem é a issue #279 |
| Doutrina de cada tema R3F | a própria skill `r3f-*` | already canonical |

## Risks / Trade-offs

- O Chrome do teste desenha por software → prova que monta, não prova desempenho.
- O requisito "Code blocks compile or are marked" segue descumprido nos 105 blocos → registrado no PR; a issue #279
  decide como fechar.
