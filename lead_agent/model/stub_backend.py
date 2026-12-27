"""A FAKE model for building and testing without downloading anything (LLM_BACKEND=stub).

It asks the four questions in order and then writes the LEAD_JSON line from the user's own
answers, so the whole flow (questions, summary, handoff) can be tried instantly.
DEVELOPMENT ONLY: never use it for the real demo, it is not the AI model.
"""
import json
import logging
import re

logger = logging.getLogger(__name__)

QUESTIONS = ["May I have your name, please?",
             "What are you looking for help with?",
             "Roughly what budget do you have in mind?",
             "When would you like to get started?"]


def _urgency(text: str) -> str:
    text = text.lower()
    if re.search(r"\b(now|asap|today|tomorrow|week|weeks|month)\b", text):
        return "within_1_month"
    if re.search(r"\b(3|three|quarter)\b", text):
        return "within_3_months"
    return "later" if re.search(r"\b(year|later|next)\b", text) else "unclear"


class StubBackend:
    def __init__(self):
        logger.warning("LLM_BACKEND=stub: canned replies, this is NOT the real model")

    def generate(self, messages: list[dict]) -> str:
        answers = [m["content"] for m in messages if m["role"] == "user"]
        latest = answers[-1].lower()
        if "human" in latest or "real person" in latest or "speak to someone" in latest:
            return ('HANDOFF_JSON: {"reason": "asked for a person", '
                    '"summary": "The person asked to talk to a human."}')
        if len(answers) <= len(QUESTIONS) - 1:
            return QUESTIONS[len(answers) - 1] if len(answers) > 1 else QUESTIONS[0]
        name, need, budget, timeline = (a.strip() for a in answers[:4])
        lead = {"name": re.sub(r"(?i)^(i'm|i am|my name is)\s+", "", name),
                "company": "", "contact": "", "need": need, "budget": budget,
                "timeline": timeline, "timeline_urgency": _urgency(timeline),
                "budget_clarity": "clear_amount" if re.search(r"\d", budget) else "rough_range",
                "summary": f"{name} needs {need}. Budget: {budget}. Start: {timeline}."}
        return "Thanks!\nLEAD_JSON: " + json.dumps(lead)

    def warm_up(self) -> None:
        pass

    def is_ready(self) -> bool:
        return True
