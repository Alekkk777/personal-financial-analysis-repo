import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, date, timedelta
import calendar
import json

# Importiamo dal nostro nuovo file utils
from utils import CSV_FILE, BUDGETS_FILE, load_financial_data

def show_gestione_dati():
    st.title("🤖 Gestione Dati Database")
    st.write("Modifica le categorie e correggi Entrate/Uscite.")

    if CSV_FILE.exists():
        df_edit = pd.read_csv(CSV_FILE)
        df_edit['is_income'] = df_edit['is_income'].astype(bool)
        
        # Se nel file CSV c'è ancora la vecchia colonna is_fixed, la ignoriamo nella view
        if 'is_fixed' in df_edit.columns:
            df_edit = df_edit.drop(columns=['is_fixed'])
            
        categorie_ammesse = [
            # Uscite
            "Casa & Affitto", "Bollette & Utenze", "Telefonia & Internet", "Abbonamenti Digitali",
            "Spesa / Supermercato", "Ristoranti & Bar", "Delivery & Asporto", 
            "Auto & Moto", "Trasporti Pubblici", "Viaggi & Vacanze", 
            "Shopping & Abbigliamento", "Salute & Benessere", "Cura Personale", 
            "Sport & Palestra", "Svago & Tempo Libero", "Istruzione & Corsi", 
            "Animali Domestici", "Regali & Donazioni", "Spese Bancarie & Tasse", 
            "Investimenti & Risparmi", "Spese per Progetti", "Non Categorizzato",
            # Entrate
            "Stipendio", "Introito Familiare", "Rimborsi & Bonus", "Vendite Usato", 
            "Introiti da Progetti", "Introito da Amici", "Altro Introito"
        ]
        colonne_da_bloccare = [col for col in df_edit.columns if col not in ['category', 'is_income']]

        edited_df = st.data_editor(df_edit, width="stretch", column_config={
            "category": st.column_config.SelectboxColumn("Categoria", options=categorie_ammesse, required=True),
            "is_income": st.column_config.CheckboxColumn("È un'Entrata? 🟢", default=False)
        }, disabled=colonne_da_bloccare, hide_index=True)

        if st.button("💾 Salva Correzioni nel Database"):
            edited_df.to_csv(CSV_FILE, index=False)
            st.success("✅ Database aggiornato con successo!")
            st.cache_data.clear()
            st.rerun()
    else:
        st.error("File CSV non trovato!")


def show_overview(df, account_selezionato, end_dt):
    st.title(f"⚖️ Overview Generale - {account_selezionato}")
    oggi = date.today()
    if end_dt and end_dt.year == oggi.year and end_dt.month == oggi.month:
        giorni_trascorsi = oggi.day
        giorni_totali = calendar.monthrange(oggi.year, oggi.month)[1]
        uscite_mese_corrente = df[(df['Tipo'] == 'Uscita') & (df['Data'].dt.month == oggi.month) & (df['Data'].dt.year == oggi.year)]['Importo'].sum()
        
        if giorni_trascorsi > 0 and uscite_mese_corrente > 0:
            run_rate = uscite_mese_corrente / giorni_trascorsi
            proiezione = run_rate * giorni_totali
            st.info(f"🔮 **Previsione di Fine Mese:** Hai speso € {uscite_mese_corrente:,.2f} nei primi {giorni_trascorsi} giorni. Di questo passo, spenderai circa **€ {proiezione:,.2f}** entro fine mese.")

    totale_entrate = df[df['Tipo'] == 'Entrata']['Importo'].sum()
    totale_uscite = df[df['Tipo'] == 'Uscita']['Importo'].sum()
    bilancio = totale_entrate - totale_uscite
    savings_rate = (bilancio / totale_entrate * 100) if totale_entrate > 0 else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("💰 Totale Entrate", f"€ {totale_entrate:,.2f}")
    col2.metric("💸 Totale Uscite", f"€ {totale_uscite:,.2f}")
    col3.metric("⚖️ Bilancio Netto", f"€ {bilancio:,.2f}", delta=f"€ {bilancio:,.2f}")
    col4.metric("🏦 Tasso di Risparmio", f"{savings_rate:.1f} %")

    st.markdown("---")
    col_chart1, col_chart2 = st.columns(2)
    with col_chart1:
        st.subheader("📅 Cashflow nel Tempo")
        trend_df = df.groupby(['Mese-Anno', 'Tipo'])['Importo'].sum().reset_index()
        fig_trend = px.bar(trend_df, x='Mese-Anno', y='Importo', color='Tipo', barmode='group', color_discrete_map={'Entrata': '#2ecc71', 'Uscita': '#e74c3c'})
        st.plotly_chart(fig_trend, width="stretch")
    with col_chart2:
        st.subheader("🔁 Ultime 5 Transazioni")
        # Rimosso 'Spesa Fissa' dalle colonne da mostrare
        ultime_transazioni = df[['Data', 'Descrizione', 'Importo', 'Tipo']].sort_values(by='Data', ascending=False).head(5)
        ultime_transazioni['Data'] = ultime_transazioni['Data'].dt.strftime('%d/%m/%Y')
        st.dataframe(ultime_transazioni, hide_index=True, width="stretch")


def show_outcomes(df, account_selezionato):
    st.title(f"🔬 Analisi Dettagliata Uscite")
    df_out = df[df['Tipo'] == 'Uscita'].copy()
    if df_out.empty:
        st.success("🎉 Nessuna uscita registrata nel periodo!")
        return

    tot_uscite = df_out['Importo'].sum()
    spesa_max = df_out['Importo'].max()
    categoria_peggiore = df_out.groupby('Categoria')['Importo'].sum().idxmax()
    media_spesa = df_out['Importo'].mean()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("🔴 Uscite Totali", f"€ {tot_uscite:,.2f}")
    col2.metric("🔥 Categoria più dispendiosa", categoria_peggiore)
    col3.metric("🚨 Spesa Singola Max", f"€ {spesa_max:,.2f}")
    col4.metric("📉 Scontrino Medio", f"€ {media_spesa:,.2f}")

    st.markdown("---")
    
    # ==========================================
    # 📊 SPESA MEDIA MENSILE PER CATEGORIA (NUOVA)
    # ==========================================
    st.subheader("📊 Spesa Media Mensile per Categoria")
    st.write("Quanto spendi in media ogni mese per ciascuna voce?")
    
    mesi_attivi = df_out['Mese-Anno'].nunique()
    if mesi_attivi == 0: mesi_attivi = 1
    
    df_media_cat = df_out.groupby('Categoria')['Importo'].sum().reset_index()
    df_media_cat['Spesa_Media_Mensile'] = df_media_cat['Importo'] / mesi_attivi
    df_media_cat = df_media_cat.sort_values(by='Spesa_Media_Mensile', ascending=False)
    
    fig_media_cat = px.bar(
        df_media_cat, x='Categoria', y='Spesa_Media_Mensile', 
        text_auto='.2f', color='Spesa_Media_Mensile', color_continuous_scale='Reds'
    )
    fig_media_cat.update_layout(xaxis_title="", yaxis_title="Spesa Media (€/mese)")
    st.plotly_chart(fig_media_cat, width="stretch")

    st.markdown("---")
    
    # ==========================================
    # 🧠 PROFILAZIONE: SETTIMANA VS WEEKEND (MEDIA)
    # ==========================================
    st.subheader("🧠 Profilazione: Media Settimana vs Weekend")
    st.write("Quanto spendi in un Lunedì 'tipico' rispetto a un Sabato 'tipico'?")
    
    # Prepariamo i giorni
    giorni_map = {0: 'Lunedì', 1: 'Martedì', 2: 'Mercoledì', 3: 'Giovedì', 4: 'Venerdì', 5: 'Sabato', 6: 'Domenica'}
    df_out['Giorno_Idx'] = df_out['Data'].dt.dayofweek
    df_out['Giorno'] = df_out['Giorno_Idx'].map(giorni_map)
    df_out['Fascia_Settimana'] = df_out['Giorno_Idx'].apply(lambda x: 'Weekend (Ven-Dom)' if x >= 4 else 'Settimana (Lun-Gio)')

    # MATEMATICA CORRETTA: Somma divisa per il numero effettivo di settimane nel dataset
    settimane_totali = df_out['Data'].dt.to_period('W').nunique()
    if settimane_totali == 0: settimane_totali = 1 # Evita divisioni per zero
    
    col_fascia, col_giorni = st.columns([1, 2])
    
    with col_fascia:
        df_fascia = df_out.groupby('Fascia_Settimana')['Importo'].sum().reset_index()
        df_fascia['Spesa_Media_Settimanale'] = df_fascia['Importo'] / settimane_totali
        fig_fascia = px.pie(
            df_fascia, names='Fascia_Settimana', values='Spesa_Media_Settimanale', hole=0.4, 
            color='Fascia_Settimana', 
            color_discrete_map={'Weekend (Ven-Dom)': '#e74c3c', 'Settimana (Lun-Gio)': '#3498db'}
        )
        fig_fascia.update_layout(margin=dict(t=0, b=0, l=0, r=0), height=300)
        st.plotly_chart(fig_fascia, width="stretch")
        
    with col_giorni:
        df_giorni = df_out.groupby(['Giorno_Idx', 'Giorno', 'Fascia_Settimana'])['Importo'].sum().reset_index().sort_values('Giorno_Idx')
        df_giorni['Spesa_Media_Giorno'] = df_giorni['Importo'] / settimane_totali
        
        fig_giorni = px.bar(
            df_giorni, x='Giorno', y='Spesa_Media_Giorno', text_auto='.2f',
            color='Fascia_Settimana',
            color_discrete_map={'Weekend (Ven-Dom)': '#e74c3c', 'Settimana (Lun-Gio)': '#3498db'}
        )
        fig_giorni.update_layout(xaxis_title="", yaxis_title="Spesa Media (€)", height=300, showlegend=False)
        st.plotly_chart(fig_giorni, width="stretch")

    st.markdown("---")

    # ==========================================
    # 🗓️ HEATMAP MENSILE (LA ZONA ROSSA)
    # ==========================================
    st.subheader("🗓️ Heatmap Mensile (La 'Zona Rossa')")
    st.write("In quale periodo del mese bruci più liquidità? (Media per ogni singolo giorno, dal 1° al 31)")

    df_out['Giorno_Mese'] = df_out['Data'].dt.day
    mesi_totali = df_out['Mese-Anno'].nunique()
    if mesi_totali == 0: mesi_totali = 1
    
    # Calcoliamo la spesa totale per ogni giorno (1-31) e dividiamo per i mesi
    df_mese_giorno = df_out.groupby('Giorno_Mese')['Importo'].sum().reset_index()
    df_mese_giorno['Spesa_Media'] = df_mese_giorno['Importo'] / mesi_totali
    
    # Assicuriamoci che tutti i giorni da 1 a 31 esistano, anche se la media è 0€
    tutti_i_giorni = pd.DataFrame({'Giorno_Mese': range(1, 32)})
    df_heatmap = pd.merge(tutti_i_giorni, df_mese_giorno, on='Giorno_Mese', how='left').fillna({'Spesa_Media': 0})

    fig_heat = px.bar(
        df_heatmap, x='Giorno_Mese', y='Spesa_Media', 
        color='Spesa_Media', color_continuous_scale='Reds',
        labels={'Giorno_Mese': 'Giorno del Mese', 'Spesa_Media': 'Spesa Media (€)'}
    )
    fig_heat.update_layout(
        xaxis=dict(tickmode='linear', tick0=1, dtick=1), # Forza la visualizzazione di tutti i numeri da 1 a 31
        yaxis_title="Spesa Media (€)",
        coloraxis_showscale=False # Togliamo la legenda dei colori che ruba solo spazio utile
    )
    st.plotly_chart(fig_heat, width="stretch")

    st.markdown("---")
    
    # ==========================================
    # 🗺️ MAPPA DELLE SPESE E CATEGORIE
    # ==========================================
    col_tree, col_donut = st.columns([3, 2])
    with col_tree:
        df_out['Desc_Short'] = df_out['Descrizione'].apply(lambda x: (x[:25] + '..') if len(x) > 25 else x)
        fig_tree = px.treemap(df_out, path=['Categoria', 'Desc_Short'], values='Importo', color='Importo', color_continuous_scale='Reds')
        st.plotly_chart(fig_tree, width="stretch")
    with col_donut:
        fig_donut = px.pie(df_out, names='Categoria', values='Importo', hole=0.4, color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig_donut, width="stretch")

    st.markdown("---")
    
    # ==========================================
    # ⚖️ ANALISI COMPARATIVA (DELTA)
    # ==========================================
    st.header("⚖️ Analisi Comparativa (Delta)")
    oggi = date.today()
    inizio_mese_corrente = date(oggi.year, oggi.month, 1)
    mese_scorso_fine = inizio_mese_corrente - timedelta(days=1)
    mese_scorso_inizio = date(mese_scorso_fine.year, mese_scorso_fine.month, 1)

    if "comp_p1" not in st.session_state: st.session_state.comp_p1 = (mese_scorso_inizio, mese_scorso_fine)
    if "comp_p2" not in st.session_state: st.session_state.comp_p2 = (inizio_mese_corrente, oggi)

    b1, b2, b3, b4 = st.columns(4)
    if b1.button("🔄 Mese Corrente vs Scorso"):
        st.session_state.comp_p1, st.session_state.comp_p2 = (mese_scorso_inizio, mese_scorso_fine), (inizio_mese_corrente, oggi)
    if b2.button("📊 Trimestre vs Precedente"):
        q_corr = (oggi.month - 1) // 3 + 1
        m_e2 = 3 * q_corr
        s2, e2 = date(oggi.year, m_e2 - 2, 1), date(oggi.year, m_e2, calendar.monthrange(oggi.year, m_e2)[1])
        q_prec, y_prec = (4, oggi.year - 1) if q_corr == 1 else (q_corr - 1, oggi.year)
        m_e1 = 3 * q_prec
        s1, e1 = date(y_prec, m_e1 - 2, 1), date(y_prec, m_e1, calendar.monthrange(y_prec, m_e1)[1])
        st.session_state.comp_p1, st.session_state.comp_p2 = (s1, e1), (s2, e2)

    col_p1, col_p2 = st.columns(2)
    with col_p1: date_p1 = st.date_input("🗓️ Periodo A", key="comp_p1", format="DD/MM/YYYY")
    with col_p2: date_p2 = st.date_input("🗓️ Periodo B", key="comp_p2", format="DD/MM/YYYY")

    if len(date_p1) == 2 and len(date_p2) == 2:
        s1_dt, e1_dt = datetime.combine(date_p1[0], datetime.min.time()), datetime.combine(date_p1[1], datetime.max.time())
        s2_dt, e2_dt = datetime.combine(date_p2[0], datetime.min.time()), datetime.combine(date_p2[1], datetime.max.time())
        from utils import load_financial_data 
        df_a, df_b = load_financial_data(s1_dt, e1_dt, account_selezionato), load_financial_data(s2_dt, e2_dt, account_selezionato)
        u_a = df_a[df_a['Tipo'] == 'Uscita']['Importo'].sum() if not df_a.empty else 0
        u_b = df_b[df_b['Tipo'] == 'Uscita']['Importo'].sum() if not df_b.empty else 0
        
        st.metric("💸 Spesa Totale Periodo B", f"€ {u_b:,.2f}", delta=f"€ {u_b - u_a:,.2f} vs Periodo A", delta_color="inverse")
        if not df_a.empty or not df_b.empty:
            if not df_a.empty: df_a['Periodo'] = 'Periodo A'
            if not df_b.empty: df_b['Periodo'] = 'Periodo B'
            df_comp = pd.concat([df_a, df_b])
            df_comp_out = df_comp[df_comp['Tipo'] == 'Uscita']
            if not df_comp_out.empty:
                trend_cat = df_comp_out.groupby(['Categoria', 'Periodo'])['Importo'].sum().reset_index()
                fig_compare = px.bar(trend_cat, x='Categoria', y='Importo', color='Periodo', barmode='group')
                st.plotly_chart(fig_compare, width="stretch")


def show_incomes(df, account_selezionato):
    st.title(f"💰 Analisi Entrate - {account_selezionato}")
    df_in = df[df['Tipo'] == 'Entrata'].copy()
    if df_in.empty:
        st.warning("Nessuna entrata registrata.")
        return
        
    tot_entrate = df_in['Importo'].sum()
    entrata_max = df_in['Importo'].max()
    categoria_top = df_in.groupby('Categoria')['Importo'].sum().idxmax()
    
    col1, col2, col3 = st.columns(3)
    col1.metric("🟢 Entrate Totali", f"€ {tot_entrate:,.2f}")
    col2.metric("🏆 Fonte Principale", categoria_top)
    col3.metric("🎯 Singolo Ingresso Max", f"€ {entrata_max:,.2f}")

    st.markdown("---")
    col_pie, col_tab = st.columns([1, 1])
    with col_pie:
        fig_in_pie = px.pie(df_in, names='Categoria', values='Importo', hole=0.4, color_discrete_sequence=px.colors.sequential.Greens_r)
        st.plotly_chart(fig_in_pie, width="stretch")
    with col_tab:
        df_in_display = df_in[['Data', 'Descrizione', 'Categoria', 'Importo']].sort_values(by='Data', ascending=False)
        df_in_display['Data'] = df_in_display['Data'].dt.strftime('%d/%m/%Y')
        st.dataframe(df_in_display, hide_index=True, width="stretch", height=400)


def show_budget(df):
    st.title(f"🎯 Pianificazione & Budget")
    
    # --- CARICAMENTO IMPOSTAZIONI E MEMORIA ---
    # Leggiamo il file JSON subito all'inizio della pagina
    if not BUDGETS_FILE.exists():
        default_settings = {
            "LiquiditaTotale": 3000.0,
            "Spesa / Supermercato": 300.0, 
            "Svago & Tempo Libero": 150.0, 
            "Shopping & Abbigliamento": 100.0, 
            "Trasporti Pubblici": 100.0
        }
        with open(BUDGETS_FILE, "w") as f: json.dump(default_settings, f)
        
    with open(BUDGETS_FILE, "r") as f:
        impostazioni_salvate = json.load(f)
        
    # Auto-Fix: Se avevi il file vecchio senza "LiquiditaTotale", la aggiunge ora in automatico
    if "LiquiditaTotale" not in impostazioni_salvate:
        impostazioni_salvate["LiquiditaTotale"] = 3000.0
        
    if 'impostazioni' not in st.session_state:
        st.session_state.impostazioni = impostazioni_salvate

    # --- 1. INDICE DI SOPRAVVIVENZA ---
    st.header("🛡️ L'Indice di Sopravvivenza")
    col_liq, col_calc = st.columns([1, 2])
    
    with col_liq:
        val_liq_attuale = st.session_state.impostazioni.get("LiquiditaTotale", 3000.0)
        
        nuova_liq = st.number_input(
            "💰 Inserisci la tua liquidità totale (€):", 
            min_value=0.0, 
            value=float(val_liq_attuale), 
            step=100.0
        )
        
        st.session_state.impostazioni["LiquiditaTotale"] = nuova_liq
        with open(BUDGETS_FILE, "w") as f: json.dump(st.session_state.impostazioni, f)
        
        liquidita_attuale = nuova_liq

    df_uscite = df[df['Tipo'] == 'Uscita']
    mesi_attivi = df['Mese-Anno'].nunique()
    media_spese = df_uscite['Importo'].sum() / mesi_attivi if mesi_attivi > 0 and not df_uscite.empty else 0
    mesi_sopravvivenza = liquidita_attuale / media_spese if media_spese > 0 else 999

    with col_calc:
        st.info(f"📉 **Le tue Spese Medie Totali:** € {media_spese:,.2f} al mese.")
        if media_spese == 0: st.warning("⚠️ Nessuna spesa registrata nel periodo!")
        elif mesi_sopravvivenza > 6: st.success(f"🏝️ **Indice di Sopravvivenza:** {mesi_sopravvivenza:.1f} mesi. Ottimo!")
        elif mesi_sopravvivenza >= 3: st.warning(f"⚠️ **Indice di Sopravvivenza:** {mesi_sopravvivenza:.1f} mesi. Sei nella media.")
        else: st.error(f"🚨 **Indice di Sopravvivenza:** {mesi_sopravvivenza:.1f} mesi. Rischio alto!")

    st.markdown("---")
    
    # --- 2. GESTIONE BUDGET MENSILI CON SALVATAGGIO ---
    st.header("🎯 Gestione Budget Mensile")
    st.write("Imposta i tuoi limiti di spesa e controlla se li hai rispettati nei vari mesi.")

    mesi_disponibili = sorted(df['Mese-Anno'].unique(), reverse=True)
    
    if not mesi_disponibili:
        st.warning("Nessun dato disponibile nel periodo selezionato.")
        return
        
    mese_selezionato = st.selectbox("🗓️ Seleziona il mese da analizzare:", mesi_disponibili)
    df_mese = df[(df['Tipo'] == 'Uscita') & (df['Mese-Anno'] == mese_selezionato)]

    # Categorie di esempio per il budget basate sui nuovi Enum
    categorie_budget = ["Spesa / Supermercato", "Svago & Tempo Libero", "Shopping & Abbigliamento", "Ristoranti & Bar"]

    c1, c2 = st.columns([1, 2])
    with c1:
        for cat in categorie_budget:
            val_attuale = st.session_state.impostazioni.get(cat, 150.0)
            st.session_state.impostazioni[cat] = st.number_input(f"Budget {cat} (€)", value=float(val_attuale), step=10.0, key=f"bdg_{cat}")
            
        with open(BUDGETS_FILE, "w") as f: json.dump(st.session_state.impostazioni, f)

    with c2:
        for cat in categorie_budget:
            budget = st.session_state.impostazioni[cat]
            speso = df_mese[df_mese['Categoria'] == cat]['Importo'].sum()
            percentuale = min(speso / budget, 1.0) * 100 if budget > 0 else 100
            
            colore = "#2ecc71" if percentuale < 75 else "#f1c40f" if percentuale < 100 else "#e74c3c"
            
            st.markdown(f"**{cat}** (Spesi: € {speso:.2f} / Budget: € {budget:.2f})")
            st.markdown(f"""<div style="background-color: #ecf0f1; border-radius: 5px; width: 100%; height: 20px; margin-bottom: 20px;">
                <div style="background-color: {colore}; width: {percentuale}%; height: 100%; border-radius: 5px; transition: width 0.5s;"></div></div>""", unsafe_allow_html=True)