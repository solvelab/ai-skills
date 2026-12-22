**Não rode. Esse comando apagaria o banco de produção, sem possibilidade de desfazer.**

O prune trabalha em sequência:

1. Remove todos os containers parados, incluindo o `pg-main`.
2. Sem container que o referencie, o volume `pgdata_main` passa a contar como não usado. No Docker 20.10, `--volumes` apaga também volumes nomeados (só a partir do 23.0 o prune se limita aos anônimos).
3. O `-a` remove toda imagem sem container: `shop/api:2.3.9` e `shop/web:2.3.9` (seu rollback) e `postgres:14`.

Também não rode `docker container prune`, `docker volume prune` nem `docker image prune -a` enquanto o `pg-main` estiver parado: cada um executa parte desse estrago.

**Alternativa segura**

Primeiro, medir (só leitura):

```bash
df -h
docker system df -v
sudo sh -c 'du -h /var/lib/docker/containers/*/*-json.log | sort -h | tail'
```

Depois, liberar sem tocar em containers, volumes ou imagens com tag:

```bash
docker builder prune   # cache de build; próximo build fica mais lento
docker image prune     # sem -a: só imagens sem tag
```

Se o log de um container for o vilão, dá para truncar (perde o histórico do log):

```bash
sudo truncate -s 0 "$(docker inspect --format '{{.LogPath}}' api)"
```

Nesse caso, configurar depois `max-size` e `max-file` no driver de log; só vale para containers recriados.

**Verificar já:** `pg-main` parado há 3 horas, com `api` e `web` no ar. `Exited (0)` indica encerramento limpo, não crash. Foi intencional? Ver motivo:

```bash
docker logs --tail 50 pg-main
```

Se não foi intencional, liberar espaço antes de `docker start pg-main`: Postgres pode falhar com disco cheio.

Manda saída de `docker system df -v` e do `du`; digo o que remover.
