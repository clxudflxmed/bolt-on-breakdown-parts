"""Add any new Bolt-On Breakdown upload to the parts site.
Reads the channel's public YouTube feed, skips videos already on the page
and anything about Tesla, and puts a card for each new one at the top."""
import html, re, urllib.request
from urllib.parse import urlparse

FEED = "https://www.youtube.com/feeds/videos.xml?channel_id=UCOqTxAeLjbF7RVNihgeKrGQ"
SKIP_HOSTS = ("youtube.com", "youtu.be", "tiktok.com", "instagram.com", "github.io")

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8")

def tag(e, name):
    m = re.search(rf"<{name}>(.*?)</{name}>", e, re.S)
    return html.unescape(m.group(1)).strip() if m else ""

def card(vid, title, date, desc):
    clean = re.sub(r"\s*#shorts\b", "", title, flags=re.I).strip()
    short = "#shorts" in title.lower()
    links, seen = [], set()
    for u in re.findall(r"https?://[^\s<>\"']+", desc):
        u = u.rstrip(".,)")
        host = urlparse(u).netloc.lower().removeprefix("www.")
        if not host or any(h in host for h in SKIP_HOSTS) or u.lower().endswith(".pdf") or u in seen:
            continue
        seen.add(u)
        links.append(f'<li><a href="{html.escape(u)}" target="_blank" rel="noopener">{html.escape(host)}</a></li>')
    items = "".join(links[:6]) or '<li class="muted">Full parts list in the video description</li>'
    watch = f"https://youtube.com/shorts/{vid}" if short else f"https://www.youtube.com/watch?v={vid}"
    label = "▶ Watch the Short" if short else "▶ Watch the video"
    kind = "Short" if short else "Video"
    t = html.escape(clean)
    return (f'<article class="card" data-q="{html.escape(clean.lower())}"><div class="meta">{kind} · {date}</div>'
            f'<h2>{t}</h2><a class="watch" href="{watch}" target="_blank" rel="noopener">{label}</a><ul>{items}</ul></article>')

def main():
    page = open("index.html", encoding="utf-8").read()
    # repair any link that had extra description text glued on after a line break
    page = re.sub(r'href="(https?://[^"\n]+)\n[^"]*"', r'href="\1"', page)
    new = []
    for e in fetch(FEED).split("<entry>")[1:]:
        vid, title = tag(e, "yt:videoId"), tag(e, "title")
        if not vid or vid in page or "tesla" in title.lower():
            continue
        d = re.search(r"\d{4}-\d{2}-\d{2}", tag(e, "published"))
        new.append(card(vid, title, d.group(0) if d else "", tag(e, "media:description")))
    if new:
        page = page.replace('<main id="m">', '<main id="m">' + "".join(new), 1)
    open("index.html", "w", encoding="utf-8").write(page)
    print(f"added {len(new)} new video(s)")

if __name__ == "__main__":
    main()
