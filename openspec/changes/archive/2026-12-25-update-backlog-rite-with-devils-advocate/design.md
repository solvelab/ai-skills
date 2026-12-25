## Context

O agente existe, foi medido em doze leituras e só responde quando chamado. Duas lacunas dele tocam o rito: a regra "a
promise is not proof" não abre exceção para trabalho em andamento, e o texto não diz que veredito dar a um comportamento
não provado (#453, *Known gaps*).

## Goals / Non-Goals

**Goals:**
- Uma chamada por momento (rascunho, plano, resultado), sem ninguém lembrar.
- Nenhuma pergunta some, e com nenhuma aberta o relatório gasta uma linha.

**Non-Goals:**
- Barrar o trabalho, trocar o `bug-hunter` ou trocar a aprovação da pessoa.

## Decisions

- **D1. Um protocolo, três chamadores.** O texto fica em `skills/execute-backlog/references/devils-advocate.md`. `backlog`,
  `execute-backlog` e a regra pessoal dizem só quando chamar, e apontam para ele. É o mesmo arranjo do `spec-rite.md`.
- **D2. Dentro dos passos que existem.** Passo 9 do `backlog`; passos 7 e 12 do `execute-backlog`. Um passo novo mudaria a
  numeração que as referências citam.
- **D3. Tamanho mínimo.** `execute-backlog`: nível `local` não chama. `backlog` não tem nível: não chama quando todos os itens
  da prévia são `XS`. Uma ideia dividida é uma chamada só, com a prévia inteira.
- **D4. O que vai.** O pedido nas palavras da pessoa, a entrega, o momento e o estado de fato: o que já rodou, com comando e
  saída, e, num plano, que nada rodou e em que passo cada prova sai. Não vai: por que as escolhas estão certas, a resposta a uma
  objeção esperada, o que o autor acha da entrega.
- **D5. Prova que ainda não pode existir.** No rascunho e no plano, uma pergunta que só cobra essa prova tem dois fins. O plano já
  diz qual checagem vai provar: respondida, citando a linha. Não diz: corrigida, pondo a checagem. Ela volta na chamada do
  resultado, onde a prova tem de existir.
- **D6. O veredito não decide nada.** O destino vem de cada pergunta e lacuna. Um comportamento pedido e sem prova no resultado é
  critério não provado, seja o veredito `holds` ou `holds-with-gaps`: segue o portão de critérios. A razão de um
  `does-not-hold` é mostrada junto com o que ficou aberto.
- **D7. Três fins.** `changed`: a entrega mudou e agora tem o que a pergunta disse que a resolveria. `answered`: evidência que se pode abrir. `open`: o resto, inclusive a dúvida.
  Uma lacuna é contada como pergunta, uma vez. Melhoria não é contada.
- **D8. Segunda rodada só para o que foi respondido.** O autor não fecha a própria pergunta: se alguma foi respondida em vez de
  corrigida, um agente novo recebe as respostas, e o que voltar `open` fica aberto. Novo porque o
  tempo de um agente retomado pode contar desde o primeiro envio (medido em transcripts locais). As de D5 não vão. Não há terceira.
- **D9. Aberta não para a execução por si.** Um achado que pertence e um critério sem prova continuam parando pelas regras deles. Vai com o plano ou com o relatório, e na pergunta do merge. Aprovar com ela à vista é aceitar.
- **D10. Linha fixa, em inglês**, como a `Roles:`: `Questioned (plan): 4 questions, 2 changed, 1 answered, 1 open, 48 s`, ou
  `Not questioned (plan): <reason>`. Uma linha que não muda de forma é o que se consegue contar depois.
- **D11. Tier `strong`.** É julgamento sobre uma entrega inteira. O modelo é o da prova; o esforço, `high`, não foi medido.
- **D12. Falha.** Agente ausente, erro ou resposta sem o contrato: segue o trabalho, sem repetir e sem substituto. A resposta
  `MISSING` é atendida uma vez.
- **D13. O registro é a própria linha.** O tempo vem do `duration_ms` que o harness entrega junto com a resposta do agente, somadas
  as rodadas. Sem esse número, a linha sai sem tempo: nunca estimado. No `execute-backlog` as linhas ficam no PR e no comentário
  da issue; a do `backlog` fica só na conversa.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Quando questionar uma entrega e o que fazer com cada pergunta | `execute-backlog` | `references/devils-advocate.md`; link a partir de `backlog` e da regra pessoal |
| Como questionar | agente `devils-advocate` | already canonical |
| Nível de verificação | `execute-backlog` | already canonical (`references/validation-matrix.md`) |
| Tier, modelo e esforço | `agent-delegation` | link |
| Destino de um achado | `execute-backlog` | already canonical (`references/execution-flow.md`) |

## Risks / Trade-offs

- Cada execução fica mais lenta → uma chamada por momento, nenhuma em `local`, e o tempo é medido.
- O autor pode mandar defesa disfarçada de fato → a regra diz o que não vai; nada mecânico confere.
- A linha do `backlog` não fica gravada no GitHub → os dez usos são contados pelas linhas do `execute-backlog`.

## Open Questions

- Quantas perguntas mudam a entrega em uso real. Só dez usos respondem; o critério 8 da issue espera por eles.
