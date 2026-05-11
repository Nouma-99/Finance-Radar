import requests
import json
import os
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

BRAVE_API_KEY = os.environ.get("BRAVE_API_KEY", "")
BRAVE_QUERIES = ["marchés financiers", "CAC 40 bourse", "économie actualités"]
BRAVE_NEWS_URL = "https://api.search.brave.com/res/v1/news/search"

RSS_FEEDS = [
    {
        "source": "Le Monde",
        "category": "politique",
        "url": "https://www.lemonde.fr/international/rss_full.xml",
    },
    {
        "source": "Le Monde Economie",
        "category": "finance",
        "url": "https://www.lemonde.fr/economie/rss_full.xml",
    },
]


def parse_rfc2822(date_str: str) -> datetime:
    """Convertit une date RSS (RFC 2822) en datetime UTC."""
    try:
        from email.utils import parsedate_to_datetime
        return parsedate_to_datetime(date_str).astimezone(timezone.utc)
    except Exception:
        return datetime.min.replace(tzinfo=timezone.utc)


def brave_age_to_datetime(age: str) -> datetime:
    """Convertit '2 hours ago', '3 days ago' en datetime approximatif."""
    now = datetime.now(timezone.utc)
    m = re.match(r"(\d+)\s+(second|minute|hour|day|week|month)", age or "")
    if not m:
        return now - timedelta(days=7)
    n, unit = int(m.group(1)), m.group(2)
    deltas = {"second": 1, "minute": 60, "hour": 3600, "day": 86400, "week": 604800, "month": 2592000}
    return now - timedelta(seconds=n * deltas.get(unit, 86400))


def parse_feed(feed: dict) -> list:
    try:
        r = requests.get(feed["url"], headers=HEADERS, timeout=10)
        r.raise_for_status()
        root = ET.fromstring(r.content)
        items = []
        for item in root.findall(".//item")[:8]:
            title   = (item.findtext("title") or "").strip()
            link    = (item.findtext("link")  or "").strip()
            pubdate = (item.findtext("pubDate") or "").strip()
            source_el = item.find("{http://purl.org/dc/elements/1.1/}creator") or item.find("source")
            source_name = source_el.text.strip() if source_el is not None and source_el.text else feed["source"]

            image = None
            desc = item.findtext("description") or ""
            m = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', desc)
            if m:
                image = m.group(1)
            if not image:
                media = item.find("{http://search.yahoo.com/mrss/}content")
                if media is not None:
                    image = media.get("url")

            if title:
                items.append({
                    "title":    title,
                    "link":     link,
                    "date":     pubdate,
                    "date_ts":  parse_rfc2822(pubdate).isoformat(),
                    "source":   source_name,
                    "category": feed.get("category", "finance"),
                    "image":    image,
                })
        return items
    except Exception as e:
        print(f"  ERREUR {feed['source']}: {e}")
        return []


def fetch_brave_news() -> list:
    if not BRAVE_API_KEY:
        print("  Brave: BRAVE_API_KEY non definie, skip")
        return []
    items = []
    headers = {"Accept": "application/json", "X-Subscription-Token": BRAVE_API_KEY}
    for query in BRAVE_QUERIES:
        try:
            r = requests.get(
                BRAVE_NEWS_URL,
                headers=headers,
                params={"q": query, "count": 6, "search_lang": "fr", "country": "fr"},
                timeout=10,
            )
            r.raise_for_status()
            results = r.json().get("results", [])
            for art in results:
                age = art.get("age", "")
                dt = brave_age_to_datetime(age)
                items.append({
                    "title":    art.get("title", "").strip(),
                    "link":     art.get("url", ""),
                    "date":     dt.strftime("%a, %d %b %Y %H:%M:%S +0000"),
                    "date_ts":  dt.isoformat(),
                    "source":   art.get("meta_url", {}).get("hostname", "Brave"),
                    "category": "finance",
                    "image":    (art.get("thumbnail") or {}).get("src"),
                })
            print(f"  Brave '{query}': {len(results)} articles")

        except Exception as e:
            print(f"  Brave ERREUR '{query}': {e}")
    return items


def main():
    rss_items = []
    for feed in RSS_FEEDS:
        items = parse_feed(feed)
        rss_items.extend(items)
        print(f"  {feed['source']}: {len(items)} articles")

    brave_items = fetch_brave_news()

    # 50/50 : 15 RSS + 15 Brave, puis tri global par date desc
    rss_items.sort(key=lambda x: x.get("date_ts", ""), reverse=True)
    brave_items.sort(key=lambda x: x.get("date_ts", ""), reverse=True)
    mixed = rss_items[:15] + brave_items[:15]
    mixed.sort(key=lambda x: x.get("date_ts", ""), reverse=True)

    out = {
        "generated_at": datetime.now().isoformat(),
        "articles": mixed,
    }
    path = os.path.join(DATA_DIR, "news.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(f"\n{len(mixed)} articles sauvegardes -> {path}")


if __name__ == "__main__":
    main()
