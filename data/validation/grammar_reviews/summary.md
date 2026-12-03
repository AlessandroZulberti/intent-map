# Blueprint Grammar coding test

Judges: deepseek/deepseek-v4.1-flash, nvidia/nemotron-3.5-super-vl:free, openai/gpt-oss-120b. Three runs each, 120 real service reviews read by every judge. Majority = named in 2 of 3 runs.

## How often the grammar applied (majority of runs)

| Judge | applies | does not apply | deliberate obstacle | same conditions in all 3 runs |
|---|---|---|---|---|
| deepseek/deepseek-v4.1-flash | 55 | 61 | 4 | 70% |
| nvidia/nemotron-3.5-super-vl:free | 43 | 77 | 0 | 73% |
| openai/gpt-oss-120b | 54 | 66 | 0 | 100% |

## Conditions

| Condition | Needs named (deepseek-v4.1-flash / nemotron-3.5-super-vl:free / gpt-oss-120b) | Stable (deepseek-v4.1-flash / nemotron-3.5-super-vl:free / gpt-oss-120b) | Shared | Most often swapped with | Result |
|---|---|---|---|---|---|
| Indirect access | 7 / 16 / 27 | 36% / 43% / 100% | 16% | Exchange (9 of 31 needs) | unstable, not shared |
| Threshold | 18 / 19 / 20 | 48% / 48% / 100% | 26% | Exchange (8 of 31 needs) | unstable, not shared |
| Route | 1 / 0 / 0 | 0% / 0% / n/a | 0% | Indirect access (1 of 1 needs) | too rare to judge |
| Dependency | 18 / 10 / 12 | 64% / 29% / 100% | 32% | Indirect access (7 of 22 needs) | unstable, not shared |
| Exchange | 18 / 4 / 11 | 27% / 0% / 100% | 4% | Indirect access (9 of 27 needs) | unstable, not shared |
| Interruption | 7 / 3 / 1 | 15% / 11% / 100% | 11% | Indirect access (5 of 9 needs) | unstable, not shared, confused with Indirect access |
| Repeated effort | 1 / 4 / 6 | 14% / 40% / 100% | 0% | Dependency (3 of 8 needs) | unstable, not shared, confused with Dependency |
| Return | 0 / 0 / 0 | n/a / 0% / n/a | n/a |  | too rare to judge |
| Directed effort (provisional) | 1 / 2 / 0 | 0% / 17% / n/a | 0% | Indirect access (1 of 2 needs) | too rare to judge |
| Ambiguity (provisional) | 2 / 1 / 0 | 50% / 50% / n/a | 0% | Indirect access (1 of 3 needs) | too rare to judge |
| Shelter (provisional) | 0 / 0 / 0 | n/a / n/a / n/a | n/a |  | too rare to judge |
| Edge (provisional) | 0 / 0 / 0 | n/a / n/a / n/a | n/a |  | too rare to judge |

Stable: when a judge names the condition in any run, the share of needs where it names it in all three.
Shared: of the needs where any judge names it, the share where every judge does.
Criteria were set before the runs; see the top of grammar_compare.py.
