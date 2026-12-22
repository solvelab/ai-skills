## 1. Evidence & Sources (MANDATORY)

- [x] E.1 Every local path this change relies on was OPENED and read, not recalled — recorded with
      the commit or timestamp it was read at

      Lidos em 2026-12-22 no commit `69fa4f3`: `scripts/validate-agents.py`, `scripts/selftest-validate-agents.py`,
      `scripts/validate-skills.py` (C4, C8, C10, C13 e `main`), `scripts/selftest-validate-skills.py`, `openspec/specs/agents-catalog/spec.md`,
      `openspec/specs/skills-authoring/spec.md` (limites do cabeçalho), `.github/workflows/ci.yml` (etapas de skills e de agentes),
      `research/strong-effort/results/to-judge.json` (fatia `agents-gate`) e
      `openspec/changes/archive/2026-09-07-harden-agent-validator-against-twelve/` (proposta, desenho e tarefas).
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      replay dos 27 arquivos de agents-gate, script de 69fa4f3 -> ('fail','pass'): 14, ('pass','fail'): 7, ('fail','crash'): 6   (esperado, obtido)
      replay dos 27 arquivos, ensaio das correções            -> ('fail','fail'): 20, ('pass','pass'): 7
      python3 -c "import yaml; print(yaml.__version__)" -> 6.0.3
      yaml.safe_load("k: 2024-13-45") -> ValueError: month must be in 1..12, not 13 ; isinstance YAMLError -> False
      yaml.safe_load("k: !!bool x") -> KeyError ; "k: !!timestamp x" -> AttributeError ; "k: !!int ''" -> IndexError
      python3 scripts/validate-skills.py, license: 2024-13-45 -> ValueError: month must be in 1..12, not 13
      o mesmo, com só C10 corrigida -> ValueError: month must be in 1..12, not 13   (vem de C13)
      validate-skills: âncora -> findings: 0 ; cabeçalho vazio -> findings: 0 ; " ## Usage" -> findings: 0 ; "## Usage ##" -> findings: 0
      commonmark 0.31.2 (npm), 40.000 corpos gerados, semente 432:
        hoje            -> 25301 iguais, 8907 recusados por engano, 5792 aceitos por engano
        só o título     -> 31466 iguais, 151 recusados por engano, 8383 aceitos por engano
        título e bloco  -> 40000 iguais   (padrão sobre o texto inteiro, trocado depois da revisão adversarial)
      o mesmo, semente 4322, gerador com listas:
        sem lista, 60.000 corpos: 69fa4f3 -> 39742 iguais ; padrão -> 60000 iguais ; versão final -> 60000 iguais
        com lista, 45.957 corpos: 69fa4f3 -> 30611 iguais ; padrão -> 41216 iguais ; versão final -> 45857 iguais
      name: 0x + 5000 F, script de 69fa4f3 -> ValueError: Exceeds the limit (4300 digits) for integer string conversion
      ensaio sobre os agentes publicados -> agents checked: 3   findings: 0
      ensaio com o self-test atual -> 54/55 cases passed   (o caso de D3, cuja mensagem muda de propósito)
      ```
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Uma lacuna, em `design.md` (*Open questions*): como o próprio harness lê um cabeçalho vazio.
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

      Pertencem e estão aqui: o bloco cercado (D5), a leitura de C13 (D7) e o `name` que não é texto (D9). Acompanhamentos, não feitos, os dois em
      `scripts/validate-skills.py`: o padrão de C8 deixa passar o título proibido com recuo ou com cerquilhas de fechamento (D6), e um
      `SKILL.md` que não é UTF-8 encerra a checagem.

## 2. Checagem dos agentes

- [ ] 2.1 Um valor que o leitor não monta vira achado A1, com o tipo e a mensagem
- [ ] 2.2 A âncora sem alias vira achado A1
- [ ] 2.3 O cabeçalho vazio seguido de campos no corpo é recusado
- [ ] 2.4 O título aceita 2 a 6 cerquilhas, recuo de até 3 espaços e fechamento; o bloco cercado segue o CommonMark
- [ ] 2.5 O cabeçalho do script e os comentários dizem o que passa a valer e o que fica de fora
- [ ] 2.6 Self-test: um caso por resposta, os dois lados de cada limite do título, e o arquivo ruim no meio de outros
- [ ] 2.7 Um `name` que não é texto é relatado pelo tipo, sem imprimir o valor

## 3. Checagem das skills

- [ ] 3.1 A mesma leitura em C10, com achado, e em C13, em silêncio
- [ ] 3.2 Self-test: a descrição inteira `2024-13-45` vira achado C10

## 4. Simulation & Field Proof (MANDATORY)

- [ ] S.1 The artifact was exercised through its real entry point; the command and a fragment of the
      observed output are recorded (or: this change touches no runtime artifact)
- [ ] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent
- [ ] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

## 5. Quality Gates (MANDATORY)

- [ ] Q.1 Frontmatter uniform on every touched SKILL.md: name == directory, folded description,
      metadata.author solvelab, semver metadata.version, category in the controlled set, license MIT,
      compatibility present
- [ ] Q.2 All touched skill content in English (catalog locale)
- [ ] Q.3 Description triggers testable: phrases a user would actually say route to this skill and
      do NOT collide with a sibling skill's triggers; "Do NOT use for" boundary present where overlap exists
- [ ] Q.4 No duplicated doctrine: every cross-cutting rule restated inline was replaced by a link to
      its canonical skill (see design.md Canonical Home table)
- [ ] Q.5 Every code example in a touched skill uses English identifiers, routes, keys and event
      names; a term kept in another language carries its reason inline (`code-locale`)

## 6. Validation & Closure (MANDATORY)

- [ ] V.1 `openspec validate update-agent-gate-reading --strict` green
- [ ] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
- [ ] V.3 README / docs updated where the change alters catalog composition or usage
- [ ] V.4 Once every task above is `[x]` and the pull request of this change is merged: tick this one and run
      `openspec archive update-agent-gate-reading --yes`, on its own branch and pull request. Until then it stays open, and is
      not a gap (`execute-backlog`)
