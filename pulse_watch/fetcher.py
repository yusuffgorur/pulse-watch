from html import unescape
import hashlib
import re
import urllib.request
import xml.etree.ElementTree as ET

from .storage import FeedItem

TAG_RE = re.compile(r"<[^>]+>")


def strip_html(text: str) -> str:
    cleaned = TAG_RE.sub(" ", unescape(text or ""))
    return re.sub(r"\s+", " ", cleaned).strip()


def _make_id(source: str, link: str, title: str) -> str:
    raw = f"{source}|{link or title}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:20]


def _local_tag(tag: str) -> str:
    if "}" in tag:
        return tag.split("}", 1)[1].lower()
    return tag.lower()


def _child_text(elem: ET.Element, names: tuple[str, ...]) -> str:
    for child in elem:
        if _local_tag(child.tag) in names and child.text:
            return child.text.strip()
    return ""


def parse_feed_xml(xml_text: str, source_name: str) -> list[FeedItem]:
    root = ET.fromstring(xml_text)
    items = []

    for node in root.iter():
        tag = _local_tag(node.tag)
        if tag not in {"item", "entry"}:
            continue

        title = strip_html(_child_text(node, ("title",)))
        link = _child_text(node, ("link",))
        if not link:
            for child in node:
                if _local_tag(child.tag) == "link" and child.attrib.get("href"):
                    link = child.attrib["href"].strip()
                    break

        published = _child_text(node, ("pubdate", "published", "updated"))
        summary = strip_html(_child_text(node, ("description", "summary", "content")))[:240]

        if not title and not link:
            continue

        items.append(
            FeedItem(
                item_id=_make_id(source_name, link, title),
                source=source_name,
                title=title or link,
                link=link,
                published=published,
                summary=summary,
            )
        )

    return items


def fetch_feed(url: str, source_name: str, timeout: int = 15) -> list[FeedItem]:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "pulse-watch/1.0"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        xml_bytes = resp.read()
    return parse_feed_xml(xml_bytes.decode("utf-8", errors="ignore"), source_name=source_name)


def matches_keywords(item: FeedItem, keywords: list[str]) -> bool:
    if not keywords:
        return True
    haystack = f"{item.title} {item.summary}".lower()
    return any(kw.lower() in haystack for kw in keywords)
