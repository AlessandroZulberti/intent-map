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
def _has_runs(d):
    return os.path.isdir(d) and any(f.endswith(".json") and not f.startswith("dry_") for f in os.listdir(d))


# Structure is read by the judges on sheet v3 (Edge narrowed). Silence is measured, not read: the v4 run, where the
# judges read Silence too, made it a catch-all (64 of 84 needs) and is kept only as a record.
_dirs = [os.path.join(ROOT, "data", "validation", v) for v in ("grammar_v3", "grammar_v2")]
GDIR = next((d for d in _dirs if _has_runs(d)), _dirs[-1])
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

# Silence, measured: the agent shopper found the answer missing or only partly published on the live pages, and the
# judges do not read the need as Edge (the service does not have the answer at all).
ap_ = os.path.join(ROOT, "data", "agent_on_map.json")
silent = 0
if os.path.exists(ap_):
    ag = json.load(open(ap_, encoding="utf-8"))["needs"]
    for t, v in out.items():
        o = ag.get(t, {}).get("text", {}).get("o")
        if o in ("not_published", "partly") and "Edge" not in v["agreed"]:
            v["measured"] = ["Silence"]
            silent += 1

path = os.path.join(ROOT, "data", "grammar_on_map.json")
json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
agreed = sum(1 for v in out.values() if v["agreed"])
print("From %s. Wrote %s: %d open needs, %d with a condition two or more judges agree on, judges: %s"
      % (os.path.relpath(GDIR, ROOT), os.path.relpath(path, ROOT), len(out), agreed, ", ".join(sorted(runs))))
print("Silence, measured from the agent shopper: %d open needs" % silent)
