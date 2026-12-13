## Context

Lido em 2026-12-13 no commit `44618ee`. A única menção a um pai na skill é a regra de não mexer nos checkboxes dele. `move-card.py` move o
card de uma issue qualquer, recusa pular coluna e voltar, e responde 0 quando o card já está na coluna pedida.

## Goals / Non-Goals

**Goals:** a pessoa dá o número do pai, e o trabalho segue do ponto certo, uma parte por execução, até o conjunto terminar.

**Non-Goals:** decidir como uma ideia é dividida; executar várias partes juntas; fazer merge; fechar uma issue por comando.

## Decisions

- **D1 — Uma consulta, sem script novo.** Uma leitura GraphQL traz partes, estado, bloqueios, prioridade, coluna e pull requests. A escolha
  é uma regra curta, escrita na skill. Alternativa descartada: um script, que repetiria uma regra de três linhas.
- **D2 — A próxima parte é a primeira aberta, sem bloqueio aberto e que ninguém começou.** Por prioridade, depois pela ordem no pai. A issue
  pedia só "aberta e sem bloqueio". Num pai real lido hoje, a primeira parte nessa condição já estava em In progress em outra sessão: propor
  essa parte duplicaria o trabalho. Parte em andamento é mostrada como tal, e retomar é escolha da pessoa.
- **D3 — O card do pai anda junto com o da parte**, nos mesmos dois momentos, e só quando está atrás dela. Pedir Ready a um card que já está em
  In progress seria uma recusa, e uma recusa para a execução.
- **D4 — O pai fecha pelo pull request da última parte, nunca por comando.** Exige as outras partes fechadas e todos os critérios do pai
  provados. Um critério sem prova mantém o pai aberto e vai para o relatório.
- **D5 — Todas as partes fechadas e o pai aberto é um caso próprio.** Acontece quando as duas últimas partes correm juntas ou quando a última
  não teve pull request, como no #343. Não há parte a executar: a skill confere os critérios e entrega à pessoa o comando que fecha.
- **D6 — Item grande demais para depois da análise e antes do plano.** Dividir devolve ao `backlog`, com a issue atual como pai das partes. O
  card não volta de coluna sozinho.

- **D7 — O que a conta não enxerga conta contra o fechamento.** O GitHub tira das listas a parte e o bloqueio que a conta não pode ver, e só o
  resumo os conta. Conferido num conjunto público: 9 partes na lista, 46 no resumo. Com parte oculta, nenhuma é a última.
- **D8 — O que o pull request fecha é lido do GitHub, em toda parte.** O GitHub ignora a negação: um pull request que dizia "does not close #62"
  fechou a 62. A intenção escrita no texto não basta.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Escolher a próxima parte, card do pai, fechamento do conjunto | `execute-backlog` (`references/split-sets.md`) | regra nova, num arquivo próprio: só é lido quando há pai ou partes |
| Quem marca os critérios do pai | `execute-backlog` (`references/acceptance-tracking.md`) | exceção à regra que já mora ali |
| Quando um item vira vários | `backlog` (`references/split-decision.md`) | já é a casa; só link |

## Risks / Trade-offs

- [Fechar o pai por engano esconde trabalho] → todas as outras partes fechadas e cada critério provado.
- [O GitHub reage sozinho ao fechamento da última parte] → medido em 2026-12-13: não reage. O pai continuou aberto e o card dele não saiu do
  lugar. A documentação não diz nada sobre isso.
- [Uma parte nova aparece durante a última execução] → o conjunto é lido de novo logo antes do texto do pull request.
- [O pai tem partes em outro repositório] → `Closes` entre repositórios não é usado pela skill; o comando de fechar vai no relatório.
