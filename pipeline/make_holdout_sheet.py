"""Make the blind labelling sheet for the 40 held-out needs.

  python3 pipeline/make_holdout_sheet.py              the current held-out sample
  python3 pipeline/make_holdout_sheet.py --sample 40  a new random sample from data/input/needs.csv (for new data);
                                                      the old sample and old labels are moved to an old_<date> folder
writes pipeline/holdout_sheet.html. Open it in a browser, label every need, then
"Download my labels" and put the file in data/validation/holdout_human/.
Blind: the sheet shows no model verdicts and no earlier labels.
Then:  python3 pipeline/score_holdout.py
"""
import json, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
import sys, glob, shutil, time
GOLD = os.path.join(HERE, "gold_labels.json")
if "--sample" in sys.argv:
    k = int(sys.argv[sys.argv.index("--sample") + 1])
    from larkhob_data import NEEDS
    stamp = time.strftime("%Y%m%d")
    old = os.path.join(ROOT, "data", "validation", "holdout_human", "old_" + stamp)
    os.makedirs(old, exist_ok=True)
    for f in glob.glob(os.path.join(ROOT, "data", "validation", "holdout_human", "human_*.json")) + glob.glob(os.path.join(ROOT, "data", "validation", "holdout_*_run*.json")) + [GOLD]:
        if os.path.exists(f):
            shutil.move(f, os.path.join(old, os.path.basename(f)))
    pick = random.Random(int(stamp)).sample([t for _, t in NEEDS], min(k, len(NEEDS)))
    json.dump({"note": "Held-out sample drawn %s from data/input/needs.csv. Labels come from people, on holdout_sheet.html." % stamp,
               "dev": [], "holdout": [{"need": t, "verdict": "", "step": ""} for t in pick], "holdout_reviewed": []},
              open(GOLD, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("New sample of %d needs; old sample and labels moved to %s" % (len(pick), os.path.relpath(old, ROOT)))
gold = json.load(open(GOLD, encoding="utf-8"))
m = json.load(open(os.path.join(ROOT, "data", "map.json"), encoding="utf-8"))
stage = {n["t"]: n["stage"] for n in m["needs"]}
needs = [{"t": g["need"], "stage": stage.get(g["need"], "")} for g in gold["holdout"]]
random.Random(5).shuffle(needs)
steps = [{"t": s["t"], "d": s.get("d", ""), "stage": s["stage"]} for s in m["steps"]]
data = json.dumps({"needs": needs, "steps": steps}, ensure_ascii=False).replace("<", "\\u003c")
html = open(os.path.join(HERE, "holdout_sheet_template.html"), encoding="utf-8").read().replace("/*DATA*/null", data)
out = os.path.join(HERE, "holdout_sheet.html")
open(out, "w", encoding="utf-8").write(html)
print("Wrote %s: %d needs, %d steps" % (os.path.relpath(out, ROOT), len(needs), len(steps)))
