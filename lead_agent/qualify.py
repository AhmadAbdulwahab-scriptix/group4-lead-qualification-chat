"""Three-question qualification: need, budget, timing, each Stated, Uncertain or Missing.

The code asks the questions and decides the status. The model only shortens the wording.
"""
import json
import re

from lead_agent.agent import AgentTurn, InvalidMessageError

QUESTIONS = ["What do you need?", "What's your budget?", "When do you need them?",
             "May I have your name?", "What phone number or email can we reach you on?"]
FIELDS = ["need", "budget", "timing"]

GREETING = re.compile(r"(hi|hello|hey|good (morning|afternoon|evening))( there)?[\s!.,]*", re.I)
HUMAN = re.compile(r"\b(human|real person|speak to (someone|a person))\b", re.I)
NO_ANSWER = re.compile(
    r"\b(not sure|don'?t know|no idea|not decided|undecided|no budget|no timeline)\b", re.I)
HEDGE = re.compile(r"\b(maybe|possibly|probably|perhaps|might|about|around|roughly|"
                   r"approximately|some|a few|soon|not sure|i think)\b", re.I)
QUANTITY = re.compile(
    r"\d|\b(a|an|one|two|three|four|five|six|seven|eight|nine|ten|"
    r"twelve|twenty|fifty|hundred|dozen)\b", re.I
)

PROMPT = """Rewrite each customer answer as a short phrase of at most 8 words.
Use only what the customer said. Do not add numbers or details.
Reply with JSON only: {"need": "...", "budget": "...", "timing": "..."}"""

ANSWER_PROMPT = """You are a sales assistant. Answer the customer's question in 1 or 2 sentences.
Never invent prices, stock or promises. If unsure, say a team member will answer."""


class Qualification:
    def __init__(self, data: dict):
        self.data = data

    def to_dict(self) -> dict:
        return self.data


def _digits(text: str) -> list[str]:
    return re.findall(r"\d+", text.replace(",", ""))


def _field(name: str, answer: str, phrase: str) -> dict:
    if NO_ANSWER.search(answer) and not _digits(answer):
        return {"value": "Not provided", "status": "missing"}
    # Reject a model phrase that changes the numbers the customer gave.
    value = phrase if phrase and _digits(phrase) == _digits(answer) else answer
    value = value.strip(" .!")
    status = "uncertain" if HEDGE.search(answer) else "stated"
    value = re.sub(r"(?i)^(some|maybe|possibly|probably|perhaps)\s+", "", value)
    value = value[:1].upper() + value[1:]
    if status == "uncertain" and name == "timing":
        value = "Possibly " + value[:1].lower() + value[1:]
    if name == "need" and not QUANTITY.search(answer):
        return {"value": value + ", quantity not given", "status": "uncertain"}
    return {"value": value, "status": status}


class QualificationAgent:
    def __init__(self, backend):
        self._backend = backend

    def is_ready(self) -> bool:
        return self._backend.is_ready()

    def _phrases(self, answers: list[str]) -> dict:
        content = "\n".join(f"{name}: {answer}" for name, answer in zip(FIELDS, answers))
        raw = self._backend.generate([{"role": "system", "content": PROMPT},
                                      {"role": "user", "content": content}])
        try:
            data = json.loads(raw[raw.index("{"):raw.rindex("}") + 1])
        except ValueError:
            return {}  # fall back to the customer's own words
        return {k: v for k, v in data.items() if isinstance(v, str)}

    def respond(self, history: list[dict], user_text: str) -> AgentTurn:
        text = (user_text or "").strip()
        if not text:
            raise InvalidMessageError("Please type a message.")

        if HUMAN.search(text):
            history_text = "\n".join(f"{m['role']}: {m['content']}" for m in history)
            summary = f"History:\n{history_text}\n\nLast message: {text}"
            return AgentTurn("A member of our team will follow up with you.", True,
                             Qualification({"status": "handoff_requested", "summary": summary}))

        said = [m["content"] for m in history if m["role"] == "user"] + [text]
        answers = [s for s in said
                   if not GREETING.fullmatch(s) and not s.endswith("?")]

        if text.endswith("?"):  # the customer asked something: answer, then carry on
            answer = self._backend.generate([{"role": "system", "content": ANSWER_PROMPT},
                                             {"role": "user", "content": text}])
            reply = f"{answer}\n\n{QUESTIONS[len(answers)]}"
        elif len(answers) < len(QUESTIONS):
            reply = QUESTIONS[len(answers)]
        else:
            return self._finish(answers[:len(QUESTIONS)])
        if not history:
            reply = f"Hi! I'm an AI assistant. {reply}"
        return AgentTurn(reply)

    def _finish(self, answers: list[str]) -> AgentTurn:
        phrases = self._phrases(answers)
        data = {name: _field(name, answer, phrases.get(name, ""))
                for name, answer in zip(FIELDS, answers)}

        gaps = []
        if "quantity not given" in data["need"]["value"]:
            gaps.append("quantity")
        elif data["need"]["status"] != "stated":
            gaps.append("need")
        if data["budget"]["status"] != "stated":
            gaps.append("budget")
        if data["timing"]["status"] != "stated":
            gaps.append("exact timing")

        lines = [f"{name.title()}: {data[name]['value']} ({data[name]['status']})"
                 for name in FIELDS]
        for name, answer in zip(["name", "contact"], answers[3:]):
            refused = re.fullmatch(r"(?i)(no|no thanks|skip|not now)[\s.!]*", answer)
            data[name] = "Not provided" if refused else answer.strip(" .!")
            lines.append(f"{name.title()}: {data[name]}")
        if gaps:
            lines.append("Missing or uncertain: " + ", ".join(gaps).capitalize())
        text = "\n".join(lines)
        data.update(status="incomplete" if gaps else "complete",
                    missing_or_uncertain=gaps, summary=text)
        return AgentTurn("Thanks! Here is your summary:\n" + text, True, Qualification(data))
