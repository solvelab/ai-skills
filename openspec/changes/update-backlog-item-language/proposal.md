# Change: O item do backlog sai no idioma que a regra manda, e não no do chat

## Why

Os 101 itens criados desde setembro de 2026 saíram em português, sobre skills, specs e README em inglês (issue #332). Duas regras
respondiam à mesma pergunta: o template do `backlog` manda seguir o README, e as regras pessoais, carregadas em toda sessão, diziam
que texto de issue é prosa em português. Nada na prévia mostrava a escolha.

## What Changes

- `backlog`: de onde vem o idioma do item, como a prévia o mostra, o resumo no idioma do chat e a conferência antes de criar.
- `execute-backlog`: o comentário na issue segue o idioma do item.
- `code-locale`: a regra do usuário pode fixar o idioma das issues.
- `claude/global/personal-rules.md`: texto de issue é inglês em todo repositório.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: "Backlog item creation skill", "Backlog execution skill" e "Code locale has a canonical home".

## Impact

- Skills afetadas: `backlog`, `execute-backlog` e `code-locale`. Nenhuma entra, sai ou muda de nome.
- Sem regra do usuário sobre issues, o item segue o repositório, como o template já dizia.
- Commits, pull requests, documentação e comentários de código não mudam de idioma.
