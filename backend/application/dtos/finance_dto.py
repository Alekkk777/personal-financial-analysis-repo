
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class AnalysisRequestDTO:
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    account_name: Optional[str] = "Tutti i Conti"