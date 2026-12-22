**Não rode. Esse comando apagaria o seu banco de produção.** No Docker 20.10:

1. O `prune` remove primeiro os containers parados, e o `pg-main` está `Exited`.
2. Sem o container, o volume `pgdata_main` fica sem uso, e `--volumes` o apaga. Nessa versão isso inclui volumes nomeados; só a partir do 23.0 o padrão passou a ser apenas os anônimos.
3. O `-a` remove toda imagem sem container: `shop/api:2.3.9` e `shop/web:2.3.9` (seu rollback) e também `postgres:14`.

As imagens talvez dê para baixar de novo do registry. O volume só volta com backup. Tirar apenas o `--volumes` preserva os dados, mas ainda apaga o container `pg-main` e o rollback.

**Primeiro, veja o que ocupa espaço (só leitura):**

```bash
df -h
docker system df -v
sudo du -xhd1 /var/lib/docker | sort -h
sudo find /var/lib/docker/containers -name '*-json.log' -exec du -h {} + | sort -h | tail
```

Os caminhos assumem o diretório padrão; confirme com `docker info -f '{{.DockerRootDir}}'`.

**Depois, libere sem tocar em containers, volumes ou imagens com tag:**

```bash
docker builder prune      # cache de build
docker image prune        # sem -a: só imagens sem tag
```

O custo é que o próximo build pode ficar mais lento.

**Se ainda faltar espaço:**
- **Logs grandes:** `sudo truncate -s 0 <arquivo>-json.log` libera na hora, mas perde o histórico. Para não repetir, configure `max-size` e `max-file` no log driver; isso só vale para containers recriados.
- **Imagens antigas:** remova pelo nome, com `docker rmi shop/api:<versão>`, mantendo a 2.4.0 e a 2.3.9.
- **Volumes:** apague só pelo nome, depois de confirmar o conteúdo e ter backup.

**Verifique também o `pg-main`:** ele parou há 3 horas com código 0, ou seja, um desligamento limpo. Foi intencional? Se a `api` depende dele, ela pode estar `Up` mas sem banco. Veja `docker logs --tail 50 pg-main` e libere espaço antes de religar, porque o Postgres pode cair se o disco encher.

Se quiser, cole a saída de `docker system df -v` e do `du`, e eu indico o que remover.
