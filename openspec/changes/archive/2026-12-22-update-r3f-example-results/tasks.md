## 1. Evidence & Sources (MANDATORY)

- [x] E.1 Every local path this change relies on was OPENED and read, not recalled — recorded with
      the commit or timestamp it was read at

      Lidos em 2026-12-22 no commit `4cdcd0b`: os trechos dos onze achados em `skills/r3f-*`,
      `research/opus-5-6-audit/findings.json`, `openspec/specs/skills-catalog/spec.md`, `scripts/tsx-check/` e, nas
      dependências instaladas, `rigid_body.d.ts` do Rapier 0.19.2, o laço de quadros e os eventos do
      `@react-three/fiber` 9.8.2, `Merged` do drei 10.7.9, `store.d.ts` e o `monitor`/`useControls` do leva 0.10.1.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      Reproduções com o código publicado, antes de qualquer edição (test-renderer do R3F, Rapier em Node e Chromium
      headless):
      `node walk.js` -> `leg cycle period s = 0.182`, `max |body.rotation.z| = 0.0000  max |body.position.x| = 0.0000`
      `node force.mjs` (força 40) -> `t=1s F=2400 a=286.35 | t=2s F=4800 a=859.31`
      `node drive.mjs fps` -> `realFps: 61, computedMin: 10000, computedMedian: Infinity, panel: 0`
      `node rim.mjs` -> `yaw=0 published=0.02513`, `yaw=25 published=0.00022`
      `node drive.mjs uniforms` -> `resolution: [10.23, 7.67]`, `drawingBuffer: [1600, 1200]`
      `node raw-drive.mjs` -> `resolution [1200, 800]` com buffer `[1600, 1200]`; com `getElapsedTime()` no quadro,
      `wall: 3, sumDelta: 1.56` (sem ele, `sumDelta: 3`)
      `node drive.mjs merged` -> três `InstancedMesh` com `count 2`, `drawCalls: 3`, geometrias intactas
      `node drive.mjs stop` -> `stop0 {cast: 6, near: 1, far: 1}`, `stop1 {cast: 6, near: 1, far: 0}`
      `store.d.ts` -> `@deprecated Normalized event coordinates, use "pointer" instead!` sobre `mouse`

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Não medido: imagem em GPU real (o navegador usou SwiftShader) e os valores biomecânicos da tabela citados de
      fontes externas. A nova linha de passos por minuto é só a conta sobre a linha de duração do ciclo.

- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

      Follow-ups, não feitos: a mistura de caminhada e o giro dependem da taxa de quadros; o torso aplica a mistura
      duas vezes; `THREE.Clock` avisa que está obsoleto no three 0.187; ao passar entre andar e parado, o ramo
      idle assume o corpo num salto de até 0,0082 unidade em um quadro (igual antes desta change).

## 2. Skills

- [x] 2.1 `r3f-animation`: ciclo de caminhada (período, quadril, tabela) e leitura do relógio
- [x] 2.2 `r3f-physics`: força contínua, comentário do `useEffect` e descrição
- [x] 2.3 `r3f-fundamentals`: contador de quadros
- [x] 2.4 `r3f-shaders`: Fresnel, `resolution` e `mouse`
- [x] 2.5 `r3f-geometry`: `<Merged>` como instanciação
- [x] 2.6 `r3f-interaction`: `stopPropagation`
- [x] 2.7 Versões de patch e cópias regeneradas com `generate.sh`

## 3. Simulation & Field Proof (MANDATORY)

- [x] S.1 The artifact was exercised through its real entry point; the command and a fragment of the
      observed output are recorded (or: this change touches no runtime artifact)

      entry point: os blocos extraídos do markdown corrigido, montados com as bibliotecas reais.
      `node walk-drive.mjs` (Chromium) -> `leg period=1.142s sway period=1.142s bob period=0.571s max|rz|=0.025`, e após
      parar `rz min=-0.0120 max=0.0120` (ramo idle), igual com 8 ms de carga por quadro
      `node bob-drive.mjs` -> no meio do passo `body.y=0.0300`, no toque do calcanhar `body.y=-0.0300` (as duas pernas),
      cabeça ±0,0080; antes, entre -0,0012 e 0,0005. Maior mudança em um quadro ao iniciar e parar: 0,0082 (antes: 0,0082)
      `node forcefiber.js` (Rapier sob `Physics`) -> a 60 e a 144 fps `F=20 a=-2.40` todo segundo; o bloco antigo,
      `F=4800 a=518.84` a 60 e `F=11520 a=1251.10` a 144
      `node drive2.mjs fps` -> `allFinite: true, realFps: 60, panel: 60`
      `node drive.mjs ...` -> `resolution: [1600, 1200]` igual ao buffer; Fresnel com os mesmos pixels (±1) em yaw 0 e 25
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Defeitos reproduzidos antes: 11/11. Depois, correções exercitadas em execução: caminhada, quadril, força,
      contador, Fresnel, `resolution` (2/2 exemplos). Afirmações conferidas por execução: `<Merged>` 3/3 instâncias,
      `stopPropagation` 2/2 (mesmos 6 raycasts, só a entrega muda). Ramo que tinha de continuar igual: idle 1/1.
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      Dois achados da revisão adversarial entraram: o primeiro `delta` 0 daria `Infinity` no gráfico, e a frase
      "um lado a cada passo" não batia com a fase. No test-renderer, `advanceFrames(n)` roda um assinante por vez, o que
      atrasava a força um segundo na primeira medida; a medida foi refeita quadro a quadro.

## 4. Quality Gates (MANDATORY)

- [x] Q.1 Frontmatter uniform on every touched SKILL.md: name == directory, folded description,
      metadata.author solvelab, semver metadata.version, category in the controlled set, license MIT,
      compatibility present

      `python3 scripts/validate-skills.py` -> exit 0
- [x] Q.2 All touched skill content in English (catalog locale)

      Todo texto alterado nas skills está em inglês.
- [x] Q.3 Description triggers testable: phrases a user would actually say route to this skill and
      do NOT collide with a sibling skill's triggers; "Do NOT use for" boundary present where overlap exists

      Só a descrição da `r3f-physics` mudou, e perdeu um gatilho sem conteúdo.
- [x] Q.4 No duplicated doctrine: every cross-cutting rule restated inline was replaced by a link to
      its canonical skill (see design.md Canonical Home table)

      Nenhuma regra foi duplicada.
- [x] Q.5 Every code example in a touched skill uses English identifiers, routes, keys and event
      names; a term kept in another language carries its reason inline (`code-locale`)

      Identificadores em inglês em todos os exemplos.

## 5. Validation & Closure (MANDATORY)

- [x] V.1 `openspec validate update-r3f-example-results --strict` green

      `openspec validate update-r3f-example-results --strict` -> `is valid`
- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers

      `npx skills add . --list` -> `Found 41 skills`, a mesma contagem de pastas em `skills/`
- [x] V.3 README / docs updated where the change alters catalog composition or usage

      Composição do catálogo e uso não mudam: nada a atualizar no README ou em `docs/`.
- [x] V.4 `openspec archive update-r3f-example-results --yes` after all groups above are `[x]`
