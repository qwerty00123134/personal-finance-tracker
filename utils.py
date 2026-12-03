"""Shared constants and helpers (no layout code here)."""

import calendar
from datetime import date, timedelta

import streamlit as st

from database import get_transactions

EXPENSE_CATEGORIES = [
    "Food",
    "Transport",
    "Rent",
    "Shopping",
    "Bills",
    "Entertainment",
    "Health",
    "Other",
]

INCOME_CATEGORIES = [
    "Salary",
    "Freelance",
    "Business",
    "Investment",
    "Other",
]

PERIODS = ["This month", "Last month", "Last 3 months"]


def format_money(amount):
    amount = amount or 0
    sign = "-" if amount < 0 else ""
    return f"{sign}₸ {abs(amount):,.0f}"


def _shift_month(year, month, delta):
    index = year * 12 + (month - 1) + delta
    return index // 12, index % 12 + 1


def get_period_dates(period):
    """Return (start, end) as ISO strings for a named reporting period."""
    today = date.today()

    if period == "This month":
        start, end = today.replace(day=1), today

    elif period == "Last month":
        end = today.replace(day=1) - timedelta(days=1)
        start = end.replace(day=1)

    else:  # Last 3 months: current month and the two before it
        year, month = _shift_month(today.year, today.month, -2)
        start, end = date(year, month, 1), today

    return start.isoformat(), end.isoformat()


def month_options(count=12):
    """Newest-first list of 'YYYY-MM' strings."""
    today = date.today()
    return [
        f"{year:04d}-{month:02d}"
        for year, month in (
            _shift_month(today.year, today.month, -i) for i in range(count)
        )
    ]


def month_label(month):
    """'2026-12' -> 'December 2026'."""
    year, number = map(int, month.split("-"))
    return f"{calendar.month_name[number]} {year}"


def month_bounds(month):
    """'2026-12' -> ('2026-12-01', '2026-12-31')."""
    year, number = map(int, month.split("-"))
    last_day = calendar.monthrange(year, number)[1]
    return (
        date(year, number, 1).isoformat(),
        date(year, number, last_day).isoformat(),
    )


def spending_pace(month):
    """Cumulative expenses per day of a month, plus an end-of-month projection.

    The projection (current month only) extends today's average daily pace
    to the last day of the month.
    """
    year, number = map(int, month.split("-"))
    days_in_month = calendar.monthrange(year, number)[1]

    today = date.today()
    is_current = (today.year, today.month) == (year, number)
    elapsed = today.day if is_current else days_in_month

    daily = {}
    for _, tx_type, _, amount, _, tx_date in get_transactions():
        if tx_type == "Expense" and tx_date.startswith(month):
            day = int(tx_date[8:10])
            if day <= elapsed:
                daily[day] = daily.get(day, 0) + amount

    days = list(range(1, elapsed + 1))
    cumulative = []
    running = 0
    for day in days:
        running += daily.get(day, 0)
        cumulative.append(running)

    projected = None
    if is_current and 0 < elapsed < days_in_month and running > 0:
        projected = running / elapsed * days_in_month

    return {
        "days": days,
        "cumulative": cumulative,
        "spent": running,
        "days_in_month": days_in_month,
        "elapsed": elapsed,
        "projected": projected,
    }


# A message set right before st.rerun() would vanish immediately, so it is
# kept in session state and shown as a toast on the next run.

def flash(message, icon=None):
    st.session_state["_flash"] = (message, icon)


def show_flash():
    item = st.session_state.pop("_flash", None)
    if item:
        st.toast(item[0], icon=item[1])
