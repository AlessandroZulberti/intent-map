"""What to do first, by expected value rather than opinion.

For every open need on the map:
  monthly value = visits x share with the need x share who hit the gap x share won back x order value
  adjusted value = monthly value x confidence (from how the gap was evidenced)
  payback (months) = cost / adjusted value
Every input is a range (data/economics.json); the gap and confidence come from the rooms (agent shopper, judge,
synthetic shoppers). A Monte Carlo of plain arithmetic, no model calls, ranks the needs and says how often each beats
the next one, and which assumption moves the ranking most: that is the next thing to measure.

  python3 pipeline/roi.py            # writes data/roi.json, read by the lab rooms and the map
"""
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
N_SIM = 4000


def load(name):
    p = os.path.join(DATA, "input", name) if os.path.exists(os.path.join(DATA, "input", name)) else os.path.join(DATA, name)
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def main():
    E, M = load("economics.json"), load("map.json")
    G = load("grammar_on_map.json") or {}
    A = (load("agent_on_map.json") or {}).get("needs", {})
    ns, sh = load("need_states.json") or {}, load("states_on_shop.json") or {"personas": []}
    tn = ns.get("task_needs", {}).get("map", {})
    leaves = {}
    for pe in sh["personas"]:
        for c in pe["cells"]:
            for t in c["tasks"]:
                if tn.get(t["task"]):
                    leaves.setdefault(tn[t["task"]], []).append(t["decision"])
    rnd = random.Random(7)
    U = lambda r: rnd.uniform(*r)
    rows, range_q = [], []
    for n in M["needs"]:
        a = A.get(n["t"], {}).get("text")
        if a:
            if a["o"] == "answered":
                continue
            if a["o"] == "not_sold":   # a range decision (stock it or not), not a fix to publish: listed apart
                range_q.append(n["t"])
                continue
            hit, conf, src = E["hit"]["agent"][a["o"]], E["confidence"]["agent"], "agent shopper"
        else:
            if n["verdict"] == "answers":
                continue
            hit, conf, src = E["hit"]["judge"][n["verdict"]], E["confidence"]["judge"], "judge"
        lv = leaves.get(n["t"], [])
        agreed = (G.get(n["t"]) or {}).get("agreed", []) + (G.get(n["t"]) or {}).get("measured", [])
        cost_src = "B" if "Silence" in agreed else "X" if "Edge" in agreed else n["src"]
        wb = E["winback_if_shoppers_leave"] if "leave" in lv else E["winback"]
        rows.append({"t": n["t"], "stage": n["stage"], "src": cost_src, "kind": "Silence" if cost_src == "B" and "Silence" in agreed else "Edge" if "Edge" in agreed else "", "tier": n["tier"], "missing": n.get("missing", ""),
                     "hit": hit, "conf": conf, "evidence": src, "shoppers_leave": "leave" in lv, "_wb": wb})
    sims = []
    draws = {"share_with_need": [], "winback": [], "order_value": [], "cost": []}
    for _ in range(N_SIM):
        share = U(E["share_with_need"])
        vals = []
        for r in rows:
            wb, ov, cost = U(r["_wb"]), U(E["order_value"][r["tier"]]), U(E["cost"][r["src"]])
            v = E["visits_per_month"] * share * r["hit"] * wb * ov * r["conf"]
            vals.append((v, cost))
        sims.append(vals)
        draws["share_with_need"].append(share)
    for i, r in enumerate(rows):
        vs = sorted(s[i][0] for s in sims)
        cs = sorted(s[i][1] for s in sims)
        pb = sorted(s[i][1] / s[i][0] if s[i][0] else 1e9 for s in sims)
        q = lambda xs, p: xs[int(p * (len(xs) - 1))]
        r.update(value=[round(q(vs, .1)), round(q(vs, .5)), round(q(vs, .9))], cost=[round(q(cs, .1)), round(q(cs, .5)), round(q(cs, .9))],
                 payback=round(q(pb, .5), 1))
    order = sorted(range(len(rows)), key=lambda i: -rows[i]["value"][1])
    for k, i in enumerate(order):
        rows[i]["rank"] = k + 1
        if k + 1 < len(order):
            j = order[k + 1]
            rows[i]["beats_next"] = round(sum(s[i][0] > s[j][0] for s in sims) / N_SIM * 100)
    # Which input moves value most: compare the spread each range alone would cause for a typical need
    mid = lambda r: (r[0] + r[1]) / 2
    spread = {"share of shoppers with the need": E["share_with_need"][1] / E["share_with_need"][0],
              "share won back": E["winback"][1] / E["winback"][0],
              "order value": max(v[1] / v[0] for v in E["order_value"].values())}
    lead = max(spread, key=spread.get)
    for r in rows:
        r.pop("_wb")
    out = {"note": E["note"], "method": __doc__.strip().split("\n\n")[1], "sims": N_SIM,
           "most_uncertain": lead, "needs": [rows[i] for i in order], "range_questions": range_q}
    with open(os.path.join(DATA, "roi.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("Wrote data/roi.json: %d open needs ranked, %d simulations. Most uncertain input: %s." % (len(rows), N_SIM, lead))
    for r in out["needs"][:8]:
        print("  %2d. £%d a month (£%d to £%d), payback %.1f months, beats the next in %s%%: %s" % (
            r["rank"], r["value"][1], r["value"][0], r["value"][2], r["payback"], r.get("beats_next", "-"), r["t"][:60]))


if __name__ == "__main__":
    main()
