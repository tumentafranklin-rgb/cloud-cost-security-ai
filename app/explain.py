"""Explain a problem in plain English, and never trust the AI's numbers."""

import re

NUMBER = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?")


def numbers_in(text):
    return {float(number.replace(",", "")) for number in NUMBER.findall(text)}


def simple_explanation(row):
    """Used when the AI is off, fails, or gets a number wrong."""
    text = f"{row['Problem']}. {row['What to do']}."
    if row["Saving per month"] > 0:
        text += f" This could save about ${row['Saving per month']:,.2f} a month."
    return text


def numbers_are_true(text, row):
    """Every number the AI writes must come from the row it was given."""
    allowed = numbers_in(row["Problem"]) | numbers_in(row["What to do"])
    allowed |= {row["Saving per month"], float(round(row["Saving per month"]))}
    # The resource name can contain digits, such as i-web-01
    return numbers_in(text.replace(row["Resource"], "")) <= allowed


def explain(row, ask_ai=None):
    """Return (text, who wrote it). ask_ai is a function that takes a row."""
    if ask_ai is None:
        return simple_explanation(row), "rules"
    try:
        text = ask_ai(row).strip()
    except Exception:
        # The dashboard must keep working when the AI does not
        return simple_explanation(row), "rules"
    if not text or not numbers_are_true(text, row):
        return simple_explanation(row), "rules"
    return text, "AI"