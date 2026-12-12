---
name: r3f-lighting
description: >-
  React Three Fiber lighting — light types and cost, shadows, and the canonical home for
  Environment/IBL/HDR setup (Environment, Lightformer, Sky, Stars, Stage, ContactShadows,
  AccumulativeShadows) plus three-point/outdoor/studio recipes. Use for any lighting, shadow or
  environment-lighting task. Loading HDR/texture files is covered in r3f-assets.
metadata:
  author: solvelab
  version: 1.2.2
  category: game
license: MIT
compatibility: Works in Claude Code, Claude.ai, and any environment with filesystem access.
---


# React Three Fiber Lighting
> **Verified against**: `three@0.187` · `@react-three/fiber@9.8` · `@react-three/drei@10.7` ·
> `react@19.3`. Probed on 2026-12-12: every block tagged `tsx` and not marked `// excerpt` was
> typechecked (TypeScript 7.0, `strict`, `noImplicitAny` off) **after adding the imports and
> sibling names it leaves out** — many blocks omit `React`, `THREE` or a component defined nearby,
> so they are not copy-paste modules. Blocks marked `// excerpt` are fragments. R3F v10 (beta)
> deprecates `state.gl` for `state.renderer` and removes `state.clock` in favour of `state.elapsed`
> / `state.delta` — check the migration guide before adopting it.

## Topics

Each topic is a reference file — read the one the task needs, not the whole set.

| Reference | Covers |
|---|---|
| [directionalLight](references/directionallight.md) | Quick Start, Light Types Overview, ambientLight, hemisphereLight, directionalLight, pointLight, spotLight, rectAreaLight |
| [Drei Lighting Helpers](references/drei-lighting-helpers.md) | Shadow Setup, Drei Lighting Helpers |
| [Common Lighting Setups](references/common-lighting-setups.md) | Common Lighting Setups, Animated Lighting, Light Helpers, Performance Tips |

## See Also

- `r3f-materials` - Material light response
- `r3f-assets` - Environment maps
- `r3f-postprocessing` - Bloom and light effects

