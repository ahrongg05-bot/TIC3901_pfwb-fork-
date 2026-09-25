# Personal Finance Web App
mysql -h mysql-cc9effd-ahrongg05-8830.b.aivencloud.com -P 16529 -u avnadmin -p


## Dashboard Design

**Designer:** Yanti

[Figma Dashboard Design](https://www.figma.com/design/E8p0gtEw41slVCz4uxi8ib/TIC3901-%E2%80%93-Personal-Finance-Web-App?node-id=4001-148&t=bOfBztF43hFVNG53-1)

---

# Scrum Sprint 2

**Period:** 13–20 September 2026

## Database Schema

![Scrum Sprint 2 Tables](image.png)

### DBML Schema

```dbml
Table users {
  id int [pk, increment]
  username varchar(100) [not null, unique]
  email varchar(255) [not null, unique]
  password_hash varchar(255) [not null]
  created_at datetime [default: `CURRENT_TIMESTAMP`]
}

Table categories {
  id int [pk, increment]
  name varchar(100) [not null, unique]
}

Table transactions {
  id int [pk, increment]
  user_id int [not null]
  category_id int
  transaction_date date [not null]
  description text
  amount decimal(10,2) [not null]
  transaction_type varchar(50) [not null]
  created_at datetime [default: `CURRENT_TIMESTAMP`]
}

Table analysis_results {
  id int [pk, increment]
  user_id int [not null]
  analysis_type varchar(100) [not null]
  result text
  created_at datetime [default: `CURRENT_TIMESTAMP`]
}

Ref: transactions.user_id > users.id
Ref: transactions.category_id > categories.id
Ref: analysis_results.user_id > users.id
```

---

# Scrum Sprint 3
**Period:** 21–28 September 2026
## Database Updates

Sprint 3 extends the existing database schema to support:

- ML/AI transaction categorisation
- Category-specific analysis results
- User budgets
- Recurring transactions

## 1. Update `transactions` Table

Two new columns were added to store ML/AI categorisation information:

- `category_source`
- `category_confidence`

```sql
ALTER TABLE transactions
ADD COLUMN category_source VARCHAR(20),
ADD COLUMN category_confidence DECIMAL(5,4);
```

### Purpose

`category_source` identifies where the transaction category came from, for example:

- User input
- Rule-based categorisation
- Machine learning model

`category_confidence` stores the confidence score produced by the categorisation model.

---

## 2. Update `analysis_results` Table

A new `category_id` column was added so that an analysis result can optionally be associated with a specific category.

```sql
ALTER TABLE analysis_results
ADD COLUMN category_id INT,
ADD CONSTRAINT fk_analysis_category
    FOREIGN KEY (category_id)
    REFERENCES categories(id);
```

---

## 3. Create `budgets` Table

The `budgets` table stores spending budgets created by users for specific categories and date ranges.

```sql
CREATE TABLE budgets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    category_id INT NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(id),

    FOREIGN KEY (category_id)
        REFERENCES categories(id)
);
```

---

## 4. Create `recurring_transactions` Table

The `recurring_transactions` table stores transactions that occur repeatedly, such as subscriptions, bills, salary, or loan payments.

```sql
CREATE TABLE recurring_transactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    category_id INT,
    description VARCHAR(255),
    amount DECIMAL(10,2) NOT NULL,
    transaction_type VARCHAR(50) NOT NULL,
    frequency VARCHAR(50) NOT NULL,
    next_date DATE,
    active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(id),

    FOREIGN KEY (category_id)
        REFERENCES categories(id)
);
```

---

## Sprint 3 Summary

During Sprint 3:

- Created the `budgets` table
- Created the `recurring_transactions` table
- Added `category_source` to `transactions`
- Added `category_confidence` to `transactions`
- Added `category_id` to `analysis_results`

## Updated Database Schema

![Scrum Sprint 3 Table Update](image-1.png)


The following changes were added to the database schema:

| Table | Change | Type / Details |
|---|---|---|
| `transactions` | Added `category_source` | `VARCHAR(20)` |
| `transactions` | Added `category_confidence` | `DECIMAL(5,4)` |
| `analysis_results` | Added `category_id` | `INT`, FK → `categories.id` |
| `budgets` | Added new table | Budget management |
| `recurring_transactions` | Added new table | Recurring income and expenses |

## Database Changes Explained

### 1. `category_source` — Transactions

`category_source` identifies **where the transaction's category came from**.

For example:

> McDonald's → Category: `Food` → Source: `AI`

If the user later changes the category manually:

> McDonald's → Category: `Dining` → Source: `User`

This allows us to distinguish between **ML-generated categories** and **user-selected categories**, which is useful for ML categorisation and future model improvement.

---

### 2. `category_confidence` — Transactions

`category_confidence` stores **how confident the ML model is about its category prediction**.

For example:

| Transaction | Predicted Category | Confidence |
|---|---|---:|
| McDonald's | Food | 0.9500 |
| Shell | Transport | 0.8700 |

The **ML model calculates the confidence score**, while the **backend saves the result into MySQL**.

```text
ML Model → Backend → MySQL
              ↓
      category_confidence
```

---

### 3. `category_id` — Analysis Results

Previously, an analysis result could indicate that spending had increased, but it could not clearly identify **which spending category caused the increase**.

Adding `category_id` allows each analysis result to reference a specific category.

For example:

> Spending increased by `$200`  
> Category: `Food`

`category_id` is a foreign key referencing:

```text
analysis_results.category_id → categories.id
```

<p align="center">
  <img src="image-2.png" alt="Category ID in analysis results" width="650">
</p>

---

### 4. `budgets` — New Table

The `budgets` table stores **how much a user plans or allows themselves to spend** for a particular category or period.

The key difference is:

> **Budget = Planned spending**  
> **Transaction = Actual money spent**

For example, a user may set a **$500 Food budget**, while the `transactions` table records how much the user actually spends on food.

<p align="center">
  <img src="image-3.png" alt="Budgets table" width="650">
</p>

---

### 5. `recurring_transactions` — New Table

The `recurring_transactions` table stores transactions that are **expected to happen repeatedly**, such as:

- Salary
- Rent
- Subscriptions
- Insurance
- Loan payments

The key difference is:

> **Recurring Transaction = Rule / Schedule**  
> **Transaction = Something that actually happened**

For example:

```text
Recurring Transaction
Salary → $3,000 → Monthly
              ↓
        Scheduled Rule

Transaction
Salary → $3,000 → 25 Sep 2026
              ↓
        Actual Occurrence
```

<p align="center">
  <img src="image-4.png" alt="Recurring transactions table" width="650">
</p>


==============================================================================================================

## ML Category Prediction Flow

When a user adds a transaction, the system can automatically predict its category using the trained ML model.

```text
User adds transaction
        ↓
FastAPI receives transaction description
        ↓
Description is sent to ML model
        ↓
ML model predicts category + confidence score
        ↓
Backend finds the predicted category in MySQL
        ↓
Transaction is saved
```

For an ML-predicted transaction, the database can store:

```text
category_id = predicted category ID
category_source = "ml"
category_confidence = 0.xx
```

For example:

```text
Description: FAIRPRICE XTRA
Predicted category: Groceries
Confidence: 0.91
category_source: ml
```

### Confidence Threshold

The system should not automatically trust every ML prediction.

| Confidence | Level | Action |
|---|---|---|
| `>= 0.80` | High | Automatically assign the predicted category |
| `0.50 - 0.79` | Medium | Suggest the predicted category to the user |
| `< 0.50` | Low | Ask the user to manually select a category |

This prevents low-confidence predictions from being stored as if they were confirmed categories.

---

## User-Selected vs ML-Predicted Categories

User-selected categories and ML-predicted categories should be treated differently.

For example:

```text
category_source = "user"
```

means the user manually selected or confirmed the category.

```text
category_source = "ml"
```

means the ML model automatically predicted the category.

This distinction is important because future ML models should preferably be trained using **confirmed or user-labelled transactions**, rather than blindly training the model using its own previous predictions.

Otherwise, incorrect ML predictions could be reused as training data and gradually reduce the quality of the model.

---

## How to Prepare Training Data

Training data is essentially a large collection of transaction descriptions together with their correct categories.

Example:

| Description | Category |
|---|---|
| FairPrice Finest | Groceries |
| NTUC FairPrice 123 | Groceries |
| FairPrice Xtra | Groceries |
| McDonald's Tampines | Dining |
| KFC Singapore | Dining |
| Shell Service Station | Transport |

### Step 1 — Decide the Categories

First, define the categories that the ML model is allowed to predict.

These categories should match the categories stored in the MySQL `categories` table.

Example:

```text
Groceries
Dining
Transport
Shopping
Entertainment
Utilities
Healthcare
Salary
```

### Step 2 — Create the Training Dataset

Create a CSV file containing transaction descriptions and their correct categories.

Example:

```csv
description,category
FairPrice Finest,Groceries
NTUC FairPrice 123,Groceries
FairPrice Xtra,Groceries
Cold Storage,Groceries
McDonald's Tampines,Dining
KFC Singapore,Dining
Shell Service Station,Transport
Grab Singapore,Transport
```

### Step 3 — Add Different Variations

The model should see different ways that the same merchant or transaction may appear.

For example, instead of only training with:

```text
FairPrice
```

include variations such as:

```text
FairPrice Finest
NTUC FairPrice
NTUC FairPrice 123
FairPrice Xtra
FairPrice Jurong
FairPrice Online
```

All of these can be labelled as:

```text
Groceries
```

This helps the model learn patterns instead of memorising only one exact description.

### Step 4 — Collect Enough Examples

A reasonable starting point is approximately:

```text
50 examples per category
```

For example, with 8 categories:

```text
8 categories × 50 examples
= approximately 400 training examples
```

More high-quality labelled data will generally improve the model.

The main goal is not just to have many examples, but to have **varied and correctly labelled examples** for every category.


=========================================================================================================
# 8. Test one new transaction

test_description = ["Burger King"]
expected_category = "Food"

prediction = model.predict(test_description)
probabilities = model.predict_proba(test_description)

predicted_category = prediction[0]

print("\n===== SINGLE TRANSACTION TEST =====")

print("Transaction:", test_description[0])
print("Expected Category:", expected_category)
print("Predicted Category:", predicted_category)

# Correct / wrong
if predicted_category == expected_category:
    print("Result: CORRECT")
    single_accuracy = 1.0
else:
    print("Result: WRONG")
    single_accuracy = 0.0

print("Single Example Accuracy:", single_accuracy)


# Show confidence
best_probability = max(probabilities[0])

print(
    "Prediction Confidence:",
    f"{best_probability:.2%}"
)


# Show probability for every category
print("\nCategory Probabilities:")

for category, probability in zip(
    model.classes_,
    probabilities[0]
):
    print(
        f"{category}: {probability:.2%}"
    )

=========================================================================================================
<p align="center">
  <img src="image-5.png" alt="Tested result of current model" width="500">
</p>