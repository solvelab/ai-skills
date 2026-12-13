## Context

Lido em 2026-12-13 no commit `809e3d7`. Hoje `agent-delegation` diz que todo commit e toda escrita para fora ficam com quem chama, e
o passo 9 do `execute-backlog` repete a regra. Ela mistura duas coisas: quem decide e quem digita.

O custo de um comando na conversa é quase todo releitura do contexto, e não o comando. Uma mensagem de operação custou US$ 0,10 em
média, e uma de despacho US$ 0,13.

## Goals / Non-Goals

**Goals:** tirar da conversa as idas e vindas de comandos, sem tirar dela a decisão nem a conferência.

**Non-Goals:** ligar a distribuição para quem não a configurou; trocar o modelo da conversa; lotes em paralelo.

## Decisions

- **D1 — O lote separa decidir de executar.** A conversa escreve a mensagem de commit, o corpo do PR e o comentário em arquivos, e o
  lote só os usa. Alternativa descartada: deixar o agente barato escrever o texto, que vai para outras pessoas.
- **D2 — O lote precisa valer mais que uma chamada.** Um comando, ou vários que cabem numa chamada com saída curta, custam menos na
  conversa que o despacho. O lote é para o que pede várias idas e vindas ou traz saída longa.
- **D3 — O agente para na primeira falha que não foi prevista.** Consertar é decisão, e decisão é da conversa.
- **D4 — Merge, deploy, migração e comando destrutivo nunca entram.** Pedem aprovação, e um modelo barato não deve tê-los à mão.
- **D5 — A conversa confere o estado final, não cada comando.** Uma leitura do estado (a PR, o quadro, o `git log`) basta, porque o
  relato do agente é uma afirmação, e não uma prova.
- **D6 — O lote é do degrau `light`, sem degrau novo.** Quem já ligou os degraus não mexe na configuração. A regra de que limite de
  confiança é `strong` fala de projetar ou escrever a mudança, e não de rodar um comando já decidido.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| O que é um lote, o degrau dele e o que nunca entra | `agent-delegation` | mora aqui, na seção nova |
| Quais etapas da issue viram lote | `execute-backlog` | fica aqui, com link para `agent-delegation` |
| Conferir pelo estado, e não pelo relato | `verify-before-claiming` | link |
| Nome de modelo por degrau | `claude/global/personal-rules.md` e `.github/backlog.yml` | ligação local |

## Risks / Trade-offs

- Modelo barato relata sucesso que não houve → a conversa lê o estado final.
- Lote pequeno demais custa mais que os comandos → D2. Mandar cada sequência, por menor que fosse, sairia 18% mais caro na
  estimativa; só as de três mensagens ou mais, 6% mais barato.
- A classificação por tipo de trabalho usa expressão regular sobre o comando → os números são aproximados e isso fica escrito.

## Open Questions

- Quanto o lote economiza numa execução inteira. Só a próxima execução real responde; nenhum texto promete economia.
