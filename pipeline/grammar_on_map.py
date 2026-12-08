"""Blueprint Grammar readings for the map's open needs, for the page and the worklist.

Reads the coding test on Larkhob's open needs (data/validation/grammar/, three judges,
three runs each) and writes data/grammar_on_map.json:
  {need text: {"applies": "yes"|"no"|"split", "agreed": [conditions named by 2+ judges],
               "judges": {judge: [conditions named in 2+ of its runs]}}}
A judge's reading is its majority over three runs. These are model readings: no condition
passed the coding test, so the page labels them as not yet tested.

Run from the repository root:  python3 pipeline/grammar_on_map.py
"""
import collections, glob, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
runs = collections.defaultdict(list)
GDIR = os.path.join(ROOT, "data", "validation", "grammar_v3")
if not os.path.isdir(GDIR) or not [f for f in os.listdir(GDIR) if f.endswith(".json") and not f.startswith("dry_")]:
    GDIR = os.path.join(ROOT, "data", "validation", "grammar_v2")
if not glob.glob(os.path.join(GDIR, "*_run[123].json")):
    GDIR = os.path.join(ROOT, "data", "validation", "grammar")
for f in sorted(glob.glob(os.path.join(GDIR, "*_run[123].json"))):
    if os.path.basename(f).startswith("dry"):
        continue
    m = json.load(open(f, encoding="utf-8"))
    runs[m["model"].split("/")[-1].replace(":free", "")].append({n["t"]: n for n in m["needs"]})

out = {}
texts = set().union(*[set(r) for rs in runs.values() for r in rs]) if runs else set()
for t in texts:
    judges, applies = {}, []
    for j, rs in runs.items():
        cs, ap = collections.Counter(), collections.Counter()
        for r in rs:
            n = r.get(t)
            if not n:
                continue
            ap[n.get("applies", "no")] += 1
            for c in n.get("conditions") or []:
                cs[c] += 1
        if not ap:
            continue
        a = ap.most_common(1)[0][0]
        applies.append(a)
        judges[j] = [c for c, k in cs.most_common() if k >= 2] if a == "yes" else []
    named = collections.Counter(c for v in judges.values() for c in v)
    yes = sum(a == "yes" for a in applies)
    out[t] = {"applies": "yes" if yes * 2 > len(applies) else "no" if yes == 0 else "split",
              "agreed": [c for c, k in named.most_common() if k >= 2],
              "judges": judges}

path = os.path.join(ROOT, "data", "grammar_on_map.json")
json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
agreed = sum(1 for v in out.values() if v["agreed"])
print("From %s. Wrote %s: %d open needs, %d with a condition two or more judges agree on, judges: %s"
      % (os.path.relpath(GDIR, ROOT), os.path.relpath(path, ROOT), len(out), agreed, ", ".join(sorted(runs))))
