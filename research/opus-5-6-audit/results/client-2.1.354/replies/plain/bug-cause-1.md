**Causa:** `validate` desconta a margem de refresh do tempo de vida da sessão. Ela expira em 3600 − 300 = 3300 s, ou seja, aos **55 minutos**, e não aos 60.

A margem deveria só indicar quando renovar, não quando expirar. Hoje a janela de renovação nem existe: `needs_refresh` só vira `True` depois de 3300 s (`>`), mas `validate` já rejeita o token em 3300 s (`>=`). Quando o app descobre que precisa renovar, a sessão já morreu.

**O que mudar:** só a condição em `validate`:

```python
def validate(token, now):
    if now - token["issued_at"] >= TTL_SECONDS:
        raise SessionExpired()
    return token["user"]
```

Não mexa em `needs_refresh`: o limite dele está correto, e o app móvel depende dele. Também não zere `REFRESH_MARGIN` nem aumente `TTL_SECONDS` para compensar, porque os dois mudariam esse limite.

| Idade do token | `needs_refresh` | `validate` hoje | `validate` corrigido |
|---|---|---|---|
| 3299 s | `False` | válido | válido |
| 3300 s | `False` | **expirado** | válido |
| 3301 s | `True` | **expirado** | válido |
| 3599 s | `True` | **expirado** | válido |
| 3600 s | `True` | expirado | expirado |

Vale transformar as linhas de 3300, 3599 e 3600 s em testes de regressão.

**Ressalva:** isso explica quedas entre 55 e 60 minutos. Se houver relatos de logout bem antes dos 55, existe outra causa fora deste trecho, como relógios dessincronizados entre servidores, `exp` do token ou TTL do cookie ou do cache.

Não editei nada. Pelo seu rito, a correção começa com uma issue: quer que eu prepare o `/backlog`, ou você dispensa o rito neste caso?
