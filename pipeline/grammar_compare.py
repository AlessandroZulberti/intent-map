"""Compare Blueprint Grammar readings across runs and judges, and test which conditions hold apart.

Usage: python3 pipeline/grammar_compare.py [--set reviews] [--dry]      (--dry reads the dry_ files instead)
Reads data/validation/grammar/<model>_run<N>.json; writes data/validation/grammar/summary.md.

Criteria, set on 2 December 2026 before any run. A condition is read as DISTINCT when all four hold:
  1. Used: at least one judge names it, on its majority of three runs, for 5 or more needs. Fewer: "too rare to judge".
  2. Stable: when a judge names it in any run for a need, it names it in every run at least 70% of the time.
  3. Shared: when any judge names it for a need, all judges name it for that need at least 50% of the time.
  4. Not a stand-in: no single other condition takes its place (one judge names this one, another names that one
     instead, for the same need) in more than a third of the needs where it is named.
A condition that fails 2 or 3 is unreliable to code; one that fails 4 is confused with the condition it is swapped with.
This measures whether models can tell the conditions apart from their definitions. It is not evidence that the
conditions exist in real services: Larkhob's needs are invented. Report the result whether it is good or bad.
"""
import glob
import itertools
import json
import os
import re
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SET = sys.argv[sys.argv.index("--set") + 1] if "--set" in sys.argv[:-1] else "larkhob"
GV = sys.argv[sys.argv.index("--gv") + 1] if "--gv" in sys.argv[:-1] else "1"   # --gv 2 for the version with Edge
DIR = os.path.join(ROOT, "data", "validation", ("grammar" if SET == "larkhob" else "grammar_reviews") + ("" if GV == "1" else "_v" + GV))
DRY = "--dry" in sys.argv
G = json.load(open(os.path.join(HERE, "grammar.json"), encoding="utf-8"))
SINGLES = [c["n"] for c in G["singles"]]
PROV = {c["n"] for c in G["singles"] if c.get("provisional")}

runs = defaultdict(dict)   # model -> run -> {need: reading}
for p in sorted(glob.glob(os.path.join(DIR, "*_run*.json"))):
    if os.path.basename(p).startswith("dry_") != DRY:
        continue
    d = json.load(open(p, encoding="utf-8"))
    runs[d["model"]][d["run"]] = {n["t"]: n for n in d["needs"] if "error" not in n}
# Two runs by default (a third only where they disagree); with two, a condition must be named in both.
NR = min(3, max((len(v) for v in runs.values()), default=0))
models = [m for m in runs if len(runs[m]) >= max(NR, 2)]
if not models:
    sys.exit("Need at least two runs for one judge.")
for m in runs:
    if m not in models:
        print("Skipping %s: %d run(s), needs %d" % (m, len(runs[m]), NR))


def conds(r):
    return set(r.get("conditions", [])) if r.get("applies") == "yes" else set()


maj, stab, usage, applies = {}, {}, {}, {}
for m in models:
    rs = [runs[m][k] for k in sorted(runs[m])[:NR]]
    needs = set.intersection(*(set(r) for r in rs))
    maj[m] = {t: {c for c in SINGLES if sum(c in conds(r[t]) for r in rs) >= 2} for t in needs}
    any_, all_ = Counter(), Counter()
    for t in needs:
        sets = [conds(r[t]) for r in rs]
        for c in set().union(*sets):
            any_[c] += 1
            all_[c] += all(c in s for s in sets)
    stab[m] = {c: (all_[c] / any_[c] if any_[c] else None) for c in SINGLES}
    stab[m]["_sets"] = sum(len({frozenset(conds(r[t])) for r in rs}) == 1 for t in needs) / len(needs)
    usage[m] = Counter(c for s in maj[m].values() for c in s)
    applies[m] = Counter(Counter(r[t].get("applies") for r in rs).most_common(1)[0][0] for t in needs)

common = set.intersection(*(set(maj[m]) for m in models))
shared, named, swaps = {}, Counter(), defaultdict(Counter)
for c in SINGLES:
    hit = [t for t in common if any(c in maj[m][t] for m in models)]
    named[c] = len(hit)
    shared[c] = (sum(all(c in maj[m][t] for m in models) for t in hit) / len(hit)) if hit else None
for t in common:
    for a, b in itertools.permutations(models, 2):
        for x in maj[a][t] - maj[b][t]:
            for y in maj[b][t] - maj[a][t]:
                swaps[x][y] += 1
swap_need = defaultdict(Counter)   # condition -> partner -> needs where swapped
for t in common:
    for x in SINGLES:
        for y in SINGLES:
            if x != y and any(x in maj[a][t] and x not in maj[b][t] and y in maj[b][t] and y not in maj[a][t]
                              for a, b in itertools.permutations(models, 2)):
                swap_need[x][y] += 1

pct = lambda v: "n/a" if v is None else "%d%%" % round(100 * v)
lines = ["# Blueprint Grammar coding test", "",
         ("Judges: %s. " + {2: "Two", 3: "Three"}[NR] + " runs each, %d " + ("real service reviews" if SET == "reviews" else "open Larkhob needs") + " read by every judge. Majority = named in 2 of " + str(NR) + " runs.") % (
             ", ".join(models), len(common)), "",
         "## How often the grammar applied (majority of runs)", "",
         "| Judge | applies | does not apply | deliberate obstacle | same conditions in every run |", "|---|---|---|---|---|"]
for m in models:
    a = applies[m]
    lines.append("| %s | %d | %d | %d | %s |" % (m, a["yes"], a["no"], a["adversarial"], pct(stab[m]["_sets"])))
lines += ["", "## Conditions", "",
          "| Condition | Needs named (%s) | Stable (%s) | Shared | Most often swapped with | Result |" % (
              " / ".join(re.sub(r"^.*/", "", m) for m in models), " / ".join(re.sub(r"^.*/", "", m) for m in models)),
          "|---|---|---|---|---|---|"]
verdicts = {}
for c in SINGLES:
    used = max(usage[m][c] for m in models)
    st = [stab[m][c] for m in models if stab[m][c] is not None]
    partner, n_sw = (sorted(swap_need[c].items(), key=lambda kv: (-kv[1], SINGLES.index(kv[0])))[0] if swap_need[c] else ("", 0))   # ties broken by list order, so reruns match
    standin = named[c] and n_sw / named[c] > 1 / 3
    if used < 5:
        v = "too rare to judge"
    else:
        fails = []
        if st and min(st) < 0.70:
            fails.append("unstable")
        if shared[c] is not None and shared[c] < 0.50:
            fails.append("not shared")
        if standin:
            fails.append("confused with %s" % partner)
        v = "distinct" if not fails else ", ".join(fails)
    verdicts[c] = v
    lines.append("| %s%s | %s | %s | %s | %s | %s |" % (
        c, " (provisional)" if c in PROV else "", " / ".join(str(usage[m][c]) for m in models),
        " / ".join(pct(stab[m][c]) for m in models), pct(shared[c]),
        "%s (%d of %d needs)" % (partner, n_sw, named[c]) if partner else "", v))
lines += ["", "Stable: when a judge names the condition in any run, the share of needs where it names it in every run.",
          "Shared: of the needs where any judge names it, the share where every judge does.",
          "Criteria were set before the runs; see the top of grammar_compare.py.", ""]
out = os.path.join(DIR, ("dry_" if DRY else "") + "summary.md")
open(out, "w", encoding="utf-8").write("\n".join(lines))
print("\n".join(lines))
print("Wrote %s" % os.path.relpath(out, ROOT))
