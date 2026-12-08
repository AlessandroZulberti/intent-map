"""Blueprint Grammar coding test: can a model read Larkhob's open needs with the grammar, and which conditions hold apart?

Each open need in data/map.json (no step answers it, or only partly) is given to a judge with the grammar's
conditions (pipeline/grammar.json, taken from the published framework page). The judge returns at most three
conditions, an optional pair, and a one-line reason, or says the grammar does not apply.

Usage:
  export OPENROUTER_API_KEY=your-key
  python3 pipeline/grammar_test.py --model openai/gpt-oss-120b --run 1
  python3 pipeline/grammar_test.py --model openai/gpt-oss-120b --run 2
  python3 pipeline/grammar_test.py --dry-run --model test --run 1          # no API calls, random answers
  python3 pipeline/grammar_test.py --model openai/gpt-oss-120b --run 1 --limit 10   # costed sample
  (version 4 by default: Edge narrowed, Silence added, agent evidence shown; --gv 3 or 2 for earlier sheets)
  python3 pipeline/grammar_test.py --set reviews --model openai/gpt-oss-120b --run 1   # real reviews (run fetch_reviews.py first)
Then: python3 pipeline/grammar_compare.py

Writes data/validation/grammar/<model>_run<N>.json. Answers are cached in pipeline/grammar_cache.json,
so an interrupted run carries on where it stopped. Requests run 4 at a time.

What counts as a result was set on 2 December 2026, before any run (see grammar_compare.py).
"""
import shop as SHOPCFG
import json
import os
import queue
import random
import re
import sys
import threading
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SET = sys.argv[sys.argv.index("--set") + 1] if "--set" in sys.argv[:-1] else "larkhob"   # larkhob | reviews
GV = sys.argv[sys.argv.index("--gv") + 1] if "--gv" in sys.argv[:-1] else "4"   # 1 = as published 2 Dec; 2 = with Edge (3 Dec); 3 = Edge narrowed, agent evidence added (8 Dec); 4 = Silence added (8 Dec). Separate folders.
VERSION = ("grammar-%s" if SET == "larkhob" else "grammar-%s-reviews") % GV
OPENROUTER = "https://openrouter.ai/api/v1/chat/completions"
CACHE = os.path.join(HERE, "grammar_cache.json")
OUTDIR = os.path.join(ROOT, "data", "validation", ("grammar" if SET == "larkhob" else "grammar_reviews") + ("" if GV == "1" else "_v" + GV))
SRC = {"B": "with the brand (help pages, specs, policies)", "M": "partly with the brand, partly outside",
       "X": "outside the brand (reviews, experts, regulators)"}
STAGE = {"pre": "before purchase", "during": "during purchase", "post": "after purchase"}


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv[:-1] else default


MODEL = arg("--model", "nvidia/nemotron-3.5-super-vl:free")
RUN = arg("--run", "1")
DRY = "--dry-run" in sys.argv
WORKERS = int(arg("--workers", "4"))

G = json.load(open(os.path.join(HERE, {"3": "grammar_v3.json", "4": "grammar_v4.json"}.get(GV, "grammar.json")), encoding="utf-8"))
AGENT = {}
if GV in ("3", "4") and os.path.exists(os.path.join(ROOT, "data", "agent_on_map.json")):
    AGENT = {t: v["text"] for t, v in json.load(open(os.path.join(ROOT, "data", "agent_on_map.json"), encoding="utf-8"))["needs"].items() if "text" in v}
AGN = {"answered": "found the full answer on the shop's pages", "partly": "found part of the answer on the shop's pages",
       "not_published": "did not find the answer anywhere on the shop's pages", "not_sold": "found the shop does not sell this product",
       "unsupported": "claimed an answer the pages do not support"}
LIMIT = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv[:-1] else 0
SPEND = {"usd": 0.0, "calls": 0}
SINGLES = [c["n"] for c in G["singles"]]
PAIRS = [p["n"] for p in G["pairs"]]
SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["reason", "applies", "conditions", "pair"],
    "properties": {
        "reason": {"type": "string"},
        "applies": {"type": "string", "enum": ["yes", "no", "adversarial"]},
        "conditions": {"type": "array", "items": {"type": "string", "enum": SINGLES}},
        "pair": {"type": "string", "enum": [""] + PAIRS},
    },
}


def grammar_text():
    out = []
    for c in G["singles"]:
        line = "- %s%s: %s" % (c["n"], " (provisional)" if c.get("provisional") else "", c["d"])
        if c.get("use"):
            line += " Use when %s Often mistaken for %s" % (c["use"], c["not"])
        out.append(line)
    out.append("Pairs, for two conditions working together:")
    for p in G["pairs"]:
        out.append("- %s%s: %s" % (p["n"], " (provisional)" if p.get("provisional") else "", p["d"]))
    return "\n".join(out)


GRAMMAR = grammar_text()
MISSING_RULE = ("A missing piece of information is Silence only when there is evidence the shop knows the answer; if there "
                "is no such evidence and no condition explains why the shopper is stuck, applies is \"no\" and conditions is empty."
                if GV == "4" else
                "If the gap is only a missing piece of information and no condition explains why the shopper is stuck, applies "
                "is \"no\" and conditions is empty.")


def prompt_review(n):
    return (
        "You read service experiences with Blueprint Grammar, a diagnostic language that names what kind of "
        "problem a service has. Below is a real customer review of a kitchen or home product bought online "
        "(brand names masked).\n\n"
        "Conditions:\n%s\n\n"
        "Rules: %s Read the service around the product: buying, delivery, returns, refunds, warranty, repair, "
        "support, and the hand-offs between seller and manufacturer. A fault in the product itself is not a service "
        "condition. If two conditions clearly work together and match a listed pair, name that pair and also list "
        "both conditions. If the review describes no service condition, applies is \"no\" and conditions is empty. "
        "If the obstacle looks deliberate, applies is \"adversarial\" and conditions is empty.\n\n"
        "The review (%d of 5 stars): \"%s\"\n\n"
        "Fill the fields in order. reason: one plain sentence under 30 words saying what the service condition is. "
        "Then applies, conditions (at most three, fewest first) and pair (or an empty string)."
        % (GRAMMAR, G["rule"], n.get("stars", 0), n["t"]))


def prompt(n, steps):
    if SET == "reviews":
        return prompt_review(n)
    s = steps[n["step"]] if n["verdict"] == "partly" else None
    evidence = [
        "Shopper need (%s): \"%s\"" % (STAGE.get(n["stage"], n["stage"]), n["t"]),
        "Where the answer lives: %s" % SRC.get(n.get("src"), "unknown"),
        "Closest journey step: %s" % ("\"%s\" (%s) answers it only in part" % (s["t"], s["d"]) if s else "none answers it"),
        "Reviewer's reason: %s" % n.get("reason", ""),
        "Step the journey is missing: %s" % (n.get("missing") or "not named"),
    ]
    a = AGENT.get(n["t"])
    if a:
        evidence.append("An AI shopping assistant that read the live shop %s%s" % (
            AGN.get(a["o"], a["o"]), (": \"%s\"" % a["answer"]) if a.get("answer") else "."))
    return (
        "You read gaps in a shop's service with Blueprint Grammar, a diagnostic language that names what kind of "
        "problem a service has. The shop is " + SHOPCFG.NAME + ", " + SHOPCFG.ABOUT + ".\n\n"
        "Conditions:\n%s\n\n"
        "Rules: %s If two conditions clearly work together and match a listed pair, name that pair and also list "
        "both conditions. %s If the obstacle looks deliberate, applies is "
        "\"adversarial\" and conditions is empty.\n\n"
        "The gap:\n%s\n\n"
        "Fill the fields in order. reason: one plain sentence under 30 words saying what the service condition is. "
        "Then applies, conditions (at most three, fewest first) and pair (or an empty string)."
        % (GRAMMAR, G["rule"], MISSING_RULE, "\n".join(evidence)))


def call(text):
    key = os.environ.get("OPENROUTER_API_KEY") or sys.exit("Set OPENROUTER_API_KEY first.")
    body = {"model": MODEL, "temperature": 0, "messages": [{"role": "user", "content": text}],
            "response_format": {"type": "json_schema", "json_schema": {"name": "reading", "strict": True, "schema": SCHEMA}},
            "provider": {"require_parameters": True, "sort": "throughput"}, "usage": {"include": True}}
    req = urllib.request.Request(OPENROUTER, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "Authorization": "Bearer " + key})
    with urllib.request.urlopen(req, timeout=120) as r:
        j = json.load(r)
        msg = j["choices"][0]["message"]
        SPEND["usd"] += float((j.get("usage") or {}).get("cost") or 0)
        SPEND["calls"] += 1
    if not msg.get("content"):
        raise RuntimeError("empty answer")
    return msg["content"]


def with_deadline(fn, arg, seconds):
    """Run fn(arg) in a daemon thread; give up after `seconds` (OpenRouter can hold a slow connection open)."""
    q = queue.Queue()
    threading.Thread(target=lambda: q.put(_try(fn, arg)), daemon=True).start()
    try:
        return q.get(timeout=seconds)
    except queue.Empty:
        return ("error", "no answer within %d seconds" % seconds)


def _try(fn, arg):
    try:
        return ("ok", fn(arg))
    except urllib.error.HTTPError as e:
        return ("http%d" % e.code, e.read().decode()[:200])
    except Exception as e:
        return ("error", "%s: %s" % (type(e).__name__, str(e)[:200]))


def read_one(n, steps):
    if DRY:
        rnd = random.Random(n["t"] + RUN)
        k = rnd.choice([0, 1, 1, 2, 3])
        conds = rnd.sample(SINGLES, k)
        return {"reason": "dry run", "applies": "yes" if k else "no", "conditions": conds, "pair": ""}
    text, last = prompt(n, steps), ""
    for attempt in range(5):
        status, out = with_deadline(call, text, 180)
        if status == "ok":
            try:
                v = json.loads(out)
                conds = [c for c in v.get("conditions", []) if c in SINGLES]
                return {"reason": v.get("reason", ""), "applies": v.get("applies", "yes"),
                        "conditions": list(dict.fromkeys(conds)), "pair": v.get("pair", "") if v.get("pair") in PAIRS else "",
                        "too_many": len(conds) > 3}
            except Exception as e:
                last = "bad JSON: %s" % e
        elif status == "http429":
            last = "rate limited"
            time.sleep(20 * (attempt + 1))
            continue
        else:
            last = "%s %s" % (status, out)
        time.sleep(3)
    return {"error": last}


def main():
    if not DRY and not os.environ.get("OPENROUTER_API_KEY"):
        sys.exit("Set OPENROUTER_API_KEY first: export OPENROUTER_API_KEY=your-key")
    m = json.load(open(os.path.join(ROOT, "data", "map.json"), encoding="utf-8"))
    needs = [n for n in m["needs"] if n.get("open")]
    if SET == "reviews":
        path = os.path.join(HERE, "reviews", "review_set.json")
        if not os.path.exists(path):
            sys.exit("No review set yet. Run: python3 pipeline/fetch_reviews.py")
        needs = json.load(open(path, encoding="utf-8"))
    cache = {} if DRY or not os.path.exists(CACHE) else json.load(open(CACHE, encoding="utf-8"))
    lock = threading.Lock()
    key = lambda n: "%s|%s|run%s||%s" % (VERSION, MODEL, RUN, n["t"])
    if LIMIT:
        needs = needs[:LIMIT]
    todo = [n for n in needs if DRY or key(n) not in cache or cache[key(n)].get("error")]
    print(("Reading %d " + ("reviews" if SET == "reviews" else "open needs") + " with %s, run %s (%d already cached)...") % (len(needs), MODEL, RUN, len(needs) - len(todo)))
    results, done = {}, [0]

    def work(q):
        while True:
            try:
                n = q.get_nowait()
            except queue.Empty:
                return
            v = read_one(n, m["steps"])
            with lock:
                results[n["t"]] = v
                if not DRY and "error" not in v:
                    cache[key(n)] = v
                    json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
                done[0] += 1
                if "error" in v:
                    print("  failed: %s" % v["error"][:120])
                if done[0] % 10 == 0:
                    print("  read %d of %d" % (done[0], len(todo)))

    q = queue.Queue()
    for n in todo:
        q.put(n)
    threads = [threading.Thread(target=work, args=(q,)) for _ in range(WORKERS)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    rows, failed = [], 0
    for n in needs:
        v = results.get(n["t"]) or cache.get(key(n)) or {"error": "missing"}
        if "error" in v:
            failed += 1
        base = {"t": n["t"], "id": n["id"], "group": n["group"]} if SET == "reviews" else {"t": n["t"], "stage": n["stage"], "verdict": n["verdict"]}
        rows.append(dict(base, **v))
    os.makedirs(OUTDIR, exist_ok=True)
    name = re.sub(r"[^a-z0-9.]+", "-", MODEL.lower()).strip("-") + "_run%s.json" % RUN
    path = os.path.join(OUTDIR, "dry_" + name if DRY else name)
    json.dump({"model": MODEL, "run": RUN, "version": VERSION, "needs": rows}, open(path, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("Wrote %s (%d needs, %d failed%s)" % (os.path.relpath(path, ROOT), len(rows), failed,
                                                 "; run the same command again to retry them" if failed else ""))
    print("Cost of this command: $%.3f (%d calls, as reported by OpenRouter)" % (SPEND["usd"], SPEND["calls"]))


if __name__ == "__main__":
    main()
