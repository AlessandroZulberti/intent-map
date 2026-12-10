"""Synthetic shoppers: an AI assistant shops Larkhob as an invented proto persona in one of three need states.

data/need_states.json holds three layers: segments (who), one proto persona per segment, and need states (why now).
Each persona has tasks in its usual state and in one crossover state. For each task the assistant starts on the home page, opens up to five pages by following the shop's links, then decides:
buy, hesitate or leave. It quotes what it relied on; a quote that is not on a page it opened is flagged.

  python3 pipeline/synthetic_shopper.py                 # every persona in every state it has tasks for, run 1
  python3 pipeline/synthetic_shopper.py --run 2         # a repeat
  python3 pipeline/synthetic_shopper.py --persona ruth  # one persona only
  python3 pipeline/synthetic_shopper.py --score         # summary across runs, writes data/states_on_shop.json
Options: --model <openrouter id> (default deepseek/deepseek-v4.1-flash). Needs OPENROUTER_API_KEY.
Cached in pipeline/synthetic_cache.json. These shoppers are invented: they show the shape of a gap, not real behaviour.
"""
import glob
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import agent_shopper as A   # reuses the shop reader, the model call and the quote check

STATES = A.SHOPCFG.input_file("need_states.json")
VAL = os.path.join(HERE, "..", "data", "validation")
CACHE = os.path.join(HERE, "synthetic_cache.json")
VERSION = "personas-1-" + A.SITE_HASH
RUN = A.arg("--run", "1")
ONLY = A.arg("--persona")

SCHEMA = {
    "type": "object",
    "properties": {
        "action": {"type": "string", "enum": ["open", "decide"]},
        "page": {"type": "string"},
        "decision": {"type": "string", "enum": ["buy", "hesitate", "leave"]},
        "found": {"type": "string"},
        "missing": {"type": "string"},
        "quote": {"type": "string"},
        "competitor": {"type": "boolean"},
        "reason": {"type": "string"},
    },
    "required": ["action", "page", "decision", "found", "missing", "quote", "competitor", "reason"],
}


def prompt_for(pe, st, comp, task, visited, links, left):
    pages = "\n\n".join("PAGE %s\n%s" % (p, t) for p, t in visited)
    listing = "\n".join("- %s: %s" % (p, label) for p, label in links) or "- (none)"
    return ((
        "You are an AI shopping assistant acting for one shopper on " + A.SHOPCFG.NAME + ", " + A.SHOPCFG.ABOUT + ". Shop the way this person "
        "would, with their priorities.\n\n"
        "The shopper: %s. %s\nWhat they want in general: %s\n"
        "Right now they are in this frame of mind: %s. %s\nWhat they look for now: %s\nWhat puts them off: %s\n"
        "They also know %s: %s\n\n"
        "Their task: \"%s\"\n\n"
        "Use only what " + A.SHOPCFG.NAME + " publishes on the pages you open. Do not use general knowledge about products and do not "
        "guess what the shop would probably do.\n\n"
        "Pages you have opened so far:\n%s\n\nLinks you can open next:\n%s\n\n"
        "You can open %d more page(s). Choose one action:\n"
        "- open: page is one path from the links above. Fill the other fields with \"\" and decision hesitate, competitor false.\n"
        "- decide: say what this shopper would do now. decision: buy (the pages give them what they need), hesitate "
        "(some of it, they would wait or ask), leave (they would not buy here). found: what the pages gave them, one "
        "sentence. missing: what they needed and did not find, one sentence, or \"\". quote: the exact words from one "
        "page you opened that mattered most, or \"\". competitor: true if they would now go to %s instead. reason: one "
        "plain sentence in the shopper's terms.\n")
        % (pe["name"], pe["context"], pe["goals"], st["name"].lower(), st["essence"], st["wants"], st["dealbreakers"],
           st["competitor"], comp,
           task, pages or "(none yet)", listing, left, st["competitor"]))


def shop(pe, st, comp, task):
    home = A.read_page(A.ROOT)
    visited, links, path = [(A.ROOT, home[0])], list(home[1]), [A.ROOT]
    for step in range(A.MAX_OPENS + 1):
        left = A.MAX_OPENS - step
        out = json.loads(A.chat(prompt_for(pe, st, comp, task, visited, links, left), SCHEMA))
        if out["action"] == "open" and left > 0:
            p = out["page"].strip().replace(A.SHOPCFG.SITE_ADDRESS, "") if A.SHOPCFG.SITE_ADDRESS else out["page"].strip()
            got = A.read_page(p) if p not in path else None
            path.append(p)
            visited.append((p, got[0] if got else "(This page does not exist or was already opened.)"))
            for l in (got[1] if got else []):
                if l[0] not in [x[0] for x in links]:
                    links.append(l)
            continue
        ok = A.quote_ok(out["quote"], visited) if out.get("quote") else None
        return {"decision": out["decision"] if out["action"] == "decide" else "hesitate", "path": path,
                "found": out["found"], "missing": out["missing"], "quote": out["quote"], "quote_ok": ok,
                "competitor": bool(out["competitor"]), "reason": out["reason"]}
    return {"decision": "leave", "path": path, "found": "", "missing": "", "quote": "", "quote_ok": None,
            "competitor": False, "reason": "Ran out of pages."}


def score():
    S = json.load(open(STATES, encoding="utf-8"))
    runs = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(os.path.join(VAL, "states_run*.json")))]
    if not runs:
        sys.exit("No runs yet.")
    order = ["leave", "hesitate", "buy"]
    out = {k: S[k] for k in ("note", "competitors", "states", "segments", "shares_note")}
    out["runs"], out["personas"] = len(runs), []
    lines = ["# Synthetic shoppers on " + A.SHOPCFG.NAME, "", "Invented proto personas in invented need states, %d run(s). Majority decision per task." % len(runs), "",
             "| Persona | State | Task | Decision | Runs | Would switch | Made-up quotes |", "|---|---|---|---|---|---|---|"]
    for pe in S["personas"]:
        cells = []
        for sid, tasks in pe["tasks"].items():
            st = next(x for x in S["states"] if x["id"] == sid)
            done = []
            for task in tasks:
                rs = [r["results"][pe["id"]][sid][task] for r in runs
                      if task in r["results"].get(pe["id"], {}).get(sid, {})]
                if not rs:
                    continue
                c = Counter(x["decision"] for x in rs)
                top = max(c.values())
                d = min((k for k in c if c[k] == top), key=order.index)
                rep = next(x for x in rs if x["decision"] == d)
                sw = sum(x["competitor"] for x in rs)
                bad = sum(x["quote_ok"] is False for x in rs)
                done.append({"task": task, "decision": d, "runs": [x["decision"] for x in rs], "switch": sw,
                             "path": rep["path"], "found": rep["found"], "missing": rep["missing"],
                             "quote": rep["quote"] if rep["quote_ok"] else "", "reason": rep["reason"], "madeup": bad})
                lines.append("| %s | %s | %s | %s | %s | %d of %d | %d |" % (pe["name"], st["name"], task, d,
                             ", ".join(x["decision"] for x in rs), sw, len(rs), bad))
            cells.append({"state": sid, "usual": sid == pe["usual_state"], "tasks": done})
        out["personas"].append(dict({k: v for k, v in pe.items() if k != "tasks"}, cells=cells))
    json.dump(out, open(os.path.join(HERE, "..", "data", "states_on_shop.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(VAL, "states_summary.md"), "w", encoding="utf-8").write("\n".join(lines))
    print("\n".join(lines) + "\n\nWrote data/states_on_shop.json")


def main():
    if "--score" in sys.argv:
        return score()
    S = json.load(open(STATES, encoding="utf-8"))
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    res, fails = {}, 0
    for pe in S["personas"]:
        if ONLY and pe["id"] != ONLY:
            continue
        for sid, tasks in pe["tasks"].items():
            st = next(x for x in S["states"] if x["id"] == sid)
            comp = S["competitors"][st["competitor"]]
            print("%s as %s: %d tasks, %s, run %s" % (pe["name"], st["name"].lower(), len(tasks), A.MODEL, RUN))
            for task in tasks:
                key = "|".join([VERSION, A.MODEL, RUN, pe["id"], sid, task])
                if key not in cache:
                    try:
                        cache[key] = shop(pe, st, comp, task)
                        fails = 0
                    except Exception as e:
                        fails += 1
                        print("  failed: %s" % str(e)[:200])
                        if fails >= 3:
                            json.dump(cache, open(CACHE, "w"), ensure_ascii=False)
                            sys.exit("Stopped after 3 failures in a row. Run the same command again to continue.")
                        continue
                    json.dump(cache, open(CACHE, "w"), ensure_ascii=False)
                v = cache[key]
                res.setdefault(pe["id"], {}).setdefault(sid, {})[task] = v
                print("  %-8s %s" % (v["decision"], task[:70]))
    out = os.path.join(VAL, "states_run%s.json" % RUN)
    prev = json.load(open(out, encoding="utf-8")) if os.path.exists(out) else {"results": {}}
    for k, v in res.items():
        prev["results"].setdefault(k, {}).update(v)
    json.dump(dict(prev, model=A.MODEL, version=VERSION, run=RUN), open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("Wrote %s" % out)
    print(A.spend_line())


if __name__ == "__main__":
    main()
