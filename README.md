# pulse-watch

Automated RSS/Atom feed tracker that filters incoming posts by keyword, deduplicates them in SQLite, writes a Markdown digest, and optionally sends Discord or Telegram alerts.

## Features

- Parses both RSS 2.0 and Atom XML feeds with zero heavy scraping dependencies
- Per-feed and global keyword matching
- Persistent SQLite state so items are never reported twice
- Markdown digest output plus optional Discord and Telegram webhook notifications
- Includes a GitHub Actions workflow to run automatically on a schedule

## Setup

```bash
pip install -r requirements.txt
```

Copy and edit `config.example.yaml` with the feeds and keywords you want to track.

Optional environment variables for notifications:

```bash
export DISCORD_WEBHOOK_URL="https://discord.com/api/webhooks/..."
export TELEGRAM_BOT_TOKEN="..."
export TELEGRAM_CHAT_ID="..."
```

## Usage

Dry run without saving state or sending alerts:

```bash
python main.py --config config.example.yaml --dry-run
```

Run and update SQLite + digest:

```bash
python main.py --config config.example.yaml
```

## Tests

```bash
python -m unittest discover -s tests -v
```
