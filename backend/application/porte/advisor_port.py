from typing import Protocol
from backend.domain.models import FinancialReport

class AIAdvisorPort(Protocol):
    def get_financial_advice(self, report: FinancialReport) -> str:
        """Genera consigli basati sui dati del report"""
        ...