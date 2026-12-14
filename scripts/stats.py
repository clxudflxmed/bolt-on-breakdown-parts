"""Write stats.json for the Work with us page.
Site numbers are counted from index.html. YouTube numbers are read from the public
channel page (no API key). If YouTube can't be read, the last successfully read
numbers are kept with the date they were read; nothing is ever estimated."""
import json, re, sys, urllib.request
from datetime import date, datetime, timezone, timedelta

sys.path.insert(0, "scripts")
import sync  # noqa: E402

CHANNEL = "UCOqTxAeLjbF7RVNihgeKrGQ"
URLS = [f"https://www.youtube.com/channel/{CHANNEL}/about", "https://www.youtube.com/@BoltOnBreakdown/about"]
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"


def num(text):
    m = re.match(r"([\d.,]+)\s*([KkMm]?)", text.strip())
    if not m:
        return None
    raw, suf = m.group(1).replace(",", ""), m.group(2).lower()
    if suf:  # abbreviated like 1.2K: not exact, skip rather than guess
        return None
    return int(float(raw))


def youtube():
    for u in URLS:
        try:
            req = urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9",
                                                     "Cookie": "CONSENT=YES+cb; SOCS=CAI"})
            page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
        except Exception as e:
            print("youtube fetch failed:", u, e)
            continue
        out = {}
        for key, name in (("subscriberCountText", "subscribers"), ("viewCountText", "views"), ("videoCountText", "videos")):
            m = re.search(rf'"{key}":"([^"]+)"', page)
            if m:
                v = num(m.group(1))
                if v is not None:
                    out[name] = v
        if out:
            out["as_of"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
            return out
        print("youtube page had no counts:", u)
    return None


def site():
    cards = sync.parse_cards(open("index.html", encoding="utf-8").read())
    dates = sorted(date.fromisoformat(c["d"]) for c in cards if re.fullmatch(r"\d{4}-\d{2}-\d{2}", c["d"] or ""))
    today = datetime.now(timezone.utc).date()
    links = {u for c in cards for u in c["links"] if "majesticcarmats.com" not in u}
    out = {
        "cards": len(cards),
        "shorts": sum(1 for c in cards if c["short"]),
        "full_videos": sum(1 for c in cards if not c["short"]),
        "parts_links": len(links),
        "stores": len({sync.store(u) for u in links}),
        "with_parts_list": sum(1 for c in cards if any("majesticcarmats.com" not in u for u in c["links"])),
    }
    if dates:
        first = dates[0]
        weeks = max((today - first).days, 1) / 7
        out["first_video"] = first.isoformat()
        out["last_30_days"] = sum(1 for d in dates if d > today - timedelta(days=30))
        out["last_7_days"] = sum(1 for d in dates if d > today - timedelta(days=7))
        out["per_week"] = round(len(dates) / weeks, 1)
    return out


def main():
    try:
        old = json.load(open("stats.json"))
    except Exception:
        old = {}
    yt = youtube() or old.get("youtube")
    data = {"updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "site": site()}
    if yt:
        data["youtube"] = yt
    json.dump(data, open("stats.json", "w"), indent=2)
    print(json.dumps(data))


if __name__ == "__main__":
    main()
