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
    "Indirect access": ("They can't get in on their own. Someone has to let them through, or there is a hidden step.",
                        "Support said only the shop that sold it could start a claim."),
    "Threshold": ("One step is hard to get past. Proof, forms or conditions block the way forward.",
                  "They wanted the original receipt and box before they would even look at it."),
    "Route": ("They have to keep track of a long sequence themselves.",
              "First the seller, then the manufacturer, then a repair centre, each with its own form."),
    "Dependency": ("What happens to them depends on work they can't see.",
                   "The refund was 'with the warehouse' for three weeks, with no update."),
    "Exchange": ("Something got lost when it was passed between people or teams.",
                 "The manufacturer had no record of what the seller had told me."),
    "Interruption": ("Something broke halfway and nobody helped them pick it up again.",
                     "The return label expired and nobody would send a new one."),
    "Repeated effort": ("They keep having to do the same small thing again.",
                        "Every call, I had to give my order number and explain it all again."),
    "Return": ("Coming back is how this service normally works, but it treats each time like the first.",
               "Every replacement filter means registering the product again."),
    "Directed effort": ("It only worked because they pushed far harder than it should take.",
                        "Only after six emails and a formal complaint did they agree."),
    "Ambiguity": ("They can carry on, but can't tell what is actually going on.",
                  "The status says 'processed' and nobody can tell me what that means."),
    "Shelter": ("After a setback, the service had to give a pause or reassurance before they could start again. Disappointment alone is not Shelter.",
                "After the failed delivery I wouldn't reorder until someone confirmed the refund had gone through."),
    "Edge": ("The service stops before their need does, and they have to find the rest themselves.",
             "They don't do repairs. If you can find a repair person, the part costs about $90."),
    "Indirect access + Threshold": ("The door looks open, but there is a hidden gate at the step itself.", ""),
    "Route + Interruption": ("A long path that breaks, and it is hard to get back on it.", ""),
    "Dependency + Exchange": ("Hidden work elsewhere, and a handover that drops things.", ""),
    "Shelter + Return": ("After a setback, they need a safe pause and a way back in.", ""),
    "Route + Shelter": ("A long path that only works with places to stop and regroup.", ""),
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
