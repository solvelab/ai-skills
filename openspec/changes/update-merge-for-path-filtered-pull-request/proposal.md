# Change: O execute-backlog faz o merge de um pull request que os filtros de caminho deixam sem checks

## Why

O passo 15 do `execute-backlog` conta como limpo só `gh pr checks` com saída 0; a única exceção é um repositório que não roda checks
em pull request, dito na pergunta antes do sim. O `solvelab/bisclip-local` roda checks em pull request, mas desde a sua #249 o
`tests.yml` só roda quando o pull request muda algo fora de `docs/**` e `**/*.md` (com `CHANGELOG.md` de volta), e o
`image-security.yml` só para Dockerfiles, lockfiles e manifests. Um pull request só de documentação fica sem nenhuma check, o repositório
não é um que "não roda nenhuma", e o passo 15 o relata como não limpo e nunca faz o merge, mesmo depois do "review and merge" (#405).

Tratar todo "sem checks" como limpo seria errado: a mesma resposta aparece logo depois de um push, antes de os workflows registrarem as
runs, e com o Actions desligado ou um workflow quebrado. `gh pr checks` sai com 1 tanto sem checks quanto com uma check que falhou
(#389): só a mensagem `no checks reported` separa os dois.

## What Changes

- Passo 14: um pull request cujo `gh pr checks` imprime `no checks reported` é nomeado na pergunta com o motivo, lido dos workflows
  do branch base contra os arquivos do pull request. Dois motivos são aceitos: o repositório não roda workflow em pull request, ou os
  `paths`/`paths-ignore` de todo workflow `pull_request` deixam de fora todos os arquivos. Qualquer outro caso é dito "not evaluated", e a
  pergunta diz que o merge vai esperar.
- Passo 15: `no checks reported` conta como limpo quando a pergunta disse o motivo para o mesmo `headRefOid`; no caso do filtro, uma
  segunda leitura 30 segundos depois ainda tem de imprimir o mesmo. O pull request de arquivamento não entra no caso do filtro.
- Cabeçalho *Verified against*: a medição de `gh pr checks` sem checks e do limite de 100 arquivos de `gh pr view --json files`.
- `docs/en/SETUP.md`: o resumo do `execute-backlog` deixa de dizer que o merge exige checks verdes sem exceção.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: requisito "An execution ends at the merge" — a pergunta nomeia o pull request sem checks e o motivo, e o pull
  request que os filtros de caminho pulam pode ser mergeado no sim, com uma segunda leitura.

## Impact

- Skill `execute-backlog`: `SKILL.md` (passos 14 e 15, cabeçalho de verificação, versão 1.23.0 para 1.23.1), mais as cópias geradas por
  `generate.sh` (`claude/skills/`, `plugins/workflow/skills/`, `cursor/rules/`).
- `docs/en/SETUP.md`, linha do `execute-backlog`.
- Nenhuma skill entra, sai ou muda de nome. Um repositório que não roda checks em pull request continua como hoje.
