# Project Analysis

## What this software does

The email assistant is an AI-powered email management agent built with LangGraph. It reads incoming emails, classifies them into one of three categories (ignore, notify, or respond), and for emails requiring a response it autonomously drafts professional replies and schedules calendar meetings. The assistant understands the user's background, response preferences, and calendar preferences — applying them when composing replies. More advanced versions add human-in-the-loop review of draft emails and persistent memory that learns from user corrections over time.

## Target users and value proposition

Target users are busy executives or knowledge workers who receive high volumes of email and want an AI assistant to handle routine correspondence. The value proposition is that the agent triages noise (marketing, company-wide announcements) away from actionable items, drafts professional context-aware responses, and schedules meetings — saving the user the cognitive load of handling each email individually. Unlike a simple rules-based filter, the agent uses LLM reasoning to understand intent and draft contextually appropriate replies.

## Capability inventory

1. **Email triage**: Classifies incoming email as `ignore`, `notify`, or `respond` using LLM reasoning and configurable triage rules.
2. **Response drafting**: For `respond` emails, drafts a professional email reply using `write_email`, incorporating user background and response preferences.
3. **Calendar availability checking**: Before scheduling meetings, calls `check_calendar_availability` to find open slots on a given day.
4. **Meeting scheduling**: Schedules calendar meetings using `schedule_meeting` when an email contains a meeting request.
5. **User question handling**: Recognises when the email asks a direct question the agent cannot answer without user input and uses the `Question` tool (HITL versions only).
6. **Memory-driven personalisation**: Stores and retrieves triage, response, and calendar preferences in a persistent store; updates them from user corrections (HITL+memory versions).

## Realistic input characteristics

Inputs are Python dicts with four fields: `author` (name+email string), `to` (name+email string), `subject` (short string, typically 5–15 words), and `email_thread` (plain-text body, typically 50–300 words). The variety of real emails spans:

- Technical questions with specific code/API references (2–4 bullet points of specifics)
- Meeting requests with proposed time slots (specific days, durations 30–90 min)
- Conference/event invitations with deadlines and discount offers
- System alerts and admin notifications (automated, no reply needed)
- Collaboration requests referencing attached documents
- Spam and marketing emails (newsletters, promotions)
- Personal non-work emails (family activities, community organisations)

The key complexity is that the agent must correctly distinguish subtle cases — e.g. a system-admin alert vs. a question from a colleague, or a generic newsletter vs. a direct invitation requiring a response.

## Hard problems and failure modes

1. **Triage boundary errors on ambiguous emails**: Emails that sit at the ignore/notify/respond boundary — e.g. a GitHub PR notification that might need a code-review reply, or an HR reminder that could need acknowledgement — are frequently misclassified. The agent must apply the default triage rules correctly to novel edge cases it hasn't seen.
2. **Meeting-scheduling logic failures**: When an email proposes specific time slots, the agent must check calendar availability for all proposed times and commit to one, rather than just proposing availability generically. Failure to call `check_calendar_availability` before `schedule_meeting`, or not referencing the proposed times, are common errors.
3. **Response quality degradation when preferences conflict with email content**: The agent has detailed response preferences (acknowledge deadlines, ask for workshop details, handle conference invitations without committing). Emails that trigger multiple preference rules simultaneously may receive incomplete or contradictory responses that miss one or more required elements.
4. **Tool call sequencing errors**: The agent is supposed to call tools one at a time in the correct order (Check calendar → Schedule meeting → Write email → Done). Skipping steps (e.g., scheduling a meeting without checking availability first) or calling Done before writing the email are failure modes captured in the agent's own instructions.
