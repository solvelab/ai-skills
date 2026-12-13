## Context

Lido em 2026-12-13 no commit `edfb70a`. `scan_file()` chama `is_minified()` do detector irmão antes de saber se o arquivo é código ou
Markdown. A regra nasceu de pacotes JavaScript gerados, onde uma linha enorme quer dizer que ninguém escreveu aquilo.

## Goals / Non-Goals

**Goals:** medir Markdown com parágrafo em uma linha só; nunca ler "nada medido" como "nada errado".

**Non-Goals:** mudar limites de detecção; mudar o detector de identificadores; fazer Markdown reprovar.

## Decisions

- **D1 — A exceção fica em `scan_file()`, e não em `is_minified()`.** O detector de identificadores usa a mesma função para código, e
  lá a regra está certa.
- **D2 — A skill olha também quantos trechos foram medidos.** Há outras razões para pular um arquivo, como uma pasta `build` ou `out`
  no caminho. Corrigir só a causa achada deixaria as outras em silêncio.
- **D3 — O resumo do detector não muda.** Ele já imprime os arquivos pulados e os trechos medidos.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| O que o detector mede e pula | `code-locale` | já mora aqui |
| Como ler o resultado antes de criar o item | `backlog` | já mora aqui, uma frase nova |

## Risks / Trade-offs

- Markdown gerado por máquina, com linhas enormes, passa a ser medido → ele só avisa, e as pastas de terceiros seguem puladas.

## Open Questions

Nenhuma.
