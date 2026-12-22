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
        com lista, 49.032 corpos: 69fa4f3 -> 33730 iguais ; padrão -> 44607 iguais ; versão final -> 48935 iguais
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

- [x] 2.1 Um valor que o leitor não monta vira achado A1, com o tipo e a mensagem
- [x] 2.2 A âncora sem alias vira achado A1
- [x] 2.3 O cabeçalho vazio seguido de campos no corpo é recusado
- [x] 2.4 O título aceita 2 a 6 cerquilhas, recuo de até 3 espaços e fechamento; o bloco cercado segue o CommonMark
- [x] 2.5 O cabeçalho do script e os comentários dizem o que passa a valer e o que fica de fora
- [x] 2.6 Self-test: um caso por resposta, os dois lados de cada limite do título, e o arquivo ruim no meio de outros
- [x] 2.7 Um `name` que não é texto é relatado pelo tipo, sem imprimir o valor

## 3. Checagem das skills

- [x] 3.1 A mesma leitura em C10, com achado, e em C13, em silêncio
- [x] 3.2 Self-test: a descrição inteira `2024-13-45` vira achado C10

## 4. Simulation & Field Proof (MANDATORY)

- [x] S.1 The artifact was exercised through its real entry point; the command and a fragment of the
      observed output are recorded (or: this change touches no runtime artifact)

      Os dois scripts, rodados como o pipeline roda, numa cópia do catálogo com uma skill e um agente com `2024-13-45`, uma skill com
      `## Usage` e um agente com cor desconhecida:

      ```
      python3 scripts/validate-skills.py -> skills checked: 41   findings: 2
        r3f-geometry [C10 frontmatter limits] a frontmatter value cannot be built by the YAML parser: ValueError: month must be in 1..12, not 13
        tdd [C8 meta section] `## Usage` — move its content to the description
      python3 scripts/validate-agents.py -> agents checked: 3   findings: 4
        grounding-researcher [A1 frontmatter] a value cannot be built by the YAML parser: ValueError: month must be in 1..12, not 13
        skill-auditor [A4 model/color] `color: taupe` is not one of [...]   (os outros dois são A7: a cópia gerada difere da fonte alterada)
      os mesmos arquivos com os scripts de 69fa4f3 -> ValueError: month must be in 1..12, not 13   (os dois)
      árvore real -> agents checked: 3   findings: 0 ; skills checked: 41   findings: 0
      ```

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Replay dos 27 arquivos da #418: 27/27 certos (20 recusados, 7 aceitos); em `69fa4f3`, 0/27. Self-test dos agentes: 120/120, dos quais 29
      títulos aceitos em silêncio e 23 recusados; os 52 conferem com o `commonmark 0.31.2`, fora o de uma cerquilha, a exceção escrita. Self-test
      das skills: 29/29. Desfazer ou deslocar cada pedaço da correção: 41/41 mudanças notadas por um caso.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      Três coisas saíram diferentes do ensaio. O padrão sobre o texto inteiro recusava um agente correto com um bloco cercado numa lista, e virou
      a função `renders_heading`; a revisão adversarial achou, não o self-test. A mesma revisão achou o `name` que encerrava a checagem dentro da
      mensagem, e a segunda, só sobre a correção, achou a linha `* * *` lida como lista. As três estão corrigidas e com caso. Continuam sem
      acompanhamento as formas nomeadas no cabeçalho do script.


## 5. Quality Gates (MANDATORY)

- [x] Q.1 Frontmatter uniform on every touched SKILL.md: name == directory, folded description,
      metadata.author solvelab, semver metadata.version, category in the controlled set, license MIT,
      compatibility present

      Nenhum `SKILL.md` muda: `python3 scripts/validate-skill-version.py` -> `0 skill(s) changed, 0 with content changes`.

- [x] Q.2 All touched skill content in English (catalog locale)

      Nenhum texto de skill muda. Os scripts e o delta estão em inglês; a proposta, o desenho e as tarefas, na língua do repositório.

- [x] Q.3 Description triggers testable: phrases a user would actually say route to this skill and
      do NOT collide with a sibling skill's triggers; "Do NOT use for" boundary present where overlap exists

      Nenhuma descrição muda.

- [x] Q.4 No duplicated doctrine: every cross-cutting rule restated inline was replaced by a link to
      its canonical skill (see design.md Canonical Home table)

      Nenhuma regra repetida; a tabela está em `design.md`.

- [x] Q.5 Every code example in a touched skill uses English identifiers, routes, keys and event
      names; a term kept in another language carries its reason inline (`code-locale`)

      Nenhum exemplo de skill muda. `check-identifier-locale.py --diff -` sobre o diff -> `findings: 0`.


## 6. Validation & Closure (MANDATORY)

- [x] V.1 `openspec validate update-agent-gate-reading --strict` green

      `openspec validate update-agent-gate-reading --strict` -> `Change 'update-agent-gate-reading' is valid`; `bash scripts/validate-rite.sh` -> `rite gate OK`.

- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers

      `npx -y skills add . --list` -> `Found 41 skills`; nenhuma entra, sai ou muda de nome.

- [x] V.3 README / docs updated where the change alters catalog composition or usage

      `docs/en/ARCHITECTURE.md` descreve o que a checagem olha, sem contagem, e continua certo. Nenhuma edição.

- [ ] V.4 Once every task above is `[x]` and the pull request of this change is merged: tick this one and run
      `openspec archive update-agent-gate-reading --yes`, on its own branch and pull request. Until then it stays open, and is
      not a gap (`execute-backlog`)
