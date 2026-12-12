## Context

Lido em 2026-12-12 no commit `1833eb3`. O consumidor é o `solvelab/mantis-computer`.

## Goals / Non-Goals

**Goals:** ler Rust como as outras linguagens; nenhum arquivo pulado em silêncio no `--diff`.

**Non-Goals:** vocabulário Win32 (`hwnd`, `lparam`), que é do consumidor; as hooks avisarem sobre arquivo sem perfil;
outras linguagens.

## Decisions

- **D1 — Raw string é bloco, e não limite declarado.** A issue aceitava o limite porque a medição tinha dado 0 casos em
  `1d9d5de`. No `mantis-computer` de hoje há 148 usos de `r#"` e 2 achados falsos que barrariam o CI. O par
  `r#"` e `"#` entra na lista de blocos, e `split_prose` não muda.
- **D2 — `'` não é aspa em Rust.** Um lifetime abre uma aspa que não fecha e esconde o resto da linha.
- **D3 — O arquivo só conta como pulado quando ganha linha.** Uma remoção não traz nada que precise ser lido.
- **D4 — Só entra em `programming-words.txt` o que a medição levantou e é da biblioteca padrão ou de crate comum.**

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Idioma do identificador | `code-locale` | already canonical |

## Risks / Trade-offs

- Falso positivo em Rust de outro repositório → `locale-ok` e a allowlist valem como nas outras linguagens.
