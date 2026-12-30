"""Find money that could be saved. These are fixed rules, not AI guesses."""

import csv
from collections import defaultdict

IDLE_CPU = 5
JUMP_TIMES = 2
RECENT_DAYS = 7
DAYS_IN_MONTH = 30


def load_resources(path):
    with open(path, newline="") as file:
        return {row["resource_id"]: row for row in csv.DictReader(file)}


def average(numbers):
    return sum(numbers) / len(numbers) if numbers else 0


def check(details, recent, before):
    """Return (problem, action, saving per day), or None if all is well."""
    if details.get("attached") == "no":
        return "Disk is not used by any server", "Back it up, then delete it", recent

    cpu = details.get("average_cpu")
    if cpu and float(cpu) < IDLE_CPU:
        return f"Server is idle ({cpu}% CPU)", "Ask around, then stop it", recent

    if before and recent > before * JUMP_TIMES:
        problem = f"Cost is {recent / before:.1f} times higher than before"
        return problem, "Ask the owner, then return it to normal size", recent - before

    return None


def find_savings(rows, resources):
    """One row for each problem, biggest saving first."""
    history = defaultdict(list)
    owner = {}
    for row in sorted(rows, key=lambda row: row["date"]):
        history[row["resource_id"]].append(row["cost"])
        owner[row["resource_id"]] = row["team"]

    found = []
    for resource_id, daily in history.items():
        recent = average(daily[-RECENT_DAYS:])
        # Skip the last 30 days so a recent jump does not hide itself
        before = average(daily[:-DAYS_IN_MONTH])
        result = check(resources.get(resource_id, {}), recent, before)
        if result:
            problem, action, per_day = result
            found.append(
                {
                    "Resource": resource_id,
                    "Owner": owner[resource_id],
                    "Problem": problem,
                    "What to do": action,
                    "Saving per month": round(per_day * DAYS_IN_MONTH, 2),
                }
            )
    return sorted(found, key=lambda item: item["Saving per month"], reverse=True)