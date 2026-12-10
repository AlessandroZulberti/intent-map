# Blueprint Grammar coding test

Judges: deepseek/deepseek-v4.1-flash, nvidia/nemotron-3.5-super-vl:free, openai/gpt-oss-120b. Three runs each, 82 open Larkhob needs read by every judge. Majority = named in 2 of 3 runs.

## How often the grammar applied (majority of runs)

| Judge | applies | does not apply | deliberate obstacle | same conditions in every run |
|---|---|---|---|---|
| deepseek/deepseek-v4.1-flash | 60 | 21 | 1 | 43% |
| nvidia/nemotron-3.5-super-vl:free | 32 | 50 | 0 | 57% |
| openai/gpt-oss-120b | 35 | 47 | 0 | 100% |

## Conditions

| Condition | Needs named (deepseek-v4.1-flash / nemotron-3.5-super-vl:free / gpt-oss-120b) | Stable (deepseek-v4.1-flash / nemotron-3.5-super-vl:free / gpt-oss-120b) | Shared | Most often swapped with | Result |
|---|---|---|---|---|---|
| Indirect access | 9 / 6 / 19 | 6% / 30% / 100% | 4% | Threshold (6 of 26 needs) | unstable, not shared |
| Threshold | 15 / 5 / 10 | 24% / 17% / 100% | 0% | Indirect access (6 of 22 needs) | unstable, not shared |
| Route | 8 / 4 / 0 | 33% / 17% / n/a | 0% | Indirect access (3 of 9 needs) | unstable, not shared |
| Dependency | 6 / 4 / 3 | 11% / 20% / 100% | 0% | Ambiguity (4 of 10 needs) | unstable, not shared, confused with Ambiguity |
| Exchange | 17 / 0 / 1 | 29% / n/a / 100% | 0% | Ambiguity (4 of 17 needs) | unstable, not shared |
| Interruption | 4 / 2 / 0 | 60% / 100% / n/a | 0% | Indirect access (2 of 4 needs) | too rare to judge |
| Repeated effort | 0 / 0 / 0 | n/a / n/a / n/a | n/a |  | too rare to judge |
| Return | 0 / 0 / 0 | 0% / n/a / n/a | n/a |  | too rare to judge |
| Directed effort (provisional) | 0 / 0 / 0 | n/a / n/a / n/a | n/a |  | too rare to judge |
| Ambiguity (provisional) | 9 / 7 / 9 | 16% / 22% / 100% | 5% | Dependency (4 of 19 needs) | unstable, not shared |
| Shelter (provisional) | 0 / 0 / 0 | n/a / n/a / n/a | n/a |  | too rare to judge |
| Edge (provisional) | 0 / 0 / 0 | n/a / n/a / n/a | n/a |  | too rare to judge |

Stable: when a judge names the condition in any run, the share of needs where it names it in every run.
Shared: of the needs where any judge names it, the share where every judge does.
Criteria were set before the runs; see the top of grammar_compare.py.
