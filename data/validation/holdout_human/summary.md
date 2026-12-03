# Judges against human labels, 40 held-out needs

Each judge on its majority of runs (a tie takes the more cautious verdict). Pass marks from eval_judge.py, set before the runs: gap recall at least 80%, false gaps at most 20%, kappa at least 0.50.

## Against AZ (38 needs)

| Judge | Runs | Agreement | Kappa | Gap recall | False gaps | Same step | Result |
|---|---|---|---|---|---|---|---|
| deepseek41flash | 3 | 53% | 0.14 | 80% (4 of 5) | 48% (16 of 33) | 11 of 26 | fail |
| gptoss120b | 3 | 63% | 0.12 | 60% (3 of 5) | 33% (11 of 33) | 12 of 26 | fail |
| nemotron | 2 | 45% | 0.02 | 60% (3 of 5) | 55% (18 of 33) | 11 of 21 | fail |
