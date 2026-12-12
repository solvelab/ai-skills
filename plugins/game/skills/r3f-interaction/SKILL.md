---
name: r3f-interaction
description: >-
  React Three Fiber interaction — pointer events, camera controls (Orbit/Map/FirstPerson and other
  Drei controls), TransformControls/PivotControls, drag with use-gesture plus spring,
  KeyboardControls, selection state, screen-to-world conversion and scroll controls. Use for user
  input and object manipulation. Selection outline rendering lives in r3f-postprocessing.
metadata:
  author: solvelab
  version: 1.2.1
  category: game
license: MIT
compatibility: Works in Claude Code, Claude.ai, and any environment with filesystem access.
---


# React Three Fiber Interaction
> **Verified against**: `three@0.187` · `@react-three/fiber@9.8` · `@react-three/drei@10.7` ·
> `react@19.3`. Probed on 2026-12-12: every block tagged `tsx` and not marked `// excerpt` was
> typechecked (TypeScript 7.0, `strict`, `noImplicitAny` off) **after adding the imports and
> sibling names it leaves out** — many blocks omit `React`, `THREE` or a component defined nearby,
> so they are not copy-paste modules. Blocks marked `// excerpt` are fragments. Known exception:
> array springs on `position` / `rotation` (`@react-spring/three` 10.1) run but fail the typecheck
> with TS2322. R3F v10 (beta) deprecates `state.gl` for `state.renderer` and removes `state.clock`
> in favour of `state.elapsed` / `state.delta` — check the migration guide before adopting it.

## Topics

Each topic is a reference file — read the one the task needs, not the whole set.

| Reference | Covers |
|---|---|
| [Pointer Events](references/pointer-events.md) | Quick Start, Pointer Events |
| [Camera Controls](references/camera-controls.md) | Camera Controls |
| [Keyboard Controls](references/keyboard-controls.md) | Transform Controls, Drag Controls, Keyboard Controls |
| [Selection System](references/selection-system.md) | Selection System, Screen-Space to World-Space, Gesture Recognition, Scroll Controls, Presentation Controls, Performance Tips |

## See Also

- `r3f-fundamentals` - Canvas and scene setup
- `r3f-animation` - Animating interactions
- `r3f-postprocessing` - Visual feedback effects (outline, selection)

