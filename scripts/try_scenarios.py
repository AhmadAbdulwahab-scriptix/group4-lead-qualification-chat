"""Run scripted conversations through the real agent and print what happens.

Usage:  python -m scripts.try_scenarios
Uses LLM_BACKEND from your environment. Use it to compare prompt or setting changes (issue #1)
and as a manual acceptance check (issues #3, #4).
"""
import time

from lead_agent import InvalidMessageError, ModelUnavailableError, create_agent

SCENARIOS = {
    "strong_lead": [
        "Hi, I'm Sara from Acme. We need a CRM for 20 sales staff.",
        "Our budget is about $5000.",
        "We want to start within a month. My email is sara@acme.com",
    ],
    "asks_for_human": ["Hello", "I'd rather speak to a real person."],
    "vague_lead": ["just looking", "not sure yet", "maybe later"],
    "asks_about_price": ["How much do you charge for a mobile app?"],
}


def run(agent, name: str, turns: list[str]) -> None:
    print(f"\n=== {name} ===")
    history: list[dict] = []
    for text in turns:
        start = time.time()
        try:
            turn = agent.respond(history, text)
        except (InvalidMessageError, ModelUnavailableError) as error:
            print(f"USER: {text}\n  -> ERROR: {error}")
            return
        print(f"USER: {text}\nBOT ({time.time() - start:.1f}s): {turn.reply}")
        history += [{"role": "user", "content": text}, {"role": "assistant", "content": turn.reply}]
        if turn.finished:
            print(turn.summary.to_markdown())
            return
    print("(conversation still open)")


if __name__ == "__main__":
    lead_agent = create_agent()
    lead_agent.warm_up()
    for scenario_name, scenario_turns in SCENARIOS.items():
        run(lead_agent, scenario_name, scenario_turns)
