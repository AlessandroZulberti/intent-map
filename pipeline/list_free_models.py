"""List OpenRouter's free models that support structured outputs (needed by the judge).

Usage: python3 pipeline/list_free_models.py          # free models
       python3 pipeline/list_free_models.py --paid   # paid models, with the cost of one 40-need holdout run
No key needed. The list changes often, so run it on the day you test.
"""
import json
import sys
import urllib.request

with urllib.request.urlopen("https://openrouter.ai/api/v1/models", timeout=60) as r:
    models = json.load(r)["data"]
ok = [m for m in models if "structured_outputs" in m.get("supported_parameters", [])]
if "--paid" in sys.argv:
    paid = [m for m in ok if not m["id"].endswith(":free") and float(m["pricing"].get("prompt") or 0) > 0]
    # one holdout run: about 40 calls of roughly 3,000 tokens in and 400 out
    cost = lambda m: 40 * (3000 * float(m["pricing"]["prompt"]) + 400 * float(m["pricing"]["completion"]))
    paid.sort(key=cost)
    print("%d paid models with structured outputs, cheapest first\n" % len(paid))
    print("%-55s %s" % ("model id", "approx. cost of one holdout run"))
    for m in paid:
        print("%-55s $%.3f" % (m["id"], cost(m)))
    sys.exit()
free = [m for m in ok if m["id"].endswith(":free")]
free.sort(key=lambda m: -m.get("context_length", 0))
print("%d free models with structured outputs\n" % len(free))
for m in free:
    print("%-55s %s" % (m["id"], (m.get("name") or "")[:50]))
print("\nPrefer the largest general model you recognise (look for a size such as 70B or 120B in the name).")
print("Avoid tiny models (1B to 8B): they will be no better than gemma3:4b.")
