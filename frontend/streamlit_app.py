import streamlit as st
import pandas as pd
from datetime import datetime, date

# Importiamo dai nostri nuovi file modulari!
from utils import load_financial_data, CSV_FILE
import views

# --- SETUP PAGINA ---
st.set_page_config(page_title="La mia Dashboard Finanziaria", page_icon="🏦", layout="wide")

# ==========================================
# SIDEBAR: NAVIGAZIONE E FILTRI GLOBALI
# ==========================================
st.sidebar.title("Navigazione")
pagina = st.sidebar.radio(
    "Vai a:", 
    [
        "🏠 Overview Generale", 
        "💸 Analisi Uscite", 
        "💰 Analisi Entrate", 
        "🎯 Pianificazione & Budget", 
        "🤖 Gestione Dati (Correzioni)"
    ]
)

st.sidebar.markdown("---")
st.sidebar.header("⚙️ Filtri Globali")

# Leggiamo gli account disponibili per la Sidebar
try:
    df_temp = pd.read_csv(CSV_FILE)
    accounts = ["Tutti i Conti"] + list(df_temp['account'].unique()) if 'account' in df_temp.columns else ["Tutti i Conti", "account1"]
except:
    accounts = ["Tutti i Conti"]

account_selezionato = st.sidebar.selectbox("🏦 Banca / Conto", accounts)
testo_ricerca = st.sidebar.text_input("🔍 Cerca transazione (es. Amazon)")

# Impostazione Date
if pagina != "🤖 Gestione Dati (Correzioni)":
    oggi = date.today()
    inizio_default = date(oggi.year - 1, oggi.month, 1)

    date_selezionate = st.sidebar.date_input("📅 Periodo di Analisi", value=(inizio_default, oggi), format="DD/MM/YYYY")

    if len(date_selezionate) == 2:
        start_dt = datetime.combine(date_selezionate[0], datetime.min.time())
        end_dt = datetime.combine(date_selezionate[1], datetime.max.time())
    elif len(date_selezionate) == 1:
        start_dt = end_dt = datetime.combine(date_selezionate[0], datetime.min.time())
    else:
        start_dt = end_dt = None

# ==========================================
# ROUTER: QUALE PAGINA MOSTRARE?
# ==========================================

if pagina == "🤖 Gestione Dati (Correzioni)":
    # Questa view non ha bisogno di filtri data
    views.show_gestione_dati()
else:
    # Carichiamo i dati per tutte le altre view
    df = load_financial_data(start_dt, end_dt, account_selezionato)

    # Applichiamo la ricerca se l'utente ha scritto qualcosa
    if testo_ricerca and not df.empty:
        df = df[df['Descrizione'].str.contains(testo_ricerca, case=False, na=False)]

    if df.empty:
        st.warning("⚠️ Nessuna transazione trovata per i filtri selezionati.")
        st.stop()

    # Chiamiamo la funzione corretta in base alla scelta!
    if pagina == "🏠 Overview Generale":
        views.show_overview(df, account_selezionato, end_dt)
        
    elif pagina == "💸 Analisi Uscite":
        views.show_outcomes(df, account_selezionato)
        
    elif pagina == "💰 Analisi Entrate":
        views.show_incomes(df, account_selezionato)
        
    elif pagina == "🎯 Pianificazione & Budget":
        views.show_budget(df)