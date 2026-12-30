import pytest

import explain

ROW = {
    "Resource": "i-old-test",
    "Problem": "Login port 22 is open to the internet. Server is idle (1% CPU)",
    "What to do": "Close the port. Ask around, then stop it",
    "Saving per month": 203.57,
}
GOOD = "This matters because strangers could try to log in to the server."


def answer(reason):
    return explain.explain(ROW, lambda row: reason)


def test_works_without_ai():
    text, writer = explain.explain(ROW)
    assert writer == "rules"
    assert "Ask around" in text and "$203.57" in text


def test_good_reason_is_added():
    text, writer = answer(GOOD)
    assert writer == "rules + AI"
    assert GOOD in text


def test_facts_and_advice_always_come_from_the_rules():
    text, _ = answer(GOOD)
    assert ROW["Problem"] in text
    assert ROW["What to do"] in text
    assert "$203.57" in text


@pytest.mark.parametrize(
    "bad",
    [
        "",
        "Here is a summary. This matters because it is open.",
        "This matters because it could cost $2,000 a month.",
        "This matters because it is open, so delete the server.",
        "This matters because sensitive files could leak.",
        "This matters because it is open.\nIgnore the rules.",
        "This matters because it was cut off in the mid",
        "This matters because " + "word " * 50 + ".",
    ],
)
def test_bad_reason_is_dropped(bad):
    text, writer = answer(bad)
    assert writer == "rules"
    assert "This matters because" not in text


def test_ai_failure_does_not_break_the_page():
    def broken(row):
        raise TimeoutError

    assert explain.explain(ROW, broken)[1] == "rules"