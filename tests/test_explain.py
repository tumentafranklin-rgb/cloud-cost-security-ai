import explain

ROW = {
    "Risk": "High",
    "Resource": "i-old-test",
    "Owner": "no owner",
    "Problem": "Login port 22 is open to the internet. Server is idle (1% CPU)",
    "What to do": "Close the port. Ask around, then stop it",
    "Saving per month": 203.57,
}


def answer(text):
    return explain.explain(ROW, lambda row: text)


def test_works_without_ai():
    text, writer = explain.explain(ROW)
    assert writer == "rules"
    assert "$203.57" in text


def test_correct_ai_answer_is_used():
    text = "i-old-test is idle and port 22 is open. Stop it to save $203.57 a month."
    assert answer(text) == (text, "AI")


def test_rounded_saving_is_allowed():
    assert answer("Stopping it saves about $204 a month.")[1] == "AI"


def test_made_up_saving_is_rejected():
    text, writer = answer("Stopping it saves $2,000 a month.")
    assert writer == "rules"
    assert "2,000" not in text


def test_made_up_percent_is_rejected():
    assert answer("This cuts your bill by 40%.")[1] == "rules"


def test_empty_answer_is_rejected():
    assert answer("  ")[1] == "rules"


def test_ai_failure_does_not_break_the_page():
    def broken(row):
        raise TimeoutError

    assert explain.explain(ROW, broken)[1] == "rules"