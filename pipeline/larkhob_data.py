# The shop's journey steps and customer needs, read from two spreadsheet files:
#   data/input/steps.csv   one row per journey step
#   data/input/needs.csv   one row per customer need
# To use a real shop, replace those two files (same columns). See data/input/README.md.
# Nothing else in the pipeline holds shop data.
import csv as _csv, json as _json, os as _os

_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_IN = _os.environ.get("INTENT_INPUT") or _os.path.join(_ROOT, "data", "input")   # another folder for a trial run
STAGES = ("pre", "during", "post")
import codes as _K

def _rows(name):
    p = _os.path.join(_IN, name)
    if not _os.path.exists(p):
        raise SystemExit("Missing %s. See data/input/README.md." % _os.path.relpath(p, _ROOT))
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(_csv.DictReader(f))

def _bad(where, msg):
    raise SystemExit("%s: %s. See data/input/README.md." % (where, msg))

_steps = _rows("steps.csv")
STEPS, STEP_TYPE, STEP_QUESTIONS = [], {}, {}
for i, r in enumerate(_steps, 2):
    st, t = (r.get("stage") or "").strip(), (r.get("step") or "").strip()
    if st not in STAGES or not t:
        _bad("steps.csv row %d" % i, "stage must be pre, during or post, and step must not be empty")
    STEPS.append((st, t, (r.get("description") or t).strip()))
    if (r.get("step_type") or "").strip():
        STEP_TYPE[t] = r["step_type"].strip()
    if (r.get("question") or "").strip():
        STEP_QUESTIONS[t] = r["question"].strip()
_titles = {t for _, t, _ in STEPS}
if len(_titles) != len(STEPS):
    _bad("steps.csv", "two steps have the same name")

CATEGORIES = [(r["code"].strip(), r["category"].strip(), (r.get("covers") or "").strip()) for r in _rows("categories.csv")]
_cat = {name: code for code, name, _ in CATEGORIES}
LARKHOB, ACC, SOURCE, OVERRIDES, _calib = [], [], [], {}, []
for i, r in enumerate(_rows("needs.csv")):
    where = "needs.csv row %d" % (i + 2)
    g = lambda k: (r.get(k) or "").strip()
    if g("stage") not in STAGES or not g("need"):
        _bad(where, "stage must be pre, during or post, and need must not be empty")
    if g("category") not in _cat:
        _bad(where, "category %r is not in categories.csv" % g("category"))
    lens = []
    for k, words in _K.COLUMNS + [("access", _K.ACCESS)]:
        if g(k) not in words:
            _bad(where, "%s must be one of: %s (not %r)" % (k, ", ".join(words), g(k)))
        lens.append(words[g(k)])
    LARKHOB.append((g("stage"), _cat[g("category")], g("need"), " ".join(lens[:5])))
    ACC.append(lens[5])
    SOURCE.append(g("source") or "invented")
    if g("fixed_verdict"):
        if g("fixed_verdict") not in ("answers", "partly", "none") or (g("fixed_step") and g("fixed_step") not in _titles):
            _bad(where, "fixed_verdict must be answers, partly or none, and fixed_step a step name from steps.csv")
        OVERRIDES[i] = (g("fixed_verdict"), g("fixed_step"), g("fixed_note"), g("fixed_missing_step"))
    if g("judge_check"):
        _calib.append((int(g("judge_check")), i))
if len({t for _, _, t, _ in LARKHOB}) != len(LARKHOB):
    _bad("needs.csv", "two needs have the same wording")
CALIB = [i for _, i in sorted(_calib)]   # needs shown in the "Check the judge" exercise, in this order

# New needs raised on the Signal desk (exported from the map as data/new_needs.json). Each needs a category and
# the same codes as needs.csv before it joins the map: add "cat" and "lens" to its entry in that file.
_NEW = _os.path.join(_ROOT, "data", "new_needs.json")
FROM_SIGNAL = {}
if _os.path.exists(_NEW):
    with open(_NEW, encoding="utf-8") as _f:
        _new = _json.load(_f)
    _uncoded = [n["t"] for n in _new if not (n.get("cat") and n.get("lens"))]
    if _uncoded:
        raise SystemExit("data/new_needs.json: code these needs first (add \"cat\" and \"lens\"):\n  " + "\n  ".join(_uncoded))
    _have = {t for _, _, t, _ in LARKHOB}
    for _n in _new:
        if _n["t"] not in _have:
            LARKHOB.append((_n["stage"], _n["cat"], _n["t"], _n["lens"]))
            ACC.append(_n.get("acc", "N")); SOURCE.append("signal")
            FROM_SIGNAL[_n["t"]] = _n.get("from", "")

NEEDS = [(st, t) for st, _, t, _ in LARKHOB]
NEED_LENS = [c for _, _, _, c in LARKHOB]
CATS = [c for _, c, _, _ in LARKHOB]
