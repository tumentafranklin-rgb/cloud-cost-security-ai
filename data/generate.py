"""Create made-up AWS billing data. Nothing here comes from a real account."""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

START = date(2026, 10, 1)
END = date(2026, 12, 20)
JUMP = date(2026, 12, 8)
OUTPUT = Path(__file__).parent / "billing.csv"

# resource id, service, team, normal cost per day in dollars
# An empty team means nobody tagged the resource
RESOURCES = [
    ("i-web-01", "EC2", "web", 9.20),
    ("i-web-02", "EC2", "web", 9.20),
    ("i-api-01", "EC2", "payments", 14.60),
    ("i-batch-01", "EC2", "data", 11.00),
    ("i-old-test", "EC2", "", 6.70),
    ("vol-web-data", "EBS", "web", 1.60),
    ("vol-orphan-1", "EBS", "", 2.70),
    ("vol-orphan-2", "EBS", "", 1.30),
    ("db-payments", "RDS", "payments", 21.50),
    ("db-reports", "RDS", "data", 12.40),
    ("bucket-logs", "S3", "platform", 3.10),
    ("bucket-exports", "S3", "data", 2.20),
    ("nat-main", "VPC", "platform", 4.80),
    ("lb-web", "ELB", "web", 1.90),
]


def build_rows():
    rng = random.Random(42)  # nosec B311
    rows = []
    day = START
    while day <= END:
        for resource_id, service, team, normal in RESOURCES:
            cost = normal * rng.uniform(0.95, 1.05)
            # The hidden problem: a data job was left running at full size
            if resource_id == "i-batch-01" and day >= JUMP:
                cost *= 5
            rows.append([day.isoformat(), service, resource_id, team, round(cost, 2)])
        day += timedelta(days=1)
    return rows


def main():
    rows = build_rows()
    with OUTPUT.open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["date", "service", "resource_id", "team", "cost"])
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {OUTPUT.name}")


if __name__ == "__main__":
    main()