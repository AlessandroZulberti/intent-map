"""Score the judges against human labels of the 40 held-out needs.

  python3 pipeline/score_holdout.py
Reads data/validation/holdout_human/human_*.json (from holdout_sheet.html) and the judge runs
data/validation/holdout_<judge>_run<N>.json. Each judge is scored on its majority of runs.
Pass marks are the ones in eval_judge.py, set before any of these runs.
Writes data/validation/holdout_human/summary.md and data/holdout_scores.json (read by the pages), and prints it.
"""
import glob, json, os, re
from collections import Counter
from eval_judge import score, MARKS

HERE = os.path.dirname(os.path.abspath(__file__))
VAL = os.path.join(os.path.dirname(HERE), "data", "validation")
HUM = os.path.join(VAL, "holdout_human")
coders = {}
for p in sorted(glob.glob(os.path.join(HUM, "human_*.json"))):
    d = json.load(open(p, encoding="utf-8"))
    coders[d.get("coder", os.path.basename(p))] = [
        {"need": l["need"], "verdict": l["verdict"], "step": l.get("step", "")} for l in d["labels"] if l.get("verdict")]
if not coders:
    raise SystemExit("No human labels yet: put human_<name>.json in data/validation/holdout_human/")

runs = {}
for p in glob.glob(os.path.join(VAL, "holdout_*_run*.json")):
    name = re.sub(r"_run\d+\.json$", "", os.path.basename(p))[len("holdout_"):]
    d = json.load(open(p, encoding="utf-8"))
    titles = [s["t"] for s in d["steps"]]
    runs.setdefault(name, []).append({n["t"]: (n["verdict"], titles[n["step"]] if n["verdict"] != "none" else "") for n in d["needs"]})

order = {"none": 0, "partly": 1, "answers": 2}
OUT = {"marks": MARKS, "coders": {}}
lines = ["# Judges against human labels, 40 held-out needs", "",
         "Each judge on its majority of runs (a tie takes the more cautious verdict). Pass marks from eval_judge.py, set before the runs: "
         "gap recall at least %d%%, false gaps at most %d%%, kappa at least %.2f." % (MARKS["gap recall"] * 100, MARKS["false gaps"] * 100, MARKS["kappa"]), ""]
for coder, gold in coders.items():
    lines += ["## Against %s (%d needs)" % (coder, len(gold)), "",
              "| Judge | Runs | Agreement | Kappa | Gap recall | False gaps | Same step | Result |", "|---|---|---|---|---|---|---|---|"]
    for name, rs in sorted(runs.items()):
        model = {}
        for t in rs[0]:
            vs = Counter(r[t][0] for r in rs if t in r)
            top = max(vs.values())
            v = min((x for x in vs if vs[x] == top), key=order.get)
            st = Counter(r[t][1] for r in rs if t in r and r[t][0] == v)
            model[t] = {"verdict": v, "step_title": st.most_common(1)[0][0] if st else ""}
        r = score(gold, model)
        ok = r["gap recall"] >= MARKS["gap recall"] and r["false gaps"] <= MARKS["false gaps"] and r["kappa"] >= MARKS["kappa"]
        OUT["coders"].setdefault(coder, {"needs": len(gold), "judges": {}})["judges"][name] = {
            "runs": len(rs), "agreement": r["agreement"], "kappa": r["kappa"], "gap_recall": r["gap recall"],
            "false_gaps": r["false gaps"], "pass": ok}
        lines.append("| %s | %d | %.0f%% | %.2f | %.0f%% (%d of %d) | %.0f%% (%d of %d) | %d of %d | %s |" % (
            name, len(rs), r["agreement"] * 100, r["kappa"], r["gap recall"] * 100, *r["gaps"],
            r["false gaps"] * 100, *r["false"], *r["step match"], "pass" if ok else "fail"))
    lines.append("")
if len(coders) > 1:
    a, b = list(coders)[:2]
    other = {g["need"]: {"verdict": g["verdict"], "step_title": g["step"]} for g in coders[b]}
    r = score(coders[a], other)
    lines += ["## %s against %s" % (a, b), "", "Agreement %.0f%%, kappa %.2f." % (r["agreement"] * 100, r["kappa"]), ""]
os.makedirs(HUM, exist_ok=True)
open(os.path.join(HUM, "summary.md"), "w", encoding="utf-8").write("\n".join(lines))
OUT["latest"] = list(coders)[-1]
with open(os.path.join(os.path.dirname(VAL), "holdout_scores.json"), "w", encoding="utf-8") as f:
    json.dump(OUT, f, ensure_ascii=False, indent=1)
print("\n".join(lines))
