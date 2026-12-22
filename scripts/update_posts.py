"""Fetch the Substack RSS feed and write posts.json for the website blog.

Runs every morning, but only changes the site when there is a new letter:
the workflow commits posts.json only if it changed. If Substack doesn't
answer (it sometimes blocks GitHub's servers), the run ends quietly and the
site keeps its current list, so no failure emails.
"""
import json
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

FEED = "https://tornubari.substack.com/feed"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept": "application/rss+xml, application/xml;q=0.9, */*;q=0.8",
}

raw = None
for attempt in range(1, 4):
    try:
        req = urllib.request.Request(FEED, headers=HEADERS)
        raw = urllib.request.urlopen(req, timeout=30).read()
        break
    except Exception as e:  # network error, 403, timeout
        print(f"Attempt {attempt} failed: {e}")
        time.sleep(20 * attempt)

if raw is None:
    print("Substack did not answer today. Keeping the current posts.json.")
    sys.exit(0)

root = ET.fromstring(raw)
posts = []
for item in root.iter("item"):
    enclosure = item.find("enclosure")
    image = enclosure.get("url", "") if enclosure is not None else ""
    posts.append({
        "title": (item.findtext("title") or "").strip(),
        "link": (item.findtext("link") or "").strip(),
        "date": parsedate_to_datetime(item.findtext("pubDate")).date().isoformat(),
        "subtitle": re.sub(r"<[^>]+>", "", item.findtext("description") or "").strip(),
        "image": image,
    })

if not posts:
    print("Feed had no posts. Keeping the current posts.json.")
    sys.exit(0)

with open("posts.json", "w", encoding="utf-8") as f:
    json.dump(posts, f, ensure_ascii=False, indent=2)
print(f"Wrote {len(posts)} posts")
