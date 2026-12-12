## Context

Lido em 2026-12-12 no commit `a6e244e`. Os consumidores baixam o script para `.rite/` e o chamam da raiz.

## Goals / Non-Goals

**Goals:** a resposta é sempre sobre o repositório de quem chama.

**Non-Goals:** as regras S1 a S3 e a leitura do corpo do PR.

## Decisions

- **D1 — `git rev-parse --show-toplevel` a partir do diretório atual.** É como o git e o `openspec` decidem, e nas duas
  chamadas que já existem dá a mesma raiz de antes.
- **D2 — `argparse` no lugar de procurar texto em `sys.argv`.** Uma opção escrita errada passa a ser erro, e não uma
  conferência do repositório errado.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Gate de spec rite | capability `skills-catalog` | already canonical |

## Risks / Trade-offs

- Quem chamava o script de fora do repositório e contava com a raiz dele agora recebe erro → a opção `--root` cobre.
