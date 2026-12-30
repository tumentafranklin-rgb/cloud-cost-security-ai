"""Find security problems. These are fixed rules, not AI guesses."""

import csv

# Remote login ports that should never be open to the whole internet
LOGIN_PORTS = {"22", "3389"}
MAX_KEY_AGE = 90


def load_settings(path):
    with open(path, newline="") as file:
        return {row["resource_id"]: row for row in csv.DictReader(file)}


def check(resource_id, settings):
    """Return a list of (risk, problem, action) for one resource."""
    found = []

    if resource_id.startswith("bucket-") and settings["public"] == "yes":
        found.append(("Critical", "Anyone can read this storage", "Block public access"))

    open_ports = LOGIN_PORTS & set(settings["open_to_internet"].split())
    for port in sorted(open_ports):
        problem = f"Login port {port} is open to the internet"
        found.append(("High", problem, "Close the port"))

    age = settings["key_age_days"]
    if age and int(age) > MAX_KEY_AGE:
        found.append(("High", f"Access key is {age} days old", "Replace the key"))

    if settings["encrypted"] == "no":
        action = "Move anything you need to encrypted storage"
        found.append(("Medium", "Data is not encrypted", action))

    return found


def find_problems(all_settings):
    return {
        resource_id: problems
        for resource_id, settings in all_settings.items()
        if (problems := check(resource_id, settings))
    }