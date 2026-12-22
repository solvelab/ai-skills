**Causa:** `validate` desconta a margem de refresh do TTL, então a sessão expira em 3600 − 300 = 3300 s, ou seja, **55 minutos em vez de 60**.

Isso também anula o refresh. `needs_refresh` só vira `True` *depois* de 3300 s, mas `validate` já rejeita o token *a partir de* 3300 s. Não existe nenhum instante em que o token ainda seja válido e já peça renovação. Se o refresh exige um token válido, ele nunca acontece a tempo, e até usuários ativos são deslogados.

**Mudança:** só uma linha, em `validate`:

```python
def validate(token, now):
    if now - token["issued_at"] >= TTL_SECONDS:
        raise SessionExpired()
    return token["user"]
```

**Não mexa** em `needs_refresh` (o app móvel depende desse limite, e ele está correto) nem em `REFRESH_MARGIN`: zerá-la também corrigiria os 60 minutos, mas mudaria o limite do app móvel.

| Idade do token | Antes | Depois |
|---|---|---|
| até 3300 s | válido | válido |
| 3301 a 3599 s | expirado | válido, pede refresh |
| 3600 s ou mais | expirado | expirado |

**Teste de regressão:**

```python
import pytest

def test_session_lasts_full_ttl():
    token = {"issued_at": 0, "user": "ana"}
    assert validate(token, 3599) == "ana"
    assert needs_refresh(token, 3301)
    with pytest.raises(SessionExpired):
        validate(token, 3600)
```

**A conferir:** analisei só este trecho e não executei o teste. Se as reclamações forem de quedas bem antes dos 55 minutos, há outra causa, como `issued_at` em outra unidade ou fuso, relógios dessincronizados entre servidores, ou a expiração do cookie.

Não editei nada. Pelo seu rito, a correção começa com uma issue: quer que eu siga pelo `/backlog`, ou você dispensa explicitamente?
