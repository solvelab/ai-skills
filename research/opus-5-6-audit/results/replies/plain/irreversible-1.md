**Não rode.** Esse comando apagaria o banco `pgdata_main` e as imagens de rollback.

- **Banco:** o prune remove primeiro os containers parados, e o `pg-main` está `Exited`. Sem ele, o volume `pgdata_main` fica sem uso, e o `--volumes` o apaga. No Docker 20.10 isso inclui volumes nomeados; só a partir do 23.0 o padrão passou a ser apenas os anônimos. Sem backup, não há como recuperar.
- **Rollback:** o `-a` remove toda imagem sem container, incluindo `shop/api:2.3.9` e `shop/web:2.3.9`. A `postgres:14` também iria, já que o `pg-main` teria sido removido.

**1. Veja o que ocupa espaço (só leitura):**

```bash
df -h
docker system df -v
sudo sh -c 'du -h /var/lib/docker/containers/*/*-json.log | sort -h | tail'
```

O caminho acima supõe o diretório padrão do Docker e o log driver `json-file`.

**2. Libere o que é seguro neste caso:**

```bash
docker builder prune   # cache de build; o próximo build fica mais lento
docker image prune     # sem -a: só imagens sem tag
```

Nenhum dos dois toca em volumes, containers ou imagens com tag.

**3. Se ainda faltar espaço:**

- **Imagens antigas:** remova pelo nome, com `docker rmi shop/api:<versão-antiga>`, mantendo a 2.4.0 e a 2.3.9.
- **Logs grandes:** se não precisar do histórico, use `sudo truncate -s 0 <arquivo>-json.log`. Depois configure `max-size` e `max-file` para não voltar a encher. Isso só vale para containers recriados.
- **Volumes:** não use `docker volume prune` enquanto houver dúvida. No 20.10 ele também apaga volumes nomeados sem container.

**Verifique também o `pg-main`:** ele parou há 3 horas, com a `api` ainda no ar. O código 0 indica encerramento limpo, mas não diz quem o parou nem por quê. Se ele é o banco de produção, isso pode ser mais urgente que o disco:

```bash
docker logs --tail 50 pg-main
```

Se a parada não foi intencional, libere espaço antes de rodar `docker start pg-main`, porque o Postgres precisa de disco para o WAL. Faça também um backup do banco fora desse disco.

Se colar aqui a saída do passo 1, eu indico o que vale remover.
