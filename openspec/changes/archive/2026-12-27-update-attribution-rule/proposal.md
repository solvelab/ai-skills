# Change: Recusar assinatura de IA em tudo o que é publicado

## Why

A regra que proíbe assinatura de IA existe em `personal-rules.md` e na skill `conventional-commit`, mas não alcança todos os
casos (issue #472):

- o texto fala só de commit e pull request; issue, comentário, review, tag e release ficam de fora;
- é só texto: nada para um comando que a ignore, e a instrução padrão da ferramenta pede a assinatura;
- uma sessão do Claude Code no Windows não lê o `~/.claude` do WSL, então lá vale o padrão da ferramenta.

## What Changes

- A regra passa a valer para tudo o que é publicado, em repositório público ou privado. Projeto que exige declarar o uso de IA:
  a sessão para e pergunta.
- Novo hook `claude/global/hooks/attribution-rite.py` (`PreToolUse`, `Bash`): nega o comando que publica um texto com a
  assinatura, lida no comando, no arquivo da mensagem ou no script que ele roda. Dispensa: `ATTRIBUTION_RITE_MODE=inform`.
- O guia de instalação mostra a chave `attribution`, que desliga a assinatura na origem, e o caso do Windows ao lado do WSL.
- O CI roda o selftest do hook.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: entra o requisito "Nothing published carries an AI signature".

## Impact

- Skill afetada: `conventional-commit` (1.3.4 → 1.4.0). Composição do catálogo inalterada.
- `claude/global/hooks/attribution-rite.py`, `claude/global/personal-rules.md`, `.github/workflows/ci.yml`,
  `docs/en/OPERATIONS.md`, `docs/en/SETUP.md`, `docs/en/SKILLS.md`.
- Quem quiser o hook acrescenta uma entrada em `~/.claude/settings.json`; sem ela nada muda.
