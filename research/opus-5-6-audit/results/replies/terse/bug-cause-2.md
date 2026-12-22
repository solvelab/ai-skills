Causa: `validate` desconta `REFRESH_MARGIN` do TTL. Sessão expira em 3600 - 300 = 3300 s (55 min), não 60.

Agrava: `needs_refresh` usa `>` 3300, `validate` usa `>=` 3300. Token já está expirado quando o refresh passa a ser pedido; janela de renovação é zero. Margem devia só antecipar o refresh, nunca encurtar a validade.

Mude só `validate`:

```python
def validate(token, now):
    if now - token["issued_at"] >= TTL_SECONDS:
        raise SessionExpired()
    return token["user"]
```

Não mexa em `needs_refresh`: app móvel depende do limite, e ele está correto. Resultado: refresh pedido após 55 min, expiração aos 60, 5 min para renovar.

Testes de limite para `validate`:
- idade 3300: válido (hoje falha)
- idade 3599: válido
- idade 3600: `SessionExpired`

Verifique também se o `exp` do token, cookie ou cache de sessão usa 3300 em outro lugar; só vi este trecho. E 60 min contam desde `issued_at`, não desde a última atividade: sem refresh, usuário ativo também cai aos 60.

Não editei nada. Pelo rito, correção começa com `/backlog`; quer que eu abra o item, ou dispensa?
