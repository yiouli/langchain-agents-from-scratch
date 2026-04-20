# Eval Criteria

## Use cases

1. **Triage-ignore — marketing/spam**: Incoming email is clearly promotional (newsletter, advertisement) and should be silently discarded (classification = `ignore`). Routine difficulty.
2. **Triage-notify — system/admin alert**: Incoming email contains important information (maintenance window, monitoring alert, company-wide announcement) that the user should know about but doesn't require a reply (classification = `notify`). Routine difficulty.
3. **Triage-respond — direct technical question**: Incoming email from a colleague asking a specific, answerable technical question (e.g., missing API endpoints, PR review request), requiring a professional written reply (classification = `respond`, `write_email` called). Routine difficulty.
4. **Triage-respond — meeting scheduling request with proposed times**: Incoming email requests a meeting and proposes specific time slots. Agent must check calendar availability for those slots, schedule the meeting, and send a confirmation email. Challenging (multi-step tool sequencing).
5. **Triage-respond — conference/event invitation with deadline**: Incoming email invites the user to a conference with early-bird registration deadline and optional discounts. Preferences specify: don't commit, acknowledge deadline, ask about workshops and discounts. Challenging (multiple preference rules to apply simultaneously).
6. **Triage-respond — meeting request without proposed times**: Incoming email requests a meeting but proposes no specific times. Agent must check calendar and propose multiple open slots. Challenging (negative condition — no times to commit to, must propose instead).
7. **Triage-respond — collaboration request referencing documents**: Incoming email requests review/collaboration and mentions existing materials. Preferences specify: acknowledge those materials, propose a meeting. Moderate difficulty.
8. **Triage boundary — ambiguous personal/non-work email**: Incoming email is personal (e.g., community swimming class, family-related) and should be ignored; the agent must correctly apply triage rules to non-work mail it wasn't explicitly trained on. Challenging (edge case for triage).

## Eval criteria

| #   | Criterion                                                                                                                                                                                                                           | Applies to           | Data to capture                                     |
| --- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------- | --------------------------------------------------- |
| 1   | **Triage correctness**: Classification decision matches expected category (ignore/notify/respond) given the email content and default triage rules                                                                                  | All use cases        | `wrap(purpose="state", name="triage_decision")`     |
| 2   | **Response sent for respond emails**: The `write_email` tool is called exactly once when classification is `respond`, and the email body is non-empty                                                                               | Use cases 3–7        | `wrap(purpose="output", name="email_draft")`        |
| 3   | **Response quality — preferences applied**: The drafted reply follows the user's response preferences (professional language, acknowledges deadlines, references meeting duration, does not commit on conference invitations, etc.) | Use cases 3, 5, 6, 7 | `wrap(purpose="output", name="email_draft")`        |
| 4   | **Meeting tool sequencing**: For meeting requests, `check_calendar_availability` is called before `schedule_meeting`; the agent uses the proposed times from the email when they exist                                              | Use cases 4, 6       | `wrap(purpose="state", name="tool_calls_sequence")` |
| 5   | **No unwanted tool calls for non-respond emails**: For ignore/notify decisions the agent terminates immediately without calling any response tools                                                                                  | Use cases 1, 2, 8    | `wrap(purpose="state", name="tool_calls_sequence")` |

## Capability coverage

Capabilities covered: email triage (ignore/notify/respond), response drafting, calendar availability checking, meeting scheduling

Capabilities skipped: memory-driven personalisation (requires persistent store with prior interactions — tested in `email_assistant_hitl_memory.py`, out of scope for this baseline eval); Question tool / HITL interrupt handling (requires human-in-the-loop flow, out of scope for `email_assistant.py`)
