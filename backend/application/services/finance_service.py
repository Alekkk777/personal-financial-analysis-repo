# src/backend/application/services/finance_service.py
import pandas as pd
from backend.domain.models import Transaction
from backend.application.porte.repository_port import TransactionRepositoryPort
from backend.application.dtos.finance_dto import AnalysisRequestDTO

class FinanceAnalyzerService:
    def __init__(self, repository):
        self.repository = repository

    def get_filtered_data(self, request: AnalysisRequestDTO) -> list[Transaction]:
        # Ora il repository restituisce oggetti Python veri e propri
        all_transactions = self.repository.load_all()
        
        filtered = []
        for txn in all_transactions:
            # Filtriamo usando gli oggetti Datetime
            if request.start_date and txn.date < request.start_date:
                continue
            if request.end_date and txn.date > request.end_date:
                continue
            filtered.append(txn)
            
        return filtered