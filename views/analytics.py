import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from database import (
    get_average_daily_spending,
    get_expenses_by_category_period,
    get_largest_expense,
    get_monthly_financial_performance,
    get_summary_by_period,
    get_top_expense_category,
)
from styles import (
    COLORS,
    callout,
    category_color,
    donut_chart,
    metric_card,
    page_header,
    plot,
    section_title,
    stat_row,
    style_fig,
)
from utils import PERIODS, format_money, get_period_dates

# =========================
# HEADER
# =========================

head, control = st.columns([3, 1], vertical_alignment="center")

with head:
    page_header(
        "Analytics",
        "Understand where your money goes and how it changes over time.",
    )

with control:
    period = st.selectbox(
        "Analysis period",
        PERIODS,
        label_visibility="collapsed",
        key="analytics_period",
    )

start_date, end_date = get_period_dates(period)

income, expenses, net_balance = get_summary_by_period(start_date, end_date)
savings_rate = (net_balance / income * 100) if income > 0 else None

# =========================
# KPIs
# =========================

st.write("")

c1, c2, c3, c4 = st.columns(4)

with c1:
    metric_card("Income", format_money(income), period, tone="income")

with c2:
    metric_card("Expenses", format_money(expenses), period, tone="expense")

with c3:
    metric_card(
        "Net balance",
        format_money(net_balance),
        period,
        tone="income" if net_balance >= 0 else "expense",
    )

with c4:
    metric_card(
        "Savings rate",
        f"{savings_rate:.1f}%" if savings_rate is not None else "—",
        "Share of income kept" if savings_rate is not None else "No income yet",
        tone="accent",
    )

st.write("")

# =========================
# MONTHLY TRENDS + CATEGORY DONUT
# =========================

left, right = st.columns([1.7, 1])

with left:
    with st.container(border=True):
        section_title("Monthly trends", "Last 12 months")

        monthly = get_monthly_financial_performance()

        if monthly:
            mdf = pd.DataFrame(
                monthly, columns=["Month", "Income", "Expenses"]
            ).tail(12)

            mdf["Label"] = pd.to_datetime(
                mdf["Month"], format="%Y-%m"
            ).dt.strftime("%b %Y")
            mdf["Net"] = mdf["Income"] - mdf["Expenses"]
            mdf["Rate"] = (
                mdf["Net"] / mdf["Income"].where(mdf["Income"] > 0) * 100
            )

            tab_flow, tab_net, tab_rate = st.tabs(
                ["Income vs expenses", "Net savings", "Savings rate"]
            )

            with tab_flow:
                fig = go.Figure()
                fig.add_trace(
                    go.Scatter(
                        x=mdf["Label"],
                        y=mdf["Income"],
                        name="Income",
                        mode="lines+markers",
                        line=dict(color=COLORS["income"], width=3),
                        marker=dict(size=7),
                        fill="tozeroy",
                        fillcolor="rgba(120,168,144,0.08)",
                        hovertemplate="Income: ₸%{y:,.0f}<extra></extra>",
                    )
                )
                fig.add_trace(
                    go.Scatter(
                        x=mdf["Label"],
                        y=mdf["Expenses"],
                        name="Expenses",
                        mode="lines+markers",
                        line=dict(color=COLORS["expense"], width=3),
                        marker=dict(size=7),
                        fill="tozeroy",
                        fillcolor="rgba(193,126,126,0.08)",
                        hovertemplate="Expenses: ₸%{y:,.0f}<extra></extra>",
                    )
                )
                style_fig(fig, height=320)
                fig.update_layout(hovermode="x unified")
                plot(fig, key="analytics_flow")

            with tab_net:
                fig = go.Figure(
                    go.Bar(
                        x=mdf["Label"],
                        y=mdf["Net"],
                        marker_color=[
                            COLORS["income"] if value >= 0 else COLORS["expense"]
                            for value in mdf["Net"]
                        ],
                        hovertemplate="Net: ₸%{y:,.0f}<extra></extra>",
                    )
                )
                style_fig(fig, height=320, legend=False)
                fig.update_layout(bargap=0.45)
                plot(fig, key="analytics_net")

            with tab_rate:
                fig = go.Figure(
                    go.Scatter(
                        x=mdf["Label"],
                        y=mdf["Rate"],
                        mode="lines+markers",
                        line=dict(color=COLORS["accent"], width=3),
                        marker=dict(size=7),
                        hovertemplate="Savings rate: %{y:.1f}%<extra></extra>",
                    )
                )
                style_fig(fig, height=320, legend=False)
                fig.update_yaxes(tickprefix="", ticksuffix="%", tickformat=".0f")
                plot(fig, key="analytics_rate")
        else:
            callout("info", "No monthly data yet.")

category_data = get_expenses_by_category_period(start_date, end_date)

with right:
    with st.container(border=True):
        section_title("Spending mix", period)

        if category_data:
            plot(
                donut_chart(
                    [row[0] for row in category_data],
                    [row[1] for row in category_data],
                    height=340,
                ),
                key="analytics_donut",
            )
        else:
            callout("info", "No expenses in this period.")

st.write("")

# =========================
# CATEGORY RANKING + HIGHLIGHTS
# =========================

left, right = st.columns([1.2, 1])

with left:
    with st.container(border=True):
        section_title("Expenses by category", period)

        if category_data:
            cdf = pd.DataFrame(
                category_data, columns=["Category", "Expenses"]
            ).sort_values("Expenses")

            total = cdf["Expenses"].sum()

            fig = go.Figure(
                go.Bar(
                    x=cdf["Expenses"],
                    y=cdf["Category"],
                    orientation="h",
                    marker_color=[category_color(c) for c in cdf["Category"]],
                    text=[f"{value / total:.0%}" for value in cdf["Expenses"]],
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate="%{y}: ₸%{x:,.0f}<extra></extra>",
                )
            )
            style_fig(
                fig,
                height=max(240, 44 * len(cdf) + 40),
                legend=False,
                horizontal=True,
            )
            fig.update_layout(bargap=0.4, margin=dict(l=4, r=40, t=8, b=4))
            plot(fig, key="analytics_categories")
        else:
            callout("info", "No expenses found for this period.")

with right:
    with st.container(border=True):
        section_title("Highlights", period)

        top_category = get_top_expense_category(start_date, end_date)
        largest = get_largest_expense(start_date, end_date)
        average = get_average_daily_spending(start_date, end_date)

        if top_category:
            stat_row(
                "Top category",
                format_money(top_category[1]),
                top_category[0],
            )

        if largest:
            largest_category, largest_amount, largest_desc, largest_date = largest
            stat_row(
                "Largest expense",
                format_money(largest_amount),
                f"{largest_category} · {largest_desc or 'No description'}"
                f" · {largest_date}",
            )

        if average:
            stat_row(
                "Average per spending day",
                format_money(average),
                "Days with at least one expense",
            )

        if income > 0:
            stat_row(
                "Expense-to-income",
                f"{expenses / income:.0%}",
            )

        if not (top_category or largest or average or income > 0):
            callout("info", "Nothing to highlight for this period yet.")

        if savings_rate is not None:
            st.write("")
            if savings_rate >= 20:
                callout(
                    "success",
                    "You kept more than 20% of your income this period.",
                )
            elif savings_rate >= 0:
                callout(
                    "info",
                    "You spent less than you earned. Raising your savings "
                    "rate is the next step.",
                )
            else:
                callout(
                    "warning",
                    "Your expenses exceeded your income in this period.",
                )
