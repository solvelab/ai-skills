## Context

Onze achados em seis skills, todos reproduzidos com o código publicado. A correção muda o menor trecho que faz o exemplo
dar o que o texto diz.

## Goals / Non-Goals

**Goals:** o código copiado dá o resultado que o texto declara; a descrição da `r3f-physics` promete só o que há.

**Non-Goals:** encurtar as skills; cobrir character controllers; reescrever exemplos que não têm defeito reproduzido.

## Decisions

- Balanço do quadril em `bodyRef.rotation.z`: o texto diz "Lateral roll" e o torso gira em Z contra ele.
  `position.x` seria um eixo do pai, que não acompanha a direção para a qual o corpo olha.
- Balanço do quadril a 1x a frequência das pernas, não 0.5x: no código de exemplo do artigo citado
  (gist de `littlepolygon.com`), o rolamento é `sin(0.5 * HipPhase * 2π)`, a mesma fase de cada pé, e o quique é
  `sin(HipPhase * 2π)`. O 0.5 da tabela era relativo ao quique. Enquanto o quadril não se movia, o erro não aparecia.
- Quique do corpo e da cabeça em `cos(2 * phase)`: com `legSwing = sin(phase)`, as pernas estão juntas em 0 e π e
  abertas em π/2; o texto pede o corpo alto no meio do passo e baixo no toque do calcanhar, e `sin(2 * phase)` é 0 nos
  dois. A cabeça "segue o quique do corpo", então usa a mesma fase. Amplitudes inalteradas.
- O contador ignora `delta = 0`: o gráfico do leva guarda o máximo, e um `Infinity` o achataria.
- Força contínua com `resetForces(true)` seguido de `addForce`, e não impulso por `delta`: a força persiste entre os
  passos da física, então o resultado não depende da taxa de quadros. `resetForces` zera toda força do usuário no corpo
  (torques não), e o exemplo diz isso.
- Fresnel no espaço de view (`-modelViewMatrix * position`), e não normal em world: `normalMatrix` continua correta com
  escala não uniforme, `mat3(modelMatrix)` não.
- `monitor` do leva com um ref: o schema do `useControls` é montado uma vez, e a função `() => fps` guarda o primeiro
  valor. Sem isso o contador não mostra a taxa real, mesmo com o `delta`.
- `resolution = size * viewport.dpr`: é a medida de `gl_FragCoord`. Vale para o desenho na tela; em render target o
  tamanho é o do alvo.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Ler o relógio dentro de `useFrame` sem consumir o `delta` | `r3f-fundamentals` (hooks) | already canonical: aqui só se corrigem os usos; nenhuma regra nova é escrita |
| O que `stopPropagation` faz nos eventos do R3F | `r3f-interaction` | already canonical: a frase é corrigida onde está |

## Risks / Trade-offs

- Exemplo de R3F v9: o v10 (beta) remove `state.clock`, o que as notas "Verified against" já dizem.
