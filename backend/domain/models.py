# src/backend/domain/models.py
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class Category_of_outcome(Enum):
    CASA_AFFITTO = "Casa & Affitto"
    BOLLETTE_UTENZE = "Bollette & Utenze"
    TELEFONIA_INTERNET = "Telefonia & Internet"
    ABBONAMENTI_DIGITALI = "Abbonamenti Digitali"
    SPESA_SUPERMERCATO = "Spesa / Supermercato"
    RISTORANTI_BAR = "Ristoranti & Bar"
    DELIVERY_ASPORTO = "Delivery & Asporto"
    AUTO_MOTO = "Auto & Moto"
    TRASPORTI_PUBBLICI = "Trasporti Pubblici"
    VIAGGI_VACANZE = "Viaggi & Vacanze"
    SHOPPING_ABBIGLIAMENTO = "Shopping & Abbigliamento"
    SALUTE_BENESSERE = "Salute & Benessere"
    CURA_PERSONALE = "Cura Personale"
    SPORT_PALESTRA = "Sport & Palestra"
    SVAGO_TEMPO_LIBERO = "Svago & Tempo Libero"
    ISTRUZIONE_CORSI = "Istruzione & Corsi"
    ANIMALI_DOMESTICI = "Animali Domestici"
    REGALI_DONAZIONI = "Regali & Donazioni"
    SPESE_BANCARIE_TASSE = "Spese Bancarie & Tasse"
    INVESTIMENTI_RISPARMI = "Investimenti & Risparmi"
    SPESE_PROGETTI = "Spese per Progetti"
    UNCATEGORIZED = "Non Categorizzato"

class Category_of_income(Enum):
    STIPENDIO = "Stipendio"
    INTROITO_FAMILIARE = "Introito Familiare"
    RIMBORSI_BONUS = "Rimborsi & Bonus"
    VENDITE_USATO = "Vendite Usato"
    INTROITI_PROGETTI = "Introiti da Progetti"
    INTROITO_AMICI = "Introito da Amici"
    ALTRO_INTROITO = "Altro Introito"


class AccountType(Enum):
    CHECKING = "Conto Corrente"


@dataclass
class Transaction:
    date: datetime
    amount: float
    description: str
    category: Enum 
    is_income: bool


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