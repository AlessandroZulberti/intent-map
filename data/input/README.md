# Using real data

Every room in the lab reads only the files in this folder. To run the lab on a real shop, replace them and run the commands below. Nothing else needs editing.

Larkhob, the shop in these files, is invented. Check what is still invented at any time:

    python3 pipeline/check_inputs.py

## 1. The files

| File | What it holds | Replace with |
|---|---|---|
| `shop.json` | The shop's name, a few words about it, and where a saved copy of its pages lives | Your shop's name and address (see step 2) |
| `steps.csv` | The journey: one row per step, in order (stage, step, description, step_type, question) | Your journey steps. Keep the columns. |
| `needs.csv` | Customer questions: one row per question, with plain-word codes | Real questions (see step 3) |
| `categories.csv` | Product categories (code, category, covers) | Your categories |
| `need_states.json` | Segments, personas, situations (why they are shopping now), competitors, and the tasks each persona shops for | Your segments and research-based personas |
| `economics.json` | Visits, conversion, order values, share of visits with the listed needs, cost of a fix and upkeep, support contact cost, all as ranges. How far to trust each gap is measured, not set here. | Your analytics, order data, contact costs and the team's estimates. After `roi.py` runs, check the printed share of revenue at stake: if it is more than a small share of revenue, a range is too generous. |
| `signals.json` | Worked cases for the search and support logs room | Your own signals from search, contacts and analytics |

Codes allowed in `needs.csv`:

- **stage:** pre, during, post
- **shopper_type:** Product-focused, Browser, Researcher, Bargain hunter, One-time shopper, Owner
- **ai_conversation:** Search query, Funneling, Exploring, Chiseling, Expanding, Pinpointing
- **price_tier:** Mass, Premium, Luxury
- **agent_role:** Agent can act, Agent helps research, Shopper keeps it
- **answer_lives:** With the brand, Both, Outside the brand
- **access:** Digital, Product, Service and place, Not about access
- **source:** where the question came from, for example `search log`, `support email`, `forum: name`. Write `invented` only for made-up rows.
- **fixed_verdict, fixed_step, fixed_note, fixed_missing_step:** optional. Your own answer where you overrule the judge.
- **judge_check:** optional. Number 1 to 10 to put the need in the "Check the judge" exercise.

## 2. Save the shop's pages

The assistants read a saved copy, so every run sees the same pages.

    python3 pipeline/fetch_site.py https://www.your-shop.co.uk pages.txt

`pages.txt` lists one path per line. Then in `shop.json` set `pages_folder` to `data/input/site`, `url_prefix` to `/`, `site_address` to your address, and the start and end of the main content (for example `<main` and `</main>`).

## 3. Real questions

Take them from site search, contact forms, chat, reviews or public forums. Reword them so no person or brand is named, and keep the source. A worked example: `data/examples/needs_from_forums.csv` (65 questions from UK forums). Try a file before using it:

    python3 pipeline/check_inputs.py --needs data/examples/needs_from_forums.csv

The checker lists any persona task or signal that still points at an old question. Relink it in `need_states.json` (`task_needs`) or `signals.json` (`map.need`), or leave it empty.

## 4. Run

From the `intent-map` folder, with Ollama running and `OPENROUTER_API_KEY` set. Costs are printed after each paid step.

    python3 pipeline/check_inputs.py
    python3 pipeline/build_map.py                          # the judge places every need on a step
    python3 pipeline/agent_shopper.py --all --limit 10     # costed sample first
    python3 pipeline/agent_shopper.py --all                # then every need
    python3 pipeline/agent_shopper.py --score
    python3 pipeline/synthetic_shopper.py                  # simulated shoppers, run 1
    python3 pipeline/synthetic_shopper.py --run 2
    python3 pipeline/synthetic_shopper.py --score
    python3 pipeline/grammar_test.py --gv 3 --model openai/gpt-oss-120b --run 1      # repeat for each judge, runs 1 and 2
    python3 pipeline/grammar_compare.py && python3 pipeline/grammar_on_map.py
    python3 pipeline/roi.py
    python3 page/build_page.py data/map.json data/twin.json
    cd .. && python3 lab/rooms/build.py

Results from an older set of questions are ignored: a room with no result for the current questions says "not tested yet".

## 5. Test the judge against people

The judge's results count as tested only after a person labels a sample. For new data, draw a new sample, label it in the browser, run the judge on it and score:

    python3 pipeline/make_holdout_sheet.py --sample 40     # writes pipeline/holdout_sheet.html; old labels are moved, not deleted
    python3 pipeline/build_map.py --only-holdout --run 1 --out ../data/validation/holdout_myjudge_run1.json
    python3 pipeline/score_holdout.py

Put the labels you download from the sheet in `data/validation/holdout_human/` before scoring. Until then the pages say "not tested yet".
