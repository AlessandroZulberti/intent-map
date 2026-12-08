"""Every number the pages state about the lab's own results, computed from the data files.

Both page builders (page/build_page.py and lab/rooms/build.py) fill {{NAME}} placeholders from facts() and refuse
to write a page with a placeholder left, so no result is ever typed into a template by hand.
"""
import json
import os
from collections import Counter

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def _load(name):
    p = os.path.join(DATA, name)
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def _rng(xs, pct=True):
    lo, hi = min(xs), max(xs)
    f = (lambda v: "%.0f%%" % (v * 100)) if pct else (lambda v: "%.2f" % v)
    return f(lo) if f(lo) == f(hi) else "%s to %s" % (f(lo), f(hi))


def _current_needs():
    """The needs in data/input/needs.csv now. Results about other needs (an older set) are ignored."""
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        from larkhob_data import NEEDS
        return {t for _, t in NEEDS}
    except SystemExit:
        return None


def facts():
    F = {}
    cur = _current_needs()
    keep = (lambda t: True) if cur is None else (lambda t: t in cur)
    n_all = len(cur) if cur else 0
    F["HOLDOUT_RESULT"] = "Not tested yet: no person has labelled a sample of these needs"
    F["HOLDOUT_SHORT"] = "not tested yet"
    h = _load("holdout_scores.json")
    gold = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gold_labels.json")
    gold_ok = os.path.exists(gold) and all(keep(g["need"]) for g in json.load(open(gold, encoding="utf-8")).get("holdout", []))
    if h and gold_ok:
        c = h["coders"][h["latest"]]
        js = list(c["judges"].values())
        m = h["marks"]
        passed = sum(j["pass"] for j in js)
        F["HOLDOUT_RESULT"] = ("%s of %d judge set-ups pass on %d held-out needs: kappa %s (pass %.2f), false gaps %s (pass %.0f%%), gap recall %s (pass %.0f%%)"
                               % ("None" if not passed else passed, len(js), c["needs"], _rng([j["kappa"] for j in js], False), m["kappa"],
                                  _rng([j["false_gaps"] for j in js]), m["false gaps"] * 100, _rng([j["gap_recall"] for j in js]), m["gap recall"] * 100))
        F["HOLDOUT_SHORT"] = "judges pass" if passed == len(js) else "judges fail" if not passed else "some judges pass"
    F["GRAMMAR_AGREED"] = F["GRAMMAR_EDGE"] = F["GRAMMAR_SILENCE"] = "0 of %d" % n_all
    g = _load("grammar_on_map.json")
    if g:
        ns = g["needs"] if isinstance(g, dict) and "needs" in g else g
        vals = [v for t, v in ns.items() if keep(t)] if isinstance(ns, dict) else ns
        agreed = [v for v in vals if v.get("agreed")]
        edge = sum(1 for v in agreed if "Edge" in v["agreed"])
        F["GRAMMAR_AGREED"] = "%d of %d" % (len(agreed), len(vals))
        F["GRAMMAR_EDGE"] = "%d of %d" % (edge, len(agreed))
        F["GRAMMAR_SILENCE"] = "%d of %d" % (sum(1 for v in vals if "Silence" in v.get("measured", [])), len(vals))
    F["AGENT_RESULT"] = "Not run yet on these needs"
    a = _load("agent_on_map.json")
    if a and "text" in a["conds"]:
        t = a["conds"]["text"]
        rows = [v["text"] for k, v in a["needs"].items() if "text" in v and keep(k)]
        if rows:
            o = Counter(r["o"] for r in rows)
            rep = [r for r in rows if len(r["runs"]) == t["runs"]]
            same = sum(1 for r in rep if len({x in ("answered", "unsupported") and "a" or x == "partly" and "p" or "n" for x in r["runs"]}) == 1)
            F["AGENT_RESULT"] = ("%d needs: %d answered in full, %d in part, %d made up. %d of them run %d times, with the same verdict in %d of %d"
                                 % (len(rows), o["answered"], o["partly"], o["unsupported"], len(rep), t["runs"], same, len(rep)))
    return F


def fill(html, where):
    """Replace {{NAME}} with facts(); fail loudly if a placeholder has no value."""
    import re
    F = facts()
    out = re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: F.get(m.group(1), m.group(0)), html)
    left = sorted(set(re.findall(r"\{\{([A-Z_]+)\}\}", out)))
    if left:
        raise SystemExit("%s: no data for %s. Run the step that writes it first." % (where, ", ".join(left)))
    return out


if __name__ == "__main__":
    for k, v in facts().items():
        print("%s: %s" % (k, v))


def check_scripts(html, where):
    """Syntax-check every inline script with node, if node is installed. Stops the build on an error,
    so a broken page is never written (the 4 December apostrophe bug)."""
    import re, shutil, subprocess, tempfile
    node = shutil.which("node")
    if not node:
        print("  (node not installed: scripts not checked; install it with 'brew install node')")
        return
    blocks = re.findall(r'(?s)<script(?![^>]*type="(?:application/(?:ld\+)?json|text/plain)")(?![^>]*src=)[^>]*>(.*?)</script>', html)
    for i, b in enumerate(blocks):
        if not b.strip():
            continue
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
            f.write(b)
        r = subprocess.run([node, "--check", f.name], capture_output=True, text=True)
        os.unlink(f.name)
        if r.returncode:
            raise SystemExit("%s: script %d has an error, page not written:\n%s" % (where, i, "\n".join(r.stderr.splitlines()[:6])))
