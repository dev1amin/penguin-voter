# Deploy no Easypanel — Penguin Voter + Painel

Sobe o bot (sempre ligado, meta de 1000/dia 00→00) e o painel web num container só.

## O que vai no ar
- **Bot**: roda 24/7 no servidor, bate a meta diária e dorme até a meia-noite; reinicia sozinho se cair.
- **Painel**: página web com `Hoje: X/1000`, total de sempre, status (ATIVO/PARADO) e últimos dias. Atualiza sozinho a cada 5s.

## Passos no Easypanel

1. **Código num Git** (GitHub ou qualquer Git). Precisa ter estes arquivos na raiz:
   `Dockerfile`, `requirements.txt`, `run.py`, `dashboard.py`, `stats.py`, `fill_penguin_form.py`.

2. No Easypanel: **Project → + Service → App**.

3. **Source**: escolha GitHub (conecte a conta e selecione o repositório/branch) ou Git (cole a URL do repo).

4. **Build**: deixe em **Dockerfile** (ele detecta o `Dockerfile` da raiz sozinho). Não precisa configurar comando.

5. **Environment** (aba Environment), cole:
   ```
   DAILY_TARGET=1000
   TZ=America/Sao_Paulo
   STATS_FILE=/data/stats.json
   PORT=8080
   CAPZY_API_KEY=<<cole aqui sua chave do Capzy>>
   ```

6. **Volumes** (aba Mounts/Volumes): adicione um **Volume** montado em `/data`.
   Isso guarda o `stats.json` (a contagem) entre deploys e reinícios. Sem isso, a contagem zera a cada redeploy.

7. **Domains / Ports**: exponha a porta **8080**. O Easypanel te dá uma URL (ou aponte um domínio seu). Essa URL é o painel.

8. **Deploy**. O primeiro build demora alguns minutos (baixa o Chromium do Playwright).

## Depois de no ar
- Abra a URL → painel.
- Logs do bot: aba **Logs** do serviço no Easypanel (o bot imprime cada voto e os waits).
- Mudar a meta: troque `DAILY_TARGET` e redeploy.
- Fuso: `TZ` define o corte 00→00. `America/Sao_Paulo` por padrão.

## Notas
- O container tem política de restart do próprio Easypanel; além disso o `run.py` reinicia o bot internamente se ele cair. Dois níveis de rede de segurança.
- O teto do ritmo é o reCAPTCHA (resolvido via Capzy). Se a taxa de falha subir muito nos logs, é sinal de pisar fundo demais — dá pra afrouxar os delays no `fill_penguin_form.py` (`MAX_DELAY`/`MIN_DELAY`).
