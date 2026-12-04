# Judges against human labels, 40 held-out needs

Each judge on its majority of runs (a tie takes the more cautious verdict). Pass marks from eval_judge.py, set before the runs: gap recall at least 80%, false gaps at most 20%, kappa at least 0.50.

## Against AZ (40 needs)

| Judge | Runs | Agreement | Kappa | Gap recall | False gaps | Same step | Result |
|---|---|---|---|---|---|---|---|
| deepseek41flash | 3 | 52% | 0.19 | 88% (7 of 8) | 47% (15 of 32) | 13 of 27 | fail |
| gptoss120b | 3 | 60% | 0.17 | 75% (6 of 8) | 31% (10 of 32) | 12 of 26 | fail |
| nemotron | 2 | 42% | 0.05 | 75% (6 of 8) | 53% (17 of 32) | 10 of 21 | fail |
