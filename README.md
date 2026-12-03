[README.md](https://github.com/user-attachments/files/35805134/README.md)
# Personal Finance Tracker

A personal finance web app built with Python and Streamlit. Record your income and expenses, set monthly and category budgets, and see where your money goes with charts and short text insights. All data is stored locally in a SQLite database. The default currency is Kazakhstani tenge (₸).

## Features

- **Overview** – balance, income, expenses and remaining budget, a 6-month chart, spending by category and the latest transactions.
- **Transactions** – add income or expenses, filter and search the history, delete a record by selecting its row.
- **Budgets** – a monthly spending limit and limits per category, progress bars, and a spending pace chart with a projection to the end of the month.
- **Analytics** – monthly trends (income vs expenses, net savings, savings rate), spending mix, the top category, the largest expense and the average spending per day.
- **Insights** – plain-language observations such as savings, the highest spending category and budget warnings.
- **Settings** – database overview and export to CSV or Excel.

## Tech stack

- Python
- Streamlit (interface and navigation)
- SQLite (storage)
- pandas (data processing)
- Plotly (charts)
- openpyxl (Excel export)

## Project structure

```
app.py                     entry point, navigation and sidebar
database.py                SQLite tables and all SQL queries
insights.py                rule-based text insights
styles.py                  theme CSS, cards, progress bars, chart styling
utils.py                   categories, money formatting, date helpers
views/                     one file per page
.streamlit/config.toml     dark theme
```

## Run locally

```
git clone https://github.com/<your-username>/personal-finance-tracker.git
cd personal-finance-tracker
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

On macOS or Linux, activate the environment with `source venv/bin/activate`.

The first run creates an empty `finance.db` next to `app.py`. Your data stays on your computer and is not part of this repository.

## Ideas for the future

- Edit existing transactions
- Import transactions from a bank statement (CSV)
- Savings goals and recurring payments
