"""Keep the Bolt-On Breakdown parts site up to date.
Reads the channel's public YouTube feed, skips videos already on the page
and anything about Tesla, and puts a card for each new one at the top.
Run with --restyle to redraw every card in the current design."""
import html, re, sys, time, urllib.error, urllib.request
from datetime import date as _d
from urllib.parse import urlparse

FEED = "https://www.youtube.com/feeds/videos.xml?channel_id=UCOqTxAeLjbF7RVNihgeKrGQ"
SKIP_HOSTS = ("youtube.com", "youtu.be", "tiktok.com", "instagram.com", "github.io")
STORES = {
    "roughcountry.com": "Rough Country", "realtruck.com": "RealTruck", "quadratec.com": "Quadratec",
    "borla.com": "Borla", "edgeautosport.com": "Edge Autosport", "curtmfg.com": "CURT",
    "wildhammermotorsports.com": "Wildhammer", "vividracing.com": "Vivid Racing",
    "trifectaperformance.com": "Trifecta", "tfswheels.com": "TFS Wheels", "shopjdm.com": "ShopJDM",
    "shopdap.com": "DAP", "rzgmotorsports.com": "RZG Motorsports", "rocky4x4.com": "Rocky 4x4",
    "remark-usa.com": "Remark", "raxiom.com": "Raxiom", "planet-miata.com": "Planet Miata",
    "ohlins.com": "Öhlins", "octanemotorsports.com": "Octane Motorsports", "oakos.com": "Oakos",
    "meganracing.com": "Megan Racing", "mbrp.com": "MBRP", "shop.mbrp.com": "MBRP",
    "jenspeedsolutions.com": "Jen Speed", "jdmuscleusa.com": "JDMuscle", "goapr.com": "APR",
    "everythingtruckparts.com": "Everything Truck Parts", "eibach.com": "Eibach",
    "americantrucks.com": "AmericanTrucks", "amazon.com": "Amazon", "summitracing.com": "Summit Racing",
    "autozone.com": "AutoZone", "ecstuning.com": "ECS Tuning", "weathertech.com": "WeatherTech",
    "majesticcarmats.com": "Majestic Car Mats",
}

# Affiliate: Majestic Car Mats (referral link). Added only to cards about floor mats / liners / cargo mats.
MAJESTIC = "https://majesticcarmats.com/?ref=sethchaney"
MAT_WORDS = ("floor liner", "floorliner", "floor mat", "floor-mat", "floor-liner", "cargo mat", "cargo liner",
             "cargo-mat", "cargo-liner", "car mat", "digifit", "all-weather-floor")

# Affiliate: Vicrez (Tapfiliate, ref m2fhndc). A "Vicrez (supports the channel)" button is added next to a
# store link ONLY when Vicrez sells that exact part (same brand + part number + fitment). Map the original
# store URL to the Vicrez product URL here. Checked 2026-12-14: Vicrez only carries its own house brands
# (Vicrez, Vicrez Performance, VCORSA tires, etc.), so none of the current parts match and this is empty.
VICREZ_REF = "m2fhndc"
VICREZ_HOME = f"https://www.vicrez.com/?ref={VICREZ_REF}"
VICREZ = {}

def vicrez_url(u):
    if re.search(r"[?&]ref=", u):
        return u
    return u + ("&" if "?" in u else "?") + "ref=" + VICREZ_REF

def tag_vicrez(page):
    """Make sure every vicrez.com link on the page carries the affiliate ref."""
    def fix(m):
        u = html.unescape(m.group(1))
        return 'href="' + html.escape(vicrez_url(u)) + '"' if "vicrez.com" in urlparse(u).netloc.lower() else m.group(0)
    return re.sub(r'href="(https?://[^"]+)"', fix, page)

def is_mat_card(title, links):
    text = (title + " " + " ".join(links)).lower()
    return any(w in text for w in MAT_WORDS)

def store(u):
    host = urlparse(u).netloc.lower().removeprefix("www.")
    return STORES.get(host) or host.split(".")[-2].replace("-", " ").title()

def pretty(d):
    try:
        y, m, dd = map(int, d.split("-"))
        return _d(y, m, dd).strftime("%b %-d, %Y")
    except Exception:
        return d

def render(vid, title, meta, d, links, short=True):
    watch = f"https://youtube.com/shorts/{vid}" if short else f"https://www.youtube.com/watch?v={vid}"
    links = [u for u in links if "majesticcarmats.com" not in u and "vicrez.com" not in u][:6]
    links = [x for u in links for x in ([u, vicrez_url(VICREZ[u])] if u in VICREZ else [u])]
    if is_mat_card(title, links):
        links = links + [MAJESTIC]
    def aff(u):
        return "majesticcarmats.com" in u or "vicrez.com" in u
    def label(u):
        return "Vicrez (supports the channel)" if "vicrez.com" in u else store(u)
    shop = "".join(f'<a class="buy{' aff' if aff(u) else ''}" href="{html.escape(u)}" target="_blank" rel="noopener {'sponsored' if aff(u) else 'nofollow'}">{html.escape(label(u))} <span>↗</span></a>' for u in links)
    shop = f'<p class="lbl">Where to buy</p><div class="shop">{shop}</div>' if shop else '<p class="lbl muted">Parts list is in the video description</p>'
    tag = "Short" if short else "Full video"
    t = html.escape(title)
    return (f'<article class="card" data-q="{html.escape(title.lower())}" data-vid="{vid}" data-short="{int(short)}" data-ep="{html.escape(meta)}" data-date="{d}">'
            f'<a class="thumb" href="{watch}" target="_blank" rel="noopener"><img loading="lazy" src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="{t}"><span class="tag">{tag}</span><span class="play">▶</span></a>'
            f'<div class="body"><div class="meta">{html.escape(meta + " · " if meta else "")}{pretty(d)}</div><h2>{t}</h2>{shop}'
            f'<a class="watch" href="{watch}" target="_blank" rel="noopener">Watch on YouTube</a></div></article>')

HEAD = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bolt-On Breakdown · Parts &amp; Prices</title><meta name="description" content="The parts and real prices from every Bolt-On Breakdown video: truck, Jeep and car mod install guides.">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' rx='22' fill='%23e8590c'/><text x='50' y='68' font-size='52' text-anchor='middle' fill='white' font-family='Arial' font-weight='700'>BB</text></svg>">
<style>
:root{--bg:#f6f7f9;--card:#fff;--ink:#14171c;--mut:#5d6673;--line:#e3e6eb;--acc:#e8590c;--acc2:#c44a08}
*{box-sizing:border-box}body{margin:0;font-family:Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--ink);line-height:1.45}
.top{background:#fff;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:5}
.bar{max-width:1180px;margin:auto;display:flex;align-items:center;justify-content:space-between;padding:12px 20px;gap:12px}
.brand{display:flex;align-items:center;gap:10px;font-weight:800;letter-spacing:.3px;color:var(--ink);text-decoration:none}
.logo{width:34px;height:34px;border-radius:9px;background:var(--acc);color:#fff;display:grid;place-items:center;font-size:.85rem}
.social{display:flex;gap:8px;flex-wrap:wrap;justify-content:flex-end}.social a.pg{border-color:var(--acc);color:var(--acc2);font-weight:600}.social a{font-size:.85rem;color:var(--ink);text-decoration:none;padding:6px 12px;border:1px solid var(--line);border-radius:999px;background:#fff}
.social a:hover{border-color:var(--ink)}
.hero{max-width:1180px;margin:auto;padding:36px 20px 8px}
.hero h1{font-size:clamp(1.7rem,4vw,2.5rem);margin:0 0 8px;line-height:1.15}.hero p{color:var(--mut);margin:0 0 18px;max-width:640px;font-size:1.05rem}
.trust{display:flex;flex-wrap:wrap;gap:8px 18px;color:var(--mut);font-size:.9rem;margin-bottom:18px}.trust b{color:var(--ink)}
#q{width:100%;max-width:560px;padding:13px 16px;border-radius:12px;border:1px solid var(--line);background:#fff;font-size:1rem;outline:none}
#q:focus{border-color:var(--acc);box-shadow:0 0 0 3px #e8590c22}
main{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:18px;padding:22px 20px 40px;max-width:1180px;margin:auto}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden;display:flex;flex-direction:column;box-shadow:0 1px 2px #0000000a}
.thumb{position:relative;display:block;aspect-ratio:16/9;background:#dfe3e8;overflow:hidden}
.thumb img{width:100%;height:100%;object-fit:cover;display:block}
.tag{position:absolute;left:10px;top:10px;background:#fff;color:var(--ink);font-size:.72rem;font-weight:700;padding:3px 8px;border-radius:6px}
.play{position:absolute;inset:0;margin:auto;width:52px;height:52px;border-radius:50%;background:#000000a0;color:#fff;display:grid;place-items:center;font-size:1.1rem;opacity:.9}
.body{padding:14px 16px 16px;display:flex;flex-direction:column;flex:1}
.meta{color:var(--mut);font-size:.8rem}.card h2{font-size:1.02rem;margin:4px 0 12px;line-height:1.3}
.lbl{font-size:.72rem;text-transform:uppercase;letter-spacing:.6px;color:var(--mut);margin:0 0 6px;font-weight:700}.muted{font-weight:500;text-transform:none;letter-spacing:0;font-size:.85rem}
.shop{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:14px}
.buy{font-size:.85rem;color:var(--ink);text-decoration:none;padding:6px 10px;border-radius:8px;background:#f1f3f6;border:1px solid var(--line)}
.buy span{color:var(--mut)}.buy:hover{border-color:var(--acc);color:var(--acc2)}
.watch{margin-top:auto;text-align:center;background:var(--acc);color:#fff;font-weight:700;text-decoration:none;padding:10px;border-radius:10px;font-size:.92rem}
.watch:hover{background:var(--acc2)}
footer{border-top:1px solid var(--line);background:#fff;color:var(--mut);font-size:.85rem}
footer div{max-width:1180px;margin:auto;padding:24px 20px}footer a{color:var(--acc2)}
.gear{max-width:1180px;margin:auto;padding:14px 20px 0}.gear h2{font-size:.72rem;text-transform:uppercase;letter-spacing:.6px;color:var(--mut);margin:0 0 8px;font-weight:700}
.gear-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}.gear-card{display:flex;flex-direction:column;gap:2px;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px;text-decoration:none;color:var(--ink);box-shadow:0 1px 2px #0000000a}
.gear-card:hover{border-color:var(--acc)}.gear-k{font-size:.8rem;color:var(--mut)}.gear-card b{font-size:1rem}.gear-go{color:var(--acc2);font-weight:600;font-size:.88rem;margin-top:4px}.disc{color:var(--mut);font-size:.8rem;margin:8px 0 0}
@media(max-width:560px){.social a{padding:5px 9px;font-size:.78rem}.bar{flex-wrap:wrap}}
</style></head><body>
<div class="top"><div class="bar"><a class="brand" href="./"><span class="logo">BB</span>Bolt-On Breakdown</a>
<nav class="social"><a class="pg" href="build.html">My build</a><a class="pg" href="sponsors.html">Work with us</a><a href="https://www.youtube.com/@BoltOnBreakdown" target="_blank" rel="noopener">YouTube</a><a href="https://www.tiktok.com/@boltonbreakdown" target="_blank" rel="noopener">TikTok</a><a href="https://www.instagram.com/boltonbreakdown/" target="_blank" rel="noopener">Instagram</a></nav></div></div>
<section class="hero"><h1>The parts from every video, with real prices.</h1>
<p>Saw a mod in one of our Shorts? Find the exact parts here and buy them straight from the brand or a well-known retailer.</p>
<div class="trust"><span><b>__COUNT__</b> videos</span><span>Links go straight to the store</span><span>Nothing sold here, no sign-up</span></div>
<input id="q" type="search" placeholder="Search your truck or mod: F-150, leveling kit, exhaust…" oninput="f()"></section>
<section class="gear"><h2>Gear we use &amp; recommend</h2><div class="gear-grid"><a class="gear-card" href="https://majesticcarmats.com/?ref=sethchaney" target="_blank" rel="noopener sponsored"><span class="gear-k">Majestic Car Mats</span><b>Custom-fit floor mats for trucks &amp; Jeeps</b><span class="gear-go">Shop floor mats ↗</span></a><a class="gear-card" href="https://www.vicrez.com/?ref=m2fhndc" target="_blank" rel="noopener sponsored"><span class="gear-k">Vicrez</span><b>Body kits, lights &amp; accessories</b><span class="gear-go">Shop Vicrez ↗</span></a></div><p class="disc">Some links are affiliate links. We may earn a small commission at no extra cost to you.</p></section>
<main id="m">"""

FOOT = """</main>
<footer><div>Prices change and results vary, so always check fitment for your exact year and trim before you buy. Install steps in our videos are general guides; follow the manufacturer's instructions and torque specs.<br><br>Some links, including Majestic Car Mats and Vicrez, are affiliate links; the channel may earn a commission at no extra cost to you.<br><br>Shop Vicrez body kits, wheels and performance parts and support the channel: <a href="__VICREZ_HOME__" target="_blank" rel="noopener sponsored">Shop Vicrez ↗</a><br><br>Want your truck next? Comment on any video. · <a href="build.html">My build</a> · <a href="sponsors.html">Work with us</a> · © Bolt-On Breakdown</div></footer>
<script>function f(){const q=document.getElementById('q').value.toLowerCase();document.querySelectorAll('.card').forEach(c=>c.style.display=c.dataset.q.includes(q)?'':'none')}</script>
<script src="bot.js?v=1" defer></script>
</body></html>
"""

def parse_cards(page):
    """Read every card on the page, whichever design it was drawn in."""
    out = []
    for a in re.findall(r'<article class="card".*?</article>', page, re.S):
        vid = re.search(r'(?:shorts/|watch\?v=|/vi/)([\w-]{11})', a).group(1)
        title = html.unescape(re.sub(r"<.*?>", "", re.search(r"<h2>(.*?)</h2>", a, re.S).group(1)))
        short = 'data-short="0"' not in a and "watch?v=" not in a
        m = re.search(r'data-ep="([^"]*)"', a)
        ep = html.unescape(m.group(1)) if m else (re.search(r'class="meta">\s*(Ep\d+)', a).group(1) if re.search(r'class="meta">\s*(Ep\d+)', a) else "")
        dm = re.search(r'data-date="([^"]*)"', a) or re.search(r"(\d{4}-\d{2}-\d{2})", a)
        links = [html.unescape(u) for u in re.findall(r'href="(https?://[^"]+)"', a)
                 if not any(h in urlparse(html.unescape(u)).netloc for h in SKIP_HOSTS + ("ytimg.com",))]
        out.append(dict(vid=vid, title=title, meta=ep, d=dm.group(1) if dm else "", links=list(dict.fromkeys(links)), short=short))
    return out

def fetch(url, attempts=6):
    """Fetch with retries. YouTube's feed throws 5xx/429 blips, so back off up to ~5 min total."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    last = None
    waits = [10, 20, 40, 60, 90]
    for attempt in range(attempts):
        try:
            return urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
        except urllib.error.HTTPError as e:
            last = e
            if e.code not in (429, 500, 502, 503, 504):
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            last = e
        if attempt < attempts - 1:
            w = waits[min(attempt, len(waits) - 1)]
            print(f"fetch failed ({last}); retry {attempt + 2}/{attempts} in {w}s")
            time.sleep(w)
    raise last

def tag(e, name):
    m = re.search(rf"<{name}>(.*?)</{name}>", e, re.S)
    return html.unescape(m.group(1)).strip() if m else ""

def from_feed(known):
    new = []
    for e in fetch(FEED).split("<entry>")[1:]:
        vid, title = tag(e, "yt:videoId"), tag(e, "title")
        if not vid or vid in known or "tesla" in title.lower():
            continue
        short = "#shorts" in title.lower()
        clean = re.sub(r"\s*#shorts\b", "", title, flags=re.I).strip()
        d = re.search(r"\d{4}-\d{2}-\d{2}", tag(e, "published"))
        links = []
        for u in re.findall(r"https?://[^\s<>\"']+", tag(e, "media:description")):
            u = u.rstrip(".,)")
            host = urlparse(u).netloc.lower()
            if host and not any(h in host for h in SKIP_HOSTS) and not u.lower().endswith(".pdf") and u not in links:
                links.append(u)
        new.append(dict(vid=vid, title=clean, meta="", d=d.group(0) if d else "", links=links, short=short))
    return new

def main():
    page = open("index.html", encoding="utf-8").read()
    page = re.sub(r'href="(https?://[^"\n]+)\n[^"]*"', r'href="\1"', page)
    cards = parse_cards(page)
    try:
        new = from_feed({c["vid"] for c in cards})
    except Exception as e:  # feed still down after retries: skip today, don't fail the run
        print(f"::warning::YouTube feed unavailable after retries ({e}); skipping video sync this run")
        return
    if not new and "--restyle" not in sys.argv:
        print("nothing new"); return
    cards = new + cards
    body = "".join(render(**c) for c in cards)
    out = HEAD.replace("__COUNT__", str(len(cards))) + body + FOOT.replace("__VICREZ_HOME__", VICREZ_HOME)
    open("index.html", "w", encoding="utf-8").write(tag_vicrez(out))
    print(f"added {len(new)} new video(s), {len(cards)} total")

if __name__ == "__main__":
    main()
