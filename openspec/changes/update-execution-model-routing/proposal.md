# Change: O modelo de cada parte da execução vem da dificuldade dela

## Why

A regra de modelo e esforço existe em `agent-delegation`, mas só alcança subagentes de leitura. Em 7 sessões de
`/execute-backlog` medidas em 2026-12-12, 97% do custo ficou na conversa principal (issue #317). A medição completa, feita
nesta mudança, dá 62% no total e 95% na execução mediana (`research/execution-routing/results.md`). Implementar, testar e validar
acontecem ali, no modelo mais caro e com o contexto inteiro relido a cada chamada.

## What Changes

- `agent-delegation`: os degraus `light`, `standard` e `strong`, quando subir de degrau, e as condições em que a implementação
  pode ser escrita por um agente.
- `backlog`: a issue ganha a seção *Execution profile*, com o degrau de cada parte e o motivo.
- `execute-backlog`: com a distribuição ligada, o plano mostra parte, degrau, modelo, esforço e motivo; as partes vão para
  agentes com modelo e esforço explícitos; a conversa principal confere, escreve commit, board, issue e PR.
- Config do backlog: chave opcional `execution`, de degrau para modelo e esforço, com teto.
- A distribuição só liga onde há uma ligação escrita (a chave `execution` ou a regra pessoal do mantenedor). Sem ela, a execução
  segue como hoje, até 3 execuções reais mostrarem o resultado.
- `claude/global/personal-rules.md`: a ligação local. Sonnet implementa por padrão, Opus é o teto, Fable não implementa.
- `research/execution-routing/`: script de medição por modelo e por issue, protocolo e resultados.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: "Delegation and the artifact boundary have a canonical home", "Backlog item creation skill", "Backlog
  execution skill" e "Backlog skills delegate reading by the delegation tests".

## Impact

- Skills afetadas: `agent-delegation`, `backlog`, `execute-backlog`. Nenhuma entra, sai ou muda de nome.
- Quem não declara `execution` não muda.
- Os três agentes do catálogo não mudam: o `model` da chamada vence o `model: inherit` da definição.
