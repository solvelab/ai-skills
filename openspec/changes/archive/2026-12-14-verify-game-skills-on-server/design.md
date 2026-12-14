## Context

Lido em 2026-12-14 no commit `faa3e46`. Duas das três lacunas da issue #294 se medem com um build; a terceira, o `fivem-fallback`, rodou num test FXServer
(`FXServer-master v1.0.0.35245 linux`, versão lida com `GetConvar("version")`) em 2026-12-14. As provas rodaram em contêineres descartáveis (`--rm`, uid do mantenedor): `mcr.microsoft.com/dotnet/sdk:9.0` (9.0.321)
para o tag de controle e `mcr.microsoft.com/dotnet/sdk:11.0` (11.0.101) para o último tag; o vite e o terser rodaram no node da máquina.

## Goals / Non-Goals

**Goals:** as duas skills dizem em que versões foram conferidas e o que a conferência achou, e um leitor que mire um host mais novo que
`pre25` não repete a descoberta.

**Non-Goals:** mudar o pin de `assettoserver-plugin`; reescrever as skills irmãs; provar dentro de um cliente de jogo.

## Decisions

- **D1 — `pre25` fica como referência, `pre49` entra como registro datado.** A imagem do DriveZone reporta `0.0.55+51d8d8a6e0`
  (= `v0.0.55-pre25`); um plugin compilado contra `pre49` (`net11.0`) não foi testado nela (o runtime dela é `net9.0`). A skill diz as duas coisas: a referência que vale
  para a imagem e o resultado medido no tag mais novo. Medido, o exemplo compila nos dois tags e o host de cada um carrega o plugin
  (`Loaded plugin ProbePlugin`), então nada na superfície que a skill ensina deixou de compilar. A direção do pedido se sustenta; a
  medição não indicou outra melhor.
- **D2 — O registro de `pre49` é uma seção própria, não uma segunda linha em `Verified against`.** O bloco `Verified against` mede o que
  vale para a referência. O registro novo repete o formato da seção "What moved between v0.0.54 and v0.0.55-pre25": data, tag, o que foi
  rodado, o que mudou, o que não foi provado.
- **D3 — O defeito do `publish` entra neste change porque a prova de `pre49` o expôs.** A skill manda detectar o TFM e passar
  `-p:TargetFramework` ao `dotnet publish`. Com o padrão do csproj em `net9.0` (o que a própria skill prescreve) e o host em `net11.0`, o
  publish falha com `NU1201: Project AssettoServer is not compatible with net9.0`. O mesmo defeito reproduz em `pre25` com o SDK 9, quando o
  padrão do csproj é `net8.0` e a propriedade diz `net9.0`: não é do `pre49`, estava escondido porque padrão e detectado coincidiam.
  Medido: um `dotnet restore -p:TargetFramework=...` explícito seguido de `dotnet publish --no-restore -p:TargetFramework=...` funciona,
  e a variável de ambiente `TargetFramework` também. Não se leu o código do SDK para saber por que o restore implícito perde a propriedade.
- **D4 — O clone precisa de histórico.** O build do host usa Nerdbank.GitVersioning, que recusa um clone raso (`Shallow clone lacks the
  objects required to calculate version height`). A skill diz "checkout no tag exato" sem avisar. Entra uma frase.
- **D5 — Um build não cobre um critério de servidor real.** O requisito novo diz que o que só um servidor de jogo responde é dito como
  medido nele, e que a conferência de build não o cobre. Aqui os dois existem: o build de `assettoserver-plugin` e a execução de
  `fivem-fallback` no test FXServer, cada um registrado no que provou.
- **D6 — O que rodou no test FXServer é dito junto com o que foi substituído.** Os blocos foram extraídos da skill sem mudança, só com os
  nomes de export e de evento prefixados para não colidir com recursos vivos. Três chamadas que exigem um cliente de jogo
  (`RegisterNUICallback`, `TriggerServerEvent`, `TriggerClientEvent`) viraram eventos locais. Era real: `SetTimeout`, handlers de net
  event, export entre recursos, `promise`/`Await`, `PerformHttpRequest` contra um serviço HTTP servido por um recurso. A skill diz as
  duas listas.
- **D7 — O timeout de 5 s do FXServer não é um prazo.** Medido: o código define `options.timeoutNoResponse = 5000ms` em
  `HttpScriptFunctions.cpp`, mas só o confere no callback de progresso do curl (`CurlXferInfo`, `HttpClient.cpp`), que não dispara numa
  conexão sem atividade. Com um serviço que aceita e nunca responde, ainda sem callback após 200 s; que responde em 8 s,
  `code=200 ms=8013`; host que não resolve, `code=0 ms=51`. A skill deixa de chamar o 5 s de timeout fixo.
- **D8 — O prazo fica no cliente, mínimo.** Logo após o `PerformHttpRequest`, um `SetTimeout(5000, ...)` resolve a promessa com
  `resultCode = 0`. Medido no mesmo servidor: silêncio, `code=0 ms=5011`; resposta lenta de 8 s, `code=0 ms=5005`, e o callback tardio
  em 8009 ms resolve a promessa de novo sem erro e sem efeito. Como a tentativa abandonada ainda pode chegar ao backend, uma escrita só
  repete com chave de idempotência; o texto aponta para a regra que já está em `SKILL.md`, não a repete.
- **D9 — A conta "10 tentativas a 5 s = 50 s" segue verdadeira.** Com o prazo, cada tentativa sem resposta termina em cerca de 5 s,
  então o pior caso do laço continua sendo 10 x 5 s. Antes a conta era falsa para a conexão muda (uma tentativa podia ficar mais de 200 s sem callback),
  e agora vale. `backend-resilience` repete a mesma conta e não muda.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Cliente HTTP do FiveM, prazo por tentativa e retry só do que é idempotente | `fivem-fallback` (`SKILL.md` e `references/http-client-retry.md`); a regra de idempotência já está em `SKILL.md` | já é a casa; a referência aponta para ela |
| Regras de build do Vite para o CEF e as versões em que valem | `fivem-nui-react` | já é a casa |
| Pin do host, TFM e passos de publicação do plugin | `assettoserver-plugin` (`SKILL.md` e `references/publish-pipeline.md`) | já é a casa |
| Que a prova de uma regra de versão leva data e comando | `verify-before-claiming` | link; nada é reescrito aqui |
| Cecil e o gate de bug-hunter sobre o DLL publicado | `bug-hunter` (`references/track-dotnet-plugin.md`) | não muda; `assettoserver-plugin` já o cita |

## Findings outside the plan (no destination decided)

- `assettoserver-ops`, `assettoserver-csp-lua` e `bug-hunter` (`references/track-dotnet-plugin.md`) também citam `v0.0.55-pre25`. O pin
  não se move, então as citações seguem corretas: nenhuma ação, nenhuma tocada.
- `AddScript(Stream, ...)` ganhou o parâmetro `leaveOpen = false` em `pre49` e passou a descartar o stream; lido no diff, não executado. A
  skill ensina só a sobrecarga `AddScript(string, ...)`, que não mudou.
- `IAssettoServerAutostart` foi removida em `pre49`; a skill não a cita.
- A nomeação do arquivo de configuração do plugin trocou `SnakeCaseNamingStrategy` (Newtonsoft) por `JsonNamingPolicy.SnakeCaseLower`;
  lido no diff. Se os dois divergem para um nome com sigla, o arquivo `plugin_<snake>_cfg.yml` mudaria: não medido.

## Risks / Trade-offs

- [O registro de `pre49` envelhece com o próximo tag] → a seção leva a data e o commit; a regra "versão que muda leva o escopo" já
  existe em `skills-authoring` e vale para ela.
- [A imagem `sdk:11.0` é uma tag móvel] → o registro nomeia o SDK medido (11.0.101), não só a tag.
- [O `SetTimeout` de 5 s corta uma resposta legítima entre 5 s e o fim da tentativa] → é o prazo que a skill já pedia; a resposta tardia
  resolve a promessa de novo sem efeito, medido.
- [A metade do cliente do jogo segue sem prova] → dita em `Verified against`; a issue a deixa fora de escopo.
- [A prova de carregamento para no conteúdo ausente do jogo] → como no change `update-assettoserver-plugin-runtime`: o limite observado é
  `Loaded plugin`, e um comando de chat executado no jogo continua sem prova.
