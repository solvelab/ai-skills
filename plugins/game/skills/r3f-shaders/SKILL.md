---
name: r3f-shaders
description: >-
  React Three Fiber custom shaders — Drei shaderMaterial with HMR, raw THREE.ShaderMaterial,
  uniforms, varyings, curated GLSL snippets (noise, fbm, fresnel, dissolve), onBeforeCompile and
  instanced shaders. Use when writing or modifying GLSL. Standard PBR materials live in
  r3f-materials.
metadata:
  author: solvelab
  version: 1.2.2
  category: game
license: MIT
compatibility: Works in Claude Code, Claude.ai, and any environment with filesystem access.
---


# React Three Fiber Shaders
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
| [shaderMaterial (Drei)](references/shadermaterial-drei.md) | Quick Start, shaderMaterial (Drei) |
| [Uniforms](references/uniforms.md) | Raw THREE.ShaderMaterial, Uniforms, Varyings |
| [Common Shader Patterns](references/common-shader-patterns.md) | Common Shader Patterns |
| [Instanced Shaders](references/instanced-shaders.md) | Extending Built-in Materials, GLSL Built-in Functions, Instanced Shaders, External Shader Files, Material Properties, Debugging Shaders, Performance Tips |

## See Also

- `r3f-materials` - Built-in material types
- `r3f-postprocessing` - Full-screen shader effects
- `r3f-assets` - Texture sampling in shaders

