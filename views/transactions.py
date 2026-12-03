from datetime import date

import pandas as pd
import streamlit as st

from database import add_transaction, delete_transaction, get_transactions
from styles import (
    COLORS,
    callout,
    page_header,
    section_title,
    table,
)
from utils import (
    EXPENSE_CATEGORIES,
    INCOME_CATEGORIES,
    flash,
    format_money,
)

page_header(
    "Transactions",
    "Record income and expenses, then review your history.",
)
st.write("")

form_col, history_col = st.columns([1, 2], gap="large")

# =========================
# ADD TRANSACTION
# =========================

with form_col:
    section_title("New transaction")

    # The type selector lives outside the form on purpose: widgets inside a
    # form do not rerun on change, so the category list would never update.
    transaction_type = st.radio(
        "Type",
        ["Expense", "Income"],
        horizontal=True,
        key="new_tx_type",
    )

    categories = (
        EXPENSE_CATEGORIES if transaction_type == "Expense" else INCOME_CATEGORIES
    )

    with st.form("add_transaction_form", clear_on_submit=True):
        category = st.selectbox("Category", categories)

        amount = st.number_input(
            "Amount (KZT)",
            min_value=0.01,
            value=1000.0,
            step=500.0,
        )

        transaction_date = st.date_input("Date", value=date.today())

        description = st.text_input(
            "Description",
            placeholder="Optional note",
        )

        submitted = st.form_submit_button("Save transaction", type="primary")

        if submitted:
            add_transaction(
                transaction_type,
                category,
                amount,
                description.strip(),
                transaction_date.isoformat(),
            )
            flash("Transaction saved", "✅")
            st.rerun()

# =========================
# HISTORY
# =========================

with history_col:
    section_title("History", "Select a row to delete it")

    rows = get_transactions()

    if not rows:
        callout(
            "info",
            "No transactions yet. Add your first one using the form.",
        )
    else:
        df = pd.DataFrame(
            rows,
            columns=["ID", "Type", "Category", "Amount", "Description", "Date"],
        )
        df["Description"] = df["Description"].fillna("")

        f1, f2, f3 = st.columns([1, 1, 1.4])

        with f1:
            type_filter = st.selectbox(
                "Type filter", ["All", "Income", "Expense"], key="tx_f_type"
            )

        with f2:
            category_filter = st.selectbox(
                "Category filter",
                ["All"] + sorted(df["Category"].unique().tolist()),
                key="tx_f_category",
            )

        with f3:
            search = st.text_input(
                "Search",
                placeholder="Search description…",
                key="tx_f_search",
            )

        view = df
        if type_filter != "All":
            view = view[view["Type"] == type_filter]
        if category_filter != "All":
            view = view[view["Category"] == category_filter]
        if search:
            view = view[
                view["Description"].str.contains(
                    search, case=False, regex=False
                )
            ]
        view = view.reset_index(drop=True)

        income_sum = view.loc[view["Type"] == "Income", "Amount"].sum()
        expense_sum = view.loc[view["Type"] == "Expense", "Amount"].sum()

        st.caption(
            f"{len(view)} transactions · income {format_money(income_sum)} "
            f"· expenses {format_money(expense_sum)}"
        )

        if view.empty:
            callout("info", "No transactions match these filters.")
        else:
            # expenses become negative so the sign and color tell the story
            shown = view.copy()
            shown["Amount"] = shown["Amount"].where(
                shown["Type"] == "Income", -shown["Amount"]
            )

            def amount_color(value):
                color = COLORS["income"] if value > 0 else COLORS["expense"]
                return f"color: {color}"

            def amount_text(value):
                sign = "+" if value > 0 else "-"
                return f"{sign}₸ {abs(value):,.0f}"

            styled = shown.style.map(
                amount_color, subset=["Amount"]
            ).format({"Amount": amount_text})

            # a new key after each delete resets the row selection
            version = st.session_state.setdefault("tx_table_version", 0)

            event = table(
                styled,
                hide_index=True,
                column_order=["Date", "Type", "Category", "Description", "Amount"],
                on_select="rerun",
                selection_mode="single-row",
                key=f"tx_table_{version}",
                height=420,
            )

            selected_rows = event.selection.rows if event else []

            if selected_rows:
                row = view.iloc[selected_rows[0]]
                st.write("")
                callout(
                    "danger",
                    f"Selected: {row['Category']} · {format_money(row['Amount'])}"
                    f" · {row['Date']}",
                )
                if st.button("Delete transaction", type="primary"):
                    delete_transaction(int(row["ID"]))
                    st.session_state["tx_table_version"] = version + 1
                    flash("Transaction deleted", "🗑️")
                    st.rerun()
