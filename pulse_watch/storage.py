from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
import sqlite3


@dataclass
class FeedItem:
    item_id: str
    source: str
    title: str
    link: str
    published: str
    summary: str


class ItemStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self):
        return closing(sqlite3.connect(self.db_path))

    def _init_schema(self) -> None:
        with self._connect() as conn:
            with conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS seen_items (
                        item_id TEXT PRIMARY KEY,
                        source TEXT NOT NULL,
                        title TEXT NOT NULL,
                        link TEXT NOT NULL,
                        published TEXT,
                        seen_at TEXT NOT NULL
                    )
                    """
                )

    def filter_new(self, items: list[FeedItem]) -> list[FeedItem]:
        if not items:
            return []
        with self._connect() as conn:
            placeholders = ",".join("?" for _ in items)
            rows = conn.execute(
                f"SELECT item_id FROM seen_items WHERE item_id IN ({placeholders})",
                [item.item_id for item in items],
            ).fetchall()
        existing = {row[0] for row in rows}
        return [item for item in items if item.item_id not in existing]

    def mark_seen(self, items: list[FeedItem]) -> int:
        if not items:
            return 0
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with self._connect() as conn:
            with conn:
                conn.executemany(
                    """
                    INSERT OR IGNORE INTO seen_items (item_id, source, title, link, published, seen_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    [
                        (item.item_id, item.source, item.title, item.link, item.published, now)
                        for item in items
                    ],
                )
            return conn.total_changes

    def count_seen(self) -> int:
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) FROM seen_items").fetchone()
        return int(row[0]) if row else 0
