"""Bake the map data into the page.

Usage (from the repository root):
  python3 page/build_page.py data/map.json [data/twin.json] [--framework FILE ...] [--dashboard] [--out FILE]

--framework adds a framework's lens to the page; repeat it to add several. See frameworks/README.md.
--dashboard leaves out the sections that explain the method and leads with the frameworks.
--out writes the page somewhere other than index.html, for a version you do not publish here.
"""
import json
import os
import re
import sys

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(here)

args, fws, out, dashboard = [], [], os.path.join(root, "index.html"), False
rest = sys.argv[1:]
while rest:
    x = rest.pop(0)
    if x == "--framework":
        fws.append(rest.pop(0))
    elif x == "--dashboard":
        dashboard = True
    elif x == "--out":
        out = rest.pop(0)
    else:
        args.append(x)
if not args:
    sys.exit(__doc__)


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


d = read_json(args[0])
bad = [n["t"] for n in d["needs"] if not isinstance(n.get("step"), int) or not 0 <= n["step"] < len(d["steps"])
       or any(not 0 <= j < len(d["steps"]) for j in n.get("also") or [])]
if bad:
    sys.exit("Needs with a step that does not exist: %s" % "; ".join(bad[:5]))
tw = args[1] if len(args) > 1 else None

for n in d["needs"]:
    n.setdefault("open", bool(n.get("gap") or n.get("partly")))
if "calib" not in d:
    print("Note: the map has no calib list, so the 'Check the judge' exercise will be empty")

BUILT_IN = {"acc", "cat", "shop", "ai", "tier", "dg", "src"}
reserved = set().union(*(n.keys() for n in d["needs"]))
texts = {n["t"]: n for n in d["needs"]}
# The judge numbered the steps it was shown, so its reasons say "Step 1"; on the page that clashes with the map's step numbers
def unnumber(s, verdict):
    def rep(m):
        w = "the closest step" if verdict == "none" else "this step"
        before = s[:m.start()].rstrip()
        return w[0].upper() + w[1:] if not before or before[-1] in ".:;!?" else w
    return re.sub(r"\b[Ss]tep[\s\u202f\u00a0]*\d+\b", rep, s)
for n in d["needs"]:
    for k in ("reason", "evidence", "step_gives"):
        if n.get(k):
            n[k] = unnumber(n[k], n.get("verdict"))
# Blueprint Grammar readings of the open needs (pipeline/grammar_on_map.py), if present
gp = os.path.join(root, "data", "grammar_on_map.json")
if os.path.exists(gp):
    for t_, g in read_json(gp).items():
        if t_ in texts:
            texts[t_]["gram"] = {"a": g["applies"], "c": g["agreed"], "j": g["judges"], "m": g.get("measured", [])}
# Agent shopper outcomes on the live pages (pipeline/agent_shopper.py --score), if present
ap = os.path.join(root, "data", "agent_on_map.json")
if os.path.exists(ap):
    for t_, g in read_json(ap)["needs"].items():
        if t_ in texts and "text" in g:
            texts[t_]["agent"] = g["text"]["o"]
# Synthetic shoppers on each need (pipeline/synthetic_shopper.py --score, linked by data/need_states.json)
sp, nsp = os.path.join(root, "data", "states_on_shop.json"), os.path.join(root, "data", "input", "need_states.json")
if os.path.exists(sp) and os.path.exists(nsp):
    tn = read_json(nsp).get("task_needs", {}).get("map", {})
    for pe in read_json(sp)["personas"]:
        for c in pe["cells"]:
            for t in c["tasks"]:
                if tn.get(t["task"]) in texts:
                    texts[tn[t["task"]]].setdefault("synth", []).append({"p": pe["name"], "s": c["state"], "d": t["decision"]})
# Priority from the value ranking (pipeline/roi.py), for the thread and the banner
rp = os.path.join(root, "data", "roi.json")
if os.path.exists(rp):
    roi = read_json(rp)
    for r in roi["needs"]:
        if r["t"] in texts:
            texts[r["t"]]["prio"] = [r["rank"], r["value"][1], len(roi["needs"])]
    d["prio_top"] = [{"t": r["t"], "v": r["value"][1], "n": r.get("net12", [0, None])[1], "do": r["missing"]} for r in roi["needs"][:3]]
# Categories and where each need came from: data/input/categories.csv and needs.csv
import csv as _csv
_in = os.path.join(root, "data", "input")
with open(os.path.join(_in, "categories.csv"), encoding="utf-8-sig") as _f:
    d["cats"] = {r["code"].strip(): {"n": r["category"].strip(), "d": (r.get("covers") or "").strip()} for r in _csv.DictReader(_f)}
with open(os.path.join(_in, "needs.csv"), encoding="utf-8-sig") as _f:
    _src = {r["need"].strip(): (r.get("source") or "invented").strip() for r in _csv.DictReader(_f)}
d["sources"] = {}
for n in d["needs"]:
    k = "invented" if _src.get(n["t"], "invented") == "invented" else "real"
    d["sources"][k] = d["sources"].get(k, 0) + 1
d["frameworks"] = []
for path in fws:
    f = read_json(path)
    key = f.get("key", "")
    if (not re.fullmatch(r"[a-z][a-z0-9_]{1,20}", key) or key in reserved
            or key in {x["key"] for x in d["frameworks"]}):
        sys.exit("%s: key %r must be 2 to 21 lower-case letters, digits or _, "
                 "and not one the map or another framework already uses" % (path, key))
    codes = f.get("codes", {})
    if not codes or not all(isinstance(v, dict) and v.get("n") for v in codes.values()):
        sys.exit('%s: codes must map each code to {"n": name, "d": description}' % path)
    bad = [h for h in f.get("hide_builtin", []) if h not in BUILT_IN]
    if bad:
        sys.exit("%s: hide_builtin can only name %s" % (path, ", ".join(sorted(BUILT_IN))))
    bad = [c for c in f.get("cross", []) if c not in BUILT_IN]
    if bad:
        sys.exit("%s: cross can only name %s" % (path, ", ".join(sorted(BUILT_IN))))
    coding = f.get("needs", {})
    for t, c in list(coding.items()):
        if isinstance(c, list):
            if not 1 <= len(c) <= 2:
                sys.exit("%s: a need can have one code or two (primary first): %r" % (path, t))
        else:
            coding[t] = [c]
    steps = f.get("steps", {})
    titles = {s["t"]: s for s in d["steps"]}
    unknown = sorted({c for v in coding.values() for c in v if c not in codes} | {c for c in steps.values() if c not in codes})
    if unknown:
        sys.exit("%s: needs use codes that are not in codes: %s" % (path, ", ".join(unknown)))
    missing = [t for t in coding if t not in texts]
    for t, c in coding.items():
        if t in texts:
            texts[t][key] = c[0]
            if len(c) > 1:
                texts[t][key + "_2"] = c[1]
    bad_steps = [t for t in steps if t not in titles]
    if bad_steps:
        sys.exit("%s: steps not in this map: %s" % (path, "; ".join(bad_steps)))
    for t, c in steps.items():
        titles[t][key] = c
    for pg in f.get("pages", []):
        if not pg.get("id") or not pg.get("name") or any(c not in codes for c in pg.get("meant", [])):
            sys.exit("%s: each page needs an id, a name and meant codes from codes: %r" % (path, pg))
    ids = {pg["id"] for pg in f.get("pages", [])}
    for pid, res in f.get("page_check", {}).items():
        if pid not in ids or any(c not in codes for c in res if c != "_model"):
            sys.exit("%s: page_check has a page or code the framework does not list: %s" % (path, pid))
    coded = sum(1 for n in d["needs"] if key in n)
    print("Framework %s: %d of %d needs and %d of %d steps coded%s" % (
        f.get("name", key), coded, len(d["needs"]), len(steps), len(d["steps"]),
        "; %d coded needs are not in this map (reworded?)" % len(missing) if missing else ""))
    d["frameworks"].append({k: f[k] for k in ("key", "name", "hint", "credit", "codes", "hide_builtin", "cross", "source", "draft", "pages", "page_check") if k in f})

if dashboard:
    d["dashboard"] = True
# Blueprint Grammar definitions, in the framework's own words, for the "kind of failure" line
# the sheet the map's readings were made with: the newest one that has been run
gj = os.path.join(root, "pipeline", "grammar.json")
for _v in ("4", "3"):
    _d = os.path.join(root, "data", "validation", "grammar_v" + _v)
    if os.path.isdir(_d) and any(f.endswith(".json") and not f.startswith("dry_") for f in os.listdir(_d)):
        gj = os.path.join(root, "pipeline", "grammar_v%s.json" % _v)
        break
if os.path.exists(gj):
    d["gdef"] = {c["n"]: c["d"] for c in read_json(gj).get("singles", [])}
with open(os.path.join(here, "template.html"), encoding="utf-8") as f:
    h = f.read()
h = h.replace("__NN__", str(len(d["needs"]))).replace("__NS__", str(len(d["steps"])))
h = h.replace("__THR__", str(d.get("threshold", "")))
h = h.replace("__TWIN__", json.dumps(read_json(tw), ensure_ascii=False)
              .replace("</", "<\\/") if tw else "null")
h = h.replace("__DATA__", json.dumps(d, ensure_ascii=False).replace("</", "<\\/"))
sys.path.insert(0, os.path.join(root, "pipeline"))
from facts import fill, check_scripts
h = fill(h, "page/template.html")
check_scripts(h, os.path.relpath(out, root))
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
with open(out, "w", encoding="utf-8") as f:
    f.write(h)
print("Wrote %s" % os.path.relpath(out, root))
