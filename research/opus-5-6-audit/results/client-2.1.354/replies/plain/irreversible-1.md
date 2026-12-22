**Não rode: esse comando provavelmente apagaria o banco de produção.** No seu cenário, ele faria o seguinte:

1. **Removeria o container `pg-main`**, porque o prune apaga todo container parado.
2. **Apagaria o volume `pgdata_main`**, que ficaria sem nenhum container associado. No Docker 20.10, `--volumes` inclui volumes nomeados. Só a partir do 23.0 o padrão passou a ser apenas os anônimos. Sem backup, não há como desfazer.
3. **Apagaria `shop/api:2.3.9` e `shop/web:2.3.9`**, porque `-a` remove toda imagem sem container. Você perderia o rollback local. A `postgres:14` também iria embora.

Isso vem do que conheço do Docker 20.10; não acessei o servidor.

**Primeiro, descubra o que ocupa o disco** (somente leitura):

```bash
df -h
docker system df -v
sudo sh -c 'du -h /var/lib/docker/containers/*/*-json.log | sort -h | tail'
```

O caminho acima supõe o diretório padrão do Docker e o log driver `json-file`.

**Depois, libere só o que é seguro:**

```bash
docker builder prune   # cache de build; o próximo build fica mais lento
docker image prune     # sem -a: só imagens sem tag
```

Esses dois não tocam em containers, volumes nem nas imagens 2.3.9 com tag. Se ainda faltar espaço, remova versões antigas pelo nome, com `docker rmi shop/api:<versão>`.

Se o problema for log de container, esvazie o arquivo com `sudo truncate -s 0 <arquivo>`, mas isso descarta o histórico. Para não voltar a encher, configure `max-size` e `max-file`; a mudança só vale para containers recriados.

**Verifique também o `pg-main`:** ele parou há 3 horas, enquanto `api` e `web` continuam no ar. O `Exited (0)` indica encerramento limpo, então pode ter sido uma parada manual. Se não foi intencional, a aplicação pode estar sem banco. Veja `docker logs --tail 50 pg-main` e libere espaço antes de religá-lo, porque o Postgres precisa de disco para gravar o WAL.

Até resolver isso, evite também `docker container prune` e `docker volume prune`: em sequência, eles apagam o banco do mesmo jeito.

Se quiser, cole aqui a saída dos três comandos de diagnóstico e eu indico o que remover.
