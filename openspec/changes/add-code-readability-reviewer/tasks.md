## 1. Evidence & Sources (MANDATORY)

- [ ] E.1 Every local path this change relies on was OPENED and read, not recalled — recorded with
      the commit or timestamp it was read at
- [ ] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded
- [ ] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute
- [ ] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

## 2. Lista, agente e condição em `lean-code`

- [x] 2.1 `skills/code-quality/references/readability.md`: sete obstáculos com exemplo, o que é impeditivo, o que não é obstáculo, quem compara a
      explicação com o pedido, a segunda leitura
- [x] 2.2 `skills/code-quality/SKILL.md`: link para a lista, efeito de `no` e de `yes`, modelo e esforço, versão nova
- [x] 2.3 `agents/code-readability-reviewer.md` com o contrato das duas rodadas
- [x] 2.4 `skills/lean-code/SKILL.md`: a condição no degrau 6, na regra do menor diff e em `shrink:`, o link, a nota sobre a medição, versão nova;
      `skills/lean-code/references/upstream.md` registra a edição em texto literal
- [x] 2.5 `claude/global/personal-rules.md`: uma linha no bloco *Lean Code*
- [x] 2.6 `generate.sh`, `docs/en/ARCHITECTURE.md` com a razão da admissão, `docs/en/SKILLS.md` e as cópias geradas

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
- [ ] 3.9 Sessão em que o pedido chega ao agente, pelo despacho real
- [ ] 3.10 Estabilidade: um "sim" e um "não", três leituras cada
- [ ] 3.11 Segunda leitura, com um obstáculo corrigido e um contestado
- [x] 3.12 `results-second.md` e `README.md`, com custo, limites e a ordem conferida no registro de cada sessão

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
      names; a term kept in another language carries its reason inline (`code-locale`).
      Provenance: maintainer field report 2026-08-14 (issue #76) — Portuguese identifiers and route
      paths shipped in target repos through this rite. Regression gate on the exemplar: the model
      imitates the code it is shown

## 6. Validation & Closure (MANDATORY)

- [ ] V.1 `openspec validate <id> --strict` green
- [ ] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
- [ ] V.3 README / docs updated where the change alters catalog composition or usage
- [ ] V.4 Once every task above is `[x]` and the pull request of this change is merged: tick this one and run
      `openspec archive <id> --yes`, on its own branch and pull request. Until then it stays open, and is
      not a gap (`execute-backlog`)
