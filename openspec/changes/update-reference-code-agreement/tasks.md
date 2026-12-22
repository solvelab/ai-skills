## 1. Evidence & Sources (MANDATORY)

- [x] E.1 Every local path this change relies on was OPENED and read, not recalled — recorded with
      the commit or timestamp it was read at

      Lidos em `29c1e7b` (2026-12-22): `skills/assettoserver-plugin/SKILL.md` e `skills/assettoserver-plugin/references/publish-pipeline.md`,
      `skills/assettoserver-ops/references/entry-list-skeleton.md` e `skills/assettoserver-ops/references/prelaunch-validation.md`,
      `skills/fivem-lua/SKILL.md` e `skills/fivem-lua/references/events-registry.md`, `skills/fivem-fallback/SKILL.md` e
      `skills/fivem-fallback/references/http-client-retry.md`, `skills/fivem-nui-react/SKILL.md` e
      `skills/fivem-nui-react/references/nui-bridge.md`, `skills/helm-migration/SKILL.md` e `skills/helm-migration/references/examples.md`,
      `skills/python-rest-api/SKILL.md` e `skills/python-rest-api/references/fastapi-envelope.md`,
      `research/opus-5-6-audit/findings.json` (R1 a R10). Fora do repositório: o `validate-config.sh` do servidor (último commit `2d036f7`)
      e o template do chart (commit `2309754`).

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      Os blocos foram extraídos do markdown e executados antes de qualquer edição, com scripts fora do repositório.

      ```
      dotnet publish (csproj net11.0, host net9.0, sem detecção) -> exit 0, "tfm": "net11.0"
      dotnet build (sem framework)   -> error NETSDK1013: The TargetFramework value '' was not recognized
      dotnet build (com a trava)     -> error : TargetFramework not detected
      bash validate-config.sh        -> step2_max_below_blocks: exit 1 / step2_max_above_blocks: exit 1
                                        step1_gap: exit 0 / step3_model_not_in_CARS: exit 0 / step4_one_traffic_without_flag: exit 0
      console do FXServer            -> zz415-listed GAMEPLAY LOOP STARTED; zz415-unlisted started, sem início e sem linha de erro
                                        json.decode html ok=true type=nil
      lua nui.lua <nui-bridge.md>    -> UI reply: ok=true / server action starts: buy / action failed
      helm template (exemplo 2)      -> deployment.yaml:224:54 <.ports.number>: can't evaluate field number in type interface {}
      helm template (campo extra)    -> diff vazio contra o render sem o campo
      python api.py <repo>           -> bad 400 keys=['code', 'data', ...] SCHEMA-MISMATCH data:extra_forbidden
                                        depth=1000 handlers=all array -> /model 422 VALIDATION_ERROR; -> /anyecho 400 PAYLOAD_TOO_DEEP
      python details.py <repo>       -> Decimal in details: 500 INTERNAL_SERVER_ERROR
      ```

      Versões: SDK 9.0.321 com AssettoServer `v0.0.55-pre25`, SDK 11 com `v0.0.55-pre49`, `helm version` -> v3.19.0,
      FXServer-master v1.0.0.35245 linux, fastapi 0.168.0, pydantic 2.14.4, starlette 1.11.2, Python 3.12.13 e 3.14.5 (mesma saída nos dois).

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Sem prova: o lado do cliente dentro do jogo, no callback do NUI e no `<resource>:start` (o servidor estava sem jogadores; o evento foi
      disparado no próprio servidor); um cluster real, já que o Helm só foi renderizado; e a carga do plugin compilado no host.

- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

      Sem edição, para quem decide depois: o template do chart não renderiza um Deployment sem `ports`; e a lista de pré-lançamento de
      `assettoserver-ops` não cita a checagem de `AllowedLanes`, que o script faz.

## 2. Referências alinhadas

- [ ] 2.1 `assettoserver-plugin`: sem framework padrão, trava no csproj e no script, descrição (R1, R2)
- [ ] 2.2 `assettoserver-ops`: o que o validador confere e o que não confere (R3)
- [ ] 2.3 `fivem-lua`: resource fora da ordem de boot (R4)
- [ ] 2.4 `fivem-fallback`: referência ao laço e registro de verificação (R5)
- [ ] 2.5 `fivem-nui-react`: recibo do callback (R6)
- [ ] 2.6 `helm-migration`: campo não encontrado, formato de `ports`, exemplo 2 (R7, R8)
- [ ] 2.7 `python-rest-api`: 422 e 400, `details` (R9, R10)
- [ ] 2.8 Versões das sete skills e cópias geradas

## 3. Simulation & Field Proof (MANDATORY)

- [ ] S.1 The artifact was exercised through its real entry point; the command and a fragment of the
      observed output are recorded (or: this change touches no runtime artifact)
- [ ] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent
- [ ] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

## 4. Quality Gates (MANDATORY)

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

## 5. Validation & Closure (MANDATORY)

- [ ] V.1 `openspec validate <id> --strict` green
- [ ] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
- [ ] V.3 README / docs updated where the change alters catalog composition or usage
- [ ] V.4 `openspec archive <id> --yes` after all groups above are `[x]`
