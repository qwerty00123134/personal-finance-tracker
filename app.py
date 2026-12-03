import streamlit as st

from database import get_financial_summary
from styles import inject_css, metric_card
from utils import format_money, show_flash

st.set_page_config(
    page_title="Personal Finance Tracker",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_css()

pages = [
    st.Page(
        "views/overview.py",
        title="Overview",
        icon=":material/dashboard:",
        default=True,
    ),
    st.Page(
        "views/transactions.py",
        title="Transactions",
        icon=":material/receipt_long:",
    ),
    st.Page(
        "views/budgets.py",
        title="Budgets",
        icon=":material/savings:",
    ),
    st.Page(
        "views/analytics.py",
        title="Analytics",
        icon=":material/bar_chart:",
    ),
    st.Page(
        "views/financial_insights.py",
        title="Insights",
        icon=":material/lightbulb:",
    ),
    st.Page(
        "views/settings.py",
        title="Settings",
        icon=":material/settings:",
    ),
]

navigation = st.navigation(pages)

with st.sidebar:
    _, _, total_balance = get_financial_summary()
    st.write("")
    metric_card("Total balance", format_money(total_balance), "All time")
    st.caption("Personal Finance Tracker · v1.0")

show_flash()
navigation.run()
