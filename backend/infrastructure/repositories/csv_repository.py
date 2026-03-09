# src/backend/infrastructure/repositories/csv_repository.py
import pandas as pd
from datetime import datetime
from  backend.domain.models import Transaction
from  backend.domain.models import Category_of_outcome, Category_of_income

class SingleCSVRepository:
    def __init__(self, file_path: str):
        self.file_path = file_path

    def load_all(self) -> list[Transaction]:
        df = pd.read_csv(self.file_path)
        transactions = []
        
        for _, row in df.iterrows():
            cat_value = row['category']

            category_enum = next(
                (c for c in list(Category_of_outcome) + list(Category_of_income) if c.value == cat_value), 
                Category_of_outcome.UNCATEGORIZED
            )
            
            txn = Transaction(
                date=pd.to_datetime(row['date']),
                amount=float(row['amount']),
                description=str(row['description']),
                category=category_enum,
                is_income=bool(row['is_income']),
                is_fixed=bool(row.get('is_fixed', False)) 
            )
            transactions.append(txn)
            
        return transactions