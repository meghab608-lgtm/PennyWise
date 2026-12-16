import pandas as pd

def calculate_summary(df):
    income = float(df.loc[df["type"] == "Income", "amount"].sum())
    expenses = float(df.loc[df["type"] == "Expense", "amount"].sum())
    return {
        "income": income,
        "expenses": expenses,
        "balance": income - expenses
    }

def category_breakdown(df):
    expenses = df[df["type"] == "Expense"]
    return (expenses.groupby("category", as_index=False)["amount"]
            .sum().rename(columns={"amount": "total"})
            .sort_values("total", ascending=False))

def monthly_trend(df):
    if df.empty:
        return pd.DataFrame(columns=["month", "type", "amount"])
    data = df.copy()
    data["month"] = pd.to_datetime(data["transaction_date"]).dt.to_period("M").astype(str)
    return (data.groupby(["month", "type"], as_index=False)["amount"]
            .sum().sort_values("month"))
