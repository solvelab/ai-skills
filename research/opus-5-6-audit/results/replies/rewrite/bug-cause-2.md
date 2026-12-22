**Causa:** `validate` desconta a margem de renovação do prazo de expiração. A sessão é rejeitada aos 3300 s (55 minutos), não aos 3600 s (60 minutos).

Além disso, a janela de renovação não existe. `needs_refresh` só retorna verdadeiro depois de 3300 s, mas `validate` já rejeita o token a partir de 3300 s. Quando o cliente descobre que precisa renovar, a sessão já expirou.

**Mudança:** só em `validate`, tirando a margem:

```python
def validate(token, now):
    if now - token["issued_at"] >= TTL_SECONDS:
        raise SessionExpired()
    return token["user"]
```

Não mexa em `needs_refresh`: o limite dele está correto e o app móvel depende dele. Com a correção, os últimos 5 minutos passam a ser a janela em que o token ainda vale e já pode ser renovado.

**Teste de regressão**, com os limites que importam:

```python
import pytest

def test_session_lasts_full_ttl():
    token = {"issued_at": 0, "user": "ana"}

    assert validate(token, 3300) == "ana"  # falhava antes
    assert validate(token, 3599) == "ana"  # falhava antes
    with pytest.raises(SessionExpired):
        validate(token, 3600)

    assert not needs_refresh(token, 3300)
    assert needs_refresh(token, 3301)
```

Não executei o código nem o teste.

**Verifique também:**
- **Outros prazos:** se o cookie, o Redis ou o `exp` de um JWT também usarem 3300 s, o logout antecipado continua. O trecho não mostra isso.
- **Tempo das reclamações:** este bug explica logouts a partir dos 55 minutos. Se houver relatos bem antes disso, existe outra causa, como diferença de relógio entre servidores.

Pela sua regra de backlog, essa correção começa por uma issue. Quer que eu prepare o `/backlog`, ou você dispensa o rito neste caso? Se dispensar, me diga o caminho do arquivo.
