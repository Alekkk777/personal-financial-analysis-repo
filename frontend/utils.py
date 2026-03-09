import streamlit as st
import pandas as pd
from pathlib import Path
from backend.infrastructure.repositories.csv_repository import SingleCSVRepository
from backend.application.services.finance_service import FinanceAnalyzerService
from backend.application.services.finance_service import AnalysisRequestDTO

# --- COSTANTI E PERCORSI ---
BASE_DIR = Path(__file__).resolve().parent.parent
CSV_FILE = BASE_DIR / "data" / "processed" / "conto_unico.csv"
BUDGETS_FILE = BASE_DIR / "data" / "budgets.json"

# --- FUNZIONE DI CARICAMENTO DATI ---
@st.cache_data
def load_financial_data(start, end, account):
    if not CSV_FILE.exists():
        return pd.DataFrame() 

    repository = SingleCSVRepository(str(CSV_FILE))
    service = FinanceAnalyzerService(repository)
    
    request = AnalysisRequestDTO(start_date=start, end_date=end, account_name=account)
    transactions = service.get_filtered_data(request)

    if not transactions:
        return pd.DataFrame()

    data = [{
        "Data": pd.to_datetime(t.date),
        "Importo": t.amount,
        "Descrizione": t.description,
        "Categoria": t.category.value,
        "Tipo": "Entrata" if t.is_income else "Uscita"
    } for t in transactions]

    df = pd.DataFrame(data)
    df['Mese-Anno'] = df['Data'].dt.to_period('M').astype(str)

    try:
        raw_df = pd.read_csv(CSV_FILE)
        if 'is_fixed' not in raw_df.columns:
            raw_df['is_fixed'] = False
            raw_df.to_csv(CSV_FILE, index=False)
            
        df['chiave'] = df['Data'].astype(str) + df['Importo'].astype(str) + df['Descrizione']
        raw_df['chiave'] = pd.to_datetime(raw_df['date']).astype(str) + raw_df['amount'].astype(str) + raw_df['description']
        
        mapping_fisse = raw_df.set_index('chiave')['is_fixed'].to_dict()
        df['Spesa Fissa'] = df['chiave'].map(mapping_fisse).fillna(False).astype(bool)
        df.drop(columns=['chiave'], inplace=True)
    except Exception as e:
        df['Spesa Fissa'] = False

    return df