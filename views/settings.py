from io import BytesIO

import pandas as pd
import streamlit as st

from database import (
    get_financial_summary,
    get_monthly_financial_performance,
    get_transactions,
)
from styles import callout, metric_card, page_header, section_title, stat_row
from utils import format_money

page_header("Settings", "Data overview, export and app information.")

rows = get_transactions()
total_income, total_expenses, balance = get_financial_summary()

# =========================
# DATA OVERVIEW
# =========================

st.write("")

c1, c2, c3, c4 = st.columns(4)

with c1:
    metric_card("Transactions", f"{len(rows):,}", "Records in database", tone="accent")

with c2:
    metric_card("Total income", format_money(total_income), "All time", tone="income")

with c3:
    metric_card("Total expenses", format_money(total_expenses), "All time", tone="expense")

with c4:
    metric_card(
        "Balance",
        format_money(balance),
        "All time",
        tone="income" if balance >= 0 else "expense",
    )

st.write("")

# =========================
# EXPORT + ABOUT
# =========================

left, right = st.columns([1.3, 1], gap="large")

with left:
    with st.container(border=True):
        section_title(
            "Export data", "Download your records for backup or analysis"
        )

        if rows:
            df = pd.DataFrame(
                rows,
                columns=[
                    "ID",
                    "Transaction Type",
                    "Category",
                    "Amount",
                    "Description",
                    "Date",
                ],
            )

            st.download_button(
                "Download CSV",
                data=df.to_csv(index=False).encode("utf-8-sig"),
                file_name="finance_transactions.csv",
                mime="text/csv",
                key="download_csv",
            )

            buffer = BytesIO()
            with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
                df.to_excel(writer, sheet_name="Transactions", index=False)

                monthly = get_monthly_financial_performance()
                if monthly:
                    pd.DataFrame(
                        monthly, columns=["Month", "Income", "Expenses"]
                    ).to_excel(writer, sheet_name="Monthly", index=False)

            st.download_button(
                "Download Excel report",
                data=buffer.getvalue(),
                file_name="personal_finance_report.xlsx",
                mime=(
                    "application/vnd.openxmlformats-officedocument."
                    "spreadsheetml.sheet"
                ),
                key="download_xlsx",
            )
        else:
            callout("info", "No transactions to export yet.")

with right:
    with st.container(border=True):
        section_title("About")

        stat_row("Application", "Personal Finance Tracker")
        stat_row("Version", "1.0.0")
        stat_row("Currency", "KZT (₸)")
        stat_row("Storage", "Local SQLite · finance.db")
        stat_row("Built with", "Python · Streamlit · Plotly")
