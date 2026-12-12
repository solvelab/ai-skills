## Context

Lido em 2026-12-12 no commit `1833eb3`, com a #259 já mergeada.

## Goals / Non-Goals

**Goals:** acusar seed real de qualquer tipo, sem acusar chave pública nem seed inventado.

**Non-Goals:** re-pinar os consumidores.

## Decisions

- **D1 — O placeholder é decidido pelo checksum, não por lista de palavras.** Um seed NKEY termina num CRC-16. Se ele
  não fecha, o texto não é um seed. Isso responde à pergunta da issue sobre o seed sintético do `housek8s`: ele passa
  sem precisar ser montado em tempo de execução.
- **D2 — O filtro de palavras não vale para esta classe.** Ele calou 2 de 1000 seeds reais, porque `XXX` e `FAKE`
  aparecem por acaso em base32.
- **D3 — `binascii.crc_hqx` da biblioteca padrão.** É o mesmo CRC-16 que o formato usa, conferido com seeds gerados
  pela biblioteca `nkeys`.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Gate de credenciais | capability `skills-authoring` | already canonical |

## Risks / Trade-offs

- Um seed com um caractere trocado não é acusado → ele também não funciona como credencial.
