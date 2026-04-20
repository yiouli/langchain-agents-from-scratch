# Evaluator Mapping

## Built-in evaluators used

None — the email assistant's criteria are either deterministic program checks or semantic
quality judgments. Built-in LLM-as-judge evaluators (Factuality, ClosedQA) require a
reference answer (`expected_output`) which isn't meaningful for agent tool-call sequences
or free-form email drafts without a single correct answer.

## Agent evaluators

| Evaluator name                            | Criterion it covers                                  | Applies to                     | Source file            |
| ----------------------------------------- | ---------------------------------------------------- | ------------------------------ | ---------------------- |
| `pixie_qa/evaluators.py:response_quality` | Response quality — preferences applied (criterion 3) | Use cases 3–7 (respond emails) | pixie_qa/evaluators.py |

## Manual custom evaluators (mechanical checks)

| Evaluator name                                   | Criterion it covers                                                       | Applies to                                                       | Source file            |
| ------------------------------------------------ | ------------------------------------------------------------------------- | ---------------------------------------------------------------- | ---------------------- |
| `pixie_qa/evaluators.py:triage_correctness`      | Triage correctness (criterion 1) — exact match of state wrap vs. expected | All entries with `expected_classification` in eval_metadata      | pixie_qa/evaluators.py |
| `pixie_qa/evaluators.py:response_sent_check`     | Response sent for respond emails (criterion 2)                            | All entries                                                      | pixie_qa/evaluators.py |
| `pixie_qa/evaluators.py:meeting_tool_sequencing` | Meeting tool sequencing (criterion 4)                                     | Entries with `requires_meeting_scheduling=true` in eval_metadata | pixie_qa/evaluators.py |

## Applicability summary

- **Dataset-level defaults** (apply to all entries): `pixie_qa/evaluators.py:triage_correctness`, `pixie_qa/evaluators.py:response_sent_check`
- **Item-specific — respond emails only**: `pixie_qa/evaluators.py:response_quality`
- **Item-specific — meeting requests only**: `pixie_qa/evaluators.py:meeting_tool_sequencing`

## Rationale

- `triage_correctness`: Purely mechanical — compares a string state value against `eval_metadata.expected_classification`. No judgment required.
- `response_sent_check`: Purely mechanical — checks presence/absence of a state wrap by name. No judgment required.
- `meeting_tool_sequencing`: Purely mechanical — checks index ordering in a list. No judgment required.
- `response_quality`: Semantic — requires reading the email draft and judging whether multiple specific preference rules were applied. Not reducible to a program check.
- Criterion 5 (no unwanted tool calls for non-respond emails) is covered by `response_sent_check`, which validates both directions (draft absent for ignore/notify AND draft present for respond).
