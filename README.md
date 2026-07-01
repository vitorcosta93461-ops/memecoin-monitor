# memecoin-monitor

Monitor de memecoins 24/7 🚀

Acompanha preços de memecoins em tempo real e dispara alertas quando há variação forte de preço. Usa apenas APIs **gratuitas e sem chave**:

- **CoinGecko** — memecoins clássicas (DOGE, SHIB, PEPE, BONK, WIF, FLOKI...)
- **DexScreener** — qualquer par de DEX (Solana, Ethereum, BSC, Base...)

## Como rodar

```bash
pip install -r requirements.txt
python main.py
```

Para testar um único ciclo sem ficar rodando:

```bash
python main.py --once
```

### Com Docker (ideal para rodar 24/7 num servidor)

```bash
docker build -t memecoin-monitor .
docker run -d --restart unless-stopped --name memecoin-monitor memecoin-monitor
```

## Configuração

Edite o `config.json`:

| Campo | Descrição |
|---|---|
| `coingecko_ids` | IDs das moedas no CoinGecko (veja o id na URL da moeda em coingecko.com) |
| `dexscreener_pairs` | Pares de DEX no formato `"chain/enderecoDoPar"` (copie da URL do dexscreener.com) |
| `poll_interval_seconds` | Intervalo entre verificações (padrão: 60s) |
| `alert_threshold_percent` | Variação % entre ciclos que dispara alerta (padrão: 5%) |
| `alert_threshold_24h_percent` | Variação % em 24h que dispara alerta (padrão: 20%; `0` desativa) |
| `alert_cooldown_seconds` | Tempo mínimo entre alertas repetidos da mesma moeda (padrão: 15 min) |

Exemplo de par do DexScreener (moeda na Solana):

```json
"dexscreener_pairs": ["solana/8sLbNZoA1cfnvMJLPfp98ZLAnFSYCFApfJKMbiXNLwxj"]
```

## Alertas no Telegram e Discord (opcional)

Por padrão os alertas aparecem no log. Para receber no celular, configure via variáveis de ambiente:

**Telegram** — crie um bot com o [@BotFather](https://t.me/BotFather) e pegue seu chat id com o [@userinfobot](https://t.me/userinfobot):

```bash
export TELEGRAM_BOT_TOKEN="123456:ABC-DEF..."
export TELEGRAM_CHAT_ID="123456789"
```

**Discord** — crie um webhook nas configurações do canal:

```bash
export DISCORD_WEBHOOK_URL="https://discord.com/api/webhooks/..."
```

No Docker, passe com `-e`:

```bash
docker run -d --restart unless-stopped \
  -e TELEGRAM_BOT_TOKEN="..." \
  -e TELEGRAM_CHAT_ID="..." \
  memecoin-monitor
```
