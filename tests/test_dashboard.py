from pathlib import Path

from streamlit.testing.v1 import AppTest

import ai

PAGE = Path(__file__).parent.parent / "app" / "dashboard.py"
REASON = "This matters because it costs money."


def open_page():
    page = AppTest.from_file(str(PAGE)).run(timeout=30)
    assert not page.exception
    return page


def test_page_opens_with_the_right_numbers():
    page = open_page()
    shown = {metric.label: metric.value for metric in page.metric}
    assert shown == {
        "Spent this month": "$2,621",
        "Expected by month end": "$4,225",
        "Monthly budget": "$3,500",
        "Cost with no owner": "$215",
    }
    assert "725 dollars over budget" in page.error[0].value


def test_ai_is_off_until_someone_turns_it_on(monkeypatch):
    monkeypatch.setattr(ai, "ask_ai", lambda row: REASON)
    page = open_page()
    assert len(page.text) == 6
    assert not any(REASON in item.value for item in page.text)

    page.toggle[0].set_value(True).run(timeout=30)
    assert not page.exception
    assert all(REASON in item.value for item in page.text)