
import sqlite3

def create_connection():
    conn = sqlite3.connect("finance.db")
    return conn



def create_table():
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_type TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT,
            date TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            month TEXT PRIMARY KEY,
            amount REAL NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS category_budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            month TEXT NOT NULL,
            amount REAL NOT NULL,
            UNIQUE(category, month)
        )
    """)

    conn.commit()
    conn.close()



create_table()




def add_transaction(transaction_type, category, amount, description, date):
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO transactions
        (transaction_type, category, amount, description, date)
        VALUES (?, ?, ?, ?, ?)
    """, (transaction_type, category, amount, description, date))

    conn.commit()
    conn.close()


def get_transactions():
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM transactions
        ORDER BY date DESC, id DESC
    """)

    data = cursor.fetchall()
    conn.close()

    return data


def delete_transaction(transaction_id):
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM transactions WHERE id = ?",
        (transaction_id,)
    )

    conn.commit()
    conn.close()


def get_financial_summary():
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            SUM(CASE WHEN transaction_type = 'Income' THEN amount ELSE 0 END),
            SUM(CASE WHEN transaction_type = 'Expense' THEN amount ELSE 0 END)
        FROM transactions
    """)

    result = cursor.fetchone()
    conn.close()

    total_income = result[0] or 0
    total_expense = result[1] or 0
    balance = total_income - total_expense

    return total_income, total_expense, balance

def get_expenses_by_category():
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT category, SUM(amount)
        FROM transactions
        WHERE transaction_type = 'Expense'
        GROUP BY category
        ORDER BY SUM(amount) DESC
    """)

    data = cursor.fetchall()
    conn.close()

    return data


def get_summary_by_period(start_date, end_date):
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            SUM(CASE WHEN transaction_type = 'Income' THEN amount ELSE 0 END),
            SUM(CASE WHEN transaction_type = 'Expense' THEN amount ELSE 0 END)
        FROM transactions
        WHERE date BETWEEN ? AND ?
    """, (start_date, end_date))

    result = cursor.fetchone()
    conn.close()

    total_income = result[0] or 0
    total_expense = result[1] or 0
    balance = total_income - total_expense

    return total_income, total_expense, balance


def get_expenses_by_category_period(start_date, end_date):
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT category, SUM(amount)
        FROM transactions
        WHERE transaction_type = 'Expense'
          AND date BETWEEN ? AND ?
        GROUP BY category
        ORDER BY SUM(amount) DESC
    """, (start_date, end_date))

    data = cursor.fetchall()
    conn.close()

    return data


def get_transactions_by_period(start_date, end_date):
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM transactions
        WHERE date BETWEEN ? AND ?
        ORDER BY date DESC, id DESC
    """, (start_date, end_date))

    data = cursor.fetchall()
    conn.close()

    return data


def get_monthly_summary():
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            SUBSTR(date, 1, 7) AS month,
            SUM(
                CASE
                    WHEN transaction_type = 'Income'
                    THEN amount ELSE 0
                END
            ) AS total_income,
            SUM(
                CASE
                    WHEN transaction_type = 'Expense'
                    THEN amount ELSE 0
                END
            ) AS total_expenses
        FROM transactions
        WHERE date >= DATE('now', 'start of month', '-5 months')
        GROUP BY SUBSTR(date, 1, 7)
        ORDER BY month
    """)

    data = cursor.fetchall()
    conn.close()

    return data

def set_monthly_budget(month, amount):
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO budgets (month,amount)
        VALUES (?, ?)
        ON CONFLICT(month)
        DO UPDATE SET amount = excluded.amount
    """, (month, amount))

    conn.commit()
    conn.close()

def get_monthly_budget(month):
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT amount
        FROM budgets
        WHERE month = ?
    """, (month,))

    result = cursor.fetchone()
    conn.close()

    return result[0] if result else 0


def get_largest_expense(start_date, end_date):
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT category, amount, description, date
        FROM transactions
        WHERE transaction_type = 'Expense'
          AND date BETWEEN ? AND ?
        ORDER BY amount DESC
        LIMIT 1
    """, (start_date, end_date))

    result = cursor.fetchone()
    conn.close()

    return result


def get_average_daily_spending(start_date, end_date):
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COALESCE(SUM(amount), 0),
            COUNT(DISTINCT date)
        FROM transactions
        WHERE transaction_type = 'Expense'
          AND date BETWEEN ? AND ?
    """, (start_date, end_date))

    total_expenses, active_days = cursor.fetchone()
    conn.close()

    if active_days == 0:
        return 0

    return total_expenses / active_days


def get_top_expense_category(start_date, end_date):
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT category, SUM(amount) AS total
        FROM transactions
        WHERE transaction_type = 'Expense'
          AND date BETWEEN ? AND ?
        GROUP BY category
        ORDER BY total DESC
        LIMIT 1
    """, (start_date, end_date))

    result = cursor.fetchone()
    conn.close()

    return result



def get_monthly_financial_performance():
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            SUBSTR(date, 1, 7) AS month,

            SUM(
                CASE
                    WHEN transaction_type = 'Income'
                    THEN amount ELSE 0
                END
            ) AS income,

            SUM(
                CASE
                    WHEN transaction_type = 'Expense'
                    THEN amount ELSE 0
                END
            ) AS expenses

        FROM transactions

        GROUP BY SUBSTR(date, 1, 7)
        ORDER BY month
    """)

    data = cursor.fetchall()
    conn.close()

    return data


# CATEGORY BUDGET MANAGEMENT

def set_category_budget(category, month, amount):
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO category_budgets
        (category, month, amount)
        VALUES (?, ?, ?)
        ON CONFLICT(category, month)
        DO UPDATE SET amount = excluded.amount
    """, (category, month, amount))

    conn.commit()
    conn.close()


def get_category_budgets(month):
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT category, amount
        FROM category_budgets
        WHERE month = ?
        ORDER BY category
    """, (month,))

    data = cursor.fetchall()
    conn.close()

    return data


def delete_category_budget(category, month):
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM category_budgets
        WHERE category = ? AND month = ?
    """, (category, month))

    conn.commit()
    conn.close()


def get_category_expenses_for_month(month):
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT category, COALESCE(SUM(amount), 0)
        FROM transactions
        WHERE transaction_type = 'Expense'
          AND date >= ? 
          AND date < DATE(?, '+1 month')
        GROUP BY category
    """, (month + "-01", month + "-01"))

    data = cursor.fetchall()
    conn.close()

    return data
