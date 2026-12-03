
def get_financial_insights(
    total_income,
    total_expenses,
    category_expenses,
    budgets
):
    insights = []

    # Income and expense comparison

    if total_income > 0:

        savings = total_income - total_expenses

        savings_rate = (
            savings / total_income
        ) * 100

        if savings > 0:
            insights.append(
                f"You saved {savings:,.0f} KZT "
                f"({savings_rate:.1f}% of your income)."
            )

        elif savings < 0:
            insights.append(
                f"Your expenses exceed your income "
                f"by {abs(savings):,.0f} KZT."
            )

        else:
            insights.append(
                "Your income equals your expenses."
            )

    else:
        insights.append(
            "You have no recorded income in this period."
        )

    # Highest spending category

    if category_expenses:

        top_category = max(
            category_expenses,
            key=lambda x: x[1]
        )

        insights.append(
            f"Your highest spending category is "
            f"{top_category[0]} "
            f"({top_category[1]:,.0f} KZT)."
        )

    # Budget analysis

    for category, budget, spent in budgets:

        if budget > 0:

            usage = (spent / budget) * 100

            if usage > 100:
                insights.append(
                    f"You exceeded your {category} budget "
                    f"by {spent - budget:,.0f} KZT."
                )

            elif usage >= 80:
                insights.append(
                    f"Warning: You have used "
                    f"{usage:.1f}% of your {category} budget."
                )

    return insights
