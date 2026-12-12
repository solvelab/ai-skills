---
name: r3f-assets
description: >-
  React Three Fiber asset loading and configuration — useGLTF, useLoader, Draco, gltfjsx, Suspense and
  preloading for models; useTexture, PBR texture sets, wrapping/filtering/colorSpace, video/canvas/data
  textures, FBO render targets and sprite sheets. Use when loading or configuring any external asset
  (3D model, texture, HDR file) in R3F. For environment lighting and IBL setup use r3f-lighting; for
  applying textures to PBR materials use r3f-materials.
metadata:
  author: solvelab
  version: 1.1.1
  category: game
license: MIT
compatibility: Works in Claude Code, Claude.ai, and any environment with filesystem access.
---

# r3f-assets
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
| [Models: useGLTF (Drei)](references/models-usegltf-drei.md) | Models: Quick Start, Models: useGLTF (Drei), Models: useLoader for GLTF (Core R3F) |
| [Models: Other Model Formats](references/models-other-model-formats.md) | Models: Other Model Formats, Models: Clone for Multiple Instances, Models: useFont, Models: Error Handling, Models: Asset Caching |
| [Models: Suspense Patterns](references/models-suspense-patterns.md) | Models: Suspense Patterns, Models: Performance Tips |
| [Textures: useTexture Hook (Drei)](references/textures-usetexture-hook-drei.md) | Textures: Quick Start, Textures: useTexture Hook (Drei), Textures: useLoader for Textures (Core R3F) |
| [Textures: Texture Configuration](references/textures-texture-configuration.md) | Textures: Texture Configuration, Textures: Environment Maps, Textures: Video Textures, Textures: Canvas Textures, Textures: Data Textures |
| [Textures: Material Texture Maps Reference](references/textures-material-texture-maps-reference.md) | Textures: Render Targets, Textures: Texture Atlas / Sprite Sheet, Textures: Material Texture Maps Reference, Textures: Second UV Channel (for AO/Lightmaps), Textures: Suspense Loading, Textures: Performance Tips |

## See also

- `r3f-lighting` - Environment lighting and IBL setup
- `r3f-materials` - Applying PBR texture sets to materials
- `r3f-fundamentals` - Suspense and Canvas basics

