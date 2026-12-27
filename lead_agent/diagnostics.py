"""Helpers to check that the model works (used by backend diagnostic scripts)."""
import time

from lead_agent.agent import InvalidMessageError, LeadAgent
from lead_agent.model.contract import ModelUnavailableError


def run_check(agent: LeadAgent, message: str) -> str:
    """Send one message through the whole agent and describe what happened."""
    start = time.time()
    try:
        turn = agent.respond([], message)
    except InvalidMessageError as error:
        return f"Message rejected: {error}"
    except ModelUnavailableError as error:
        return f"MODEL ERROR: {error}"
    text = f"Reply in {time.time() - start:.1f}s:\n{turn.reply}"
    if turn.summary is not None:
        text += "\n\n" + turn.summary.to_markdown()
    return text
