from datetime import date

import costs


def row(day, cost, team="web", service="EC2"):
    return {
        "date": day,
        "service": service,
        "resource_id": "i-1",
        "team": team,
        "cost": cost,
    }


def test_total():
    assert costs.total([row(date(2026, 12, 1), 1.5), row(date(2026, 12, 2), 2.5)]) == 4.0


def test_empty_team_becomes_no_owner(tmp_path):
    file = tmp_path / "billing.csv"
    file.write_text("date,service,resource_id,team,cost\n2026-12-01,EC2,i-1,,5.00\n")
    assert costs.load_billing(file)[0]["team"] == "no owner"


def test_group_by_puts_highest_first():
    rows = [row(date(2026, 12, 1), 1, "web"), row(date(2026, 12, 1), 9, "data")]
    assert list(costs.group_by(rows, "team").items()) == [("data", 9), ("web", 1)]


def test_compares_the_same_days_last_month():
    rows = [
        row(date(2026, 11, 2), 10),
        row(date(2026, 11, 25), 99),
        row(date(2026, 12, 2), 20),
    ]
    assert costs.total(costs.same_days_last_month(rows)) == 10


def test_january_looks_back_to_december():
    rows = [row(date(2026, 12, 3), 7), row(date(2027, 1, 5), 8)]
    assert costs.total(costs.same_days_last_month(rows)) == 7


def test_forecast_uses_recent_days():
    # 10 days at $1, then 10 days at $3, with 11 days left in December
    rows = [row(date(2026, 12, day), 1 if day <= 10 else 3) for day in range(1, 21)]
    assert costs.forecast(rows) == 10 + 30 + 11 * 3