"""Lead summary display (issue #3). Shows the data built by lead_agent/qualify.py."""
import html

FIELDS = {"need": "Need", "budget": "Budget", "timing": "Timing"}


def clean(text):
    """Stop customer text from being rendered as HTML or Markdown."""
    text = html.escape(" ".join(str(text).split()))
    for char in "\\`*_[]|":
        text = text.replace(char, f"&#{ord(char)};")
    return text


def format_summary(data):
    """Turn the summary data into Markdown. Never fills in missing facts."""
    data = data if isinstance(data, dict) else {}
    lines = ["### Lead summary", ""]

    if data.get("status") == "handoff_requested":
        lines.append("**The customer asked to talk to a person.**")
        if data.get("summary"):
            lines.append(f"\nTheir message: {clean(data['summary'])}")
        return "\n".join(lines)

    follow_up = []
    for key, label in FIELDS.items():
        field = data.get(key)
        field = field if isinstance(field, dict) else {}
        value = str(field.get("value") or "").strip()
        status = str(field.get("status") or "").lower()

        if not value or status == "missing":
            lines.append(f"- **{label}:** Not provided (Missing)")
            follow_up.append(f"{label} (missing)")
        elif status == "stated":
            lines.append(f"- **{label}:** {clean(value)} (Stated)")
        else:  # anything unrecognised is treated as uncertain
            lines.append(f"- **{label}:** {clean(value)} (Uncertain)")
            follow_up.append(f"{label} (uncertain)")

    for key, label in (("name", "Name"), ("contact", "Contact")):
        lines.append(f"- **{label}:** {clean(data.get(key) or 'Not provided')}")

    lines.append(f"\n**To follow up:** {', '.join(follow_up) or 'None'}")
    return "\n".join(lines)
