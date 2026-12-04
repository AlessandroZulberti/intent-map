# Blueprint Grammar coding test

Judges: deepseek/deepseek-v4.1-flash, nvidia/nemotron-3.5-super-vl:free, openai/gpt-oss-120b. Three runs each, 82 open Larkhob needs read by every judge. Majority = named in 2 of 3 runs.

## How often the grammar applied (majority of runs)

| Judge | applies | does not apply | deliberate obstacle | same conditions in all 3 runs |
|---|---|---|---|---|
| deepseek/deepseek-v4.1-flash | 80 | 2 | 0 | 84% |
| nvidia/nemotron-3.5-super-vl:free | 79 | 3 | 0 | 91% |
| openai/gpt-oss-120b | 56 | 26 | 0 | 55% |

## Conditions

| Condition | Needs named (deepseek-v4.1-flash / nemotron-3.5-super-vl:free / gpt-oss-120b) | Stable (deepseek-v4.1-flash / nemotron-3.5-super-vl:free / gpt-oss-120b) | Shared | Most often swapped with | Result |
|---|---|---|---|---|---|
| Indirect access | 1 / 0 / 6 | 0% / n/a / 20% | 0% | Edge (6 of 7 needs) | unstable, not shared, confused with Edge |
| Threshold | 1 / 1 / 4 | 0% / 100% / 14% | 0% | Edge (4 of 5 needs) | too rare to judge |
| Route | 0 / 0 / 0 | 0% / n/a / n/a | n/a |  | too rare to judge |
| Dependency | 0 / 0 / 2 | 0% / n/a / 25% | 0% | Edge (2 of 2 needs) | too rare to judge |
| Exchange | 1 / 0 / 2 | 0% / n/a / 25% | 0% | Edge (2 of 3 needs) | too rare to judge |
| Interruption | 3 / 1 / 0 | 75% / 100% / n/a | 0% | Edge (2 of 3 needs) | too rare to judge |
| Repeated effort | 0 / 0 / 0 | n/a / n/a / n/a | n/a |  | too rare to judge |
| Return | 0 / 0 / 0 | n/a / n/a / n/a | n/a |  | too rare to judge |
| Directed effort (provisional) | 0 / 0 / 0 | n/a / n/a / n/a | n/a |  | too rare to judge |
| Ambiguity (provisional) | 2 / 0 / 2 | 33% / n/a / 25% | 0% | Edge (4 of 4 needs) | too rare to judge |
| Shelter (provisional) | 0 / 0 / 0 | n/a / n/a / n/a | n/a |  | too rare to judge |
| Edge (provisional) | 72 / 77 / 45 | 83% / 91% / 46% | 51% | Indirect access (6 of 80 needs) | unstable |

Stable: when a judge names the condition in any run, the share of needs where it names it in all three.
Shared: of the needs where any judge names it, the share where every judge does.
Criteria were set before the runs; see the top of grammar_compare.py.
