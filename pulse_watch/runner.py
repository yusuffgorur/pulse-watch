from pathlib import Path
import sys
import urllib.error

from .config import WatchConfig, load_config
from .fetcher import fetch_feed, matches_keywords
from .notifier import dispatch_notifications
from .storage import FeedItem, ItemStore


def run_once(config: WatchConfig, dry_run: bool = False) -> list[FeedItem]:
    store = ItemStore(config.db_path)
    matched: list[FeedItem] = []

    for feed in config.feeds:
        try:
            items = fetch_feed(feed.url, source_name=feed.name)
        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            print(f"{feed.name} akışı alınamadı: {exc}", file=sys.stderr)
            continue

        keywords = feed.keywords or config.global_keywords
        for item in items:
            if matches_keywords(item, keywords):
                matched.append(item)

    new_items = store.filter_new(matched)
    if not dry_run and new_items:
        store.mark_seen(new_items)
        dispatch_notifications(new_items, config.digest_path)
    elif dry_run:
        for item in new_items:
            print(f"[{item.source}] {item.title} -> {item.link}")

    return new_items


def run_from_file(config_path: Path, dry_run: bool = False) -> list[FeedItem]:
    config = load_config(config_path)
    return run_once(config, dry_run=dry_run)
