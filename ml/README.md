ML Component – Personal Financial Management Web Application

Overview

This folder contains the Machine Learning component for the Personal Financial Management Web Application.

The ML component will eventually support:

Transaction categorisation
Financial forecasting
Anomaly detection
Recurring payment detection
Budget recommendations

The current implementation focuses on transaction categorisation.

Current Implementation

The current prototype uses:

Python
pandas
scikit-learn
TF-IDF
Logistic Regression

The model takes a transaction description as input and predicts a financial category.

Example:

"McDonald's" → Food
"Netflix" → Entertainment
"SMRT" → Transport
"IKEA" → Shopping
Project Structure
ml/
├── data/
│   └── transactions.csv
├── models/
├── src/
│   ├── train_classifier.py
│   └── predict.py
└── requirements.txt
Folders

data/
Contains the current development/training dataset.

models/
Will contain trained ML models.

src/
Contains Python source code for training and prediction.

Dataset

The current transactions.csv is a small development dataset used to test the ML pipeline.

It contains:

Transaction description
Transaction amount
Transaction category

Example:

description,amount,category
McDonald's,8.50,Food
Netflix,17.98,Entertainment
SMRT,2.10,Transport
Important

The current dataset is only for development/testing. It is too small to represent the performance of the final ML system.

A larger and more realistic dataset will be required for proper model training and evaluation.

Setup

Make sure Python is installed.

Create a virtual environment from the ml directory:

python -m venv .venv

Activate it:

.venv\Scripts\Activate.ps1

Install the required packages:

pip install pandas scikit-learn
Running the Classifier

From the ml directory:

python src/train_classifier.py

The script will:

Load the transaction dataset
Separate descriptions and categories
Split the data into training and testing sets
Convert transaction descriptions using TF-IDF
Train a Logistic Regression classifier
Predict categories for the test data
Calculate evaluation metrics
Train/Test Split

The current prototype uses:

test_size=0.3

This means approximately:

70% of the data is used for training
30% of the data is used for testing

The test data is not used to train the model, allowing us to evaluate how well the model performs on unseen transactions.

Current ML Pipeline
Transaction Dataset
        ↓
Data Loading
        ↓
Train/Test Split
        ↓
TF-IDF Vectorisation
        ↓
Logistic Regression
        ↓
Prediction
        ↓
Model Evaluation
Evaluation

The classifier currently reports:

Accuracy
Precision
Recall
F1-score

These metrics are used to evaluate how well the model predicts transaction categories.

Because the current dataset is very small, these metrics should not be considered representative of the final system.

Future Integration

The current prototype reads transaction data from a CSV file because the backend and database are still under development.

In the final system, transaction data is expected to come from the backend/database.

Expected workflow:

React Frontend
      ↓
FastAPI Backend
      ↓
MySQL Database
      ↓
Transaction Data
      ↓
ML Model
      ↓
Predicted Category
      ↓
Database
      ↓
React Frontend

The CSV dataset is therefore a temporary development/training resource and is not intended to be the final source of user transaction data.

Future ML Development

Planned ML development:

1. Transaction Categorisation

Automatically classify transactions into categories such as:

Food
Groceries
Transport
Entertainment
Shopping
Rent
Income
2. Anomaly Detection

Identify transactions that significantly differ from a user's normal spending behaviour.

Potential algorithm:

Isolation Forest
3. Financial Forecasting

Predict future cash flow and account balance using historical transactions.

Potential approaches include:

Moving Average
Regression models
Random Forest / Gradient Boosting
Time-series models
4. Recurring Payment Detection

Identify recurring transactions such as:

Rent
Netflix
Spotify
Insurance
Subscriptions
5. Budget Recommendations

Combine predicted spending with user-defined financial goals and constraints to generate personalised budget suggestions.

Current Status

Completed

Initial transaction dataset
ML development environment
Transaction classification prototype
TF-IDF preprocessing
Logistic Regression classifier
Train/test split
Initial model evaluation

Next Steps

Expand and improve the dataset
Save trained model
Create prediction script
Test with new/unseen transactions
Develop anomaly detection
Develop financial forecasting
Integrate ML with FastAPI backend