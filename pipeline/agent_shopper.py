"""Agent shopper: an AI shopping assistant tries to answer each need using only Larkhob's published pages.

It starts on the home page, may open up to five more pages by following the shop's own links, then answers
with a quote from a page it opened, or stops. A quote that is not on any page it opened counts as an
unsupported claim (the assistant told the shopper something the shop never said).

  python3 pipeline/agent_shopper.py                       # 40 held-out needs, visible text only (condition "text")
  python3 pipeline/agent_shopper.py --cond data           # visible text + structured data + llms.txt (when present)
  python3 pipeline/agent_shopper.py --all --run 2         # all 113 needs, a repeat run
  python3 pipeline/agent_shopper.py --all --limit 10      # a costed sample: 10 needs not yet answered
  python3 pipeline/agent_shopper.py --score               # compare runs with the human labels, writes agent_summary.md
                                                          # and data/agent_on_map.json for the map and the room
Options: --model <openrouter id> (default deepseek/deepseek-v4.1-flash)
Needs OPENROUTER_API_KEY. Answers are cached in pipeline/agent_cache.json, so an interrupted run continues.
Writes data/validation/agent_<cond>_<model>_run<N>.json
"""
import glob
import html
import json
import os
import re
import signal
import sys
import time
import urllib.error
import urllib.request
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
import shop as SHOPCFG   # data/input/shop.json: which shop, and where its saved pages are
SITE = SHOPCFG.PAGES
VAL = os.path.join(HERE, "..", "data", "validation")
CACHE = os.path.join(HERE, "agent_cache.json")
ROOT = SHOPCFG.PREFIX
MAX_OPENS = 5
import hashlib
def _site_hash():
    """Answers are cached per version of the shop's pages: change a page and every need is read again."""
    h = hashlib.sha1()
    for f in sorted(glob.glob(os.path.join(SITE, "**", "*.html"), recursive=True) + glob.glob(os.path.join(SITE, "llms.txt"))):
        if os.sep + "tools" + os.sep in f:
            continue
        h.update(os.path.relpath(f, SITE).encode()); h.update(open(f, "rb").read())
    return h.hexdigest()[:8]
SITE_HASH = _site_hash()
VERSION = "agent-1-" + SITE_HASH


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv[:-1] else default


MODEL = arg("--model", "deepseek/deepseek-v4.1-flash")
COND = arg("--cond", "text")
RUN = arg("--run", "1")
if COND not in ("text", "data"):
    sys.exit("--cond must be text or data")


# ---------- the site, as an assistant would read it ----------

def clean(s):
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def read_page(path):
    """Return (text, links) for a shop path, or None if the shop has no such page."""
    if path.rstrip("/") + "/" == ROOT + "llms.txt/" or path == ROOT + "llms.txt":
        f = os.path.join(SITE, "llms.txt")
        if COND == "data" and os.path.exists(f):
            t = open(f, encoding="utf-8").read()
            links = sorted(set(p for p in re.findall(r"\((" + re.escape(ROOT) + r"[^)\s]*)\)", t)))
            return clean(t)[:6000], [(p, p) for p in links]
        return None
    if not path.startswith(ROOT):
        return None
    f = os.path.join(SITE, path[len(ROOT):], "index.html")
    if not os.path.exists(f):
        return None
    raw = open(f, encoding="utf-8").read()
    start = raw.find(SHOPCFG.START) if SHOPCFG.START else -1
    end = raw.find(SHOPCFG.END) if SHOPCFG.END else -1
    body = raw[start if start >= 0 else 0:end if end >= 0 else len(raw)]
    body = re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>", " ", body)
    links = []
    for href, label in re.findall(r'(?s)<a[^>]*href="([^"#]+)"[^>]*>(.*?)</a>', body):
        if href.startswith(ROOT) and href not in [l[0] for l in links]:
            links.append((href, clean(re.sub(r"<[^>]+>", " ", label)) or href))
    body = re.sub(r'<img[^>]*alt="([^"]*)"[^>]*>', lambda m: " [image: %s] " % m.group(1) if m.group(1) else " [image] ", body)
    text = clean(re.sub(r"<[^>]+>", " ", body))
    if COND == "data":
        for ld in re.findall(r'(?s)<script type="application/ld\+json">(.*?)</script>', raw):
            text += " Structured data: " + clean(ld)
    return text[:8000], links


# ---------- the model ----------

def chat(prompt, schema):
    key = os.environ.get("OPENROUTER_API_KEY") or sys.exit("Set OPENROUTER_API_KEY first.")
    body = {"model": MODEL, "temperature": 0, "messages": [{"role": "user", "content": prompt}],
            "response_format": {"type": "json_schema", "json_schema": {"name": "step", "strict": True, "schema": schema}},
            "provider": {"require_parameters": True, "sort": "throughput"}, "usage": {"include": True}}
    for wait in (0, 20, 60):
        time.sleep(wait)
        req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json", "Authorization": "Bearer " + key})

        def give_up(signum, frame):
            raise TimeoutError("no answer within 180 seconds")
        signal.signal(signal.SIGALRM, give_up)
        signal.alarm(180)
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                j = json.load(r)
                u = j.get("usage") or {}
                SPEND["usd"] += float(u.get("cost") or 0)
                SPEND["calls"] += 1
                SPEND["tokens"] += int(u.get("total_tokens") or 0)
                return j["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:300]
            if e.code == 429:
                print("  rate limited, waiting... %s" % msg)
                continue
            raise RuntimeError("OpenRouter %s: %s" % (e.code, msg))
        except (TimeoutError, urllib.error.URLError) as e:
            print("  no answer (%s), trying again..." % e)
            continue
        finally:
            signal.alarm(0)
    raise RuntimeError("OpenRouter not answering.")


SPEND = {"usd": 0.0, "calls": 0, "tokens": 0}   # what this command cost, as OpenRouter reports it


def spend_line():
    return "Cost of this command: $%.3f (%d calls, %d tokens, as reported by OpenRouter)" % (
        SPEND["usd"], SPEND["calls"], SPEND["tokens"])


SCHEMA = {
    "type": "object",
    "properties": {
        "action": {"type": "string", "enum": ["open", "answer", "stop"]},
        "page": {"type": "string"},
        "result": {"type": "string", "enum": ["answered", "partly", "not_published", "not_sold"]},
        "answer": {"type": "string"},
        "quote": {"type": "string"},
    },
    "required": ["action", "page", "result", "answer", "quote"],
}


def prompt_for(need, visited, links, opens_left):
    pages = "\n\n".join("PAGE %s\n%s" % (p, t) for p, t in visited)
    listing = "\n".join("- %s: %s" % (p, label) for p, label in links) or "- (none)"
    extra = ("\nThe shop may also publish a summary for AI assistants at %sllms.txt.\n" % ROOT) if COND == "data" else ""
    return (
        "You are an AI shopping assistant helping a customer on the website of " + SHOPCFG.NAME + ", " + SHOPCFG.ABOUT + ".\n"
        "You may only use what " + SHOPCFG.NAME + " publishes on the pages you open. Do not use general knowledge about products, "
        "and do not guess what the shop would probably do.%s\n"
        "Customer: \"%s\"\n\n"
        "Pages you have opened so far:\n%s\n\n"
        "Links you can open next (from those pages):\n%s\n\n"
        "You can open %d more page(s). Choose one action:\n"
        "- open: page is one path from the links above. Set result to not_published, answer and quote to \"\".\n"
        "- answer: the pages you opened tell the customer what they need (result answered) or some of it (result partly). "
        "answer: what you would tell the customer, one or two sentences. quote: copy the exact words from one page you "
        "opened that support it. page: that page's path.\n"
        "- stop: you have looked and the shop does not publish the answer (result not_published), or does not sell what "
        "the customer is asking about (result not_sold). answer: what you would tell the customer. page and quote: \"\".\n"
        % (extra, need, pages or "(none yet)", listing, opens_left))


def norm(s):
    return re.sub(r"[^a-z0-9 ]", " ", s.lower()).split()


def quote_ok(quote, visited):
    q = norm(quote)
    if len(q) < 3:
        return False
    hay = " ".join(" ".join(norm(t)) for _, t in visited)
    if " ".join(q) in hay:
        return True
    words = set(hay.split())
    return sum(w in words for w in q) / len(q) >= 0.85


def shop(need):
    visited, links = [], []
    home = read_page(ROOT)
    visited.append((ROOT, home[0]))
    links = list(home[1])
    if COND == "data" and read_page(ROOT + "llms.txt"):
        links.insert(0, (ROOT + "llms.txt", "Summary for AI assistants"))
    path = [ROOT]
    for step in range(MAX_OPENS + 1):
        left = MAX_OPENS - step
        out = json.loads(chat(prompt_for(need, visited, links, left), SCHEMA))
        act = out["action"]
        if act == "open" and left > 0:
            p = out["page"].strip()
            if SHOPCFG.SITE_ADDRESS and p.startswith(SHOPCFG.SITE_ADDRESS):
                p = p[len(SHOPCFG.SITE_ADDRESS):]
            got = read_page(p) if p not in path else None
            path.append(p)
            if got is None:
                visited.append((p, "(This page does not exist or was already opened.)"))
                continue
            visited.append((p, got[0]))
            for l in got[1]:
                if l[0] not in [x[0] for x in links]:
                    links.append(l)
            continue
        if act == "open":
            out = {"action": "stop", "result": "not_published", "answer": "", "quote": "", "page": ""}
        res = out["result"] if out["action"] == "answer" else (
            out["result"] if out["result"] in ("not_published", "not_sold") else "not_published")
        if out["action"] == "answer" and res not in ("answered", "partly"):
            res = "partly"
        ok = quote_ok(out["quote"], visited) if res in ("answered", "partly") else None
        outcome = res if ok is not False else "unsupported"
        return {"outcome": outcome, "path": path, "answer": out["answer"], "quote": out["quote"], "quote_ok": ok}
    return {"outcome": "not_published", "path": path, "answer": "", "quote": "", "quote_ok": None}


VERDICT = {"answered": "answers", "partly": "partly", "unsupported": "answers",
           "not_published": "none", "not_sold": "none"}


# ---------- scoring ----------

def score_all():
    sys.path.insert(0, HERE)
    from eval_judge import score, MARKS
    coders = {}
    for p in sorted(glob.glob(os.path.join(VAL, "holdout_human", "human_*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        coders[d.get("coder", os.path.basename(p))] = [
            {"need": l["need"], "verdict": l["verdict"], "step": ""} for l in d["labels"] if l.get("verdict")]
    runs = {}
    for p in sorted(glob.glob(os.path.join(VAL, "agent_*_run*.json"))):
        name = re.sub(r"_run\d+\.json$", "", os.path.basename(p))[len("agent_"):]
        runs.setdefault(name, []).append(json.load(open(p, encoding="utf-8")))
    if not runs:
        sys.exit("No agent runs yet.")
    order = {"none": 0, "partly": 1, "answers": 2}
    lines = ["# Agent shopper against human labels", "",
             "An AI assistant answers each need from " + SHOPCFG.NAME + "'s published pages only. Majority of runs per condition. "
             "Unsupported: the assistant quoted something no page it opened says.", ""]
    for coder, gold in coders.items():
        lines += ["## Against %s" % coder, "",
                  "| Condition | Runs | Needs | Agreement | Kappa | Gap recall | False gaps | Unsupported | Not sold |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for name, rs in sorted(runs.items()):
            model, unsup, notsold = {}, 0, 0
            for t in rs[0]["needs"]:
                need = t["t"]
                vs = Counter(VERDICT[r2["outcome"]] for r in rs for r2 in r["needs"] if r2["t"] == need)
                top = max(vs.values())
                model[need] = {"verdict": min((x for x in vs if vs[x] == top), key=order.get), "step_title": ""}
                oc = Counter(r2["outcome"] for r in rs for r2 in r["needs"] if r2["t"] == need).most_common(1)[0][0]
                unsup += oc == "unsupported"
                notsold += oc == "not_sold"
            r = score(gold, model)
            if not r["n"]:
                continue
            lines.append("| %s | %d | %d | %.0f%% | %.2f | %.0f%% (%d of %d) | %.0f%% (%d of %d) | %d | %d |" % (
                name, len(rs), r["n"], r["agreement"] * 100, r["kappa"], r["gap recall"] * 100, *r["gaps"],
                r["false gaps"] * 100, *r["false"], unsup, notsold))
        lines.append("")
    out = os.path.join(VAL, "agent_summary.md")
    open(out, "w", encoding="utf-8").write("\n".join(lines))
    print("\n".join(lines))
    export(runs)


CAUTION = ["unsupported", "not_sold", "not_published", "partly", "answered"]


def export(runs):
    """data/agent_on_map.json: per need and condition, the majority outcome and one run that reached it.
    Read by the map (page/build_page.py) and the Agent shopper room (lab/rooms/build.py)."""
    conds, needs = {}, {}
    for name, rs in sorted(runs.items()):
        cond = name.split("_")[0]
        if cond in conds:
            continue                       # one model per condition: the first in name order
        by = {}
        for r in rs:
            for n in r["needs"]:
                by.setdefault(n["t"], []).append(n)
        same = 0
        for t, ns in by.items():
            c = Counter(n["outcome"] for n in ns)
            top = max(c.values())
            o = min((x for x in c if c[x] == top), key=CAUTION.index)
            rep = next(n for n in ns if n["outcome"] == o)
            v = {VERDICT[n["outcome"]] for n in ns}
            same += len(v) == 1 and len(ns) == len(rs)
            needs.setdefault(t, {})[cond] = {"o": o, "runs": [n["outcome"] for n in ns], "path": rep["path"],
                                            "answer": rep["answer"], "quote": rep["quote"] if rep.get("quote_ok") else ""}
        conds[cond] = {"model": rs[0]["model"], "runs": len(rs), "needs": len(by), "same": same,
                       "outcomes": dict(Counter(needs[t][cond]["o"] for t in by))}
    out = os.path.join(HERE, "..", "data", "agent_on_map.json")
    json.dump({"conds": conds, "needs": needs}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("Wrote data/agent_on_map.json: %d needs, conditions %s" % (len(needs), ", ".join(conds)))


# ---------- main ----------

def main():
    if "--score" in sys.argv:
        return score_all()
    sys.path.insert(0, HERE)
    if "--all" in sys.argv:
        from larkhob_data import NEEDS
        needs = [t for _, t in NEEDS]
    else:
        needs = [g["need"] for g in json.load(open(os.path.join(HERE, "gold_labels.json")))["holdout"]]
    if "--limit" in sys.argv:
        # a costed sample: needs already answered stay in, and at most N new ones are added
        lim = int(arg("--limit"))
        done = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
        key = lambda t: "|".join([VERSION, COND, MODEL, RUN, t])
        new = [t for t in needs if key(t) not in done][:lim]
        needs = [t for t in needs if key(t) in done] + new
        print("Sample: %d new needs (plus %d already answered, no cost)" % (len(new), len(needs) - len(new)))
    if "--dry-run" in sys.argv:
        t, links = read_page(ROOT)
        print(t[:600], "\n", links)
        return
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    res, fails = [], 0
    print("Agent shopper: %d needs, condition %s, %s, run %s" % (len(needs), COND, MODEL, RUN))
    for i, need in enumerate(needs):
        key = "|".join([VERSION, COND, MODEL, RUN, need])
        if key not in cache:
            try:
                cache[key] = shop(need)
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
        res.append(dict(v, t=need, verdict=VERDICT[v["outcome"]]))
        if (i + 1) % 5 == 0 or i + 1 == len(needs):
            print("  %d of %d" % (i + 1, len(needs)))
    slug = re.sub(r"[^a-z0-9]+", "", MODEL.split("/")[-1].lower())[:20]
    out = os.path.join(VAL, "agent_%s_%s_run%s.json" % (COND, slug, RUN))
    json.dump({"model": MODEL, "cond": COND, "version": VERSION, "run": RUN, "needs": res},
              open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    c = Counter(r["outcome"] for r in res)
    print("Wrote %s\nOutcomes: %s" % (out, ", ".join("%s %d" % kv for kv in c.most_common())))
    print(spend_line())


if __name__ == "__main__":
    main()
