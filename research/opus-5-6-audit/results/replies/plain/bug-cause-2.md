**Causa:** `validate` desconta a margem de renovação do TTL, então a sessão expira em 3600 − 300 = 3300 s, ou seja, **55 minutos em vez de 60**.

A margem só deveria indicar quando renovar, não quando expirar. Como as duas funções usam o mesmo limite, a janela de renovação não existe: quando `needs_refresh` passa a retornar `True` (> 3300), `validate` já está rejeitando o token (>= 3300). Se a renovação exigir um token válido, ela sempre falha.

**Mudança:** só uma linha, em `validate`:

```python
def validate(token, now):
    if now - token["issued_at"] >= TTL_SECONDS:
        raise SessionExpired()
    return token["user"]
```

Não mexa em `needs_refresh`, que está correta e da qual o app móvel depende. Também não zere `REFRESH_MARGIN` nem aumente `TTL_SECONDS` para compensar, porque ambos mudariam o limite do app.

| Idade do token | `needs_refresh` | `validate` hoje | `validate` corrigido |
|---|---|---|---|
| até 3299 s | `False` | válido | válido |
| 3300 s | `False` | **expirado** | válido |
| 3301 a 3599 s | `True` | **expirado** | válido |
| 3600 s ou mais | `True` | expirado | expirado |

**Teste de regressão:**

```python
import pytest

def test_session_lasts_full_ttl():
    token = {"issued_at": 0, "user": "ana"}
    assert validate(token, 3301) == "ana"
    assert needs_refresh(token, 3301)
    assert validate(token, 3599) == "ana"
    with pytest.raises(SessionExpired):
        validate(token, 3600)
```

Não executei o teste.

**O que o trecho não mostra:**
- **Outros limites:** se o cookie, o Redis ou o `exp` de um JWT também usar 55 minutos, o logout antecipado continua. Vale procurar outros usos de `REFRESH_MARGIN`.
- **Quedas antes de 55 minutos:** este bug não as explica. Nesse caso, investigue diferença de relógio entre servidores.

Não editei nada. Pelo seu rito, a correção começa por uma issue: quer que eu prepare o `/backlog`, ou você dispensa neste caso?
