"""Tests for the qualification module."""

import re

from lead_agent.qualify import (
    _field,
    NO_ANSWER,
)
from tests.fakes import make_agent, lead_line, FIRST_MESSAGE


def test_missing_budget_and_timeline_via_field():
    # "no budget" and "no timeline" should be flagged as missing
    assert _field("budget", "no budget", "") == {"value": "Not provided", "status": "missing"}
    assert _field("timing", "no timeline", "") == {"value": "Not provided", "status": "missing"}


def test_handoff_includes_history_and_last_message():
    agent, _ = make_agent(["What do you need?",
                           'HANDOFF_JSON: {"reason": "asked for a person", "summary": "Asked."}'])
    first = agent.respond([], "Hi, I need help")
    handoff = agent.respond(
        [{"role": "user", "content": "Hi, I need help"},
         {"role": "assistant", "content": first.reply}],
        "I want to talk to a real person")
    assert handoff.finished
    assert handoff.summary.status == "handoff_requested"


def test_qualified_lead_status_is_lowercase():
    agent, _ = make_agent([lead_line()])
    turn = agent.respond([], FIRST_MESSAGE)
    assert turn.finished
    assert turn.summary.status == "qualified"


def test_unqualified_lead_status_is_lowercase():
    # lead with low score
    reply = lead_line(timeline_urgency="unclear", budget_clarity="not_given", need="a site")
    agent, _ = make_agent([reply])
    turn = agent.respond([], FIRST_MESSAGE)
    assert turn.finished
    assert turn.summary.status == "unqualified"


# Ensure NO_ANSWER regex includes "no budget" and "no timeline"
def test_no_budget_and_timeline_in_no_answer():
    assert re.search("no budget", NO_ANSWER.pattern, re.I)
    assert re.search("no timeline", NO_ANSWER.pattern, re.I)
