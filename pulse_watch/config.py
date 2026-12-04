from dataclasses import dataclass, field
from pathlib import Path
import yaml


@dataclass
class FeedSource:
    name: str
    url: str
    keywords: list[str] = field(default_factory=list)


@dataclass
class WatchConfig:
    db_path: Path
    digest_path: Path
    feeds: list[FeedSource]
    global_keywords: list[str] = field(default_factory=list)


def load_config(path: Path) -> WatchConfig:
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    feeds = [
        FeedSource(
            name=str(item["name"]),
            url=str(item["url"]),
            keywords=[str(k).lower() for k in item.get("keywords", [])],
        )
        for item in raw.get("feeds", [])
    ]
    return WatchConfig(
        db_path=Path(raw.get("db_path", "pulse_watch.db")),
        digest_path=Path(raw.get("digest_path", "digest.md")),
        feeds=feeds,
        global_keywords=[str(k).lower() for k in raw.get("keywords", [])],
    )
