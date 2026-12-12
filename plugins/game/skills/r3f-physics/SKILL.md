---
name: r3f-physics
description: >-
  React Three Fiber physics with @react-three/rapier — RigidBody, colliders, forces, collision
  events, sensors, joints, instanced physics and world snapshots. Use when adding physics
  simulation, collision detection or character controllers. Do NOT use for non-physical motion,
  tweens or GLTF clips (that is `r3f-animation`) or for plain geometry with no simulation (that is
  `r3f-geometry`).
metadata:
  author: solvelab
  version: 1.2.2
  category: game
license: MIT
compatibility: Works in Claude Code, Claude.ai, and any environment with filesystem access.
---


# React Three Fiber Physics (Rapier)
> **Verified against**: `three@0.187` · `@react-three/fiber@9.8` · `@react-three/drei@10.7` ·
> `react@19.3` · `@react-three/rapier@2.2`. Probed on 2026-12-12: every block tagged `tsx` and not
> marked `// excerpt` was typechecked (TypeScript 7.0, `strict`, `noImplicitAny` off) **after
> adding the imports and sibling names it leaves out** — many blocks omit `React`, `THREE` or a
> component defined nearby, so they are not copy-paste modules. Blocks marked `// excerpt` are
> fragments. R3F v10 (beta) deprecates `state.gl` for `state.renderer` and removes `state.clock` in
> favour of `state.elapsed` / `state.delta` — check the migration guide before adopting it.

## Topics

Each topic is a reference file — read the one the task needs, not the whole set.

| Reference | Covers |
|---|---|
| [RigidBody](references/rigidbody.md) | Quick Start, Installation, Physics Component, RigidBody |
| [Colliders](references/colliders.md) | Colliders, Applying Forces |
| [Collision Events](references/collision-events.md) | Collision Events, Sensors, Collision Groups |
| [Joints](references/joints.md) | Joints |
| [Accessing the World](references/accessing-the-world.md) | Instanced Physics, Accessing the World, Attractors, Debug Visualization, Performance Tips |

## See Also

- `r3f-fundamentals` - R3F basics and hooks
- `r3f-interaction` - User input and controls
- `r3f-animation` - Combining physics with animation

