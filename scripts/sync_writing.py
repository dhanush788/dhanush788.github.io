#!/usr/bin/env python3
"""Refresh the Writing section of index.html from the Medium feed.

Writes plain HTML between the WRITING:START/END markers so the posts are
crawlable text, not a client-side fetch. Run by .github/workflows/writing.yml
on a schedule; safe to run locally too.

    python3 scripts/sync_writing.py [--dry-run]
"""
import html
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

FEED = "https://medium.com/@dhanushpk50/feed"
PAGE = Path(__file__).resolve().parent.parent / "index.html"
START, END = "<!-- WRITING:START -->", "<!-- WRITING:END -->"
MAX_POSTS = 4
NS = {"content": "http://purl.org/rss/1.0/modules/content/"}
MONTHS = dict(Jan="Jan", Feb="Feb", Mar="Mar", Apr="Apr", May="May", Jun="Jun",
              Jul="Jul", Aug="Aug", Sep="Sep", Oct="Oct", Nov="Nov", Dec="Dec")

# Medium lowercases and hyphenates tags; .title() would render "Mysql", "Devops".
TAG_CASE = {
    "mysql": "MySQL", "postgresql": "PostgreSQL", "devops": "DevOps", "aws": "AWS",
    "gcp": "GCP", "ci-cd": "CI/CD", "nodejs": "Node.js", "javascript": "JavaScript",
    "typescript": "TypeScript", "golang": "Go", "ios": "iOS", "api": "API",
    "sql": "SQL", "oracle": "Oracle", "github": "GitHub", "ssh": "SSH",
    "database-replication": "Replication", "software-engineering": "Engineering",
    "github-contribution-graph": "GitHub",
}


def tag_label(tag: str) -> str:
    return TAG_CASE.get(tag.lower(), tag.replace("-", " ").title())


def summarise(body: str, limit: int = 155) -> str:
    """First real sentence of the post — skipping section headings."""
    text = html.unescape(re.sub(r"<[^>]+>", " ", body))
    text = re.sub(r"\s+", " ", text).replace(" )", ")").replace("( ", "(").strip()
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        s = sentence.strip()
        if len(s) < 50:          # a heading like "What Is MySQL Replication?"
            continue
        if len(s) <= limit:
            return s
        cut = s[:limit].rsplit(" ", 1)[0]
        if cut.count("(") > cut.count(")"):      # never end inside a parenthetical
            cut = cut[:cut.rfind("(")].rstrip()
        return cut.rstrip(",;:—-") + "…"
    return ""


def fetch_items():
    req = urllib.request.Request(FEED, headers={"User-Agent": "dhanush.lymsta.com/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        root = ET.fromstring(r.read())
    out = []
    for item in root.find("channel").findall("item")[:MAX_POSTS]:
        pub = (item.findtext("pubDate") or "").split()          # Sun, 05 Jul 2026 ...
        date = f"{MONTHS.get(pub[2], pub[2])} {pub[3]}" if len(pub) > 3 else ""
        tags = [c.text for c in item.findall("category") if c.text][:2]
        out.append({
            "title": item.findtext("title", "").strip(),
            "link": (item.findtext("link") or "").split("?")[0],
            "kicker": " · ".join([tag_label(t) for t in tags] + [date]) if tags else date,
            "summary": summarise(item.findtext("content:encoded", "", NS)),
        })
    return out


def render(items) -> str:
    blocks = []
    for it in items:
        blocks.append(
            '  <div class="art">\n'
            f'    <h3><a href="{html.escape(it["link"])}">{html.escape(it["title"])}</a></h3>\n'
            f'    <p class="kicker">{html.escape(it["kicker"])}</p>\n'
            f'    <p>{html.escape(it["summary"])}</p>\n'
            '  </div>'
        )
    return "\n".join(blocks)


def main() -> int:
    items = fetch_items()
    if not items:
        print("no items in feed; leaving the page alone")
        return 1
    if "--dry-run" in sys.argv:
        print(render(items))
        return 0
    page = PAGE.read_text()
    if START not in page or END not in page:
        print(f"markers missing in {PAGE}")
        return 1
    body = f"{START}\n{render(items)}\n{END}"
    updated = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: body, page, flags=re.S)
    if updated == page:
        print("writing section already current")
        return 0
    PAGE.write_text(updated)
    print(f"updated {len(items)} posts")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
