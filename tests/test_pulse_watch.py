from pathlib import Path
import tempfile
import unittest

from pulse_watch.fetcher import matches_keywords, parse_feed_xml
from pulse_watch.notifier import format_markdown_digest, write_digest
from pulse_watch.storage import ItemStore

SAMPLE_RSS = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Dev Feed</title>
    <item>
      <title>Python 3.14 Performance Updates</title>
      <link>https://example.com/py314</link>
      <pubDate>Mon, 01 Dec 2025 10:00:00 GMT</pubDate>
      <description>&lt;p&gt;Faster interpreter loops and tooling improvements.&lt;/p&gt;</description>
    </item>
    <item>
      <title>Gardening Tips for Winter</title>
      <link>https://example.com/garden</link>
      <pubDate>Mon, 01 Dec 2025 09:00:00 GMT</pubDate>
      <description>How to protect indoor plants.</description>
    </item>
  </channel>
</rss>
"""

SAMPLE_ATOM = """<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>Releases</title>
  <entry>
    <title>New SQLite Automation Toolkit</title>
    <link href="https://example.com/sqlite-tool" />
    <updated>2025-12-01T12:00:00Z</updated>
    <summary>Lightweight Python workflow engine.</summary>
  </entry>
</feed>
"""


class TestPulseWatch(unittest.TestCase):
    def test_parse_rss_and_keyword_filter(self) -> None:
        items = parse_feed_xml(SAMPLE_RSS, source_name="Dev Feed")
        self.assertEqual(len(items), 2)
        filtered = [i for i in items if matches_keywords(i, ["python"])]
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0].link, "https://example.com/py314")

    def test_parse_atom_and_sqlite_dedupe(self) -> None:
        items = parse_feed_xml(SAMPLE_ATOM, source_name="Releases")
        self.assertEqual(len(items), 1)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = ItemStore(root / "watch.db")
            first = store.filter_new(items)
            self.assertEqual(len(first), 1)

            store.mark_seen(first)
            self.assertEqual(store.count_seen(), 1)
            self.assertEqual(len(store.filter_new(items)), 0)

            digest = write_digest(first, root / "digest.md")
            content = digest.read_text(encoding="utf-8")
            self.assertIn("New SQLite Automation Toolkit", content)
            self.assertIn("Pulse Watch Digest", format_markdown_digest(first))


if __name__ == "__main__":
    unittest.main()
