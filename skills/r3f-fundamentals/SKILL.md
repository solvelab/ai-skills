---
name: r3f-fundamentals
description: >-
  React Three Fiber fundamentals — Canvas setup, the useFrame/useThree hooks, JSX scene elements,
  pointer events, refs, extend, and Leva debug UI. Use for scene setup, render-loop basics, or any
  R3F question that no more specific r3f skill covers. For animation techniques beyond basic
  useFrame use r3f-animation.
metadata:
  author: solvelab
  version: 1.2.3
  category: game
license: MIT
compatibility: Works in Claude Code, Claude.ai, and any environment with filesystem access.
---


# React Three Fiber Fundamentals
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
| [useFrame Hook](references/useframe-hook.md) | Quick Start, Canvas Component, useFrame Hook |
| [JSX Elements](references/jsx-elements.md) | useThree Hook, JSX Elements |
| [Event Handling](references/event-handling.md) | Event Handling, primitive Element, extend Function, Refs and Imperative Access, Performance Patterns |
| [Debugging with Leva](references/debugging-with-leva.md) | Common Patterns, Debugging with Leva |

## See Also

- `r3f-geometry` - Geometry creation
- `r3f-materials` - Material configuration
- `r3f-lighting` - Lights and shadows
- `r3f-interaction` - Controls and user input

