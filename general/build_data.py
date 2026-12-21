"""Turn the Order Pad CSV into the data.json the app reads.

Usage: python build_data.py data/order-pad.csv data.json

9L cases = cases sold x bottles per case x litres per bottle / 9.
Each item is ranked by 9L cases within its sub-category (PIM Item Sub Class).

The output is public, so it carries no volumes: only the rank, an overall popularity
position ("pop") for sorting, and the change against last year as a fraction ("chg").
"""
import csv, json, re, sys, collections

def num(text):
    text = re.sub(r"[^0-9.\-]", "", text or "")
    return float(text) if text not in ("", "-", ".") else 0.0

def litres(size):
    m = re.match(r"\s*([0-9.]+)\s*(ML|L|Z)\s*$", size.upper())
    if not m:
        return None  # e.g. "UNIT": no volume, so no 9L figure
    n = float(m.group(1))
    return {"ML": n / 1000, "L": n, "Z": n * 0.0295735}[m.group(2)]

def tidy(x, places=1):
    x = round(x, places)
    return int(x) if x == int(x) else x

rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8-sig", newline="")))
divisions, items = [], []
for r in rows:
    if not (r.get("Corp Item Nbr") or "").strip():
        continue
    div = r["Division"].strip()
    if div not in divisions:
        divisions.append(div)
    bpc, cases, vol = int(num(r["Corp Item Bottles Per Case"])), num(r["DCM Cases"]), litres(r["Corp Item Size"])
    items.append({
        "nbr": int(num(r["Corp Item Nbr"])), "desc": r["Corp Item Description"].strip(), "size": r["Corp Item Size"].strip(),
        "bpc": bpc, "brand": r["Corp Item Brand Name"].strip(), "cls": r["Corp Item Product Class Name"].strip(),
        "sub": r["PIM Item Sub Class Description"].strip(), "supplier": r["Corp Supplier Name"].strip(),
        "div": divisions.index(div), "cost": tidy(num(r["Appx Btl Cost"]), 2),
        "cases": tidy(cases), "ly": tidy(num(r["DCM Cases LY"])),
        "nine": None if vol is None else tidy(cases * bpc * vol / 9),
    })

# Rank by 9L cases within division + sub-category. Ties share a rank; items with no volume figure are unranked.
groups = collections.defaultdict(list)
for it in items:
    groups[(it["div"], it["sub"])].append(it)
for group in groups.values():
    ranked = sorted((i for i in group if i["nine"] is not None), key=lambda i: -i["nine"])
    for pos, it in enumerate(ranked):
        it["rank"] = ranked[pos - 1]["rank"] if pos and ranked[pos - 1]["nine"] == it["nine"] else pos + 1
    for it in group:
        it.setdefault("rank", None)
        it["of"] = len(ranked)

# Overall popularity position by 9L cases (1 = most), and change vs last year, in place of the volumes themselves.
for pos, it in enumerate(sorted(items, key=lambda i: -(i["nine"] if i["nine"] is not None else -1))):
    it["pop"] = pos + 1
for it in items:
    if it["ly"] > 0:
        it["chg"] = round((it["cases"] - it["ly"]) / it["ly"], 3)
    else:
        it["chg"] = "new" if it["cases"] > 0 else None

cols = ["nbr", "desc", "size", "bpc", "brand", "cls", "sub", "supplier", "div", "cost", "rank", "of", "pop", "chg"]
j = lambda o: json.dumps(o, separators=(",", ":"), ensure_ascii=False)
with open(sys.argv[2], "w") as f:
    f.write('{"divisions":%s,\n"columns":%s,\n"items":[\n' % (j(divisions), j(cols)))
    f.write(",\n".join(j([it[c] for c in cols]) for it in items))
    f.write("\n]}\n")
print(len(items), "items,", len(groups), "sub-category groups,", divisions)
print("no volume:", sum(1 for i in items if i["nine"] is None))
