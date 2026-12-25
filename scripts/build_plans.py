#!/usr/bin/env python3
"""Rebuild everything in the Plan Library that is derived from the #plans-data JSON.

Run after any change to plans/index.html's #plans-data:
  python3 scripts/build_plans.py
It regenerates, from the data alone:
  - the pre-rendered plan grid (#grid) that search engines and no-JS visitors see
  - the JSON-LD ItemList (one CreativeWork per plan)
  - the meta / og descriptions (plan count + architects)
  - the homepage Plan Library footnote fallback (#pl-count) and the Cottages card size range
"""
import json, re, html, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent / "website"
PLANS, HOME = ROOT / "plans/index.html", ROOT / "index.html"
ARCH_URL = {
    "Court Atkins Group": "https://www.courtatkins.com/",
    "Clarke Design Group": "https://www.clarkedesigngroup.com/",
    "Pearce Scott Architects": "https://pscottarch.com/",
    "Markalunas Architecture + Design": "https://markalunas.design/",
}
NUM = {1:"One",2:"Two",3:"Three",4:"Four",5:"Five",6:"Six",7:"Seven",8:"Eight",9:"Nine",10:"Ten",11:"Eleven",12:"Twelve",13:"Thirteen",14:"Fourteen",15:"Fifteen",16:"Sixteen",17:"Seventeen",18:"Eighteen",19:"Nineteen",20:"Twenty"}
e = lambda t: html.escape(str(t), quote=True)

s = PLANS.read_text(encoding="utf-8")
m = re.search(r'<script type="application/json" id="plans-data">(.*?)</script>', s, re.S)
d = json.loads(m.group(1)); C = {c["id"]: c for c in d["collections"]}
P = sorted(d["plans"], key=lambda p: 1e9 if p.get("gross") is None else p["gross"])
missing = {p["architect"] for p in P} - ARCH_URL.keys()
if missing: sys.exit(f"Add a website for {missing} to ARCH_URL in this script first.")
archs = sorted({p["architect"] for p in P}, key=lambda a: list(ARCH_URL).index(a))
arch_txt = ", ".join(archs[:-1]) + (" and " if len(archs) > 1 else "") + archs[-1]

# 1. pre-rendered grid (mirrors the card markup in the page script)
cards = []
for p in P:
    col = C[p["collection"]]; cls = ' class="ph"' if p.get("photo") else ""
    size = "<span>Size on request</span>" if p.get("gross") is None else f"<span>{p['gross']:,} sq ft under roof</span>"
    cards.append(f'<a class="pcard" href="#plan/{p["id"]}"><div class="th"><picture><source type="image/webp" srcset="{p["elev"]}.webp"><img src="{p["elev"]}.jpg" alt="{e(p["name"]+" "+p["type"]+" by "+p["architect"])}" loading="lazy"{cls}></picture></div><p class="lbl">{e(col["label"])} &middot; {e(p["levels"])}</p><h3>{e(p["name"])}</h3><div class="meta"><span>{e(p["beds"])} bed</span><span>{e(p["baths"])} bath</span>{size}</div><p class="by">{e(p["architect"])}</p><noscript><p>{e(p["line"])}</p></noscript></a>')
s, n = re.subn(r'(<div class="grid" id="grid">).*?(</div>\n  </section>)', lambda mm: mm.group(1) + "".join(cards) + mm.group(2), s, count=1, flags=re.S)
assert n == 1, "grid not found"

# 2. JSON-LD ItemList
m2 = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', s, re.S); ld = json.loads(m2.group(2))
il = [x for x in ld["@graph"] if x["@type"] == "ItemList"][0]; items = []
for i, p in enumerate(P, 1):
    nm = f"{p['type']} {p['name']}" if p["name"].startswith("Plan ") else (p["name"] if p["type"].split()[-1] in p["name"] or p["name"].startswith("The ") else f"{p['name']} {p['type']}")
    kw = f"{p['type'].lower()} plan, {p['beds']} bedroom, {p['baths']} bath" + ("" if p.get("gross") is None else f", {p['gross']} square feet")
    items.append({"@type": "ListItem", "position": i, "item": {"@type": "CreativeWork", "name": nm,
        "url": f"https://elevenjacksonville.com/plans/#plan/{p['id']}", "description": p["line"],
        "image": f"https://elevenjacksonville.com/plans/{p['elev']}.jpg",
        "creator": {k: v for k, v in {"@type": "Organization", "name": p["architect"], "url": ARCH_URL[p["architect"]]}.items() if v}, "keywords": kw}})
il["itemListElement"] = items; il["numberOfItems"] = len(items)
s = s[:m2.start(2)] + json.dumps(ld, ensure_ascii=False) + s[m2.end(2):]

# 3. meta descriptions
s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="Guest cottage, farmhouse, bunkie, guest house, pool house and barn plans for The Eleven at Congaree &amp; Penn in Jacksonville, FL, by {e(arch_txt)}. Search by size, bedrooms and architect.">', s, count=1)
s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{len(P)} plans for The Eleven: cottages, farmhouse estates and accessory buildings by {e(arch_txt)}. Search by size, bedrooms and architect.">', s, count=1)
PLANS.write_text(s, encoding="utf-8")

# 4. homepage footnote fallback + Cottages card range
h = HOME.read_text(encoding="utf-8")
cnt = lambda c: sum(p["collection"] == c for p in P)
pl = lambda k, one, many: f"{k} {one if k == 1 else many}"
parts = [pl(cnt(c), a, b) for c, a, b in (("cottages", "cottage", "cottages"), ("farmhouse", "farmhouse estate", "farmhouse estates"), ("accessory", "accessory building", "accessory buildings")) if cnt(c)]
foot = f'<span class="n">{pl(len(P), "plan", "plans")}</span> in the library and growing &middot; ' + " &middot; ".join(parts) + " &middot; by the architects of The Collective"
h, n = re.subn(r'(<p class="pl-count" id="pl-count">).*?(</p>)', lambda mm: mm.group(1) + foot + mm.group(2), h, count=1, flags=re.S)
assert n == 1, "homepage #pl-count not found"
cot = [p for p in P if p["collection"] == "cottages" and p.get("gross")]
ca = sorted({p["architect"] for p in P if p["collection"] == "cottages"}, key=lambda a: list(ARCH_URL).index(a))
ca_txt = ", ".join(ca[:-1]) + (" and " if len(ca) > 1 else "") + ca[-1]
word = NUM.get(cnt("cottages"), str(cnt("cottages")))
h, n = re.subn(r'(<button type="button" class="pl-card" data-c="cottages">.*?<p>)[^<]*(</p>\s*</button>)',
    lambda mm: mm.group(1) + f"{word} cottages by {ca_txt}, from {min(p['gross'] for p in cot):,} to {max(p['gross'] for p in cot):,} square feet under roof. A first building to live the land from." + mm.group(2), h, count=1, flags=re.S)
assert n == 1, "homepage Cottages card not found"
HOME.write_text(h, encoding="utf-8")
print(f"{len(P)} plans: " + ", ".join(f"{c} {cnt(c)}" for c in C))
