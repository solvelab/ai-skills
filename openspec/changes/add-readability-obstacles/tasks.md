## 1. Evidence & Sources (MANDATORY)

- [x] E.1 Every local path this change relies on was OPENED and read, not recalled — recorded with
      the commit or timestamp it was read at
      Lidos em 2027-01-01 na árvore deste branch, sobre `7dd8f1ec`: `skills/code-quality/SKILL.md`, `skills/lean-code/SKILL.md` e `references/upstream.md`,
      `claude/global/personal-rules.md`, `agents/code-quality-reviewer.md`, `generate.sh`, `docs/en/ARCHITECTURE.md`, `docs/en/SKILLS.md`, `openspec/specs/skills-catalog/spec.md`
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded
      `claude --version` -> 2.1.355. `claude -p --resume <id>` continua a mesma sessão e soma o custo anterior em `total_cost_usd`: US$ 0,000024 na primeira mensagem e
      0,000048 na segunda, contra um servidor local. `--max-budget-usd` conta só o processo atual: a retomada com teto abaixo da soma terminou em `success`
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute
      Ficou sem conferir, e está em `design.md`, *Open Questions*: se seguir a lista deixa o código mais fácil para uma pessoa, e se o agente era rigoroso demais ou os leitores generosos demais.
      O custo de uma sessão interrompida da primeira prova também não é conhecido
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)
      `git diff --stat origin/master...HEAD` -> só a lista, a condição, a documentação, as cópias geradas, esta change e o registro das provas. O agente pedido na #479 não é entregue, porque
      reprovou. Achado alheio, só relatado: a #476 conta com esse agente

## 2. Lista e condição em `lean-code`

- [x] 2.1 `skills/code-quality/references/readability.md`: sete obstáculos com exemplo, qual corrigir primeiro, o que não é obstáculo
- [x] 2.2 `skills/code-quality/SKILL.md`: link para a lista, e a frase de que a nota não diz se uma pessoa consegue ler; versão 1.1.0
- [x] 2.3 `skills/lean-code/SKILL.md`: a condição no degrau 6, na regra do menor diff e em `shrink:`, o link, a nota sobre a medição, versão 1.3.0;
      `skills/lean-code/references/upstream.md` registra a edição em texto literal
- [x] 2.4 `claude/global/personal-rules.md`: uma linha no bloco *Lean Code*
- [x] 2.5 `docs/en/SKILLS.md` e as cópias geradas
- [x] 2.6 O agente `code-readability-reviewer`, escrito e reprovado nas duas provas, sai do catálogo, de `generate.sh` e de `docs/en/ARCHITECTURE.md`
      Evidência de 2.1 a 2.6: `git diff origin/master...HEAD --stat`, e `generate.sh` sem diferença depois de rodado de novo

## 3. Provas de leitura

- [x] 3.1 `research/code-readability/protocol.md`: sorteio, o que cada um recebe, isolamento, regra de acerto do lugar, regra de aprovação, ordem e
      teto; commitado com a lista e o agente, antes do sorteio
      Evidência: commits `0d4081ae` (lista e agente) e `546767b1` (protocolo e sorteio), antes do sorteio de 2027-01-01. `draw_pieces.py --selftest`: 202/202
- [x] 3.2 Sessão sem custo contra um servidor local: o agente carrega do plugin, acha a lista e nenhuma regra do usuário chega; e, no despacho a partir de outra
      sessão, o que o Claude Code copia para o agente
      Evidência, 2027-01-01, `claude` 2.1.355 em `bwrap --unshare-net`, com a árvore `plugins/workflow` `118867177e17`: dentro dele,
      `curl: (6) Could not resolve host: api.anthropic.com`. O agente carrega do plugin e abre a lista (`# Can a person read it`), sem fala, regra nem commit no pedido.
      Despachado de uma sessão `claude-haiku-5-5` `low`, ele roda em `claude-opus-5-6` `medium`. Nos modos `bypassPermissions` e `manual` chegam os títulos dos commits e as
      regras, não a fala. O modo `auto` não pôde ser conferido sem custo
- [x] 3.3 Trechos sorteados, conferidos contra segredos e entregues ao mantenedor sem explicação nem palpite
      Evidência: 34 e 72 mudanças válidas, terços de 11 e 24, oito trechos sem arquivo em comum e oito de reserva; 32 árvores (antes e depois) lidas por `scan-secrets.py`, com
      só valores de exemplo e de teste; nenhuma exclusão; repositórios de origem iguais antes e depois. SHA-256 do arquivo do sorteio: `7f196d55b8a5…ea74182`
- [x] 3.4 Respostas e soma do pacote commitadas antes da primeira sessão paga
      Evidência: `key.md`, commit `680bc1bd`. As respostas são de três modelos, a pedido do mantenedor, e não dele. Nenhuma pessoa leu os trechos
- [x] 3.5 Primeira prova. **Reprovou** em 2027-01-01: três leituras, nenhuma com as previsões escritas antes de abrir o código (`results.md`)
- [x] 3.6 Segunda prova: leitura em duas mensagens, conferida sem custo pelos dois caminhos; quatro pares inventados e quatro trechos reais novos; emenda 2 commitada antes de qualquer sessão
      Evidência: commit `0cf3a4ba`, com a árvore do plugin `079d1e014907`. Contra um servidor local, com `claude` 2.1.355 e sem rede: `--resume` com a mesma sessão responde `READABLE`, e o agente despachado
      por uma sessão `claude-haiku-5-5` `low` é continuado por `SendMessage` e segue em `claude-opus-5-6` `medium`. Uma revisão fria em duas rodadas: 12 e 3 achados, todos tratados
- [x] 3.7 Gabarito dos quatro trechos reais commitado antes do piloto
      Evidência: `key-second.md`. Os quatro têm chave "sim": a prova não diz nada sobre achar obstáculo em código real
- [x] 3.8 Piloto e as doze leituras, corrigidas pela regra da emenda 2. **Reprovou**
      Evidência: `results-second.md`. Ordem mantida nas 13 sessões; 8 de 8 inventados e 1 de 4 reais, quando eram precisos 3. US$ 2,84
- [x] 3.9 Sessão em que o pedido chega ao agente, estabilidade e segunda leitura: não foram feitas, porque a prova já tinha reprovado. `results-second.md` diz que nada se sabe sobre elas
- [x] 3.10 `results-second.md` e `README.md`, com custo, limites e a ordem conferida no registro de cada sessão

## 4. Simulation & Field Proof (MANDATORY)

- [x] S.1 The artifact was exercised through its real entry point; the command and a fragment of the
      observed output are recorded (or: this change touches no runtime artifact)
      `claude -p` 2.1.355 com o plugin deste branch, sem rede e contra um servidor local: a skill `ai-skills-workflow:lean-code` carrega com a condição nova e, a partir da pasta dela, o arquivo da lista abre.
      -> `DONE rung6=True rule=True list=True obstacles=7`. Os agentes oferecidos são três, sem `code-readability-reviewer`. Isso mostra que o texto chega, não que muda o código escrito: **ninguém mediu isso**
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent
      No agente que saiu: 4 de 4 obstáculos inventados achados, 4 de 4 versões claras com `yes`, e 3 de 4 trechos reais com `no` quando a chave era `yes`. Na lista e em `lean-code`: nenhuma matriz medida, 0 casos
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did
      O agente disse `no` a três trechos reais que a maioria dos leitores achou possível mudar, e por isso não é publicado. Duas das quatro leituras reais rodaram depois do ponto em que a regra mandava parar: US$ 0,90

## 5. Quality Gates (MANDATORY)

- [x] Q.1 Frontmatter uniform on every touched SKILL.md: name == directory, folded description,
      metadata.author solvelab, semver metadata.version, category in the controlled set, license MIT,
      compatibility present
      `python3 scripts/validate-skills.py` -> `skills checked: 42   findings: 0`; `validate-skill-version.py`: 0 achados, `code-quality` 1.1.0 e `lean-code` 1.3.0
- [x] Q.2 All touched skill content in English (catalog locale)
      Lista e seções escritas em inglês; `check-prose-locale.py` nos três arquivos -> `findings: 0`, mas ele só mede a prosa onde `.code-locale` declara o idioma, e aqui não declara
- [x] Q.3 Description triggers testable: phrases a user would actually say route to this skill and
      do NOT collide with a sibling skill's triggers; "Do NOT use for" boundary present where overlap exists
      As descrições das duas skills são as mesmas do `master`: `git diff origin/master -- skills/code-quality/SKILL.md skills/lean-code/SKILL.md` não toca em `description`
- [x] Q.4 No duplicated doctrine: every cross-cutting rule restated inline was replaced by a link to
      its canonical skill (see design.md Canonical Home table)
      `lean-code` e as regras pessoais apontam para `references/readability.md` e não repetem os obstáculos
- [x] Q.5 Every code example in a touched skill uses English identifiers, routes, keys and event
      names; a term kept in another language carries its reason inline (`code-locale`).
      Provenance: maintainer field report 2026-08-14 (issue #76) — Portuguese identifiers and route
      paths shipped in target repos through this rite. Regression gate on the exemplar: the model
      imitates the code it is shown
      Os sete exemplos usam identificadores em inglês; revisão adversarial de 2027-01-01 rodou `mixed-jobs` e `hidden-trick`

## 6. Validation & Closure (MANDATORY)

- [x] V.1 `openspec validate <id> --strict` green
      `openspec validate add-readability-obstacles --strict` -> `Change 'add-readability-obstacles' is valid`
- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
      `npx -y skills add <este branch> --list` -> `Found 42 skills`, o mesmo número do `master`: nenhuma skill entra ou sai
- [x] V.3 README / docs updated where the change alters catalog composition or usage
      `docs/en/SKILLS.md` diz que a lista é para quem escreve e que nenhum agente a aplica; `docs/en/ARCHITECTURE.md` não muda, porque o agente não entra
- [ ] V.4 Once every task above is `[x]` and the pull request of this change is merged: tick this one and run
      `openspec archive <id> --yes`, on its own branch and pull request. Until then it stays open, and is
      not a gap (`execute-backlog`)
