from typing import Protocol, List, Optional
from datetime import datetime
from  backend.domain.models import Transaction, Account

class TransactionRepositoryPort(Protocol):
    def get_transactions(
        self, 
        file_path: str, 
        start_date: Optional[datetime] = None, 
        end_date: Optional[datetime] = None
    ) -> List[Transaction]:
        """Carica e filtra le transazioni da una sorgente dati"""
        ...