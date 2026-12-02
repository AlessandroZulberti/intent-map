"""Build a set of real service experiences for the Blueprint Grammar test.

Downloads the Home and Kitchen 5-core review file of the Amazon review data (McAuley Lab, UCSD, 2014 release,
about 550,000 reviews, roughly 170 MB), streams it without loading it into memory, and keeps 1 and 2 star
reviews that describe a service experience: returns, refunds, warranty, repair, replacement, customer service,
delivery. Brand names are masked. 120 reviews are sampled, spread across Larkhob's four product groups and
everything else, with a fixed seed so the set can be rebuilt exactly.

Run once from the repo folder:  python3 pipeline/fetch_reviews.py
Writes pipeline/reviews/review_set.json (review text, not committed) and
data/validation/grammar_reviews/review_ids.json (ids only, committed, so the set can be rebuilt).

Cite if you use the data: McAuley, Targett, Shi and van den Hengel, SIGIR 2015; He and McAuley, WWW 2016.
The source page states no licence: treat it as research use only, and do not publish the review text.
"""
import ast
import gzip
import json
import os
import random
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAWDIR = os.path.join(HERE, "reviews")
RAW = os.path.join(RAWDIR, "reviews_Home_and_Kitchen_5.json.gz")
OUT = os.path.join(RAWDIR, "review_set.json")
IDS = os.path.join(ROOT, "data", "validation", "grammar_reviews", "review_ids.json")
PER_GROUP = 24
SEED = 7
URLS = [
    "https://mcauleylab.ucsd.edu/public_datasets/data/amazon/productGraph/categoryFiles/reviews_Home_and_Kitchen_5.json.gz",
    "https://datarepo.eng.ucsd.edu/mcauley_group/data/amazon/productGraph/categoryFiles/reviews_Home_and_Kitchen_5.json.gz",
    "http://snap.stanford.edu/data/amazon/productGraph/categoryFiles/reviews_Home_and_Kitchen_5.json.gz",
]
# Larkhob's groups, as in intent-map-ollama/real/fetch_real.py, plus O for everything else in Home and Kitchen.
GROUPS = [
    ("T", r"\b(coffee|espresso|grinder|kettle|tea|french press|frother|latte|cappuccino)\b"),
    ("A", r"\b(toaster|blender|food processor|stand mixer|hand mixer|mixer|juicer|air fryer|slow cooker|rice cooker|waffle)\b"),
    ("C", r"\b(pans?|skillet|pots?|saucepan|wok|dutch oven|casserole|cookware|frying|griddle|stockpot|bakeware)\b"),
    ("K", r"\b(knife|knives|utensils?|cutting board|storage|containers?|towels?|bedding|vacuum)\b"),
]
# A service experience, not only a product fault: the customer dealt with returns, support, warranty or delivery.
STRONG = r"(customer service|customer support|warranty|refund|sent (it|them) back|send (it|them) back|returned (it|them)|" \
         r"replacement|repair|exchange|the manufacturer|their support|called (them|the)|emailed|on hold|return label|rma)"
WEAK = r"\b(return(ed|ing)?|ship(ped|ping)|deliver(y|ed)|contact(ed)?|support|replace(d)?|seller|guarantee)\b"
BRANDS = ["all-clad", "le creuset", "cuisinart", "kitchenaid", "breville", "nespresso", "keurig", "ninja", "vitamix",
          "lodge", "t-fal", "tefal", "calphalon", "instant pot", "hamilton beach", "oster", "de'?longhi", "krups",
          "bodum", "smeg", "oxo", "farberware", "rachael ray", "circulon", "anolon", "scanpan", "staub", "zwilling",
          "henckels", "mauviel", "de buyer", "nutribullet", "magic bullet", "black ?& ?decker", "sunbeam", "mr\\.? coffee",
          "bunn", "chemex", "hario", "baratza", "capresso", "gaggia", "saeco", "jura", "philips", "braun", "dash",
          "presto", "rival", "crock-?pot", "amazon", "prime", "dyson", "shark", "hoover", "bissell", "eureka", "rubbermaid",
          "pyrex", "corelle", "corningware", "wusthof", "victorinox", "global", "shun", "j\\.? ?a\\.? henckels"]
BRAND_RE = re.compile(r"\b(" + "|".join(BRANDS) + r")\b", re.I)


def download():
    if os.path.exists(RAW) and os.path.getsize(RAW) > 10_000_000:
        return
    os.makedirs(RAWDIR, exist_ok=True)
    for u in URLS:
        try:
            print("Downloading", u, "(about 170 MB, a few minutes)")
            urllib.request.urlretrieve(u, RAW)
            if os.path.getsize(RAW) > 10_000_000:
                return
        except Exception as e:
            print("  failed:", e)
    sys.exit("Could not download. Open https://jmcauley.ucsd.edu/data/amazon/ , download the Home and Kitchen "
             "5-core reviews file and save it as\n  " + RAW)


def clean(t):
    t = re.sub(r"\s+", " ", t).strip()
    return BRAND_RE.sub("the brand", t)


def main():
    download()
    rows, n = [], 0
    with gzip.open(RAW, "rt", encoding="utf-8", errors="ignore") as f:
        for line in f:
            n += 1
            try:
                d = json.loads(line)
            except Exception:
                try:
                    d = ast.literal_eval(line)
                except Exception:
                    continue
            if float(d.get("overall", 5)) > 2:
                continue
            t = d.get("reviewText", "")
            if not (250 <= len(t) <= 1500) or "http" in t:
                continue
            if not re.search(STRONG, t, re.I) or len(set(m.lower() for m in re.findall(WEAK, t, re.I))) < 1:
                continue
            group = next((g for g, p in GROUPS if re.search(p, t, re.I)), "O")
            rows.append({"id": "%s|%s|%s" % (d.get("reviewerID", ""), d.get("asin", ""), d.get("unixReviewTime", "")),
                         "t": clean(t), "summary": clean(d.get("summary", "")), "stars": int(float(d["overall"])),
                         "group": group})
            if n % 100000 == 0:
                print("  read %d reviews, kept %d" % (n, len(rows)))
    print("Read %d reviews. %d are 1 or 2 stars and describe a service experience." % (n, len(rows)))
    rng = random.Random(SEED)
    sample = []
    for g in [g for g, _ in GROUPS] + ["O"]:
        pool = sorted((r for r in rows if r["group"] == g), key=lambda r: r["id"])
        rng.shuffle(pool)
        sample += pool[:PER_GROUP]
        print("  %s: %d available, %d sampled" % (g, len(pool), min(PER_GROUP, len(pool))))
    json.dump(sample, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.makedirs(os.path.dirname(IDS), exist_ok=True)
    json.dump({"source": os.path.basename(RAW), "seed": SEED, "per_group": PER_GROUP,
               "ids": [r["id"] for r in sample]}, open(IDS, "w"), indent=1)
    print("Wrote %s with %d reviews (not committed) and the id list to %s.\n"
          "Next: python3 pipeline/grammar_test.py --set reviews --model openai/gpt-oss-120b --run 1"
          % (os.path.relpath(OUT, ROOT), len(sample), os.path.relpath(IDS, ROOT)))


if __name__ == "__main__":
    main()
