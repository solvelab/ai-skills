---
name: r3f-materials
description: >-
  React Three Fiber materials — material type comparison, meshStandard/meshPhysical PBR properties
  (transmission, iridescence, sheen), Drei special materials (Reflector, Wobble, Distort,
  Transmission, Discard) and multi-material setups. Use when styling meshes. Custom GLSL shader
  materials live in r3f-shaders; texture loading in r3f-assets.
metadata:
  author: solvelab
  version: 1.2.1
  category: game
license: MIT
compatibility: Works in Claude Code, Claude.ai, and any environment with filesystem access.
---


# React Three Fiber Materials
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
| [meshPhysicalMaterial (Advanced PBR)](references/meshphysicalmaterial-advanced-pbr.md) | Quick Start, Material Types Overview, meshBasicMaterial, meshStandardMaterial (PBR), meshPhysicalMaterial (Advanced PBR) |
| [Drei Special Materials](references/drei-special-materials.md) | Drei Special Materials, Points and Lines Materials, Common Material Properties |
| [Dynamic Materials](references/dynamic-materials.md) | Dynamic Materials, Multiple Materials, Material with Textures, Emissive Materials (Glow), Environment Maps, Custom Shader Materials, Performance Tips |

## See Also

- `r3f-assets` - Texture loading and configuration
- `r3f-shaders` - Custom shader development
- `r3f-lighting` - Light interaction with materials

