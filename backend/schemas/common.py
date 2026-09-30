# backend/schemas/common.py
# Shared allowed values.
from typing import Literal

TransactionType = Literal["income", "expense"]
#Frequency = Literal["daily", "weekly", "monthly", "yearly"]
#CategorySource = Literal["user", "ml"]
#AnalysisType = Literal["forecast", "anomaly", "categorization"]