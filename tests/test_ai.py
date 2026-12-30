import ai

ROW = {
    "Resource": "vol-1",
    "Problem": "Disk is not used by any server",
    "What to do": "Back it up, then delete it",
    "Saving per month": 81.99,
}


class FakeResponse:
    def raise_for_status(self):
        pass

    def json(self):
        return {"message": {"content": "This matters because it wastes money."}}


def test_sends_only_the_problem_to_this_computer(monkeypatch):
    sent = {}

    def fake_post(url, json, timeout):
        sent.update(json, url=url)
        return FakeResponse()

    monkeypatch.setattr(ai.requests, "post", fake_post)
    assert ai.ask_ai(ROW) == "This matters because it wastes money."
    assert sent["url"].startswith("http://localhost:")
    question = sent["messages"][-1]["content"]
    assert ROW["Problem"] in question
    assert "delete" not in question and "81.99" not in question