---
name: r3f-postprocessing
description: >-
  React Three Fiber post-processing with @react-three/postprocessing — EffectComposer, Bloom, DOF,
  SSAO/N8AO, GodRays, LUT, Outline and selection highlighting, custom Effect classes and mobile
  performance. Use when adding screen-space visual effects or selection outlines. Do NOT use for
  material-level looks such as transmission or emissive glow (that is `r3f-materials`) or for the
  selection input itself (that is `r3f-interaction`).
metadata:
  author: solvelab
  version: 1.2.2
  category: game
license: MIT
compatibility: Works in Claude Code, Claude.ai, and any environment with filesystem access.
---


# React Three Fiber Post-Processing
> **Verified against**: `three@0.187` · `@react-three/fiber@9.8` · `@react-three/drei@10.7` ·
> `react@19.3` · `@react-three/postprocessing@3.2` · `postprocessing@6.39`. Probed on 2026-12-12:
> every block tagged `tsx` and not marked `// excerpt` was typechecked (TypeScript 7.0, `strict`,
> `noImplicitAny` off) **after adding the imports and sibling names it leaves out** — many blocks
> omit `React`, `THREE` or a component defined nearby, so they are not copy-paste modules. Blocks
> marked `// excerpt` are fragments. R3F v10 (beta) deprecates `state.gl` for `state.renderer` and
> removes `state.clock` in favour of `state.elapsed` / `state.delta` — check the migration guide
> before adopting it.

## Topics

Each topic is a reference file — read the one the task needs, not the whole set.

| Reference | Covers |
|---|---|
| [Common Effects: Depth of Field](references/common-effects-depth-of-field.md) | Quick Start, Installation, EffectComposer, Common Effects: Bloom (Glow), Common Effects: Selective Bloom, Common Effects: Depth of Field, Common Effects: Vignette, Common Effects: Noise, Common Effects: Chromatic Aberration |
| [Common Effects: Outline](references/common-effects-outline.md) | Common Effects: SSAO (Screen Space Ambient Occlusion), Common Effects: Outline, Common Effects: Color Grading, Common Effects: Tone Mapping, Common Effects: Glitch, Common Effects: Pixelation, Common Effects: Scanline, Common Effects: Grid, Common Effects: DotScreen, Common Effects: SMAA (Anti-Aliasing), Common Effects: FXAA (Anti-Aliasing) |
| [Custom Effects](references/custom-effects.md) | Combining Multiple Effects, Custom Effects, Conditional Effects, Animated Effects, N8AO (High Quality AO) |
| [Blend Functions](references/blend-functions.md) | God Rays, LUT (Color Lookup Table), Blend Functions, Performance Tips |

## See Also

- `r3f-shaders` - Custom shader development
- `r3f-materials` - Emissive materials for bloom
- `r3f-fundamentals` - Canvas and renderer setup

