# The shop the assistants read: its name, a few words about it, and where a copy of its pages lives.
# Set in data/input/shop.json. For a real shop, save its pages first with pipeline/fetch_site.py.
import json, os
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT = os.path.join(ROOT_DIR, "data", "input")
def _load():
    p = os.path.join(INPUT, "shop.json")
    if not os.path.exists(p):
        raise SystemExit("Missing data/input/shop.json. See data/input/README.md.")
    s = json.load(open(p, encoding="utf-8"))
    for k in ("name", "description", "pages_folder", "url_prefix"):
        if not s.get(k):
            raise SystemExit("data/input/shop.json: %s is empty. See data/input/README.md." % k)
    return s
SHOP = _load()
NAME, ABOUT = SHOP["name"], SHOP["description"]
PAGES = os.path.normpath(os.path.join(ROOT_DIR, SHOP["pages_folder"]))
PREFIX = SHOP["url_prefix"] if SHOP["url_prefix"].endswith("/") else SHOP["url_prefix"] + "/"
SITE_ADDRESS = SHOP.get("site_address", "").rstrip("/")
START, END = SHOP.get("content_starts_at", ""), SHOP.get("content_ends_at", "")
def input_file(name):
    """An input in data/input/, or the older place in data/ while files move."""
    p = os.path.join(INPUT, name)
    return p if os.path.exists(p) else os.path.join(ROOT_DIR, "data", name)
