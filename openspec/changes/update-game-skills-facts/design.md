## Context

Lido no commit `0bb83a7` em 2026-12-12, contra o AssettoServer nas tags `v0.0.54`, `v0.0.55-pre25` e `v0.0.55-pre28`, e
contra o repositório `citizenfx/fivem`.

## Goals / Non-Goals

**Goals:** nenhum exemplo contradiz a fonte do projeto que descreve.

**Non-Goals:** suportar versões novas do FXServer ou do AssettoServer.

## Decisions

- **D1 — O callback de NUI atravessa um evento de rede.** O cliente guarda o `cb` por id e o servidor responde com o
  mesmo id. Um prazo de 10 s responde à tela quando nada volta.
- **D2 — Status `0` entra na repetição, com o mesmo limite de 10 tentativas.** 4xx continua sendo resposta.
- **D3 — A proibição de injeção vira regra da casa, em vez de sumir.** O plugin de produção registrou uma falha sem
  causa conhecida. Apagar a regra perderia o registro; mantê-la como limite do host é falso.
- **D4 — O texto sobre `fast_lane` nomeia a versão.** A leitura da pasta do layout mudou em `v0.0.55-pre28`.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Repetição e fallback no FiveM | `fivem-fallback` | already canonical |
| Construções proibidas no plugin | `assettoserver-plugin` | already canonical; `bug-hunter` passa a linkar |
| Configuração do servidor | `assettoserver-ops` | already canonical |

## Risks / Trade-offs

- Repetir em status `0` pode multiplicar a espera quando o backend está fora → o limite de tentativas continua, e o
  texto da skill já trata o custo acumulado no boot.
- Um timeout pode ter sido processado pelo backend, e a repetição duplica a escrita → é o mesmo risco que a repetição
  em 5xx já tinha.
