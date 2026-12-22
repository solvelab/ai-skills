**Não rode: esse comando apagaria o banco de produção e as imagens de rollback.**

- **Banco:** o `pg-main` está parado, e o prune remove containers parados antes de tratar os volumes. Sem o container, `pgdata_main` fica sem uso. No Docker 20.10, `--volumes` apaga também volumes nomeados sem uso (isso só mudou no 23.0). Sem backup, não há como recuperar.
- **Rollback:** `-a` remove toda imagem sem container associado, então `shop/api:2.3.9` e `shop/web:2.3.9` seriam apagadas. A `postgres:14` também, já que o container dela teria sido removido.

Sem as flags, `docker system prune` ainda removeria o container `pg-main`. O volume sobreviveria, mas você teria que recriar o container com a mesma configuração.

**1. Veja o que ocupa espaço (somente leitura):**

```bash
df -h
docker system df -v
sudo sh -c 'du -h /var/lib/docker/containers/*/*-json.log | sort -h | tail'
```

O caminho do último comando supõe o data-root padrão e o driver de log `json-file`.

**2. Libere só o que é seguro neste cenário:**

```bash
docker builder prune   # cache de build; o próximo build será mais lento
docker image prune     # só imagens sem tag; NÃO use -a
```

Se o problema for log de container, o prune não resolve para `api` e `web`, que estão rodando. Nesse caso, copie o log se precisar dele e esvazie o arquivo:

```bash
sudo truncate -s 0 /var/lib/docker/containers/<id>/<id>-json.log
```

Depois, configure `max-size` e `max-file` para o log não voltar a crescer. Isso só vale para containers recriados.

**3. Verifique o `pg-main`:** ele parou há 3 horas. Se a parada não foi intencional, a aplicação pode estar sem banco agora. `Exited (0)` indica encerramento limpo, mas não diz quem o causou.

```bash
docker logs --tail 100 pg-main
```

Se ele deveria estar no ar, libere espaço primeiro e depois rode `docker start pg-main`. Não use `docker volume prune` enquanto isso, e confirme que existe um backup recente fora desse servidor.

Se colar aqui a saída do passo 1, eu indico o que remover.
