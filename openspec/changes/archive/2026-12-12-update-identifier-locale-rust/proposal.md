# Change: O check-identifier-locale lê Rust e conta o que o --diff pula

## Why

Um identificador em português num `.rs` passa pela escrita, pelo Stop gate e pelo CI sem que nenhum diga que não leu
(issue #262). Em `--diff`, todo arquivo sem perfil (`.rs`, `.toml`, `.html`) some da saída: `findings: 0`, sem a linha de
pulados que o modo arquivo imprime.

## What Changes

- Perfil `rust` no tokenizador: comentários, blocos, strings e raw strings.
- `--diff` conta cada arquivo sem perfil que ganhou linha, e imprime a mesma linha de pulados do modo arquivo. O código de
  saída não muda.
- Vocabulário Rust em `KEYWORDS` e em `programming-words.txt`.
- O detector de prosa passa a medir comentários Rust onde existe `.code-locale`, porque usa as mesmas tabelas.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: "A shipped enforcement script declares what escapes it" ganha o caso do `--diff`.

## Impact

- Skills afetadas: `code-locale` (minor). Composição do catálogo inalterada.
- Um consumidor só recebe a mudança ao re-pinar. Depois disso, linhas Rust novas em português reprovam.
