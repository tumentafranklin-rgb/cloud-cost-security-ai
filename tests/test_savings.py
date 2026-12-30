from datetime import date, timedelta
from pathlib import Path

import costs
import savings

DATA = Path(__file__).parent.parent / "data"


def history(daily_costs):
    first = date(2026, 11, 1)
    return [
        {
            "date": first + timedelta(days=number),
            "service": "EC2",
            "resource_id": "thing",
            "team": "web",
            "cost": cost,
        }
        for number, cost in enumerate(daily_costs)
    ]


def test_unused_disk_saves_its_full_cost():
    found = savings.find_savings(history([2] * 40), {"thing": {"attached": "no"}})
    assert found[0]["Saving per month"] == 60


def test_idle_server_is_found():
    found = savings.find_savings(history([2] * 40), {"thing": {"average_cpu": "1"}})
    assert "idle" in found[0]["Problem"]


def test_cost_jump_saves_only_the_extra():
    found = savings.find_savings(history([10] * 33 + [50] * 7), {})
    assert found[0]["Saving per month"] == (50 - 10) * 30


def test_healthy_resource_is_left_alone():
    details = {"thing": {"average_cpu": "40", "attached": "yes"}}
    assert savings.find_savings(history([2] * 40), details) == []


def test_finds_exactly_the_hidden_problems():
    rows = costs.load_billing(DATA / "billing.csv")
    resources = savings.load_resources(DATA / "resources.csv")
    found = [item["Resource"] for item in savings.find_savings(rows, resources)]
    assert found == ["i-batch-01", "i-old-test", "vol-orphan-1", "vol-orphan-2"]