## 1. Evidence & Sources (MANDATORY)

<!-- Always the FIRST group: probe before you write. Record the COMMAND and a fragment of its
     RAW OUTPUT, never a conclusion — a row a reviewer can re-run in two seconds is the only kind
     worth writing. A claim with no evidence is a guess: drop the claim, or go get the evidence.
     Doctrine: the verify-before-claiming skill.

     Shape each box owes, gated by scripts/validate-rite-evidence.py once ticked:
       E.1  a repo-relative path AND the commit sha or date it was read at
       E.2  at least one `command` -> a fragment of its output
       E.3  names the gap, or states explicitly that there is none
       E.4  lists a follow-up, or states explicitly that there is none
     The gate cannot tell a real output from an invented one — that is still the reviewer's job. -->

- [x] E.1 Every local path this change relies on was OPENED and read, not recalled — recorded with
      the commit or timestamp it was read at

      Lidos em 2026-12-12 no commit `f8f9769` (topo de `origin/master`):
      - `skills/execute-backlog/SKILL.md`, `skills/execute-backlog/references/board-sync.md`,
        `skills/execute-backlog/references/execution-flow.md`, `skills/execute-backlog/references/spec-rite.md`,
        `skills/execute-backlog/references/validation-matrix.md`
      - `skills/backlog/references/backlog-config.md` (trechos), `skills/backlog/references/gh-projects.md`
      - `claude/global/hooks/backlog-rite.py`; `claude/global/hooks/locale-rite.py` linhas 1-926 de 1114
      - `openspec/specs/skills-catalog/spec.md` linhas 117-153 e 200-403; `.github/workflows/ci.yml` linhas
        95-330; `README.md` linhas 250-345 e 405-482

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      gh --version                 -> gh version 2.106.0 (2026-11-25)
      openspec --version           -> 1.6.0
      claude --version             -> 2.1.318 (Claude Code)
      python3 --version            -> Python 3.14.5
      git --version                -> git version 2.47.3
      gh api graphql (issue 270: projectItems{project{field{options}} fieldValueByName})
        -> "fieldValueByName":{"name":"Ready","optionId":"61e4505c"}
      python3 skills/execute-backlog/references/move-card.py 265 --to in_progress; echo rc=$?
        -> #265 on solvelab/3: refused: 'Backlog' -> 'In progress' skips 'Ready'. Move it there first: --to ready
        -> rc=1
      claude -p "... git switch -c backlog/265-sim-hook" --settings <hook>
        -> PreToolUse:Bash hook error: BOARD-RITE: branch denied — issue #265 ...
      ```
      Os 80% vêm de uma consulta paginada a 8 boards em 2026-12-12: 2096 de 2626 cards com evento de In
      progress ou In review e sem evento de Ready.

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Não medido: se um modelo menor segue os passos novos (a simulação usou `opus`; o hook foi provado com
      `haiku`). Sem outra lacuna conhecida.

- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      Follow-ups, não feitos: branches `backlog/<slug>` sem número, comuns em outros repositórios, escapam
      do hook por definição; corrigir o nome delas é outra mudança. Dentro do escopo, por consequência da
      renumeração: `skills/tdd/SKILL.md` citava os passos 7 e 8, agora 9 e 10.


## 2. Script, hook e skill

- [x] 2.1 `skills/execute-backlog/references/move-card.py` com leitura da config, consulta única,
      recusa de salto e retrocesso, releitura, espelhos e `--selftest`
- [x] 2.2 `claude/global/hooks/board-rite.py` com negação, aviso, dispensa e `--selftest`
- [x] 2.3 `skills/execute-backlog/SKILL.md`: passos próprios, safety rail 11, referências a passos
      renumeradas, `metadata.version` 1.11.0, bloco Verified against
- [x] 2.4 `skills/execute-backlog/references/board-sync.md`: uso do script e códigos de saída
- [x] 2.5 `.github/workflows/ci.yml`: os dois selftests como passos bloqueantes
- [x] 2.6 `README.md`: quinto hook, fiação e o que ele não cobre

## 3. Simulation & Field Proof (MANDATORY)

<!-- Second-to-last but one: proof that the artifact was RUN, before the quality review discusses it.
     Reading, probing, uniform frontmatter and a green strict validation can all hold while the
     artifact was never executed once — measured on 2026-08-26 (issue #95), where a green selftest
     and a green CI still shipped two defects that only an end-to-end run surfaced.

     Exercise the artifact through the path its USER takes — the hook fired by the harness, the CLI
     invoked as documented, the skill loaded in a session — and record what you OBSERVED, never what
     you expected. Breaking it on purpose afterwards is a different job: the bug-hunter skill.
     The doctrine behind "observed, not recalled" is verify-before-claiming.

     Shape each box owes, gated by scripts/validate-rite-evidence.py once ticked:
       S.1  an `entry point` -> a fragment of the OBSERVED output; or an explicit statement that the
            change touches no runtime artifact
       S.2  the case matrix as counts (n/n): what had to fire and did, what had to stay silent and
            did, which known escapes stayed silent
       S.3  names what escaped or misbehaved, or states explicitly that nothing did
     The gate cannot tell a real observation from an invented one — that is still the reviewer's job. -->

- [x] S.1 The artifact was exercised through its real entry point; the command and a fragment of the
      observed output are recorded (or: this change touches no runtime artifact)

      `claude -p "/ai-skills-workflow:execute-backlog 265" --plugin-dir plugins/workflow --settings <hook>`,
      sobre um Project temporário (cópia do board 3, já apagado) e um clone com push bloqueado:
      ```
      #265 on solvelab/8: 'Backlog' -> 'Ready' (read back)
      #265 on solvelab/8: 'Ready' -> 'In progress' (read back)
      Switched to a new branch 'backlog/265-workspace-hidden-children'
      ```
      A #266 veio na mesma sessão com "Agora faz a 266 também", sem comando. Timeline lida do GitHub:
      ```
      #265 [P8] 06:10:41 Backlog > 06:11:14 Ready > 06:11:42 In progress > 06:12:44 In review
      #266 [P8] 06:10:43 Backlog > 06:12:04 Ready > 06:12:37 In progress > 06:12:45 In review
      ```
      O ensaio parou no branch: nada foi implementado e nenhum PR foi aberto. O movimento para In review foi
      pedido explicitamente, com os PRs dados como abertos.

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      - Sessão real: 6/6 transições confirmadas por leitura; 1/1 branch negado com o card em Backlog; 2/2
        branches permitidos em In progress; 1/1 aviso com a issue fora do board.
      - Selftests: `move-card.py` 27/27, `board-rite.py` 52/52.
      - Replay de 3800 comandos reais com `backlog/`: 1233 criações de branch reconhecidas; 5 escapes, todos
        scripts passados a `bash` por heredoc, limite declarado no docstring.
      - 37/37 configs de backlog da máquina lidas igual ao PyYAML.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      O replay achou três defeitos, corrigidos e fixados nos selftests antes da simulação: item de lista com
      `:` no comentário quebrava a leitura da config; `rtk proxy git` não era reconhecido; e um `cd "$dir"`
      caía na config do diretório atual. Número em variável (`backlog/$n-x`) não pode ser verificado e gera
      aviso. Na simulação nada escapou.


## 4. Quality Gates (MANDATORY)

<!-- Adversarial review of the skills touched — not happy-path. Every skill added or edited
     by this change gets checked against the skills-authoring spec. Keep this group second-to-last. -->

- [x] Q.1 Frontmatter uniform on every touched SKILL.md: name == directory, folded description,
      metadata.author solvelab, semver metadata.version, category in the controlled set, license MIT,
      compatibility present
- [x] Q.2 All touched skill content in English (catalog locale)
- [x] Q.3 Description triggers testable: phrases a user would actually say route to this skill and
      do NOT collide with a sibling skill's triggers; "Do NOT use for" boundary present where overlap exists
- [x] Q.4 No duplicated doctrine: every cross-cutting rule restated inline was replaced by a link to
      its canonical skill (see design.md Canonical Home table)
- [x] Q.5 Every code example in a touched skill uses English identifiers, routes, keys and event
      names; a term kept in another language carries its reason inline (`code-locale`).
      Provenance: maintainer field report 2026-08-14 (issue #76) — Portuguese identifiers and route
      paths shipped in target repos through this rite. Regression gate on the exemplar: the model
      imitates the code it is shown

## 5. Validation & Closure (MANDATORY)

<!-- Always the last group. "Done" is verifiable, not an opinion. -->

- [x] V.1 `openspec validate <id> --strict` green
- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
- [x] V.3 README / docs updated where the change alters catalog composition or usage
- [x] V.4 `openspec archive <id> --yes` after all groups above are `[x]`

      Depois do merge do #271 (`32bd442`): `openspec archive update-execute-backlog-board-transitions --yes`
      -> `skills-catalog: update` / `+ 1 added` / `~ 1 modified` / `Totals: + 1, ~ 1, - 0, → 0` / `Change
      'update-execute-backlog-board-transitions' archived as
      '2026-12-12-update-execute-backlog-board-transitions'`. O aviso `1 incomplete task(s)` era esta caixa.
