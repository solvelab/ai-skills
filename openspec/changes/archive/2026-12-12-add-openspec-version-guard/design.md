## Context

`scripts/validate-rite.sh` foi lido no commit `0bb83a7` em 2026-12-12. Sem `openspec` no PATH ele usa
`npx @fission-ai/openspec@1.6.0`, que é o caminho do CI; com um no PATH, usa esse, qualquer que seja a versão.

## Goals / Non-Goals

**Goals:** o gate nunca reprova por causa da versão sem dizer isso; o comando destrutivo fica avisado onde se lê sobre ele.

**Non-Goals:** migrar o rito ou os specs para a 2.x; impedir que alguém rode `openspec update` à mão.

## Decisions

- **D1 — Aceitar a série 1.x inteira, não só a 1.6.0.** O comentário do script já decidiu que o binário local pode
  diferir do CI. A change só fecha a fronteira medida como destrutiva.
  Medido nesta árvore: 1.6.0 a 1.10.0 passam; a partir da 1.11.0 o `--strict` tem regras novas e reprova. Por isso uma
  falha sob outra 1.x diz qual versão o CI usa.
- **D2 — Versão ilegível também é recusada.** Um gate que não sabe com o que mede não deve aprovar.
- **D3 — Recusar em vez de cair no `npx` em silêncio.** A queda silenciosa validaria o repositório e deixaria a 2.x
  pronta para o `openspec update` seguinte.
- **D4 — O selftest da guarda entra em `validate-rite.sh --selftest`,** que o CI passa a chamar no lugar do script Python
  que ele já executava por baixo.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Ciclo de vida do OpenSpec e diferenças de versão | `openspec` | already canonical |

## Risks / Trade-offs

- A guarda não protege quem roda `openspec update` antes do gate → o aviso fica na skill e no README.
