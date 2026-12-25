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

(depois das sessões)
