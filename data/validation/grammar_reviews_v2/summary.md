# Blueprint Grammar coding test

Judges: deepseek/deepseek-v4.1-flash, nvidia/nemotron-3.5-super-vl:free, openai/gpt-oss-120b. Three runs each, 120 real service reviews read by every judge. Majority = named in 2 of 3 runs.

## How often the grammar applied (majority of runs)

| Judge | applies | does not apply | deliberate obstacle | same conditions in all 3 runs |
|---|---|---|---|---|
| deepseek/deepseek-v4.1-flash | 60 | 54 | 6 | 73% |
| nvidia/nemotron-3.5-super-vl:free | 56 | 64 | 0 | 75% |
| openai/gpt-oss-120b | 56 | 64 | 0 | 73% |

## Conditions

| Condition | Needs named (deepseek-v4.1-flash / nemotron-3.5-super-vl:free / gpt-oss-120b) | Stable (deepseek-v4.1-flash / nemotron-3.5-super-vl:free / gpt-oss-120b) | Shared | Most often swapped with | Result |
|---|---|---|---|---|---|
| Indirect access | 6 / 11 / 21 | 50% / 64% / 62% | 17% | Edge (9 of 23 needs) | unstable, not shared, confused with Edge |
| Threshold | 11 / 14 / 14 | 64% / 56% / 45% | 18% | Edge (5 of 22 needs) | unstable, not shared |
| Route | 1 / 0 / 0 | 100% / 0% / n/a | 0% | Indirect access (1 of 1 needs) | too rare to judge |
| Dependency | 14 / 7 / 9 | 56% / 44% / 45% | 29% | Indirect access (4 of 17 needs) | unstable, not shared |
| Exchange | 12 / 1 / 6 | 35% / 14% / 11% | 6% | Indirect access (4 of 16 needs) | unstable, not shared |
| Interruption | 2 / 3 / 2 | 33% / 100% / 67% | 0% | Indirect access (2 of 5 needs) | too rare to judge |
| Repeated effort | 3 / 4 / 2 | 0% / 25% / 17% | 17% | Indirect access (1 of 6 needs) | too rare to judge |
| Return | 0 / 0 / 0 | n/a / 0% / 0% | n/a |  | too rare to judge |
| Directed effort (provisional) | 0 / 0 / 0 | 0% / 0% / n/a | n/a |  | too rare to judge |
| Ambiguity (provisional) | 0 / 0 / 0 | 0% / 0% / n/a | n/a |  | too rare to judge |
| Shelter (provisional) | 0 / 0 / 0 | n/a / n/a / n/a | n/a |  | too rare to judge |
| Edge (provisional) | 26 / 30 / 17 | 61% / 51% / 50% | 31% | Indirect access (9 of 36 needs) | unstable, not shared |

Stable: when a judge names the condition in any run, the share of needs where it names it in all three.
Shared: of the needs where any judge names it, the share where every judge does.
Criteria were set before the runs; see the top of grammar_compare.py.
