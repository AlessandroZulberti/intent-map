"""Make the blind labelling sheet for the 40 held-out needs.

  python3 pipeline/make_holdout_sheet.py
writes pipeline/holdout_sheet.html. Open it in a browser, label every need, then
"Download my labels" and put the file in data/validation/holdout_human/.
Blind: the sheet shows no model verdicts and no earlier labels.
Then:  python3 pipeline/score_holdout.py
"""
import json, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
gold = json.load(open(os.path.join(HERE, "gold_labels.json"), encoding="utf-8"))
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
