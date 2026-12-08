"""Score human coders against each other and against the model judges, on the 30 reviews of the coding sheet.

Usage: python3 pipeline/grammar_human.py
Reads data/validation/grammar_reviews/human/human_*.json (answers downloaded from the coding sheet) and the
judges' runs in data/validation/grammar_reviews/. Writes data/validation/grammar_reviews/summary_human.md.

For each pair of coders (human or judge, judges on their majority of three runs):
  - Applies: share of reviews where both give the same answer (applies, does not apply, deliberate), and
    Cohen's kappa for that answer.
  - Conditions: on reviews both say the grammar applies to, the mean overlap of their condition sets
    (shared conditions divided by all conditions named by either, 1 = identical).
  - Per condition: of the reviews where either names it, the share where both do.
Human against human is the test that matters: if two people cannot agree, the definitions need work whatever the
models do. If humans agree and models do not, the models are the problem.
"""
import glob
import itertools
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DIR = os.path.join(ROOT, "data", "validation", "grammar_reviews")
GV = sys.argv[sys.argv.index("--gv") + 1] if "--gv" in sys.argv[:-1] else "1"   # --gv 2: score against the runs with the revised sheet
RUNDIR = DIR + "_v" + GV if GV != "1" and os.path.isdir(DIR + "_v" + GV) else DIR
G = json.load(open(os.path.join(HERE, "grammar.json"), encoding="utf-8"))
SINGLES = [c["n"] for c in G["singles"]]
SAMPLE = json.load(open(os.path.join(DIR, "human_sample_ids.json")))["ids"]


def norm(x):
    a = x.get("applies") or ""
    return {"applies": a, "conds": frozenset(x.get("conditions", [])) if a == "yes" else frozenset(), "subs": x.get("subs") or {}}


coders = {}
for p in sorted(glob.glob(os.path.join(DIR, "human", "human_*.json"))):
    d = json.load(open(p, encoding="utf-8"))
    coders["Human: " + d.get("coder", os.path.basename(p))] = {r["id"]: norm(r) for r in d["readings"] if r.get("applies")}
runs = {}
for p in glob.glob(os.path.join(RUNDIR, "*_run*.json")):
    if os.path.basename(p).startswith("dry_"):
        continue
    d = json.load(open(p, encoding="utf-8"))
    runs.setdefault(d["model"], []).append({r["id"]: norm(r) for r in d["needs"] if "error" not in r and r.get("id")})
for m, rs in runs.items():
    if len(rs) < 3:
        continue
    maj = {}
    for i in SAMPLE:
        got = [r[i] for r in rs if i in r]
        if len(got) < 2:
            continue
        a = Counter(g["applies"] for g in got).most_common(1)[0][0]
        conds = frozenset(c for c in SINGLES if sum(c in g["conds"] for g in got) >= 2) if a == "yes" else frozenset()
        maj[i] = {"applies": a, "conds": conds, "subs": {}}
    coders["Model: " + m.split("/")[-1]] = maj

if not any(k.startswith("Human") for k in coders):
    raise SystemExit("No human answers yet: put human_<name>.json files in " + os.path.relpath(os.path.join(DIR, "human"), ROOT))


def kappa(a, b):
    n = len(a)
    if not n:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return None if pe == 1 else (po - pe) / (1 - pe)


def compare(x, y):
    ids = [i for i in SAMPLE if i in x and i in y]
    a = [x[i]["applies"] for i in ids]
    b = [y[i]["applies"] for i in ids]
    both = [i for i in ids if x[i]["applies"] == y[i]["applies"] == "yes"]
    jac = [len(x[i]["conds"] & y[i]["conds"]) / len(x[i]["conds"] | y[i]["conds"]) for i in both if x[i]["conds"] | y[i]["conds"]]
    per = {}
    for c in SINGLES:
        hit = [i for i in ids if c in x[i]["conds"] or c in y[i]["conds"]]
        if hit:
            per[c] = (sum(c in x[i]["conds"] and c in y[i]["conds"] for i in hit), len(hit))
    subs = {}
    for c in ("Threshold", "Dependency", "Exchange"):
        k = [i for i in ids if c in x[i]["subs"] and c in y[i]["subs"]]
        if k:
            subs[c] = (sum(x[i]["subs"][c] == y[i]["subs"][c] for i in k), len(k))
    return {"n": len(ids), "same": sum(p == q for p, q in zip(a, b)), "kappa": kappa(a, b),
            "both": len(both), "overlap": (sum(jac) / len(jac)) if jac else None, "per": per, "subs": subs}


pct = lambda v: "n/a" if v is None else "%d%%" % round(100 * v)
f2 = lambda v: "n/a" if v is None else "%.2f" % v
names = list(coders)
pairs = [(a, b) for a, b in itertools.combinations(names, 2) if a.startswith("Human") or b.startswith("Human")]
pairs.sort(key=lambda p: (not (p[0].startswith("Human") and p[1].startswith("Human")), p))
lines = ["# Blueprint Grammar: human coders against each other and the models", "",
         "%d reviews from the coding sheet (fixed sample, 6 per product group). Models on their majority of three runs." % len(SAMPLE), "",
         "| Pair | Reviews | Same answer on applies | Kappa (applies) | Both say applies | Condition overlap |", "|---|---|---|---|---|---|"]
results = {}
for a, b in pairs:
    r = compare(coders[a], coders[b])
    results[(a, b)] = r
    lines.append("| %s vs %s | %d | %d (%s) | %s | %d | %s |" % (a, b, r["n"], r["same"], pct(r["same"] / r["n"] if r["n"] else None),
                                                          f2(r["kappa"]), r["both"], pct(r["overlap"])))
lines += ["", "Condition overlap: on reviews both say the grammar applies to, shared conditions divided by all conditions either named.", ""]
hh = [(a, b) for a, b in pairs if a.startswith("Human") and b.startswith("Human")]
if hh:
    lines += ["## Per condition, human against human", "", "| Condition | " + " | ".join("%s vs %s" % p for p in hh) + " |",
              "|---|" + "---|" * len(hh)]
    for c in SINGLES:
        cells = []
        for p in hh:
            v = results[p]["per"].get(c)
            cells.append("%d of %d" % v if v else "")
        if any(cells):
            lines.append("| %s | %s |" % (c, " | ".join(cells)))
    lines += ["", "Of the reviews where either coder named the condition, how many both named.", "",
              "## Follow-up answers, human against human", "",
              "Threshold (what blocks it), Dependency (waiting for what), Exchange (what failed to pass). Scored apart from the conditions: of the reviews where both coders ticked the condition and both answered the follow-up, how many gave the same answer.", ""]
    for p in hh:
        sb = results[p]["subs"]
        lines.append("- %s vs %s: %s" % (p[0], p[1], "; ".join("%s %d of %d" % (c, v[0], v[1]) for c, v in sb.items()) or "no follow-ups answered by both"))
    lines.append("")
else:
    lines += ["Only one human coder so far: human against human needs a second coder.", ""]
out = os.path.join(RUNDIR, "summary_human.md")
open(out, "w", encoding="utf-8").write("\n".join(lines))
print("\n".join(lines))
print("Wrote", os.path.relpath(out, ROOT))
