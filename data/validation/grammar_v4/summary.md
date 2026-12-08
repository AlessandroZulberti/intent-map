# Blueprint Grammar coding test

Judges: deepseek/deepseek-v4.1-flash, nvidia/nemotron-3.5-super-vl:free, openai/gpt-oss-120b. Two runs each, 84 open Larkhob needs read by every judge. Majority = named in 2 of 2 runs.

## How often the grammar applied (majority of runs)

| Judge | applies | does not apply | deliberate obstacle | same conditions in every run |
|---|---|---|---|---|
| deepseek/deepseek-v4.1-flash | 84 | 0 | 0 | 90% |
| nvidia/nemotron-3.5-super-vl:free | 78 | 6 | 0 | 90% |
| openai/gpt-oss-120b | 68 | 16 | 0 | 98% |

## Conditions

| Condition | Needs named (deepseek-v4.1-flash / nemotron-3.5-super-vl:free / gpt-oss-120b) | Stable (deepseek-v4.1-flash / nemotron-3.5-super-vl:free / gpt-oss-120b) | Shared | Most often swapped with | Result |
|---|---|---|---|---|---|
| Indirect access | 0 / 0 / 1 | 0% / n/a / 50% | 0% |  | too rare to judge |
| Threshold | 1 / 0 / 2 | 100% / n/a / 100% | 0% |  | too rare to judge |
| Route | 0 / 0 / 0 | 0% / n/a / n/a | n/a |  | too rare to judge |
| Dependency | 0 / 0 / 0 | n/a / n/a / n/a | n/a |  | too rare to judge |
| Exchange | 0 / 0 / 0 | n/a / n/a / n/a | n/a |  | too rare to judge |
| Interruption | 1 / 0 / 0 | 50% / 0% / n/a | 0% |  | too rare to judge |
| Repeated effort | 0 / 0 / 0 | n/a / n/a / n/a | n/a |  | too rare to judge |
| Return | 0 / 0 / 0 | n/a / n/a / n/a | n/a |  | too rare to judge |
| Directed effort (provisional) | 0 / 0 / 0 | n/a / n/a / n/a | n/a |  | too rare to judge |
| Ambiguity (provisional) | 0 / 0 / 1 | n/a / n/a / 100% | 0% |  | too rare to judge |
| Shelter (provisional) | 0 / 0 / 0 | n/a / n/a / n/a | n/a |  | too rare to judge |
| Edge (provisional) | 18 / 5 / 12 | 82% / 50% / 92% | 13% |  | unstable, not shared |

Stable: when a judge names the condition in any run, the share of needs where it names it in every run.
Shared: of the needs where any judge names it, the share where every judge does.
Criteria were set before the runs; see the top of grammar_compare.py.
