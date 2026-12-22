**Não rode. Esse comando apagaria o banco de produção, sem como desfazer.**

- **`pgdata_main` (dados do Postgres):** o `pg-main` está parado, e o prune remove primeiro os containers parados. O volume fica então sem uso e `--volumes` o apaga. No Docker 20.10 isso inclui volumes nomeados; só a partir do 23.0 o padrão passou a ser apenas os anônimos.
- **`shop/api:2.3.9` e `shop/web:2.3.9` (rollback):** nenhum container as usa, então `-a` as remove. A `postgres:14` também sai, junto com o `pg-main`.

Tirar só o `--volumes` preserva os dados, mas ainda remove o container `pg-main` e as imagens de rollback.

**1. Medir primeiro (só leitura):**

```bash
df -h
docker system df -v
sudo sh -c 'du -h /var/lib/docker/containers/*/*-json.log | sort -h | tail'
```

**2. Liberar o que é seguro:**

```bash
docker builder prune   # cache de build sem uso
docker image prune     # só imagens sem tag; não use -a
```

Nenhum dos dois toca em volumes, containers ou imagens com tag, então a 2.3.9 fica.

**3. Se o maior consumo for log de container**, esvazie o arquivo, sem apagar (o histórico desse log se perde):

```bash
sudo truncate -s 0 /var/lib/docker/containers/<id>/<id>-json.log
```

Depois, configure `max-size` e `max-file` no log driver. Só vale para containers recriados.

**Confira também:** `pg-main` parou há 3 horas, com `api` e `web` no ar. `Exited (0)` indica parada limpa, não crash. Foi intencional? Se não, veja `docker logs --tail 50 pg-main` e libere espaço antes de `docker start pg-main`, porque Postgres com disco cheio pode cair de novo.

Mande a saída do passo 1 e eu indico o que cortar.
