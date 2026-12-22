## 1. Evidence & Sources (MANDATORY)

- [x] E.1 Every local path this change relies on was OPENED and read, not recalled — recorded with
      the commit or timestamp it was read at

      Lidos em 2026-12-22 no commit `1ca8bab`: `scripts/validate-skills.py`, `scripts/selftest-validate-skills.py`,
      `scripts/validate-agents.py`, `skills/code-locale/references/check-identifier-locale.py` (argumentos e leitura dos blocos),
      `openspec/specs/skills-authoring/spec.md`, `openspec/specs/agents-catalog/spec.md`, `docs/en/ARCHITECTURE.md` (parágrafo das checagens),
      `.github/workflows/ci.yml` e `openspec/changes/archive/2026-12-22-update-agent-gate-reading/`.
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      python3 scripts/validate-skills.py, uma cópia por linha, no fim de um SKILL.md:
        "## Usage" -> findings: 1 (C8) ; " ## Usage", "   ## Usage", "## Usage ##", "##\tUsage", "##  Usage" -> findings: 0
        "    ## Usage" -> findings: 0 ; "## Usage##" -> findings: 0 ; "### Usage" -> findings: 0
        "## Usage" dentro de bloco cercado, ou de comentário HTML -> findings: 1 (C8)
        byte 0xE7 -> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xe7 in position 14398: unexpected end of data
        pasta references/x.md -> IsADirectoryError ; link quebrado references/y.md -> FileNotFoundError
      check-identifier-locale.py --markdown-fences skills, com `def criar_pedido` numa skill -> findings: 2
        o mesmo, com o byte 0xE7 em outra skill -> UnicodeDecodeError, rc=1
      ensaio, byte ruim em duas skills, "## Usage" em outra e `criar_pedido` em outra:
        com C9 como hoje  -> findings: 3   (criar_pedido não aparece)
        com C9 corrigida  -> os dois arquivos, C8 e C9 `criar_pedido` [pt-verb: 'criar']
      ensaio sobre as skills publicadas -> skills checked: 41   findings: 0 ; self-test atual -> 29/29
      commonmark 0.31.2 (npm), 20.000 textos gerados, semente 443, 3.701 com título proibido:
        hoje -> 16391 iguais, 3609 não vistos ; ensaio -> 20000 iguais
      o mesmo, 40.000 textos, agora com espaço Unicode, quebra de página e dois espaços entre palavras, 4.756 com título proibido:
        1ca8bab -> 35377 iguais, 4623 não vistos ; versão final -> 40000 iguais
      python3 --version -> Python 3.14.5 ; openspec --version -> 1.6.0
      ```
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Uma lacuna, em `design.md` (*Open questions*): a página do próprio GitHub não foi testada.
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

      Pertencem e estão aqui: C9, a pasta e o link quebrado `.md`, e o que a revisão adversarial achou (D10). Acompanhamentos, não feitos: o alarme
      falso de C8 dentro de bloco cercado e de HTML; os avisos `en-unknown` que C9 imprime como achados quando há um só achado real; C9 calada
      quando o detector termina por um motivo que não é o arquivo; e `docs/en/ARCHITECTURE.md:295`, que publica `27/27` e já eram 29.


## 2. Checagem das skills

- [x] 2.1 C8 reconhece o título com recuo de até 3 espaços, espaços ou tab e cerquilhas de fechamento; o que fica de fora está escrito nela
- [x] 2.2 Um arquivo que não pode ser lido vira um achado com o caminho e o motivo, uma vez só, e as outras checagens continuam
- [x] 2.3 C9 recebe só os arquivos legíveis e continua olhando as outras skills
- [x] 2.4 `check_readable` olha tudo o que as checagens leem, também atrás de uma pasta que é um link, e relata o nome que não é UTF-8
- [x] 2.5 C8 lê só o corpo e aceita qualquer espaço no fim da linha; C11 não termina com uma página que é um link para fora da skill

## 3. Self-test

- [x] 3.1 Casos que relatam: recuo de 1 e de 3 espaços, tab, cerquilhas de fechamento
- [x] 3.2 Casos em silêncio: recuo de 4 espaços, `## Usage##`, `### Usage`
- [x] 3.3 `SKILL.md` e página de `references/` que não são UTF-8: o caminho no achado, e um defeito de C8 e um de C9 em outras skills relatados
- [x] 3.4 Pasta e link quebrado com nome `.md` em `references/`
- [x] 3.5 Um caso para cada achado da revisão adversarial e para cada mudança que o self-test não notava
- [x] 3.6 O self-test novo contra o script de `1ca8bab`: cada caso falha, menos os de silêncio e os dois que prendem o que já funcionava

## 4. Simulation & Field Proof (MANDATORY)

- [x] S.1 The artifact was exercised through its real entry point; the command and a fragment of the
      observed output are recorded (or: this change touches no runtime artifact)

      O script rodado como o pipeline roda, numa cópia do catálogo com seis defeitos em seis skills:

      ```
      python3 scripts/validate-skills.py -> skills checked: 41   findings: 297   (292 são avisos `en-unknown` de C9)
        [unreadable file] skills/api-resilience-testing/SKILL.md: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xe7
        [unreadable file] skills/svg-animation/references/platform.md: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xe7
        tdd [C8 meta section] `## Usage` ; ui-design [C8 meta section] `## Prompt ##` ; python-rest-api [C9] `criar_pedido`
        lean-code, com o título recuado em 4 espaços -> nada
      a mesma cópia com o script de 1ca8bab -> UnicodeDecodeError: 'utf-8' codec can't decode byte 0xe7 in position 14765
      árvore real -> skills checked: 41   findings: 0
      ```

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Self-test: 29/29 classes de defeito e 27/27 casos exatos, dos quais 10 de silêncio, em Python 3.14.5; em 3.12, 26/26, antes do último
      caso. Contra o script de `1ca8bab`: 15 dos 27 falham; passam os 10 de silêncio e 2 que prendem o que já funcionava. Desfazer ou deslocar cada
      pedaço da correção: 43/43 mudanças notadas. CommonMark: 40000/40000.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      A primeira versão tinha duas regressões que deixavam passar o que antes reprovava, uma que reprovava à toa, e dois arquivos que ainda
      encerravam ou calavam uma checagem; a revisão adversarial achou, não o self-test (D10). Depois dela, a comparação com o `commonmark` achou
      um alarme falso com espaço Unicode depois das cerquilhas de fechamento, e a revisão da correção, o título entre duas linhas `---` num
      arquivo sem cabeçalho. Tudo corrigido e com caso.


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

      Nenhum exemplo de skill muda. `check-identifier-locale.py --diff -` sobre o diff dos scripts -> `findings: 0`.


## 6. Validation & Closure (MANDATORY)

- [x] V.1 `openspec validate update-skill-gate-reading --strict` green

      `openspec validate update-skill-gate-reading --strict` -> `Change 'update-skill-gate-reading' is valid`; `bash scripts/validate-rite.sh` -> `rite gate OK`.

- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers

      `npx -y skills add . --list` -> `Found 41 skills`; nenhuma entra, sai ou muda de nome.

- [x] V.3 README / docs updated where the change alters catalog composition or usage

      `docs/en/ARCHITECTURE.md` lista C1–C13 e continua certo: o achado novo não tem número. Nenhuma edição.

- [ ] V.4 Once every task above is `[x]` and the pull request of this change is merged: tick this one and run
      `openspec archive update-skill-gate-reading --yes`, on its own branch and pull request. Until then it stays open, and is
      not a gap (`execute-backlog`)
