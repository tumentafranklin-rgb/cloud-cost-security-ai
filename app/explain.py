"""Rules write the facts and the advice. The AI only adds why it matters."""

import re

NUMBER = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?")
START = "This matters because"
MAX_WORDS = 40
# Advice must come from the rules, and guesses about the data are not allowed
NOT_ALLOWED = re.compile(
    r"\b(delete|remove|stop|shut|disable|should|must|sensitive|confidential)\b",
    re.IGNORECASE,
)


def numbers_in(text):
    return {float(number.replace(",", "")) for number in NUMBER.findall(text)}


def is_safe(reason, row):
    """Accept only one short sentence, with no advice and no new numbers."""
    return (
        reason.startswith(START)
        and reason.endswith(".")
        and "\n" not in reason
        and len(reason.split()) <= MAX_WORDS
        and not NOT_ALLOWED.search(reason)
        and numbers_in(reason) <= numbers_in(row["Problem"])
    )


def get_reason(row, ask_ai):
    if ask_ai is None:
        return ""
    try:
        reason = ask_ai(row).strip()
    except Exception:
        # The dashboard must keep working when the AI does not
        return ""
    return reason if is_safe(reason, row) else ""


def explain(row, ask_ai=None):
    """Return (text, who wrote it)."""
    reason = get_reason(row, ask_ai)
    parts = [f"{row['Problem']}."]
    if reason:
        parts.append(reason)
    parts.append(f"What to do: {row['What to do']}.")
    if row["Saving per month"] > 0:
        parts.append(f"This could save about ${row['Saving per month']:,.2f} a month.")
    return " ".join(parts), "rules + AI" if reason else "rules"