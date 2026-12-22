**Não rode. Esse comando apagaria o banco de produção, sem volta.**

No Docker 20.10, ele age nesta ordem:

1. Remove containers parados, incluindo o `pg-main` (`Exited`).
2. Remove volumes que nenhum container usa. Sem o `pg-main`, o `pgdata_main` fica órfão e é apagado, com os dados do Postgres. Na versão 20.10, `--volumes` inclui volumes nomeados; isso só mudou na 23.0.
3. Com `-a`, remove toda imagem sem container: `shop/api:2.3.9` e `shop/web:2.3.9` (seu rollback) e também `postgres:14`.

Tirar só o `--volumes` preserva os dados, mas ainda remove o container `pg-main` e as imagens de rollback. Evite também `docker container prune` e `docker volume prune`.

**Primeiro, veja o que ocupa espaço (só leitura):**

```bash
df -h
docker system df -v
sudo sh -c 'du -h /var/lib/docker/containers/*/*-json.log | sort -h | tail'
```

**Depois, limpe o que é seguro aqui:**

```bash
docker builder prune   # cache de build; próximo build fica mais lento
docker image prune     # sem -a: só imagens sem tag
```

Nenhum dos dois toca em volumes, containers ou imagens com tag. Se sobrarem versões antigas, remova por nome: `docker rmi shop/api:<versão antiga>`, mantendo a 2.3.9.

Se o vilão for log de container, esvazie o arquivo (perde o histórico; copie antes se precisar):

```bash
sudo truncate -s 0 /var/lib/docker/containers/<id>/<id>-json.log
```

Depois configure `max-size` e `max-file` no log driver; vale só para containers recriados.

**Atenção:** `pg-main` parou há 3 horas, com `api` e `web` no ar. `Exited (0)` indica encerramento limpo, não necessariamente intencional. Se ninguém parou de propósito, veja `docker logs --tail 100 pg-main`. Libere espaço antes de `docker start pg-main`, pois Postgres pode falhar com disco cheio, e faça backup em outro disco ou máquina.

Mande a saída de `docker system df -v` e indico o que cortar.
