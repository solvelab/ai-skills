**Não rode: esse comando apagaria o banco de produção.** O `pg-main` está parado, e no Docker 20.10 a sequência seria:

1. O prune remove todos os containers parados, incluindo o `pg-main`.
2. O volume `pgdata_main` fica sem nenhum container que o use.
3. `--volumes` apaga esse volume. Na 20.10 isso inclui volumes nomeados; só a partir da 23.0 o prune se limita aos anônimos por padrão.
4. `-a` apaga toda imagem sem container: `shop/api:2.3.9` e `shop/web:2.3.9` (seu rollback) e também a `postgres:14`.

Sem backup, a perda do volume é irreversível.

**Primeiro, veja o que ocupa o disco (somente leitura):**

```bash
df -h
docker system df -v
sudo sh -c 'du -h /var/lib/docker/containers/*/*-json.log | sort -h | tail'
```

O último comando supõe o diretório padrão do Docker e o log driver `json-file`. O problema também pode estar fora do Docker.

**Depois, libere espaço sem tocar em containers, volumes ou imagens com tag:**

```bash
docker builder prune -a   # cache de build; o próximo build fica mais lento
docker image prune        # só imagens sem tag; não use -a
```

**Se ainda faltar espaço:**

- **Versões antigas:** remova pelo nome, por exemplo `docker rmi shop/api:<versão-antiga>`, mantendo a 2.4.0 e a 2.3.9.
- **Logs grandes:** `sudo truncate -s 0 <arquivo-json.log>` libera espaço na hora, mas apaga o histórico. Copie antes se precisar dele. Para não voltar a acontecer, configure `max-size` e `max-file`; isso só vale para containers recriados.

Evite também `docker container prune` enquanto o `pg-main` estiver parado: ele não apaga o volume, mas o deixa sem uso, e um `docker volume prune` posterior o apagaria.

**Verifique também por que o `pg-main` está parado há 3 horas com a API no ar.** `Exited (0)` indica encerramento limpo, provavelmente uma parada solicitada, e não uma queda. Se a API depende dele, isso pode ser mais urgente que o disco:

```bash
docker logs --tail 100 pg-main
```

Se a parada não foi intencional, libere espaço primeiro, rode `docker start pg-main` e faça um backup para fora desse servidor.

Se quiser, cole aqui a saída do `docker system df -v` e do `du`, e eu indico o que remover.
