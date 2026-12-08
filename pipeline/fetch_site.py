"""Save a copy of a real shop's pages, so the agent shopper and synthetic shoppers can read them.

Usage (from the intent-map folder):
  python3 pipeline/fetch_site.py https://www.example-shop.co.uk pages.txt

pages.txt lists one page path per line, for example:
  /
  /cookware/
  /help/returns/
Each page is saved as data/input/site/<path>/index.html. Links between saved pages keep working.
Then set data/input/shop.json:  "pages_folder": "data/input/site",  "url_prefix": "/",
"site_address": "https://www.example-shop.co.uk", and the start and end of the main content
(for example "<main" and "</main>"). Only save pages you are allowed to: the script obeys robots.txt
and waits two seconds between pages.
"""
import os, sys, time, urllib.parse, urllib.request, urllib.robotparser

if len(sys.argv) != 3:
    sys.exit(__doc__)
site, listfile = sys.argv[1].rstrip("/"), sys.argv[2]
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "input", "site")
rp = urllib.robotparser.RobotFileParser(site + "/robots.txt")
try:
    rp.read()
except Exception:
    sys.exit("Could not read %s/robots.txt; check the address." % site)
paths = [l.strip() for l in open(listfile, encoding="utf-8") if l.strip() and not l.startswith("#")]
for p in paths:
    url = site + (p if p.startswith("/") else "/" + p)
    if not rp.can_fetch("*", url):
        print("skipped (robots.txt says no):", p); continue
    req = urllib.request.Request(url, headers={"User-Agent": "intent-map research (one copy per page)"})
    try:
        html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    except Exception as e:
        print("failed:", p, e); continue
    html = html.replace('href="' + site + "/", 'href="/')          # links to the same site become paths
    d = os.path.join(out, urllib.parse.urlparse(url).path.strip("/"))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(html)
    print("saved:", p)
    time.sleep(2)
print("Pages are in data/input/site. Now set data/input/shop.json (see the top of this file).")
