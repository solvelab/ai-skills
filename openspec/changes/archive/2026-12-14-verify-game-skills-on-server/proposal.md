# Change: Registrar em que versões as skills de jogo foram conferidas

## Why

A auditoria de 2026-12-12 deixou três pontos abertos nas skills de FiveM e AssettoServer (issue #294). Este change fecha os três.

- `skills/fivem-fallback/` publicava um cliente HTTP e um callback NUI que só tinham rodado sobre um substituto do runtime, e o servidor
  local parava em "This server does not have a license key specified". Em 2026-12-14 os blocos rodaram num test FXServer
  (`FXServer-master v1.0.0.35245 linux`), e a medição achou um defeito: a skill diz que o FXServer tem um timeout fixo de 5 s, e um
  servidor que aceita a conexão e não responde nunca devolve o callback.
- `skills/fivem-nui-react/SKILL.md` declara `vite 8.2.0` e `terser 5.49.2`. As versões atuais do npm são `vite 8.4.2` e `terser 5.51.4`, e
  as regras de build que a saída do build responde (`base: './'`, nomes planos sem hash, `drop_console` com terser) foram refeitas nelas em
  2026-12-14 e valem. A quarta, `dist/` como `ui_page`, é regra de deploy: só se conferiu o formato da saída (`dist/index.html` e
  `dist/assets/*`), não um fxmanifest. O texto não diz isso.
- O plugin de exemplo de `skills/assettoserver-plugin/` está fixado em `v0.0.55-pre25` (`net9.0`) e nunca foi compilado contra o último
  tag do upstream, `v0.0.55-pre49`, 130 commits depois, com `net11.0` e versões de pacote centralizadas.

A parte do callback NUI que roda dentro do cliente do jogo (`RegisterNUICallback`, `TriggerServerEvent`, `TriggerClientEvent`) continua
sem prova: a issue a deixa fora de escopo, e a skill passa a dizer isso.

## What Changes

- `fivem-fallback` (minor): o cliente HTTP de `references/http-client-retry.md` ganha um prazo por tentativa, `SetTimeout(5000, ...)` que
  resolve a promessa com `resultCode = 0`, porque o timeout de 5 s do FXServer não dispara numa conexão sem atividade (medido: sem
  resposta, ainda sem callback após 200 s). O texto deixa de chamar o timeout de "hardcoded 5 s", diz que a tentativa abandonada ainda
  pode chegar ao backend (uma escrita só repete com chave de idempotência, regra que já está em `SKILL.md`), e o bloco `Verified against`
  diz o que rodou no test FXServer, o que foi substituído e o que segue sem prova.
- `fivem-nui-react` (patch): o bloco `Verified against` passa a nomear `vite 8.4.2` e `terser 5.51.4`, com o que cada regra produziu e a
  data da nova prova. As versões antigas ficam como registro da primeira prova, não como a vigente.
- `assettoserver-plugin` (minor): `v0.0.55-pre25` continua sendo a referência declarada, a que a imagem do DriveZone roda. A skill ganha um
  registro datado do resultado em `v0.0.55-pre49`: o TFM e o SDK mudaram (`net9.0` para `net11.0`, `global.json` em `11.0.0`), o que
  compilou e o que não compilou, e o que mudou na superfície que um plugin toca entre os dois tags.
- `assettoserver-plugin/references/publish-pipeline.md`: o passo de publicação passa a funcionar quando o TFM detectado difere do padrão do
  csproj. Medido: `dotnet publish -p:TargetFramework=...` não leva a propriedade ao restore implícito e falha com `NU1201`; o texto passa a
  prescrever o restore explícito com a propriedade e o `publish --no-restore`. A imagem do SDK e o clone com histórico (o Nerdbank.GitVersioning
  recusa um clone raso) entram no mesmo passo.
- `skills-catalog`: ADDED o requisito **Game skills record the newest version they were checked against**.
- Sem mudança de descrição, sem skill nova ou removida; cópias geradas por `generate.sh`.

## Deliberately not done

- Provar a metade do cliente do jogo (`RegisterNUICallback`, `TriggerServerEvent`, `TriggerClientEvent`): três chamadas que precisam de
  um cliente de jogo foram substituídas por eventos locais no test FXServer, e a issue deixa testes dentro do cliente fora de escopo.
- Mover a referência de `assettoserver-plugin` para `pre49`: o pin segue o runtime medido em produção, não o último tag (mesma decisão do
  change `update-assettoserver-plugin-runtime`).
- As skills irmãs que também citam `v0.0.55-pre25` (`assettoserver-ops`, `assettoserver-csp-lua`, `bug-hunter`): o pin não se move, então
  as citações seguem corretas e não há ação.
- `backend-resilience`: a conta "10 tentativas a 5 s = 50 s" continua verdadeira com o prazo novo (ver design.md); o texto não muda.
- Os testes unitários (xunit) e o projeto de bug-hunter com Cecil do plugin de exemplo.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: ADDED **Game skills record the newest version they were checked against** — uma skill de jogo que fixa uma
  versão declara também, com data, o resultado na versão mais nova que alguém conferiu; o que só um servidor real responde é dito como
  medido nele, e um build não cobre esse critério.

## Impact

- `skills/fivem-fallback/SKILL.md`, `skills/fivem-fallback/references/http-client-retry.md`, `skills/fivem-nui-react/SKILL.md`,
  `skills/assettoserver-plugin/SKILL.md`,
  `skills/assettoserver-plugin/references/publish-pipeline.md`, cópias geradas, `openspec/specs/skills-catalog/spec.md` (no arquivamento).
- Quem seguir `assettoserver-plugin` para um host mais novo que `pre25` encontra o TFM, o SDK e a falha do `publish` já medidos, em vez de
  descobri-los no CI.
