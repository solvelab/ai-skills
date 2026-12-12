# Change: Atualizar as skills de processo para os modelos e ferramentas de hoje

## Why

`backlog`, `execute-backlog`, `claude-statusline` e as regras pessoais descrevem modelos, versões e hábitos que mudaram
(issue #281):

- `backlog` e `execute-backlog` mandam abrir subagente Explore sempre. Em 87 sessões medidas do `/execute-backlog`, só 22
  abriram, e a `agent-delegation` condiciona a delegação a três testes. As duas regras se contradizem.
- A receita `gh project item-list` sem `--limit` devolve 30 itens. No board real, de 111, ela não acha a issue nova.
- O `gh` mínimo declarado é 2.40. `--jq` nos comandos de projeto entrou no 2.42, e `closedByPullRequestsReferences` no
  2.73.
- A status line usa preços antigos, e as regras pessoais citam Opus 4.8 e Haiku 4.5.

## What Changes

- As duas skills mandam ler direto e delegar só quando a leitura passa nos três testes da `agent-delegation`.
- A receita do board leva `--limit 1000`.
- O `gh` mínimo passa a 2.42 na `backlog` e a 2.73 na `execute-backlog` e no README.
- A tabela de preços da status line cobre os modelos atuais e registra a data da conferência.
- As regras pessoais citam Opus 5.5, Fable 5.2, Haiku 5.5 e Sonnet 5.5.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: entram os requisitos "Backlog skills delegate reading by the delegation tests" e "Process skills
  state facts that hold for current tools".

## Impact

- Skills afetadas: `backlog` (1.6.0 → 1.6.1), `execute-backlog` (1.11.0 → 1.11.1), `claude-statusline`
  (2.2.0 → 2.2.1). Composição do catálogo inalterada.
- Quem usa `gh` abaixo de 2.73 já tinha a `execute-backlog` falhando na busca de PRs; agora o requisito diz isso.
