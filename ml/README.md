# ML Component 

The ML component currently contains three functions:

* Transaction categorisation
* Financial spending forecasting
* Anomaly detection

`generate_forecast_data.py` is used to generate dummy transaction data for testing the forecasting and anomaly detection functions.

## Project Structure

```text
ml/
├── data/
│   ├── transactions.csv
│   └── forecast_transactions.csv
├── models/
├── src/
│   ├── train_classifier.py
│   ├── predict.py
│   ├── generate_forecast_data.py
│   ├── train_forecast.py
│   └── detect_anomalies.py
└── requirements.txt
```

# Setup

1. Ensure Python is installed.

2. Create a virtual environment from the `ml` directory:
`python -m venv .venv`

3. Activate the virtual environment:
`.venv\Scripts\Activate.ps1`

4. Install required packages:
`pip install pandas scikit-learn`


# Transaction Categorisation

1. Run the classifier:
`python src/train_classifier.py`

2. The classifier uses:
* TF-IDF
* Logistic Regression

3. The model predicts categories based on transaction descriptions, for example:
`McDonald's → Food`
`Netflix → Entertainment`
`SMRT → Transport`

4. The current classifier uses a 70/30 train/test split.

5. Evaluation metrics include:
* Accuracy
* Precision
* Recall
* F1-score

6. The current web application allows users to manually select a category. The ML classifier is currently a standalone prototype and can be integrated later for automatic category suggestions.


# Forecasting

1. Generate the development dataset:
`python src/generate_forecast_data.py`

2. This creates:
`data/forecast_transactions.csv`

3. Run the forecasting model:
`python src/train_forecast.py`

4. The forecasting process:
* Filters expense transactions
* Calculates total spending per month
* Uses the first 9 months for training
* Uses the last 3 months for testing
* Trains a Linear Regression model
* Calculates Mean Absolute Error (MAE)
* Predicts spending for the next month

# Anomaly Detection

1. Make sure `forecast_transactions.csv` has been generated.

2. Run:
`python src/detect_anomalies.py`

3. The model uses Isolation Forest to identify potentially unusual expense transactions.

4. The current model uses:
`contamination=0.05`

5. The script displays:
* Transaction date
* Description
* Category
* Amount
* Total expense transactions
* Number of potential anomalies

The detected transactions are considered potentially unusual and are not confirmed fraudulent transactions.

# ML Data

`transactions.csv`
* Used for transaction categorisation.
* Contains transaction description, amount and category.

`forecast_transactions.csv`
* Generated using `generate_forecast_data.py`.
* Contains simulated transaction data from October 2025 to September 2026.
* Used for forecasting and anomaly detection.

The current datasets are for development/testing only and are not representative of the final system.

# Future Development
* Expand the training datasets
* Save trained ML models
* Improve transaction categorisation
* Improve anomaly detection using more transaction features
* Improve forecasting accuracy
* Recurring payment detection
* Budget recommendations
* Integrate ML functions with the FastAPI backend
* Connect ML outputs to the MySQL database and React frontend
