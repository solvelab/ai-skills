## Context

Lido em 2026-12-13 no commit `1204ee0`. A única regra sobre divisão está no passo de rascunho de `skills/backlog/SKILL.md`: três ou mais
issues ganham um pai, duas usam só a ligação de bloqueio. O critério para chegar a esse número não existe.

## Goals / Non-Goals

**Goals:** toda prévia responde "quantos itens e por quê"; uma ideia grande chega dividida sem a pessoa pedir; uma pequena continua inteira.

**Non-Goals:** mudar como a divisão é publicada; executar uma ideia dividida (#341); dividir issues que já existem.

## Decisions

- **D1 — O passo vem depois das perguntas e antes da triagem do rito.** Cada item leva o próprio veredito do rito, então o número de
  itens precisa existir antes dele. Os passos seguintes ganham um número a mais, e as referências a eles acompanham.
- **D2 — A unidade é o resultado, não a tarefa.** Um item é um resultado que uma pessoa consegue conferir. Dividir por camada ou por tipo
  de trabalho gera partes que ninguém confere sozinhas.
- **D3 — Uma parte não espera por outra que vem depois dela.** "Sem as outras", escrito ao pé da letra, proibiria toda sequência. O teste é
  poder ser mesclada e conferida com o que veio antes.
- **D4 — Em workspace, um item continua podendo tocar vários repositórios.** São as pontas do mesmo resultado, com um PR por repositório.
- **D5 — O limite de seis partes pede revisão e não recusa.** O número foi decidido na issue, não medido.
- **D6 — A regra curta fica no passo; critérios e exemplos, na referência.** A regra decide toda execução, inclusive a de um item só, e por
  isso não pode depender de abrir outro arquivo.
- **D7 — Ordem sem dependência vira prioridade.** Uma ligação de bloqueio falsa faria o `execute-backlog` parar um item que está livre.
- **D8 — A divisão pedida pela pessoa vale.** Se ela contraria o critério, a prévia diz em uma linha, e quem decide é ela.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Quando dividir, quando não dividir, em que ordem | `backlog` (`references/split-decision.md`) | mora aqui, novo |
| Como a divisão é publicada | `backlog` (passo de rascunho, *Parent item*) | já canônico, sem mudança |
| O que é um bloqueio | `backlog` (passo de rascunho) | já canônico; a referência aponta para ele |
| Dividir a execução em fatias por modelo | `agent-delegation` e `execute-backlog` | já canônico; a referência diz que fatia não é item |

## Risks / Trade-offs

- Issues pequenas demais → a regra de não dividir por camada, a de juntar parte que ninguém confere, e uma simulação com ideia pequena.
- Prévia mais longa → uma linha quando é um item só.
- Outro texto citar o número antigo de um passo → busca por "step N" antes do PR.

## Open Questions

Nenhuma.
