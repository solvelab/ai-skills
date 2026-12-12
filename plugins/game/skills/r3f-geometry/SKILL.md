---
name: r3f-geometry
description: >-
  React Three Fiber geometry — built-in and custom BufferGeometry, Drei Instances/Merged
  instancing, Points, Lines, Text3D and Bounds. Use when creating or optimizing 3D shapes and
  meshes. Do NOT use for styling the mesh (that is `r3f-materials`) or for physics colliders on it
  (that is `r3f-physics`).
metadata:
  author: solvelab
  version: 1.2.2
  category: game
license: MIT
compatibility: Works in Claude Code, Claude.ai, and any environment with filesystem access.
---


# React Three Fiber Geometry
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
| [Built-in Geometries](references/built-in-geometries.md) | Quick Start, Built-in Geometries, Drei Shape Helpers |
| [Custom BufferGeometry](references/custom-buffergeometry.md) | Custom BufferGeometry, Drei Instancing |
| [Points (Particle Systems)](references/points-particle-systems.md) | Points (Particle Systems), Lines, Edges and Wireframe, Text Geometry, Geometry Utilities, Performance Tips |

## See Also

- `r3f-fundamentals` - JSX elements and refs
- `r3f-materials` - Materials for meshes
- `r3f-shaders` - Custom vertex manipulation

