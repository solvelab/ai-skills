# Change: Proteger o repositório do OpenSpec 2.x

## Why

O rito foi escrito e medido com o OpenSpec 1.6.0, mas `scripts/validate-rite.sh` usa qualquer `openspec` do PATH e o
README manda instalar a versão mais nova, que hoje é a 2.x (issue #275). Medido com a 2.4.0 em clones descartáveis:

- `openspec update` e `openspec init` trocam `skills/openspec/`, a skill publicada por este catálogo, por um link para a
  skill que o OpenSpec distribui, e criam outros seis links em `skills/`. Nenhum dos dois pergunta.
- `openspec validate --all --strict` reprova os 4 itens que a 1.6.0 aprova, por textos de requisito acima de 500
  caracteres. O erro não diz que a causa é a versão.

## What Changes

- `scripts/validate-rite.sh` recusa um `openspec` fora da série 1.x e diz como rodar a versão suportada.
- A skill `openspec` avisa para não rodar `init` nem `update` da 2.x num repositório que tem a própria skill `openspec`,
  e descreve o que muda na 2.x.
- O README fixa a versão na instrução de instalação.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: entra o requisito "The rite gate refuses an OpenSpec major it was not measured with".

## Impact

- Skills afetadas: `openspec` (1.1.2 → 1.1.3). Composição do catálogo inalterada.
- `scripts/validate-rite.sh`, `.github/workflows/ci.yml`, `README.md`.
- Quem tem a 2.x no PATH passa a receber uma recusa explicada em vez de uma lista de avisos.
