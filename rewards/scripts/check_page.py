#!/usr/bin/env python3
"""Check rewards/index.html: link-preview tags present, og:image is an absolute https URL to a file
in rewards/, and every tenure tier holds at least one gift. Prints PASS or FAIL last.
Run: python3 -I rewards/scripts/check_page.py"""
import os, sys
from html.parser import HTMLParser
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # rewards/
BASE = "https://halo-agency.github.io/halo-public/rewards/"
PUBLIC = "https://rewards.haloangels.net/"  # the address people get; a Worker on HALO's Cloudflare proxies BASE

class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.meta = {}; s.tiers = []; s.in_gift = 0; s.depth = []
    def handle_starttag(s, tag, a):
        a = dict(a); cls = (a.get("class") or "").split()
        if tag == "meta":
            k = a.get("property") or a.get("name")
            if k: s.meta[k] = a.get("content", "")
        if tag == "li" and "stop" in cls:
            s.tiers.append({"tier": a.get("data-tier", ""), "gifts": [], "placeholders": 0})
        if tag == "li" and "gift" in cls and s.tiers:
            s.tiers[-1]["gifts"].append(""); s.in_gift = 1
            if "placeholder" in cls: s.tiers[-1]["placeholders"] += 1
        elif tag == "li" and s.in_gift: s.in_gift += 1
    def handle_endtag(s, tag):
        if tag == "li" and s.in_gift: s.in_gift -= 1
    def handle_data(s, d):
        if s.in_gift and s.tiers: s.tiers[-1]["gifts"][-1] += d

p = P(); p.feed(open(os.path.join(HERE, "index.html"), encoding="utf-8").read())
fails = []
for k in ("og:title", "og:description", "og:image", "og:url", "twitter:card"):
    if not p.meta.get(k, "").strip(): fails.append(f"missing {k}")
img = p.meta.get("og:image", "")
u = urlparse(img)
if u.scheme != "https" or not u.netloc: fails.append(f"og:image not absolute https: {img!r}")
elif not img.startswith(BASE): fails.append(f"og:image not under {BASE}: {img!r}")
elif not os.path.isfile(os.path.join(HERE, img[len(BASE):])): fails.append(f"og:image file missing in rewards/: {img[len(BASE):]}")
if p.meta.get("og:url") and p.meta["og:url"] != PUBLIC: fails.append(f"og:url is {p.meta['og:url']!r}, want {PUBLIC}")
if p.meta.get("twitter:card") not in (None, "", "summary_large_image"): fails.append("twitter:card is not summary_large_image")
if not p.tiers: fails.append("no tiers found")
ph = 0
for t in p.tiers:
    gifts = [g.strip() for g in t["gifts"] if g.strip()]
    if not t["tier"]: fails.append("a tier has no data-tier name")
    if not gifts: fails.append(f"tier {t['tier']!r} is empty")
    ph += t["placeholders"]
    print(f"tier {t['tier']}: {len(gifts)} gift(s), {t['placeholders']} placeholder(s)")
if ph: print(f"WARN {ph} placeholder gift(s) still on the page")
for f in fails: print("FAIL:", f)
print("FAIL" if fails else "PASS")
sys.exit(1 if fails else 0)
