## Context

Lido em 2026-12-12 no commit `4385aec`. Git instalado: 2.47.3.

## Goals / Non-Goals

**Goals:** medir sem gravar nada no repositório medido; nenhum lock sobra quando o git é morto.

**Non-Goals:** remover lock órfão que já existe, porque ele pode ser de um git vivo; pular diretórios ocultos (#265).

## Decisions

- **D1 — `diff.autoRefreshIndex=false`, não cópia do índice nem troca por `git status`.** A issue propunha as duas. A
  opção do próprio git desliga a regravação, é uma linha em `GIT_PIN`, e a saída do diff é a mesma. A cópia custaria uma
  leitura e uma escrita do índice por repositório em todo Stop.
- **D2 — `GIT_OPTIONAL_LOCKS=0` na status line.** É a variável do git para comando de fundo. Ela vale para `git status` e
  não para `git diff`, e por isso não serve no Stop gate.
- **D3 — O teste usa um filtro `clean` que trava só quando vê o `index.lock`.** Assim o git morre segurando o lock, no
  ponto exato, sem depender de sorte com o tempo.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Medição no fim do turno | capability `skills-catalog`, requisito do Stop gate | already canonical |
| Status line | `claude-statusline` | already canonical |

## Risks / Trade-offs

- Sem regravar o índice, um arquivo com stat sujo é relido a cada Stop → custo medido no workspace do mantis, no PR.
