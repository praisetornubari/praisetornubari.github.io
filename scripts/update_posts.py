"""Fetch the Substack RSS feed and write posts.json for the website blog."""
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

FEED = "https://tornubari.substack.com/feed"

req = urllib.request.Request(FEED, headers={"User-Agent": "Mozilla/5.0"})
root = ET.fromstring(urllib.request.urlopen(req, timeout=30).read())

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

with open("posts.json", "w", encoding="utf-8") as f:
    json.dump(posts, f, ensure_ascii=False, indent=2)
print(f"Wrote {len(posts)} posts")
