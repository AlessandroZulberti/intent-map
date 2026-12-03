"""Make the Blueprint Grammar coding sheet for a human coder.

Picks 30 of the 120 reviews (6 per product group, fixed seed, so every coder gets the same 30), and writes one
self-contained HTML file. The coder opens it in a browser, codes each review with the published conditions,
and downloads their answers as a small JSON file. Nothing is sent anywhere; progress is kept in the browser.

Run from the repo folder:  python3 pipeline/make_coding_sheet.py
Writes pipeline/reviews/coding_sheet.html (contains review text: share it only with the coder, do not publish).
Answers come back as human_<name>.json: put them in data/validation/grammar_reviews/human/ and run
python3 pipeline/grammar_human.py
"""
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SET = os.path.join(HERE, "reviews", "review_set.json")
OUT = os.path.join(HERE, "reviews", "coding_sheet.html")
IDS = os.path.join(ROOT, "data", "validation", "grammar_reviews", "human_sample_ids.json")
PER_GROUP = 6
SEED = 11


# Plain-language lines for the human coder, with a review-style example. They sit next to each tick box.
PLAIN = {
    "Indirect access": ("They can't start the fix themselves: someone else has to approve it or open it first. If only the shop can start it, this is Indirect access.",
                        "Support said the repair centre had to authorise the claim."),
    "Threshold": ("One condition blocks the next step. If the shop is just hard work to get back to, this is Threshold.",
                  "Paying a fifth of the price in shipping to get a replacement, so they kept the broken one."),
    "Route": ("They have to steer a sequence of steps across different places themselves.",
              "Brand, then repair centre, then back to the brand, each with its own process."),
    "Dependency": ("They are waiting on people they can't see, with no word.",
                   "Emailed the brand a week ago, still no answer."),
    "Exchange": ("Something doesn't pass between seller, maker and repairer: the case details, or the responsibility.",
                 "The authorised repair shop refused to honour the maker's warranty."),
    "Interruption": ("A fix already under way breaks, and they're left without the product or a way to restart.",
                     "Sent the old oven back first; the new one arrived without its rack."),
    "Repeated effort": ("They keep doing the same small task: explaining again, resending, retrying.",
                        "Took it out and put it back in, as told, again and again."),
    "Return": ("The service's answer is to send it back and get the same thing, so the loop repeats.",
               "Returned it four times; each replacement broke."),
    "Directed effort": ("Only pushing hard got a result: arguing, escalating, threatening.",
                        "Refused until they threatened to go to the shop and report it."),
    "Ambiguity": ("They can carry on but can't tell where things stand: no status, or mixed messages.",
                  "Told yes on the phone, no in the email."),
    "Shelter": ("After a setback, they needed a pause or reassurance before they'd try again. Disappointment alone is not Shelter.",
                "Wouldn't reorder until the first refund had arrived."),
    "Edge": ("The service stops before their need does, and they are on their own.",
             "No spare blades anywhere, so they bought a new grinder."),
    "Indirect access + Threshold": ("The door looks open, but there is a hidden gate at the step itself.", ""),
    "Route + Interruption": ("A long path that breaks, and it is hard to get back on it.", ""),
    "Dependency + Exchange": ("Hidden work elsewhere, and a handover that drops things.", ""),
    "Shelter + Return": ("After a setback, they need a safe pause and a way back in.", ""),
    "Route + Shelter": ("A long path that only works with places to stop and regroup.", ""),
}
# Optional sub-choice, shown only when the condition is ticked; scored apart from the condition.
SUBS = {
    "Threshold": ("What blocks it?", ["Cost", "Proof", "Effort of getting it back"]),
    "Dependency": ("Waiting for what?", ["An answer", "The fix", "Their money"]),
    "Exchange": ("What failed to pass?", ["Information", "Responsibility"]),
}


def sample():
    rows = json.load(open(SET, encoding="utf-8"))
    rng, out = random.Random(SEED), []
    for g in ["T", "A", "C", "K", "O"]:
        pool = sorted((r for r in rows if r["group"] == g), key=lambda r: r["id"])
        rng.shuffle(pool)
        out += pool[:PER_GROUP]
    rng.shuffle(out)   # mixed order, so groups do not come in blocks
    return out


def main():
    g = json.load(open(os.path.join(HERE, "grammar.json"), encoding="utf-8"))
    rows = sample()
    for c in g["singles"] + g["pairs"]:
        c["plain"], c["eg"] = PLAIN.get(c["n"], ("", ""))
        if c["n"] in SUBS:
            c["subq"], c["subs"] = SUBS[c["n"]]
    data = {"version": "grammar-2-reviews", "rule": g["rule"], "singles": g["singles"], "pairs": g["pairs"],
            "reviews": [{"id": r["id"], "t": r["t"], "stars": r["stars"]} for r in rows]}
    html = open(os.path.join(HERE, "coding_sheet_template.html"), encoding="utf-8").read()
    html = html.replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    open(OUT, "w", encoding="utf-8").write(html)
    os.makedirs(os.path.dirname(IDS), exist_ok=True)
    json.dump({"seed": SEED, "per_group": PER_GROUP, "ids": [r["id"] for r in rows]}, open(IDS, "w"), indent=1)
    print("Wrote %s (%d reviews). Share this file only with the coder; it holds review text.\n"
          "Their answers: data/validation/grammar_reviews/human/human_<name>.json, then python3 pipeline/grammar_human.py"
          % (os.path.relpath(OUT, ROOT), len(rows)))


if __name__ == "__main__":
    main()
