"""What to do first, by expected value rather than opinion.

For every open need on the map:
  before or while buying: monthly value = visits x share with this need x share who hit the gap x share ready to buy x share an answer keeps x order value
  after buying:           monthly value = visits x share with this need x share who hit the gap x share who contact support x cost of a contact
  adjusted value = monthly value x confidence that the gap is real
  net value over 12 months = 12 x adjusted value - cost of the fix - a year's upkeep
  payback (months) = cost of the fix / (adjusted value - monthly upkeep)
Share with this need = share of visits with any listed need / number of needs, until each is measured.
Needs that share a missing step share its cost. Every input is a range (data/input/economics.json). Confidence is measured, not set: a 95% adjusted-Wald range
(Sauro and Lewis) from the AI assistant test's reruns and from how often a person agrees with the judge's gaps.
A Monte Carlo of plain arithmetic ranks the needs by net value over 12 months, says how often each beats the next,
and checks the total at stake against the shop's own revenue.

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


def adj_wald(x, n, z=1.96):
    """95% adjusted-Wald range for x successes in n (Sauro and Lewis 2005): good coverage at small samples."""
    if not n:
        return None
    p = (x + z * z / 2) / (n + z * z)
    h = z * (p * (1 - p) / (n + z * z)) ** 0.5
    return [round(max(0.0, p - h), 3), round(min(1.0, p + h), 3)]


def measured_confidence(M, A):
    """How far to trust a gap, from the lab's own checks. Returns {source: {"range": [lo, hi], "basis": text}}."""
    import glob, re
    out = {}
    rows = [v["text"] for v in A.values() if "text" in v]
    top = max((len(r.get("runs", [])) for r in rows), default=0)
    rep = [r for r in rows if top > 1 and len(r.get("runs", [])) == top]
    if rep:
        same = sum(1 for r in rep if len({x in ("answered", "unsupported") and "a" or x == "partly" and "p" or "n" for x in r["runs"]}) == 1)
        out["agent"] = {"range": adj_wald(same, len(rep)), "basis": "same result on rerun in %d of %d needs" % (same, len(rep))}
    hum = sorted(glob.glob(os.path.join(DATA, "validation", "holdout_human", "human_*.json")), key=os.path.getmtime)
    if hum:
        lab = {l["need"]: l["verdict"] for l in json.load(open(hum[-1], encoding="utf-8"))["labels"] if l.get("verdict")}
        key = re.sub(r"[^a-z0-9]", "", (M.get("model") or "").lower())
        files = [f for f in glob.glob(os.path.join(DATA, "validation", "holdout_*_run*.json"))
                 if re.sub(r"_run\d+\.json$", "", os.path.basename(f))[len("holdout_"):].split("-")[0].replace("41", "4.1") and
                 re.sub(r"[^a-z0-9]", "", re.sub(r"_run\d+\.json$", "", os.path.basename(f))[len("holdout_"):]) in key]
        votes = {}
        for f in files:
            for n in json.load(open(f, encoding="utf-8"))["needs"]:
                votes.setdefault(n["t"], []).append(n["verdict"])
        said = [t for t, v in votes.items() if t in lab and max(set(v), key=v.count) in ("none", "partly")]
        if said:
            ok = sum(1 for t in said if lab[t] in ("none", "partly"))
            out["judge"] = {"range": adj_wald(ok, len(said)), "basis": "a person agreed with %d of %d gaps the judge found" % (ok, len(said))}
    for k in ("agent", "judge"):
        out.setdefault(k, {"range": [0.2, 0.8], "basis": "not measured yet: a wide range is used"})
    return out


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
    CONF = measured_confidence(M, A)
    rows, range_q = [], []
    for n in M["needs"]:
        a = A.get(n["t"], {}).get("text")
        if a:
            if a["o"] == "answered":
                continue
            if a["o"] == "not_sold":   # a range decision (stock it or not), not a fix to publish: listed apart
                range_q.append(n["t"])
                continue
            hit, src, ck = E["hit"]["agent"][a["o"]], "agent shopper", "agent"
        else:
            if n["verdict"] == "answers":
                continue
            hit, src, ck = E["hit"]["judge"][n["verdict"]], "judge", "judge"
        lv = leaves.get(n["t"], [])
        agreed = (G.get(n["t"]) or {}).get("agreed", []) + (G.get(n["t"]) or {}).get("measured", [])
        cost_src = "B" if "Silence" in agreed else "X" if "Edge" in agreed else n["src"]
        kept = E["kept_by_answer_if_shoppers_leave"] if "leave" in lv else E["kept_by_answer"]
        rows.append({"t": n["t"], "stage": n["stage"], "src": cost_src, "kind": "Silence" if cost_src == "B" and "Silence" in agreed else "Edge" if "Edge" in agreed else "", "tier": n["tier"], "missing": n.get("missing", ""),
                     "hit": hit, "evidence": src, "shoppers_leave": "leave" in lv, "_kept": kept, "_conf": CONF[ck]["range"],
                     "effect": "support contacts avoided" if n["stage"] == "post" else "orders kept"})
    from collections import Counter
    # the map groups the judge's missing steps; needs in one group are fixed by one page and share its cost
    group = {}
    for g in M.get("missing", []):
        for i in g["needs"]:
            if 0 <= i < len(M["needs"]):
                group[M["needs"][i]["t"]] = g["name"]
    open_in = Counter(group[r["t"]] for r in rows if r["t"] in group)
    for r in rows:
        g = group.get(r["t"])
        r["fix"] = g or r["missing"]
        r["shares_fix_with"] = open_in[g] - 1 if g else 0
    sims, stake, revenue = [], [], []
    for _ in range(N_SIM):
        share = U(E["share_with_listed_needs"]) / len(rows)
        vals = []
        for r in rows:
            conf, cost = U(r["_conf"]), U(E["cost"][r["src"]]) / (1 + r["shares_fix_with"])
            if r["stage"] == "post":
                v = E["visits_per_month"] * share * r["hit"] * U(E["contact_rate"]) * U(E["cost_per_contact"]) * conf
            else:
                v = E["visits_per_month"] * share * r["hit"] * U(E["ready_to_buy"]) * U(r["_kept"]) * U(E["order_value"][r["tier"]]) * conf
            upkeep = cost * E["upkeep_per_year"] / 12
            net12 = 12 * v - cost - 12 * upkeep
            pb = cost / (v - upkeep) if v > upkeep else 999
            vals.append((v, cost, net12, pb))
        sims.append(vals)
        stake.append(sum(x[0] for x in vals))
        revenue.append(E["visits_per_month"] * U(E["conversion_rate"]) * U(E["average_order_value"]))
    q = lambda xs, p: sorted(xs)[int(p * (len(xs) - 1))]
    for i, r in enumerate(rows):
        vs, cs, ns_, pbs = ([s[i][k] for s in sims] for k in range(4))
        r.update(value=[round(q(vs, .1)), round(q(vs, .5)), round(q(vs, .9))], cost=[round(q(cs, .1)), round(q(cs, .5)), round(q(cs, .9))],
                 net12=[round(q(ns_, .1)), round(q(ns_, .5)), round(q(ns_, .9))], payback=round(q(pbs, .5), 1),
                 pays_back_in_year=round(sum(1 for x in ns_ if x > 0) / N_SIM * 100))
    order = sorted(range(len(rows)), key=lambda i: -rows[i]["net12"][1])
    for k, i in enumerate(order):
        rows[i]["rank"] = k + 1
        if k + 1 < len(order):
            j = order[k + 1]
            rows[i]["beats_next"] = round(sum(s[i][2] > s[j][2] for s in sims) / N_SIM * 100)
    ratio = sorted(s / r for s, r in zip(stake, revenue))
    spread = {"how many shoppers have each need": 4.0,   # equal shares hide a spread of easily 4x between needs
              "share ready to buy": E["ready_to_buy"][1] / E["ready_to_buy"][0],
              "share an answer keeps": E["kept_by_answer"][1] / E["kept_by_answer"][0],
              "cost of the fix": max(v[1] / v[0] for v in E["cost"].values())}
    lead = max(spread, key=spread.get)
    for r in rows:
        r.pop("_kept"); r.pop("_conf")
    out = {"note": E["note"], "method": __doc__.strip().split("\n\n")[1], "sims": N_SIM, "most_uncertain": lead,
           "confidence": CONF, "revenue": [round(q(revenue, .1)), round(q(revenue, .5)), round(q(revenue, .9))],
           "stake": [round(q(stake, .1)), round(q(stake, .5)), round(q(stake, .9))],
           "stake_share": [round(q(ratio, .1) * 100), round(q(ratio, .5) * 100), round(q(ratio, .9) * 100)],
           "pay_back_in_year": sum(1 for r in rows if r["net12"][1] > 0),
           "needs": [rows[i] for i in order], "range_questions": range_q}
    with open(os.path.join(DATA, "roi.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("Wrote data/roi.json: %d open needs ranked, %d simulations. Most uncertain input: %s." % (len(rows), N_SIM, lead))
    print("Confidence: agent %s (%s); judge %s (%s)" % (CONF["agent"]["range"], CONF["agent"]["basis"], CONF["judge"]["range"], CONF["judge"]["basis"]))
    print("Revenue a month: middle £%d. At stake across all needs: middle £%d, %d%% of revenue (%d%% to %d%%). %d of %d needs pay back within a year." % (
        out["revenue"][1], out["stake"][1], out["stake_share"][1], out["stake_share"][0], out["stake_share"][2], out["pay_back_in_year"], len(rows)))
    for r in out["needs"][:8]:
        print("  %2d. net £%d over 12 months (£%d to £%d), £%d a month, costs £%d, payback %.1f months, pays back in a year in %d%%: %s" % (
            r["rank"], r["net12"][1], r["net12"][0], r["net12"][2], r["value"][1], r["cost"][1], r["payback"], r["pays_back_in_year"], r["t"][:50]))


if __name__ == "__main__":
    main()
