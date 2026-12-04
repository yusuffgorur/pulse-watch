from datetime import datetime, timezone
from pathlib import Path
import json
import os
import urllib.request

from .storage import FeedItem


def format_markdown_digest(items: list[FeedItem]) -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [f"# Pulse Watch Özeti ({stamp})", ""]
    if not items:
        lines.append("Yeni eşleşen içerik bulunamadı.")
        return "\n".join(lines) + "\n"

    for item in items:
        lines.append(f"- **[{item.title}]({item.link})** (`{item.source}`)")
        if item.summary:
            lines.append(f"  {item.summary}")
    return "\n".join(lines) + "\n"


def write_digest(items: list[FeedItem], output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(format_markdown_digest(items), encoding="utf-8")
    return output_path


def send_discord(items: list[FeedItem], webhook_url: str) -> None:
    if not items:
        return
    lines = [f"**{item.source}**: [{item.title}]({item.link})" for item in items[:10]]
    payload = json.dumps({"content": "\n".join(lines)[:1900]}).encode("utf-8")
    req = urllib.request.Request(
        webhook_url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15):
        return


def send_telegram(items: list[FeedItem], bot_token: str, chat_id: str) -> None:
    if not items:
        return
    lines = [f"{item.source} - {item.title}\n{item.link}" for item in items[:10]]
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = json.dumps({"chat_id": chat_id, "text": "\n\n".join(lines)[:3900]}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15):
        return


def dispatch_notifications(items: list[FeedItem], digest_path: Path) -> None:
    write_digest(items, digest_path)

    discord_url = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()
    if discord_url:
        send_discord(items, discord_url)

    tg_token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    tg_chat = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if tg_token and tg_chat:
        send_telegram(items, tg_token, tg_chat)
