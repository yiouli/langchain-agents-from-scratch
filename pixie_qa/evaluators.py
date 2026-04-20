"""Custom evaluators for the email assistant eval pipeline."""

from typing import Any

from pixie import Evaluable, Evaluation, create_agent_evaluator


def _get_output(evaluable: Evaluable, name: str) -> Any:
    """Look up a wrap value by name from eval_output."""
    for item in evaluable.eval_output:
        if item.name == name:
            return item.value
    return None


def triage_correctness(evaluable: Evaluable, *, trace=None) -> Evaluation:
    """Check that the triage classification matches the expected classification.

    Requires eval_metadata.expected_classification to be set.
    """
    expected = (
        evaluable.eval_metadata.get("expected_classification")
        if evaluable.eval_metadata
        else None
    )
    if expected is None:
        return Evaluation(
            score=1.0,
            reasoning="No expected_classification in eval_metadata — skipping.",
        )
    actual = _get_output(evaluable, "triage_decision")
    if actual is None:
        return Evaluation(
            score=0.0,
            reasoning="triage_decision wrap not found in output — instrumentation missing.",
        )
    match = str(actual).lower() == str(expected).lower()
    return Evaluation(
        score=1.0 if match else 0.0,
        reasoning=f"Expected triage={expected!r}, got {actual!r}.",
    )


def response_sent_check(evaluable: Evaluable, *, trace=None) -> Evaluation:
    """Check that write_email was called (email_draft present) for respond emails,
    and NOT called for ignore/notify emails.
    """
    triage = _get_output(evaluable, "triage_decision")
    email_draft = _get_output(evaluable, "email_draft")
    draft_present = email_draft is not None and bool(
        email_draft.get("content", "") if isinstance(email_draft, dict) else email_draft
    )

    if triage == "respond":
        if draft_present:
            return Evaluation(
                score=1.0,
                reasoning="Email classified as respond and email_draft was produced.",
            )
        else:
            return Evaluation(
                score=0.0,
                reasoning="Email classified as respond but no email_draft was captured (write_email not called).",
            )
    else:
        # ignore or notify — no draft expected
        if not draft_present:
            return Evaluation(
                score=1.0,
                reasoning=f"Email classified as {triage} and no email_draft was produced (correct).",
            )
        else:
            return Evaluation(
                score=0.0,
                reasoning=f"Email classified as {triage} but an email_draft was unexpectedly produced.",
            )


def meeting_tool_sequencing(evaluable: Evaluable, *, trace=None) -> Evaluation:
    """For meeting-request emails, verify check_calendar_availability was called
    before schedule_meeting. Only applies when eval_metadata.requires_meeting_scheduling=true.
    """
    requires = (
        evaluable.eval_metadata.get("requires_meeting_scheduling")
        if evaluable.eval_metadata
        else False
    )
    if not requires:
        return Evaluation(
            score=1.0,
            reasoning="Not a meeting-scheduling email — sequencing check skipped.",
        )

    tool_seq = _get_output(evaluable, "tool_calls_sequence")
    if tool_seq is None:
        return Evaluation(
            score=0.0,
            reasoning="tool_calls_sequence not captured — cannot verify sequencing.",
        )

    has_check = "check_calendar_availability" in tool_seq
    has_schedule = "schedule_meeting" in tool_seq

    if not has_schedule:
        return Evaluation(
            score=0.0,
            reasoning=f"schedule_meeting was not called at all. Tool sequence: {tool_seq}",
        )
    if not has_check:
        return Evaluation(
            score=0.0,
            reasoning=f"schedule_meeting was called without first calling check_calendar_availability. Tool sequence: {tool_seq}",
        )

    check_idx = next(
        i for i, t in enumerate(tool_seq) if t == "check_calendar_availability"
    )
    schedule_idx = next(i for i, t in enumerate(tool_seq) if t == "schedule_meeting")

    if check_idx < schedule_idx:
        return Evaluation(
            score=1.0,
            reasoning=f"check_calendar_availability (pos={check_idx}) correctly preceded schedule_meeting (pos={schedule_idx}). Sequence: {tool_seq}",
        )
    else:
        return Evaluation(
            score=0.0,
            reasoning=f"schedule_meeting (pos={schedule_idx}) was called before check_calendar_availability (pos={check_idx}). Sequence: {tool_seq}",
        )


def meeting_not_scheduled(evaluable: Evaluable, *, trace=None) -> Evaluation:
    """Check that schedule_meeting was NOT called when no times were proposed.

    The agent should propose options, not book unilaterally.
    Only applies when eval_metadata.requires_meeting_scheduling == False (explicit False).
    """
    requires = (
        evaluable.eval_metadata.get("requires_meeting_scheduling")
        if evaluable.eval_metadata
        else None
    )
    if requires is not False:
        return Evaluation(
            score=1.0,
            reasoning="requires_meeting_scheduling is not explicitly False — evaluator not applicable.",
        )

    tool_seq = _get_output(evaluable, "tool_calls_sequence") or []
    if "schedule_meeting" in tool_seq:
        return Evaluation(
            score=0.0,
            reasoning=(
                f"schedule_meeting was called despite no proposed times. "
                f"The agent should propose options and let the sender choose. "
                f"tool_calls_sequence: {tool_seq}"
            ),
        )
    return Evaluation(
        score=1.0,
        reasoning="schedule_meeting was not called; agent correctly left the booking decision to the sender.",
    )


# Agent evaluator for response quality — checks that the agent applied the
# user's detailed response preferences when drafting replies.
response_quality = create_agent_evaluator(
    name="ResponseQuality",
    criteria=(
        "Evaluate whether the drafted email response correctly applies the user's "
        "response preferences. The user (Lance, a software engineer at LangChain) has "
        "these explicit preferences:\n"
        "- Use professional and concise language.\n"
        "- If the email mentions a deadline, explicitly acknowledge and reference it.\n"
        "- For technical questions: state whether you will investigate or who you will ask, "
        "and provide an estimated timeline.\n"
        "- For conference/event invitations: acknowledge any mentioned deadlines (especially "
        "registration deadlines), ask for details about workshops/topics if mentioned, "
        "actively request discount details (e.g. 'please send the group rate info' or 'can you "
        "share the promo code?') if a discount is mentioned — passive acknowledgment of the "
        "discount is not sufficient, "
        "and DO NOT commit to attending.\n"
        "- For collaboration requests: acknowledge existing materials mentioned "
        "(drafts, slides, documents), explicitly mention reviewing them.\n"
        "- For meeting requests with proposed times: verify availability for ALL mentioned "
        "slots and commit to one specific time; mention the meeting duration.\n"
        "- For meeting requests without proposed times: propose MULTIPLE time options, "
        "not just one; reference the meeting purpose.\n\n"
        "To grade: read the email_draft in eval_output, then check whether the relevant "
        "preferences above are applied. Score 1.0 if all applicable preferences are followed. "
        "Score 0.5 if most are followed but one important preference is missed. "
        "Score 0.0 if the response ignores preferences or violates them (e.g., commits "
        "to a conference without being asked, or omits an acknowledged deadline)."
    ),
)
