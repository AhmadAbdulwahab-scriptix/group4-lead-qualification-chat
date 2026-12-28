from lead_agent.summary_display import format_summary


def field(value, status):
    return {"value": value, "status": status}


def test_complete_summary():
    text = format_summary({
        "need": field("10 laptops", "Stated"),
        "budget": field("5000000", "Stated"),
        "timing": field("Two weeks", "Stated"),
        "name": "Musa",
    })
    assert "10 laptops (Stated)" in text
    assert "**Name:** Musa" in text
    assert "**Contact:** Not provided" in text
    assert "**To follow up:** None" in text


def test_incomplete_summary():
    text = format_summary({
        "need": field("Laptops", "Uncertain"),
        "budget": field("Not provided", "Missing"),
    })
    assert "Laptops (Uncertain)" in text
    assert "**Budget:** Not provided (Missing)" in text
    assert "**Timing:** Not provided (Missing)" in text


def test_handoff_and_unsafe_text():
    text = format_summary({"status": "handoff_requested",
                           "summary": "<b>human</b>"})
    assert "talk to a person" in text
    assert "<b>" not in text
