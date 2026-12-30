from pathlib import Path

from streamlit.testing.v1 import AppTest

PAGE = Path(__file__).parent.parent / "app" / "dashboard.py"


def test_page_opens_with_the_right_numbers():
    page = AppTest.from_file(str(PAGE)).run(timeout=30)
    assert not page.exception
    shown = {metric.label: metric.value for metric in page.metric}
    assert shown == {
        "Spent this month": "$2,621",
        "Expected by month end": "$4,225",
        "Monthly budget": "$3,500",
        "Cost with no owner": "$215",
    }
    assert "725 dollars over budget" in page.error[0].value