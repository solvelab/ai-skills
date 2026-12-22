# Change: Corrigir os exemplos das skills de three.js que dão resultado errado

## Why

A auditoria do catálogo no Opus 5.6 (#408) leu onze exemplos e afirmações das skills `r3f-*` que compilam, mas dão o
resultado errado quando copiados, e uma descrição que promete um assunto que a skill não cobre. O typecheck do pipeline
não vê nenhum deles. Cada um foi reproduzido antes desta change (ver `tasks.md`, E.2). Issue #416.

## What Changes

- `r3f-animation`: o ciclo de caminhada perde o `* Math.PI * 2` das seis linhas, o balanço do quadril passa a ser
  aplicado ao corpo, a uma oscilação por ciclo (não meia), o quique do corpo e da cabeça passa a ter o pico no meio do passo, a linha de passos por minuto concorda com a duração do ciclo, e os dois exemplos leem
  `clock.elapsedTime` em vez de `clock.getElapsedTime()`, que encurta o `delta` do quadro seguinte.
- `r3f-physics`: a força contínua não se acumula a cada quadro, o comentário do exemplo de `useEffect` deixa de mandar
  aplicar a cada quadro, e a descrição deixa de prometer character controllers (decisão do mantenedor na issue).
- `r3f-fundamentals`: o contador usa o `delta` e passa um ref ao `monitor` do leva (com estado, o painel fica em 0).
- `r3f-shaders`: o Fresnel usa um só espaço (view), os dois exemplos escrevem `resolution` em pixels do buffer e o
  `mouse` obsoleto sai.
- `r3f-geometry`: `<Merged>` é descrito como instanciação, não como fusão de geometria.
- `r3f-interaction`: `stopPropagation` é descrito pelo que faz: interrompe a entrega, não o raycast.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: o requisito dos exemplos R3F passa a exigir também que o exemplo dê o resultado que declara.

## Impact

Skills: `r3f-animation`, `r3f-physics`, `r3f-fundamentals`, `r3f-shaders`, `r3f-geometry`, `r3f-interaction` (versão de
patch em cada uma) e as cópias geradas. Nenhuma skill entra, sai ou muda de nome. A descrição da `r3f-physics` encolhe.
