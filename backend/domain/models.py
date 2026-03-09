# src/backend/domain/models.py
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class Category_of_outcome(Enum):
    SHOPPING = "Shopping"
    FOOD = "Alimentari"
    RENT = "Affitto/Casa"
    LEISURE = "Svago"
    TRANSPORT = "Trasporti"
    HEALTH = "Salute"               # <-- AGGIUNTO
    BANK_FEES = "Spese Bancarie"    # <-- AGGIUNTO
    UTILITIES = "Bollette/Utenze"   # <-- AGGIUNTO
    UNCATEGORIZED = "Non Categorizzato"

class Category_of_income(Enum):
    SALARY = "Stipendio"
    FAMILY_INCOME = "Introito Familiare"
    PROJECT_INCOME = "Introito da Progetti"
    OTHER_INCOME = "Altro Introito"


class AccountType(Enum):
    CHECKING = "Conto Corrente"


@dataclass
class Transaction:
    date: datetime
    amount: float
    description: str
    category: Enum 
    is_income: bool
    is_fixed: bool = False  # <-- AGGIUNTO IL CAMPO FONDAMENTALE!

    def __post_init__(self):
        # Validazione base: non vogliamo transazioni con importo zero
        if self.amount == 0:
            raise ValueError("L'importo della transazione non può essere zero.")

    

@dataclass
class Account:
    name: str
    type: Enum
    description: str
    file_csv_path: str

@dataclass
class FinancialReport:
    start_date: datetime
    end_date: datetime
    Account: Account
    Transactions: list[Transaction]