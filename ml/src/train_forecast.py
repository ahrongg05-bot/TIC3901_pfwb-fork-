import pandas as pd
from pathlib import Path

from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error


# --------------------------------------------------
# Load data
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

data = pd.read_csv(
    BASE_DIR / "data" / "forecast_transactions.csv"
)

data["transaction_date"] = pd.to_datetime(data["transaction_date"])


# --------------------------------------------------
# Keep expenses only
# --------------------------------------------------

expenses = data[data["transaction_type"] == "expense"].copy()


# --------------------------------------------------
# Calculate total spending per month
# --------------------------------------------------

monthly_spending = (
    expenses
    .set_index("transaction_date")
    .resample("ME")["amount"]
    .sum()
    .reset_index()
)

monthly_spending["month_number"] = range(
    1, len(monthly_spending) + 1
)

print("\nMonthly spending:")
print(monthly_spending)


# --------------------------------------------------
# Prepare training data
# --------------------------------------------------

X = monthly_spending[["month_number"]]
y = monthly_spending["amount"]


# --------------------------------------------------
# Train/test split
# --------------------------------------------------

# Use the first 9 months for training
# and the last 3 months for testing.

X_train = X.iloc[:-3]
X_test = X.iloc[-3:]

y_train = y.iloc[:-3]
y_test = y.iloc[-3:]


# --------------------------------------------------
# Train model
# --------------------------------------------------

model = LinearRegression()

model.fit(X_train, y_train)


# --------------------------------------------------
# Test model
# --------------------------------------------------

y_pred = model.predict(X_test)

mae = mean_absolute_error(y_test, y_pred)


print("\nActual vs Predicted:")
for actual, predicted in zip(y_test, y_pred):
    print(
        f"Actual: ${actual:.2f} | "
        f"Predicted: ${predicted:.2f}"
    )

print(f"\nMean Absolute Error: ${mae:.2f}")


# --------------------------------------------------
# Predict next month
# --------------------------------------------------

next_month = [[len(monthly_spending) + 1]]

forecast = model.predict(next_month)[0]

print(
    f"\nPredicted spending for next month: "
    f"${forecast:.2f}"
)