from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

import ai
import costs
import explain
import priorities
import savings
import security

DATA = Path(__file__).parent.parent / "data" / "billing.csv"
MONTHLY_BUDGET = 3500


def dollars(amount):
    return f"${amount:,.0f}"


def cost_table(totals, name):
    return pd.DataFrame({name: list(totals), "Cost": list(totals.values())})


@st.cache_data(show_spinner="Asking the AI on this computer...")
def ask_once(row):
    """Remember each answer, so the same question is not asked twice."""
    return ai.ask_ai(row)


def line_chart(table):
    """A chart that stays still when someone scrolls past it."""
    return (
        alt.Chart(table)
        .mark_line()
        .encode(
            x=alt.X("Day:T", title=None, axis=alt.Axis(format="%b %d")),
            y=alt.Y("Cost:Q", title="Dollars per day"),
            tooltip=[
                alt.Tooltip("Day:T", format="%b %d"),
                alt.Tooltip("Cost:Q", format="$,.2f"),
            ],
        )
    )


def bar_chart(table, name):
    return (
        alt.Chart(table)
        .mark_bar()
        .encode(
            x=alt.X("Cost:Q", title="Dollars"),
            y=alt.Y(f"{name}:N", sort="-x", title=None),
            tooltip=[f"{name}:N", alt.Tooltip("Cost:Q", format="$,.2f")],
        )
    )


st.set_page_config(page_title="Cloud Cost and Security", layout="wide")

rows = costs.load_billing(DATA)
month = costs.this_month(rows)
latest = max(row["date"] for row in month)

spent = costs.total(month)
change = spent - costs.total(costs.same_days_last_month(rows))
expected = costs.forecast(rows)
over = expected - MONTHLY_BUDGET
by_team = costs.group_by(month, "team")

st.title("Cloud Cost and Security")
st.caption(f"Made-up practice data, up to {latest:%B %d, %Y}")

if over > 0:
    st.error(
        f"This month is heading for {over:,.0f} dollars over budget.",
        icon=":material/warning:",
    )

first, second, third, fourth = st.columns(4)
first.metric(
    "Spent this month",
    dollars(spent),
    f"{change:+,.0f} vs same days last month",
    delta_color="inverse",
)
second.metric("Expected by month end", dollars(expected))
third.metric("Monthly budget", dollars(MONTHLY_BUDGET))
fourth.metric("Cost with no owner", dollars(by_team.get(costs.NO_OWNER, 0)))

st.subheader("Fix these first")
saved = savings.find_savings(rows, savings.load_resources(DATA.parent / "resources.csv"))
risky = security.find_problems(security.load_settings(DATA.parent / "security.csv"))
owners = {row["resource_id"]: row["team"] for row in rows}
fixes = priorities.fix_first(saved, risky, owners)
possible = sum(item["Saving per month"] for item in fixes)
st.write(
    f"{len(risky)} resources have a security problem. "
    f"Fixing the cost problems could save about {possible:,.0f} dollars a month."
)
st.dataframe(
    pd.DataFrame(fixes),
    hide_index=True,
    column_config={"Saving per month": st.column_config.NumberColumn(format="$%.2f")},
)

use_ai = st.toggle("Let AI explain why each problem matters")
for fix in fixes:
    text, writer = explain.explain(fix, ask_once if use_ai else None)
    with st.expander(f"{fix['Risk']}: {fix['Resource']}"):
        # st.text shows AI words as plain text, never as links or code
        st.text(text)
        st.caption(f"Written by: {writer}")

st.subheader("Cost per day")
daily = cost_table(costs.group_by(rows, "date"), "Day")
daily["Day"] = pd.to_datetime(daily["Day"])
st.altair_chart(line_chart(daily.sort_values("Day")))

left, right = st.columns(2)
with left:
    st.subheader("This month by service")
    services = cost_table(costs.group_by(month, "service"), "Service")
    st.altair_chart(bar_chart(services, "Service"))
with right:
    st.subheader("This month by team")
    teams = cost_table(by_team, "Team")
    st.altair_chart(bar_chart(teams, "Team"))

st.subheader("Most expensive resources this month")
resources = cost_table(costs.group_by(month, "resource_id"), "Resource")
st.dataframe(resources.head(5), hide_index=True)