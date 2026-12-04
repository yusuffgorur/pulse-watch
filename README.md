# pulse-watch

RSS ve Atom akışlarını anahtar kelimelere göre filtreleyen, SQLite ile tekrarları engelleyen, Markdown özeti çıkaran ve isteğe bağlı Discord/Telegram bildirimi gönderen otomasyon botu.

## Özellikler

- Ek ağır kütüphane gerektirmeden RSS 2.0 ve Atom XML akışlarını ayrıştırır
- Kaynak bazlı veya genel anahtar kelime filtrelemesi yapar
- Görülen içerikleri SQLite veritabanında saklayarak aynı öğeyi iki kez bildirmez
- Markdown özet dosyası üretir; istenirse Discord ve Telegram webhook bildirimleri gönderir
- GitHub Actions üzerinde belirli aralıklarla otomatik çalışmaya hazır iş akışı içerir

## Kurulum

```bash
pip install -r requirements.txt
```

Takip etmek istediğin kaynakları ve anahtar kelimeleri düzenlemek için `config.example.yaml` dosyasını kullanabilirsin.

İsteğe bağlı bildirim ortam değişkenleri:

```bash
export DISCORD_WEBHOOK_URL="https://discord.com/api/webhooks/..."
export TELEGRAM_BOT_TOKEN="..."
export TELEGRAM_CHAT_ID="..."
```

## Kullanım

Veritabanını güncellemeden ve bildirim göndermeden test et (`--dry-run`):

```bash
python main.py --config config.example.yaml --dry-run
```

Normal çalıştır (SQLite + Markdown özet + webhook bildirimleri):

```bash
python main.py --config config.example.yaml
```

## Testler

```bash
python -m unittest discover -s tests -v
```
