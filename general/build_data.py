"""Turn the owner's order-form CSV into the data.json the general order pad reads.

Usage: python build_data.py "<Order_Form Mon YY R12.csv>" data.json ["file name, if the CSV was saved under another name"] [bottle picture folder]

Bottle pictures: an item gets a picture when a file named <12-digit UPC>.webp exists. Pictures live in the
img/ folder beside data.json. Pass a picture folder (the price-checker repository's docs/img) to copy in the
ones this file can use. UPCs that Excel rounded (like 6.19947E+11) cannot be matched and are skipped.

Two layouts are understood, matched by column name:
  - the rolling-12 form (Class (PIM), Sub-Class (PIM), Item, Item No., 12M LME 9L Depl, 12M LY, ...)
  - the earlier order pad (Corp Item Description, Corp Item Nbr, DCM Cases, DCM Cases LY, ...)
Division, bottles per case and bottle cost are optional; the app hides what a file does not carry.

The output is public, so it carries no volumes: only each item's rank by 9L cases within its
sub-category, an overall popularity position ("pop"), and the change against last year ("chg").
"""
import csv, json, os, re, sys, collections

ALIASES = {
    "nbr": ["Item No.", "Corp Item Nbr"],
    "desc": ["Item", "Corp Item Description"],
    "size": ["Size", "Corp Item Size"],
    "cls": ["Class (PIM)", "Corp Item Product Class Name"],
    "sub": ["Sub-Class (PIM)", "PIM Item Sub Class Description"],
    "supplier": ["Supplier", "Corp Supplier Name"],
    "group": ["Sub Group", "Corp Product Sub-Group Name"],
    "brand": ["Brand", "Corp Item Brand Name"],
    "tier": ["Price Tier (PIM)"],
    "upc": ["UPC"],
    "div": ["Division"],
    "bpc": ["Bottles Per Case", "Corp Item Bottles Per Case"],
    "cost": ["Appx Btl Cost"],
    "vol9": ["12M LME 9L Depl"],      # already in 9L cases
    "cases": ["DCM Cases"],           # physical cases: converted with pack and bottle size
    "ly": ["12M LY", "DCM Cases LY"],
}

def num(text):
    text = re.sub(r"[^0-9.\-]", "", text or "")
    try:
        return float(text)
    except ValueError:
        return 0.0

def litres(size):
    m = re.match(r"\s*([0-9.]+)\s*(ML|L|Z)\s*$", size.upper())
    if not m:
        return None
    n = float(m.group(1))
    return {"ML": n / 1000, "L": n, "Z": n * 0.0295735}[m.group(2)]

def tidy(x, places=2):
    x = round(x, places)
    return int(x) if x == int(x) else x

import shutil
IMG_DIR = os.path.join(os.path.dirname(os.path.abspath(sys.argv[2])), "img")
POOL = sys.argv[4] if len(sys.argv) > 4 else None
os.makedirs(IMG_DIR, exist_ok=True)

def picture(raw):
    """The UPC when a picture exists for it, else None."""
    if not raw or "E" in raw.upper():
        return None
    upc = re.sub(r"\D", "", raw).zfill(12)
    if len(upc) != 12:
        return None
    have = os.path.join(IMG_DIR, upc + ".webp")
    if not os.path.exists(have) and POOL and os.path.exists(os.path.join(POOL, upc + ".webp")):
        shutil.copy(os.path.join(POOL, upc + ".webp"), have)
    return upc if os.path.exists(have) else None

rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8-sig", newline="")))
header = rows[0].keys()
col = {key: next((h for h in names if h in header), None) for key, names in ALIASES.items()}
for need in ("nbr", "desc", "size", "cls", "sub", "supplier", "ly"):
    if not col[need]:
        sys.exit(f"The file has no column for {need}: expected one of {ALIASES[need]}")
if not (col["vol9"] or col["cases"]):
    sys.exit("The file has no volume column (12M LME 9L Depl or DCM Cases)")
get = lambda r, key: (r.get(col[key]) or "").strip() if col[key] else ""

divisions, items = [], []
for r in rows:
    if not get(r, "nbr"):
        continue
    div = get(r, "div")
    if div not in divisions:
        divisions.append(div)
    bpc = int(num(get(r, "bpc"))) or None
    if col["vol9"]:
        vol, ly = num(get(r, "vol9")), num(get(r, "ly"))
    else:
        per = litres(get(r, "size"))
        factor = None if per is None or not bpc else bpc * per / 9
        vol = None if factor is None else num(get(r, "cases")) * factor
        ly = num(get(r, "ly"))  # same unit as cases, so the ratio below still holds
        if factor is not None:
            ly *= factor
    if vol is None:
        chg = None
    elif ly > 0:
        chg = round((vol - ly) / ly, 3)
    else:
        chg = "new" if vol > 0 else None
    items.append({
        "nbr": int(num(get(r, "nbr"))), "desc": get(r, "desc"), "size": get(r, "size"), "bpc": bpc,
        "brand": get(r, "brand"), "group": get(r, "group"), "tier": get(r, "tier"),
        "cls": get(r, "cls"), "sub": get(r, "sub"), "supplier": get(r, "supplier"), "div": divisions.index(div),
        "cost": tidy(num(get(r, "cost"))) if get(r, "cost") else None, "chg": chg, "_vol": vol,
        "img": picture(get(r, "upc")),
    })

# Rank by 9L cases within division + sub-category. Ties share a rank; items with no volume are unranked.
groups = collections.defaultdict(list)
for it in items:
    groups[(it["div"], it["sub"])].append(it)
for group in groups.values():
    ranked = sorted((i for i in group if i["_vol"] is not None), key=lambda i: -i["_vol"])
    for pos, it in enumerate(ranked):
        it["rank"] = ranked[pos - 1]["rank"] if pos and ranked[pos - 1]["_vol"] == it["_vol"] else pos + 1
    for it in group:
        it.setdefault("rank", None)
        it["of"] = len(ranked)
for pos, it in enumerate(sorted(items, key=lambda i: -(i["_vol"] if i["_vol"] is not None else float("-inf")))):
    it["pop"] = pos + 1

# "Order_Form Nov26 R12.csv" -> "Nov 2026": shown in the app so the buyer can see how current the data is.
m = re.search(r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*[ _-]?(\d{2,4})", sys.argv[3] if len(sys.argv) > 3 else os.path.basename(sys.argv[1]), re.I)
as_of = f"{m.group(1).title()} {m.group(2) if len(m.group(2)) == 4 else '20' + m.group(2)}" if m else ""

cols = ["nbr", "desc", "size", "bpc", "brand", "group", "tier", "cls", "sub", "supplier", "div", "cost", "rank", "of", "pop", "chg", "img"]
j = lambda o: json.dumps(o, separators=(",", ":"), ensure_ascii=False)
with open(sys.argv[2], "w") as f:
    f.write('{"asOf":%s,\n"divisions":%s,\n"columns":%s,\n"items":[\n' % (j(as_of), j(divisions), j(cols)))
    f.write(",\n".join(j([it[c] for c in cols]) for it in items))
    f.write("\n]}\n")
used = {i["img"] for i in items if i["img"]}
for name in os.listdir(IMG_DIR):  # drop pictures no item uses any more
    if name.endswith(".webp") and name[:-5] not in used:
        os.remove(os.path.join(IMG_DIR, name))
print("pictures:", sum(1 for i in items if i["img"]), "items,", len(used), "files")
print(len(items), "items,", len(groups), "sub-category groups, divisions:", divisions, "| as of:", as_of or "(not in file name)")
print("has pack:", any(i["bpc"] for i in items), "| has cost:", any(i["cost"] for i in items), "| has brand:", any(i["brand"] for i in items))
