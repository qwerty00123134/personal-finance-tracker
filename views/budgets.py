import plotly.graph_objects as go
import streamlit as st

from database import (
    delete_category_budget,
    get_category_budgets,
    get_category_expenses_for_month,
    get_monthly_budget,
    set_category_budget,
    set_monthly_budget,
)
from styles import (
    COLORS,
    budget_bar,
    callout,
    metric_card,
    page_header,
    plot,
    section_title,
    style_fig,
)
from utils import (
    EXPENSE_CATEGORIES,
    flash,
    format_money,
    month_label,
    month_options,
    spending_pace,
)

# =========================
# HEADER
# =========================

head, control = st.columns([3, 1], vertical_alignment="center")

with head:
    page_header(
        "Budgets",
        "Set spending limits and keep an eye on them.",
    )

with control:
    month = st.selectbox(
        "Month",
        month_options(12),
        format_func=month_label,
        label_visibility="collapsed",
        key="budget_month",
    )

# =========================
# DATA
# =========================

monthly_budget = get_monthly_budget(month)
category_budgets = get_category_budgets(month)
spent_by_category = dict(get_category_expenses_for_month(month))
total_spent = sum(spent_by_category.values())
remaining = monthly_budget - total_spent

# =========================
# OVERVIEW
# =========================

st.write("")

c1, c2, c3 = st.columns(3)

with c1:
    metric_card(
        "Monthly limit",
        format_money(monthly_budget) if monthly_budget > 0 else "Not set",
        month_label(month),
        tone="accent" if monthly_budget > 0 else "neutral",
    )

with c2:
    metric_card("Spent", format_money(total_spent), month_label(month), tone="expense")

with c3:
    if monthly_budget > 0:
        metric_card(
            "Remaining",
            format_money(remaining),
            "Over the limit" if remaining < 0 else "Still available",
            tone="expense" if remaining < 0 else "income",
        )
    else:
        metric_card("Remaining", "—", "Set a monthly limit", tone="neutral")

# =========================
# SPENDING PACE
# =========================

pace = spending_pace(month)

st.write("")

with st.container(border=True):
    section_title("Spending pace", f"Cumulative spending · {month_label(month)}")

    if monthly_budget > 0:
        budget_bar("Monthly budget", total_spent, monthly_budget)

    if pace["spent"] > 0:
        days_in_month = pace["days_in_month"]

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=pace["days"],
                y=pace["cumulative"],
                name="Spent",
                mode="lines",
                line=dict(color=COLORS["accent"], width=3),
                fill="tozeroy",
                fillcolor="rgba(108,155,209,0.10)",
                hovertemplate="Day %{x}: ₸%{y:,.0f}<extra></extra>",
            )
        )

        if monthly_budget > 0:
            fig.add_trace(
                go.Scatter(
                    x=[1, days_in_month],
                    y=[monthly_budget, monthly_budget],
                    name="Limit",
                    mode="lines",
                    line=dict(color=COLORS["expense"], width=2, dash="dash"),
                    hovertemplate="Limit: ₸%{y:,.0f}<extra></extra>",
                )
            )

        if pace["projected"] is not None:
            fig.add_trace(
                go.Scatter(
                    x=[pace["elapsed"], days_in_month],
                    y=[pace["spent"], pace["projected"]],
                    name="Projection",
                    mode="lines",
                    line=dict(color=COLORS["warning"], width=2, dash="dot"),
                    hovertemplate="Projected: ₸%{y:,.0f}<extra></extra>",
                )
            )

        style_fig(fig, height=300)
        fig.update_xaxes(range=[1, days_in_month], dtick=5)
        plot(fig, key="budget_pace")

        projected = pace["projected"]
        if projected is not None:
            text = (
                "At the current pace you will spend about "
                f"{format_money(projected)} by the end of the month"
            )
            if monthly_budget > 0 and projected > monthly_budget:
                callout(
                    "warning",
                    f"{text}, {format_money(projected - monthly_budget)} "
                    "over your limit.",
                )
            elif monthly_budget > 0:
                callout("success", f"{text}, within your limit.")
            else:
                callout("info", f"{text}.")
    else:
        callout("info", "No expenses in this month yet.")

st.write("")

# =========================
# FORMS
# =========================

form_left, form_right = st.columns(2, gap="large")

with form_left:
    section_title("Monthly limit", "Total you plan to spend this month")

    with st.form("monthly_budget_form"):
        new_limit = st.number_input(
            "Spending limit (KZT)",
            min_value=0.0,
            value=float(monthly_budget),
            step=10000.0,
        )

        if st.form_submit_button("Save monthly limit", type="primary"):
            set_monthly_budget(month, new_limit)
            flash("Monthly limit saved", "✅")
            st.rerun()

with form_right:
    section_title("Category limit", "Add or update a limit for one category")

    with st.form("category_budget_form"):
        category = st.selectbox("Category", EXPENSE_CATEGORIES)

        category_limit = st.number_input(
            "Category limit (KZT)",
            min_value=0.01,
            value=10000.0,
            step=1000.0,
        )

        if st.form_submit_button("Save category limit", type="primary"):
            set_category_budget(category, month, category_limit)
            flash(f"{category} limit saved", "✅")
            st.rerun()

st.write("")

# =========================
# CATEGORY LIMITS
# =========================

with st.container(border=True):
    section_title("Category limits", month_label(month))

    if category_budgets:
        for name, limit in category_budgets:
            bar_col, button_col = st.columns([6, 1], vertical_alignment="center")

            with bar_col:
                budget_bar(name, spent_by_category.get(name, 0), limit)

            with button_col:
                if st.button("Remove", key=f"remove_budget_{month}_{name}"):
                    delete_category_budget(name, month)
                    flash(f"{name} limit removed", "🗑️")
                    st.rerun()

        limited = {name for name, _ in category_budgets}
        unlimited = {
            name: value
            for name, value in spent_by_category.items()
            if name not in limited and value > 0
        }

        if unlimited:
            st.write("")
            callout(
                "info",
                "Spending without a limit: "
                + ", ".join(
                    f"{name} {format_money(value)}"
                    for name, value in sorted(
                        unlimited.items(), key=lambda item: -item[1]
                    )
                ),
            )
    else:
        callout("info", "No category limits for this month yet.")
