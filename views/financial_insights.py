import streamlit as st

from database import (
    get_category_budgets,
    get_category_expenses_for_month,
    get_summary_by_period,
)
from insights import get_financial_insights
from styles import callout, metric_card, page_header, section_title
from utils import format_money, month_bounds, month_label, month_options

# =========================
# HEADER
# =========================

head, control = st.columns([3, 1], vertical_alignment="center")

with head:
    page_header(
        "Insights",
        "Plain-language observations about your month.",
    )

with control:
    month = st.selectbox(
        "Month",
        month_options(12),
        format_func=month_label,
        label_visibility="collapsed",
        key="insights_month",
    )

# =========================
# DATA
# =========================

start_date, end_date = month_bounds(month)

income, expenses, net = get_summary_by_period(start_date, end_date)
category_expenses = get_category_expenses_for_month(month)
spent_by_category = dict(category_expenses)

budgets = [
    (category, limit, spent_by_category.get(category, 0))
    for category, limit in get_category_budgets(month)
]

insights = get_financial_insights(
    income,
    expenses,
    category_expenses,
    budgets,
)

# =========================
# SUMMARY
# =========================

st.write("")

c1, c2, c3 = st.columns(3)

with c1:
    metric_card("Income", format_money(income), month_label(month), tone="income")

with c2:
    metric_card("Expenses", format_money(expenses), month_label(month), tone="expense")

with c3:
    metric_card(
        "Net",
        format_money(net),
        month_label(month),
        tone="income" if net >= 0 else "expense",
    )

st.write("")


def insight_kind(text):
    lowered = text.lower()
    if "exceed" in lowered:
        return "danger"
    if lowered.startswith("warning"):
        return "warning"
    if lowered.startswith("you saved"):
        return "success"
    return "info"


# =========================
# INSIGHTS
# =========================

with st.container(border=True):
    section_title("What stands out", month_label(month))

    if income == 0 and expenses == 0:
        callout("info", "No transactions in this month yet.")
    else:
        for text in insights:
            callout(insight_kind(text), text)
