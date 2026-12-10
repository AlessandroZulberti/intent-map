"""Code the needs a framework file does not cover yet, after the needs list has changed.

Keeps every existing code (they may have been reviewed), codes only the new needs with the same
prompt as add_framework.py, and moves codes for needs no longer in data/input/needs.csv under
"needs_earlier" so nothing is lost. New codes are listed under "needs_draft" for review.

Usage (from the repository root, same judge options as build_map.py):
  python3 pipeline/fill_framework.py private/frameworks/levels.json
Then rebuild the page:
  python3 page/build_page.py data/map.json data/twin.json --framework private/frameworks/levels.json --dashboard --out private/index.html
"""
import json, sys
import add_framework as F
from larkhob_data import NEEDS

path = next((a for a in sys.argv[1:] if a.endswith(".json")), None) or sys.exit(__doc__)
fw = json.load(open(path, encoding="utf-8"))
levels = [{"code": c, "name": v["n"], "question": v["d"]} for c, v in fw["codes"].items() if c != "U"]
current = [t for _, t in NEEDS]
old = fw.get("needs", {})
earlier = dict(fw.get("needs_earlier", {}))
earlier.update({t: v for t, v in old.items() if t not in current})
keep = {t: v for t, v in old.items() if t in current}
todo = [t for t in current if t not in keep]
print("%s: %d needs already coded, %d to code, %d set aside as earlier" % (fw["name"], len(keep), len(todo), len(earlier)))
draft = list(fw.get("needs_draft", []))
for i in range(0, len(todo), F.BATCH):
    batch = list(enumerate(todo[i:i + F.BATCH]))
    got = F.code_batch("needs", batch, levels)
    for k, v in got.items():
        keep[batch[k][1]] = v[0] if len(v) == 1 else v
        draft.append(batch[k][1])
    print("  coded %d of %d" % (min(i + F.BATCH, len(todo)), len(todo)))
missing = [t for t in current if t not in keep]
fw["needs"] = {t: keep[t] for t in current if t in keep}
fw["needs_earlier"] = earlier
fw["needs_draft"] = [t for t in dict.fromkeys(draft) if t in fw["needs"]]
json.dump(fw, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("Wrote %s: %d needs coded, %d of them new drafts for review%s" % (path, len(fw["needs"]), len(fw["needs_draft"]),
      (", %d not coded (run again)" % len(missing)) if missing else ""))
