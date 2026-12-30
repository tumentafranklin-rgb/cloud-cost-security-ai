"""Cost calculations. Every number on the dashboard comes from here."""

import calendar
import csv
from collections import defaultdict
from datetime import date

NO_OWNER = "no owner"


def load_billing(path):
    with open(path, newline="") as file:
        return [
            {
                "date": date.fromisoformat(row["date"]),
                "service": row["service"],
                "resource_id": row["resource_id"],
                "team": row["team"] or NO_OWNER,
                "cost": float(row["cost"]),
            }
            for row in csv.DictReader(file)
        ]


def total(rows):
    return round(sum(row["cost"] for row in rows), 2)


def between(rows, first, last):
    return [row for row in rows if first <= row["date"] <= last]


def this_month(rows):
    latest = max(row["date"] for row in rows)
    return between(rows, latest.replace(day=1), latest)


def same_days_last_month(rows):
    """Day 1 to 20 is compared with day 1 to 20, not with a full month."""
    latest = max(row["date"] for row in rows)
    year, month = (latest.year, latest.month - 1) if latest.month > 1 else (latest.year - 1, 12)
    last_day = min(latest.day, calendar.monthrange(year, month)[1])
    return between(rows, date(year, month, 1), date(year, month, last_day))


def group_by(rows, field):
    """Total cost for each value of a field, highest first."""
    totals = defaultdict(float)
    for row in rows:
        totals[row[field]] += row["cost"]
    ordered = sorted(totals.items(), key=lambda item: item[1], reverse=True)
    return {name: round(cost, 2) for name, cost in ordered}


def forecast(rows):
    """Spent so far, plus the average of the last 7 days for each day left."""
    month = this_month(rows)
    latest = max(row["date"] for row in month)
    days_left = calendar.monthrange(latest.year, latest.month)[1] - latest.day
    by_day = group_by(month, "date")
    recent = [by_day[day] for day in sorted(by_day)[-7:]]
    return round(total(month) + days_left * sum(recent) / len(recent), 2)