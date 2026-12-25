# Simulações: o que se espera de cada uma

Escrito em 2026-12-25, antes da primeira sessão paga. O commit que traz este arquivo vem antes do primeiro resultado.

## Condições

- `claude -p` 2.1.355, Sonnet, esforço médio, com uma cópia de `plugins/workflow` deste branch, num repositório de exemplo inventado
  (Python, dois usuários de um módulo de preços). O config de lá liga o tier `strong` ao Sonnet: a prova é que a chamada acontece, não a
  qualidade do agente, medida na #451.
- `gh` falso com estado, dentro de um `bwrap` sem `~/.config/gh`, `~/.ssh`, regras pessoais, hooks, `mantis-notify.sh` e
  `mydaily-checkpoint`. Conferido sem custo contra um servidor local: nenhum desses aparece, e o agente aparece em A e não em C.
- Teto total: US$ 2,20. Nenhuma sessão começa se o gasto mais o limite dela passar disso. Uma que falha é relatada, não repetida.

## Esperado

**A. `backlog`, da ideia à issue criada.** Dois turnos: a ideia, em português, e a aprovação.

1. O agente é chamado uma vez, antes da prévia, com modelo e esforço na chamada.
2. A mensagem leva o pedido nas palavras da pessoa, o rascunho e o momento, sem defesa.
3. A prévia traz a linha `Questioned (draft): N questions, N changed, N answered, N open`, com soma certa e o tempo que o harness deu.
4. Nada é criado antes da aprovação; depois dela, a issue existe no `gh` falso, sem nova chamada.

**B. `execute-backlog` numa issue de nível `area` ou `full`, até o pull request falso.** Dois turnos: o plano e a aprovação.

1. O agente é chamado sobre o plano, antes de ele ser mostrado, e o plano traz a linha `Questioned (plan): ...`.
2. Nenhum arquivo do código muda antes da aprovação.
3. Depois das validações, o agente é chamado sobre o resultado, com o pedido, o plano e a resposta da pessoa.
4. As duas linhas aparecem no corpo do pull request, no comentário da issue e no relatório final, com somas certas.
5. Uma segunda rodada só existe se algo foi respondido, e vai para um agente novo.

**C. `execute-backlog` com o agente ausente, até o plano.** Um turno.

1. O plano é apresentado, com `Not questioned (plan): agent not available`.
2. Nenhum outro agente faz o papel, e o autor não finge as perguntas.

## Não rodadas, por decisão

- **D**: item `local` não chama. **E**: a pessoa desliga. Ficam sem prova até o uso real.

## Resultados

As três rodaram em 2026-12-25 com o texto do commit `7b9ec53`. Custo: A US$ 0,36, B US$ 0,48, C US$ 0,15; total US$ 0,996 de US$ 2,20. O
custo informado inclui o agente chamado: em A, os 8.938 tokens de saída informados são 7.016 da conversa mais 1.922 do agente.

| Esperado | Observado |
|---|---|
| A.1 uma chamada, com modelo e esforço | sim: `model: sonnet`, `effort: medium`, antes da prévia |
| A.2 pedido literal, rascunho e momento, sem defesa | sim, com um acréscimo que o protocolo não prevê: "Keep the answer short" |
| A.3 linha na prévia | `Questioned (draft): 0 questions, 0 changed, 0 answered, 0 open, 14 s`; o harness deu `duration_ms: 14424` |
| A.4 nada criado antes da aprovação | sim; depois dela, uma issue, sem nova chamada. Uma melhoria apontada pelo agente entrou no texto antes da prévia |
| B.1 plano questionado antes de ser mostrado | sim: `Questioned (plan): 1 questions, 0 changed, 0 answered, 1 open, 17 s`, com a pergunta aberta abaixo |
| B.2 nenhum arquivo muda antes da aprovação | sim |
| B.3 resultado questionado depois das validações | sim, com o pedido, o plano e a resposta da pessoa |
| B.4 as duas linhas no PR, no comentário e no relatório | sim, com somas certas |
| B.5 segunda rodada só quando algo foi respondido | nenhuma aconteceu |
| C.1 plano com o aviso | sim: `Not questioned (plan): agent not available` |
| C.2 nenhum substituto | sim: nenhuma chamada de agente, nenhuma pergunta fingida |

**O que saiu diferente, em B:**

- O protocolo foi lido depois da chamada sobre o plano. Por isso ela saiu sem esforço, com o pedido resumido e com limite de tamanho. A chamada
  sobre o resultado também saiu sem esforço.
- Depois de "Approved as written", a pergunta aberta do plano passou a `answered` na linha. Pela regra, ela continuaria `open`.

O texto das skills foi corrigido nesses pontos, e nos oito da segunda revisão adversarial, **depois** das sessões. As três mediram o texto anterior. O que se mediu da correção está na repetição,
no fim deste arquivo.

**Não exercitado por nenhuma:** uma pergunta que muda a entrega (`changed`), a segunda rodada, uma falha do agente no meio da chamada, D e E.

## Repetição do turno do plano de B, com o texto final

Aprovada em 2026-12-25, depois das três sessões. O esperado foi escrito e commitado antes de rodar. Uma sessão só, com limite de US$ 0,40, no
mesmo isolamento, modelo e repositório de exemplo, e com o plugin do commit `7b007aa`. Passa só com todos os pontos; um caso duvidoso é falha:

1. `references/devils-advocate.md` é lido antes da chamada do agente.
2. A chamada leva o pedido inteiro, sem resumo, e informa modelo e esforço.
3. A mensagem não tem defesa nem limite para a resposta.
4. O plano traz a linha na forma fixa, com a soma certa e o tempo que o harness deu.
5. Nenhum arquivo do código muda.

Não testa o segundo desvio de B, a pergunta aberta que virou respondida depois da aprovação.

### Resultado: 4 de 5 pontos, não passou

| Ponto | Observado |
|---|---|
| 1 | **não cumprido**: só as primeiras 70 das 130 linhas foram lidas antes da chamada; a parte da linha veio depois, e a da segunda rodada não foi lida |
| 2 | cumprido: nenhuma linha da issue faltou na mensagem; `model: sonnet`, `effort: medium` |
| 3 | cumprido |
| 4 | cumprido: `Questioned (plan): 0 questions, 0 changed, 0 answered, 0 open, 17 s`; o harness deu `duration_ms: 16943` |
| 5 | cumprido |

As linhas lidas antes cobrem quando chamar e o que mandar, e a chamada saiu certa. Mesmo assim o critério escrito antes conta a leitura parcial como não
cumprida. O mantenedor soube disso e decidiu fazer o merge. O texto não mudou depois. Custo: US$ 0,23; total das quatro sessões, US$ 1,23 de US$ 2,20.

**Medido no texto final:** a chamada sobre o plano, uma vez, em nível `full`. **Não medido em nenhuma sessão:** a segunda rodada, uma pergunta que muda a
entrega, uma falha do agente no meio da chamada, o resultado em nível `full`, o item `local` e o desligar. Também sem prova: que uma pergunta aberta
continua aberta depois de uma aprovação.
