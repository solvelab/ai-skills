## Context

Lido no commit `fbe7acb` em 2026-12-12. O backend da prova é o próprio código publicado em
`skills/python-rest-api/references/fastapi-envelope.md`, extraído do arquivo, e não uma imitação.

## Goals / Non-Goals

**Goals:** cliente e API gerados pelas duas skills conversam sem ajuste; cada exemplo tocado faz o que o texto diz.

**Non-Goals:** trocar axios ou zustand; escrever o adaptador de tempo real; conferir o template Helm real.

## Decisions

- **D1 — O cliente se adapta ao envelope, não o contrário.** O backend já publica `details`, e o formato vem do
  pydantic. O cliente converte para `{ campo: mensagem }`, que é o que um formulário usa.
- **D2 — Módulos completos no lugar de trechos.** O modelo preenche o que o trecho omite, e é aí que o erro entra.
- **D3 — A nova tentativa leva o token renovado e o interceptor não o troca.** Se a loja ainda não guardou o token
  novo, injetar o dela mandaria o vencido de novo.
- **D4 — Cancelamento tem código próprio.** Como `NETWORK`, sair da tela mostraria "sem conexão".
- **D5 — A coluna do índice é o "por" da frase.** "Uma sessão aberta por jogador" é índice em `player_id`. Com
  `session_id` junto, o jogador abre duas.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Envelope e códigos | `python-rest-api` | already canonical; `react-api-client` aponta para lá |
| Cliente tipado | `react-api-client` | already canonical |
| Limitar números remotos | `backend-resilience` | already canonical |

## Risks / Trade-offs

- A referência do cliente cresce → só entra o que foi compilado e executado.
- O template Helm real não está nesta máquina → a skill já manda ler a cópia local antes.
