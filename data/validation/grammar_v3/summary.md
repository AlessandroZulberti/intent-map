# Blueprint Grammar coding test

Judges: deepseek/deepseek-v4.1-flash, nvidia/nemotron-3.5-super-vl:free, openai/gpt-oss-120b. Two runs each, 84 open Larkhob needs read by every judge. Majority = named in 2 of 2 runs.

## How often the grammar applied (majority of runs)

| Judge | applies | does not apply | deliberate obstacle | same conditions in every run |
|---|---|---|---|---|
| deepseek/deepseek-v4.1-flash | 31 | 53 | 0 | 73% |
| nvidia/nemotron-3.5-super-vl:free | 31 | 53 | 0 | 75% |
| openai/gpt-oss-120b | 35 | 49 | 0 | 94% |

## Conditions

| Condition | Needs named (deepseek-v4.1-flash / nemotron-3.5-super-vl:free / gpt-oss-120b) | Stable (deepseek-v4.1-flash / nemotron-3.5-super-vl:free / gpt-oss-120b) | Shared | Most often swapped with | Result |
|---|---|---|---|---|---|
| Indirect access | 6 / 10 / 17 | 55% / 53% / 94% | 10% | Route (1 of 21 needs) | unstable, not shared |
| Threshold | 5 / 3 / 5 | 62% / 33% / 100% | 0% | Edge (1 of 10 needs) | unstable, not shared |
| Route | 0 / 1 / 1 | 0% / 50% / 100% | 0% | Indirect access (1 of 2 needs) | too rare to judge |
| Dependency | 0 / 0 / 0 | n/a / 0% / 0% | n/a |  | too rare to judge |
| Exchange | 0 / 0 / 0 | n/a / 0% / 0% | n/a |  | too rare to judge |
| Interruption | 1 / 1 / 0 | 50% / 50% / n/a | 0% | Return (1 of 1 needs) | too rare to judge |
| Repeated effort | 0 / 0 / 0 | 0% / n/a / n/a | n/a |  | too rare to judge |
| Return | 0 / 0 / 1 | n/a / n/a / 100% | 0% | Interruption (1 of 1 needs) | too rare to judge |
| Directed effort (provisional) | 0 / 0 / 0 | 0% / 0% / n/a | n/a |  | too rare to judge |
| Ambiguity (provisional) | 1 / 2 / 1 | 17% / 22% / 50% | 0% | Indirect access (1 of 4 needs) | too rare to judge |
| Shelter (provisional) | 0 / 0 / 0 | n/a / n/a / n/a | n/a |  | too rare to judge |
| Edge (provisional) | 10 / 5 / 11 | 48% / 56% / 85% | 0% | Indirect access (1 of 19 needs) | unstable, not shared |

Stable: when a judge names the condition in any run, the share of needs where it names it in every run.
Shared: of the needs where any judge names it, the share where every judge does.
Criteria were set before the runs; see the top of grammar_compare.py.
