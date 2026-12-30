"""Show what the AI says about every row: python app/try_ai.py"""

import time
from pathlib import Path

import costs
import priorities
import savings
import security
from ai import ask_ai
from explain import explain

DATA = Path(__file__).parent.parent / "data"

rows = costs.load_billing(DATA / "billing.csv")
fixes = priorities.fix_first(
    savings.find_savings(rows, savings.load_resources(DATA / "resources.csv")),
    security.find_problems(security.load_settings(DATA / "security.csv")),
    {row["resource_id"]: row["team"] for row in rows},
)

for fix in fixes:
    start = time.perf_counter()
    text, writer = explain(fix, ask_ai)
    seconds = time.perf_counter() - start
    print(f"\n{fix['Resource']} [{writer}, {seconds:.0f}s]\n{text}")