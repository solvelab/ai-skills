## Context

Lido e executado em 2026-12-22 no commit `29c1e7b`. As saídas estão em `tasks.md`, E.2.

## Goals / Non-Goals

**Goals:** cada referência faz o que o `SKILL.md` dela pede, e onde os dois discordavam a execução decidiu o lado.

**Non-Goals:** o código do cliente HTTP de `fivem-fallback`; o template do chart; exemplos novos.

## Decisions

- **D1 — O plugin não tem framework padrão (decisão do mantenedor).** Um padrão mais novo que o host publica com sucesso uma DLL que o host não
  foi feito para carregar: com `net11.0` no csproj e host `net9.0`, `dotnet publish` saiu com 0. A trava entra no alvo que já existe, antes do
  restore, então vale para restore, build e publish. O SDK sozinho já falha (`NETSDK1013`), mas a mensagem não diz o que fazer.
- **D2 — A mensagem cita o restore.** `dotnet publish -p:TargetFramework=...` sem restore separado também cai na trava, porque o restore
  implícito não recebe a propriedade. Uma mensagem que só dissesse "passe a propriedade" enganaria quem acabou de passar.
- **D3 — O validador do servidor é descrito pelo que ele faz hoje.** Rodado com onze configurações: recusa `MAX_CLIENTS` para mais e para menos,
  `MODEL` ou `SKIN` fora do disco e tráfego ligado sem nenhuma vaga de IA; aceita índice com buraco ou repetido, `MODEL` fora de `CARS` e
  bloco de tráfego sem flag. A frase lista os dois grupos.
- **D4 — `ports` segue o workload, e `protocol` só aparece onde é lido.** Lista com `protocol` em `daemonset` e `statefulset`; objeto único, sem
  `protocol`, em `deployment` e `cronjob`. Pôr `protocol: TCP` no objeto, como a auditoria propôs, emitiria um campo que o chart ignora, que
  é o que a skill proíbe. Uma origem que não cabe (mais de uma porta, ou UDP, num Deployment) é relatada.
- **D5 — O exemplo 2 ganha `fixedNameImage: true`.** Sem ele o template monta `<image><name>:<version>` e a imagem sai
  `your-registry/your-app:1.0.0your-app:1.0.0`.
- **D6 — `details` do começo ao fim.** O parâmetro das exceções também muda de `data` para `details`; trocar só no handler deixaria
  dois nomes para a mesma coisa, que é como o defeito nasceu. O valor passa por `jsonable_encoder`: com um `Decimal`, o erro 400 virava 500.
- **D7 — 422 e 400 para corpo aninhado.** 422 quando o endpoint recusa o corpo; 400 quando o corpo é aceito e a recursão estoura depois, ou
  quando o próprio parser desiste. O critério da skill é "nunca 500", e os dois cumprem.
- **D8 — O callback do NUI responde `received`, não `ok`.** `ok` é a chave do resultado em `fivem-fallback`; o mesmo nome antes de a ação
  começar diz sucesso. O caminho do resultado é o daquela skill, por link.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Callback do NUI avisa a falha | `fivem-fallback` | já é a casa; `fivem-nui-react` passa a apontar para ela |
| Catálogo de eventos e ordem de boot | `fivem-lua` | já é a casa |
| Envelope e códigos de erro | `python-rest-api` | já é a casa |
| Campo fora do template é relatado | `helm-migration` | já é a casa; a regra geral é `verify-before-claiming`, já ligada |
| Vagas e `MAX_CLIENTS` | `assettoserver-ops` | já é a casa |
| Framework do plugin | `assettoserver-plugin` | já é a casa |

## Risks / Trade-offs

- **O csproj não abre sozinho numa IDE sem a propriedade.** → É a decisão tomada: falhar com mensagem em vez de adivinhar.
- **Quem copiou as exceções usa `data=`.** → Uma chamada antiga falha com `TypeError` ao trocar a referência, visível no primeiro teste.
- **O template do chart muda.** → O texto diz a data e o commit do template, e a cópia local continua mandando.
