# Agent shopper against human labels

An AI assistant answers each need from Larkhob's published pages only. Majority of runs per condition. Unsupported: the assistant quoted something no page it opened says.

## Against AZ

| Condition | Runs | Needs | Agreement | Kappa | Gap recall | False gaps | Unsupported | Not sold |
|---|---|---|---|---|---|---|---|---|
| data_deepseekv41flash | 3 | 40 | 18% | -0.02 | 88% (7 of 8) | 88% (28 of 32) | 0 | 7 |
| text_deepseekv41flash | 3 | 40 | 20% | 0.02 | 88% (7 of 8) | 88% (28 of 32) | 0 | 11 |

## Against AZ r2

| Condition | Runs | Needs | Agreement | Kappa | Gap recall | False gaps | Unsupported | Not sold |
|---|---|---|---|---|---|---|---|---|
| data_deepseekv41flash | 3 | 40 | 28% | 0.02 | 93% (13 of 14) | 85% (22 of 26) | 0 | 7 |
| text_deepseekv41flash | 3 | 40 | 30% | 0.06 | 93% (13 of 14) | 85% (22 of 26) | 0 | 11 |
