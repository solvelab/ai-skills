## Context

Lido em 2026-12-19 no commit `2c19ee6`. `skills/execute-backlog/SKILL.md`: o passo 14 diz "A repository that runs no checks on pull
requests is named in the question."; o passo 15 lê `gh pr checks <pr>` com o comentário "0 passed; 8 pending; any other exit is not
clean, "no checks reported" included" e aceita só "reports no checks in a repository that runs none, which the question said before the
yes". O requisito "An execution ends at the merge" de `openspec/specs/skills-catalog/spec.md` diz o mesmo. O `ci.yml` deste catálogo
tem `pull_request:` sem filtro, então o catálogo não muda de comportamento com esta change.

Medido com `gh 2.96.0`: sem checks, `gh pr checks` imprime `no checks reported on the '<branch>' branch` no stderr e sai com 1
(solvelab/talk-to-me#4), o mesmo código de uma check que falhou (#389); `gh pr view --json files` devolve no máximo 100 arquivos
(100 dos 120 de solvelab/ai-skills#134, cujo `changedFiles` é 120).

Regras do GitHub lidas em docs.github.com (*Workflow syntax for GitHub Actions*), 2026-12-19: "You cannot use both the `paths` and
`paths-ignore` filters for the same event in a workflow."; "A matching negative pattern (prefixed with `!`) after a positive match will
exclude the path." e "A matching positive pattern after a negative match will include the path again."; "If at least one path matches a
pattern in the `paths` filter, the workflow runs."; "When all the path names match patterns in `paths-ignore`, the workflow will not
run."; "three-dot diffs for pull requests"; "If there are no files changed, the workflow will not run."; com check obrigatória pulada
pelo filtro, "checks associated with that workflow will remain in a "Pending" state".

## Goals / Non-Goals

**Goals:** a pergunta do passo 14 diz por que um pull request não tem checks; o passo 15 faz o merge do pull request que os filtros de
caminho pulam, no sim e com uma segunda leitura; qualquer outro "sem checks" continua não limpo.

**Non-Goals:** checks obrigatórias e rulesets do GitHub; merge de pull request que o run não abriu; outros códigos de saída de
`gh pr checks`; um avaliador de globs em script.

## Decisions

- **D1 — O modelo lê o filtro, em prosa.** O passo 14 diz o que ler e o que aceitar; nenhum script avalia os globs. O erro de leitura só
  faz merge sem teste se o GitHub também deixou de registrar um workflow que devia rodar, e a segunda leitura guarda.
  `lean: prosa -> script quando uma simulação ou execução real ler um filtro errado`.
- **D2 — O pull request de arquivamento não entra no caso do filtro.** A pergunta não leu o head dele; sem checks, ele é relatado como
  pendente. Nenhum repositório medido tem `openspec/` junto com um filtro que pule `openspec/**`.
  `lean: pendente -> estender quando aparecer o primeiro repositório assim`.
- **D3 — Arquivos por `gh pr view <pr> --json changedFiles,files`.** `files` para em 100; com `changedFiles` acima dos arquivos lidos,
  o caso é "not evaluated" e o pull request não é limpo. `lean: 100 -> paginar quando um pull request desses travar`.
- **D4 — Só `paths`/`paths-ignore` de `pull_request` são avaliados.** "Not evaluated", logo não limpo: workflow `pull_request_target`;
  `push` cujo filtro de branch inclui o branch do pull request; filtro `branches` ou `types` que deixa o pull request de fora; pull
  request que muda arquivo em `.github/workflows/`; pull request sem arquivo; leitura de workflow que falhou. Eventos que não rodam no
  pull request (`push` só para outros branches, `workflow_run`, `schedule`, `workflow_dispatch`) são ignorados: sem isso, o
  `release.yml` e o `push` de `main` do bisclip-local travariam o caso que a #405 quer resolver.
- **D5 — Segunda leitura 30 segundos depois da primeira, só no caso do filtro.** É a mesma espera da releitura do card; o caso "runs
  none" fica como hoje.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Quando o merge do passo 15 roda, e o que a pergunta do passo 14 nomeia | `execute-backlog` (`SKILL.md`, passos 14 e 15) | already canonical here |
| Onde roda a corrida completa quando o pipeline filtra caminhos | `execute-backlog` (`references/validation-matrix.md`, *One complete run before merge*) | sem mudança; só citada |
| Resumo do fluxo para quem instala | `docs/en/SETUP.md` | link do resumo ao comportamento do passo 15, uma linha |

## Risks / Trade-offs

- [A leitura à mão dos globs (`*` contra `**`, ordem dos `!`) discorda do GitHub] → a leitura só propõe a linha da pergunta; o estado real
  das checks é a verdade, e a segunda leitura guarda.
- [`exit 1` é o mesmo para "sem checks" e "check falhou"] → a regra se apoia na mensagem `no checks reported`, nunca só no código.
- [`files` para em 100] → D3, falha fechada.
- [Um pull request que muda `.github/workflows/` desliga a própria check] → D4, not evaluated.
- [CI externo, status de um app que não é o Actions, não aparece em `.github/workflows`] → risco que já existe no caso "runs none"; fica
  nomeado aqui, sem leitura nova.
- [Check obrigatória pulada pelo filtro] → o GitHub a deixa `Pending` e `mergeStateStatus` não fica limpo; o run não faz merge de qualquer
  jeito. Fora de escopo.
- [Pull request com conflito] → o GitHub não roda `pull_request`; `mergeable` já barra.

## Open questions

- Qual versão do arquivo do workflow um `pull_request` usa: a documentação diz que `GITHUB_SHA` é o merge commit
  (`refs/pull/N/merge`); que o arquivo do workflow vem dele é inferência, não citação. A leitura no branch base, mais "not evaluated"
  para pull request que muda `.github/workflows/`, deixa as duas versões iguais no caso aceito.
