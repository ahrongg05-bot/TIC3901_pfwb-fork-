import pandas as pd
from pathlib import Path

from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error


BASE_DIR = Path(__file__).resolve().parent.parent


def get_forecast():
    # Load synthetic demo transactions
    data = pd.read_csv(
        BASE_DIR / "data" / "forecast_transactions.csv"
    )

    data["transaction_date"] = pd.to_datetime(
        data["transaction_date"]
    )

    # Keep expenses only
    expenses = data[
        data["transaction_type"] == "expense"
    ].copy()

    # Calculate total spending per month
    monthly_spending = (
        expenses
        .set_index("transaction_date")
        .resample("ME")["amount"]
        .sum()
        .reset_index()
    )

    if len(monthly_spending) < 4:
        raise ValueError(
            "At least 4 months of spending data are required."
        )

    monthly_spending["month_number"] = range(
        1, len(monthly_spending) + 1
    )

    X = monthly_spending[["month_number"]]
    y = monthly_spending["amount"]

    # Evaluate using the last 3 months
    X_train = X.iloc[:-3]
    X_test = X.iloc[-3:]
    y_train = y.iloc[:-3]
    y_test = y.iloc[-3:]

    evaluation_model = LinearRegression()
    evaluation_model.fit(X_train, y_train)

    predictions = evaluation_model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)

    # Retrain using all available months
    final_model = LinearRegression()
    final_model.fit(X, y)

    # Predict the month after the latest data
    next_month_number = len(monthly_spending) + 1
    forecast = final_model.predict(
        [[next_month_number]]
    )[0]

    forecast_date = (
        monthly_spending["transaction_date"].max()
        + pd.offsets.MonthEnd(1)
    )

    # Prepare historical data for the frontend
    history = []

    for _, row in monthly_spending.iterrows():
        history.append({
            "month": row["transaction_date"].strftime("%b %Y"),
            "amount": round(float(row["amount"]), 2)
        })

    return {
        "forecast_month": forecast_date.strftime("%b %Y"),
        "predicted_spending": round(
            max(0.0, float(forecast)), 2
        ),
        "mae": round(float(mae), 2),
        "history": history,
        "data_source": "Synthetic demo data"
    }


if __name__ == "__main__":
    result = get_forecast()

    print("\nForecast result:")
    print(result)