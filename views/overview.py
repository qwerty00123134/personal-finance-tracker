from datetime import date

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from database import (
    get_category_budgets,
    get_category_expenses_for_month,
    get_expenses_by_category_period,
    get_financial_summary,
    get_monthly_budget,
    get_monthly_financial_performance,
    get_summary_by_period,
    get_transactions,
)
from styles import (
    COLORS,
    budget_bar,
    callout,
    donut_chart,
    metric_card,
    page_header,
    plot,
    section_title,
    style_fig,
    transaction_list,
)
from utils import (
    PERIODS,
    format_money,
    get_period_dates,
    month_bounds,
    month_label,
)

# =========================
# HEADER
# =========================

head, control = st.columns([3, 1], vertical_alignment="center")

with head:
    page_header(
        "Financial Overview",
        "Your balance, spending and budget at a glance.",
    )

with control:
    period = st.selectbox(
        "Reporting period",
        PERIODS,
        label_visibility="collapsed",
        key="overview_period",
    )

# =========================
# DATA
# =========================

start_date, end_date = get_period_dates(period)

income, expenses, _ = get_summary_by_period(start_date, end_date)
_, _, total_balance = get_financial_summary()

current_month = date.today().strftime("%Y-%m")
month_start, month_end = month_bounds(current_month)
_, month_spent, _ = get_summary_by_period(month_start, month_end)
monthly_budget = get_monthly_budget(current_month)

# monthly history feeds both the card sparklines and the bar chart below
monthly = get_monthly_financial_performance()
trend = (
    pd.DataFrame(monthly, columns=["Month", "Income", "Expenses"])
    if monthly
    else None
)

if trend is not None:
    income_trend = trend["Income"].tail(6).tolist()
    expense_trend = trend["Expenses"].tail(6).tolist()
    balance_trend = (
        (trend["Income"] - trend["Expenses"]).cumsum().tail(6).tolist()
    )
else:
    income_trend = expense_trend = balance_trend = None

# =========================
# METRICS
# =========================

st.write("")

c1, c2, c3, c4 = st.columns(4)

with c1:
    metric_card(
        "Total balance",
        format_money(total_balance),
        "All-time balance",
        tone="accent",
        spark=balance_trend,
    )

with c2:
    metric_card(
        "Income",
        format_money(income),
        period,
        tone="income",
        spark=income_trend,
    )

with c3:
    metric_card(
        "Expenses",
        format_money(expenses),
        period,
        tone="expense",
        spark=expense_trend,
    )

with c4:
    if monthly_budget > 0:
        remaining = monthly_budget - month_spent
        metric_card(
            "Budget left",
            format_money(remaining),
            f"of {format_money(monthly_budget)} · {month_label(current_month)}",
            tone="expense" if remaining < 0 else "warning",
        )
    else:
        metric_card(
            "Budget left",
            "Not set",
            "Set a monthly limit in Budgets",
            tone="neutral",
        )

st.write("")

# =========================
# MONTHLY PERFORMANCE + BUDGET
# =========================

left, right = st.columns([1.7, 1])

with left:
    with st.container(border=True):
        section_title(
            "Monthly performance", "Income and expenses, last 6 months"
        )

        if trend is not None:
            monthly_df = trend.tail(6).copy()

            monthly_df["Label"] = pd.to_datetime(
                monthly_df["Month"], format="%Y-%m"
            ).dt.strftime("%b %Y")

            fig = go.Figure()
            fig.add_trace(
                go.Bar(
                    x=monthly_df["Label"],
                    y=monthly_df["Income"],
                    name="Income",
                    marker_color=COLORS["income"],
                    hovertemplate="Income: ₸%{y:,.0f}<extra></extra>",
                )
            )
            fig.add_trace(
                go.Bar(
                    x=monthly_df["Label"],
                    y=monthly_df["Expenses"],
                    name="Expenses",
                    marker_color=COLORS["expense"],
                    hovertemplate="Expenses: ₸%{y:,.0f}<extra></extra>",
                )
            )
            style_fig(fig, height=320)
            fig.update_layout(barmode="group", bargap=0.45, bargroupgap=0.1)
            plot(fig, key="overview_monthly")
        else:
            callout("info", "No financial activity yet.")

with right:
    with st.container(border=True):
        section_title("Budget", month_label(current_month))

        spent_by_category = dict(get_category_expenses_for_month(current_month))
        category_budgets = get_category_budgets(current_month)

        if monthly_budget > 0:
            budget_bar("Monthly limit", month_spent, monthly_budget)
        else:
            callout("info", "No monthly limit yet. Set one in Budgets.")

        if category_budgets:
            ranked = sorted(
                category_budgets,
                key=lambda item: (
                    spent_by_category.get(item[0], 0) / item[1]
                    if item[1]
                    else 0
                ),
                reverse=True,
            )[:4]

            st.write("")
            for category, limit in ranked:
                budget_bar(category, spent_by_category.get(category, 0), limit)

st.write("")

# =========================
# CATEGORIES + RECENT TRANSACTIONS
# =========================

left, right = st.columns([1, 1.2])

with left:
    with st.container(border=True):
        section_title("Spending by category", period)

        category_data = get_expenses_by_category_period(start_date, end_date)

        if category_data:
            categories = [row[0] for row in category_data]
            amounts = [row[1] for row in category_data]
            plot(donut_chart(categories, amounts), key="overview_donut")
        else:
            callout("info", "No expenses in this period.")

with right:
    with st.container(border=True):
        section_title("Recent transactions", "Latest 6 operations")

        transactions = get_transactions()

        if transactions:
            transaction_list(
                (row[1], row[2], row[3], row[4], row[5])
                for row in transactions[:6]
            )
        else:
            callout(
                "info",
                "No transactions yet. Add the first one in Transactions.",
            )
