"""Check the input files before a run. Plain answers: what is wrong, what is still invented.

  python3 pipeline/check_inputs.py                 check data/input/
  python3 pipeline/check_inputs.py --needs FILE    check data/input/ with FILE in place of needs.csv
"""
import csv, json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN = os.path.join(ROOT, "data", "input")
problems, notes = [], []

folder = IN
if "--needs" in sys.argv:
    cand = sys.argv[sys.argv.index("--needs") + 1]
    folder = tempfile.mkdtemp()
    for f in os.listdir(IN):
        if os.path.isfile(os.path.join(IN, f)):
            shutil.copy(os.path.join(IN, f), folder)
    shutil.copy(cand, os.path.join(folder, "needs.csv"))
    notes.append("Trying %s as needs.csv (nothing in data/input/ is changed)." % cand)

# 1. steps, needs and categories: the loader's own checks
r = subprocess.run([sys.executable, "-c", "import larkhob_data as L; print(len(L.STEPS), len(L.NEEDS))"],
                   cwd=os.path.join(ROOT, "pipeline"), env=dict(os.environ, INTENT_INPUT=folder), capture_output=True, text=True)
if r.returncode:
    problems.append((r.stderr or r.stdout).strip().splitlines()[-1])
else:
    s, n = r.stdout.split()
    notes.append("%s journey steps, %s needs." % (s, n))

def rows(name):
    with open(os.path.join(folder, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))
needs = {x["need"].strip(): x for x in rows("needs.csv")} if os.path.exists(os.path.join(folder, "needs.csv")) else {}
src = {}
for x in needs.values():
    k = (x.get("source") or "invented").strip()
    src[k] = src.get(k, 0) + 1
if needs:
    notes.append("Needs by source: " + ", ".join("%s %d" % kv for kv in sorted(src.items())))

# 2. the shop and its saved pages
def load(name):
    p = os.path.join(folder, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None
shop = load("shop.json")
if not shop:
    problems.append("shop.json is missing.")
else:
    pages = os.path.normpath(os.path.join(ROOT, shop.get("pages_folder", "")))
    found = sum(1 for _, _, fs in os.walk(pages) for f in fs if f == "index.html") if os.path.isdir(pages) else 0
    if not found:
        problems.append("shop.json: no saved pages in %s. Save them with pipeline/fetch_site.py." % shop.get("pages_folder"))
    else:
        notes.append("Shop: %s, %d saved pages%s." % (shop["name"], found, " (invented)" if shop.get("source") == "invented" else ""))

# 3. people, money and signals: still linked to the needs?
ns = load("need_states.json")
if ns:
    tn = ns.get("task_needs", {}).get("map", {})
    lost = [t for t, need in tn.items() if need and need not in needs]
    if lost:
        problems.append("need_states.json: %d tasks point at needs that are not in needs.csv (task_needs). Relink them, or leave them empty." % len(lost))
    if "invented" in ns.get("note", "").lower():
        notes.append("Personas, segments and need states: invented.")
eco = load("economics.json")
if eco:
    miss = [k for k in ("visits_per_month", "conversion_rate", "average_order_value", "share_with_listed_needs", "ready_to_buy", "kept_by_answer", "kept_by_answer_if_shoppers_leave", "order_value", "contact_rate", "cost_per_contact", "cost", "upkeep_per_year", "hit") if k not in eco]
    if miss:
        problems.append("economics.json is missing: " + ", ".join(miss))
    if "invented" in eco.get("note", "").lower():
        notes.append("Money figures (visits, order values, costs): invented.")
sig = load("signals.json")
if sig is not None:
    lost = [c["id"] for c in sig if (c.get("map") or {}).get("need") and c["map"]["need"] not in needs]
    if lost:
        problems.append("signals.json: %d signals point at needs that are not in needs.csv: %s" % (len(lost), ", ".join(lost)))

print("\n".join("  " + x for x in notes))
if problems:
    print("\nFix before running:")
    print("\n".join("  - " + x for x in problems))
    sys.exit(1)
print("\nInputs are ready.")
