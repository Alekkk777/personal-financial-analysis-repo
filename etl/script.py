import pdfplumber
import pandas as pd
import re
import json
from pathlib import Path

# NOTA: Importiamo gli Enum solo per i fallback
from backend.domain.models import Category_of_outcome
from backend.domain.models import Category_of_income 

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_DIR = BASE_DIR / "data" / "raw"        # <-- Cartella generica per i PDF
OUTPUT_DIR = BASE_DIR / "data" / "processed"
CSV_OUTPUT = OUTPUT_DIR / "conto_unico.csv"

class FinanceETL:
    def __init__(self):
        # Regex per trovare date e importi
        self.date_pattern = re.compile(r'^\d{2}\.\d{2}\.\d{2}$')
        self.amount_pattern = re.compile(r'^-?\d{1,3}(?:\.\d{3})*,\d{2}$')
        
        # --- CARICAMENTO REGOLE DA JSON ---
        rules_path = BASE_DIR / "data" / "category_rules.json"
        
        if rules_path.exists():
            with open(rules_path, "r", encoding="utf-8") as f:
                self.category_rules = json.load(f)
            print(f"⚙️ Regole caricate dal file JSON ({len(self.category_rules)} categorie mappate).")
        else:
            print(f"⚠️ Attenzione: File delle regole non trovato in {rules_path}.")
            print("Tutte le transazioni verranno segnate come 'Non Categorizzato'.")
            self.category_rules = {} # Dizionario vuoto per evitare crash

    def extract_and_transform(self, pdf_path: str):
        transactions = []
        account_name = Path(pdf_path).parent.name # Prende dinamicamente il nome "account1"
        
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                words = page.extract_words()
                if not words: continue
                
                lines = {}
                for word in words:
                    y = round(word['top'] / 2) * 2 
                    if y not in lines: lines[y] = []
                    lines[y].append(word)

                for y in sorted(lines.keys()):
                    line_words = sorted(lines[y], key=lambda x: x['x0'])
                    if len(line_words) < 4: continue
                        
                    first_word = line_words[0]['text']
                    second_word = line_words[1]['text']
                    
                    if self.date_pattern.match(first_word) and self.date_pattern.match(second_word):
                        date_op = first_word
                        amount = 0.0
                        is_income = False
                        desc_parts = []
                        
                        for w in line_words[2:]:
                            x1 = w['x1']
                            text = w['text']
                            
                            if self.amount_pattern.match(text) and amount == 0.0:
                                clean_num = text.replace(".", "").replace(",", ".")
                                amount = float(clean_num)
                                is_income = True if x1 >= 210 else False
                            else:
                                desc_parts.append(text)
                                
                        if amount > 0:
                            description = " ".join(desc_parts)
                            transactions.append({
                                "account": account_name, 
                                "date": date_op,
                                "amount": amount,
                                "description": description,
                                "is_income": is_income,
                                "category": self._assign_category(description, is_income),
                                "is_fixed": False
                            })
                            
        return pd.DataFrame(transactions)

    def _assign_category(self, description, is_income):
        desc_lower = description.lower()
        
        # Cerca nel dizionario caricato dal JSON
        for category, keywords in self.category_rules.items():
            for keyword in keywords:
                if keyword in desc_lower:
                    return category
                    
        # Se non trova nessuna corrispondenza nel JSON, applica i fallback di default
        return "Altro Introito" if is_income else Category_of_outcome.UNCATEGORIZED.value

if __name__ == "__main__":
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    etl = FinanceETL()
    all_dataframes = []
    
    print(f"\n🚀 Inizio scansione nella cartella: {INPUT_DIR.name}/")
    pdf_files = list(INPUT_DIR.glob("*.pdf"))
    
    if pdf_files:
        for pdf_file in pdf_files:
            df = etl.extract_and_transform(str(pdf_file))
            if not df.empty:
                all_dataframes.append(df)

        if all_dataframes:
            # 1. Creiamo il DataFrame con le NUOVE estrazioni dai PDF
            new_df = pd.concat(all_dataframes, ignore_index=True)
            new_df['date'] = pd.to_datetime(new_df['date'], format='%d.%m.%y').dt.strftime('%Y-%m-%d')
            
            # --- LOGICA DELTA (MEMORIA STORICA) ---
            if CSV_OUTPUT.exists():
                print("📚 Trovato CSV storico! Recupero le tue correzioni manuali e dell'AI...")
                storico_df = pd.read_csv(CSV_OUTPUT)
                
                master_df = pd.concat([storico_df, new_df], ignore_index=True)
                
                master_df = master_df.drop_duplicates(
                    subset=['account', 'date', 'amount', 'description'], 
                    keep='first'
                )
            else:
                print("🆕 Nessun CSV precedente trovato. Creo un nuovo database.")
                master_df = new_df
                master_df = master_df.drop_duplicates(subset=['account', 'date', 'amount', 'description'])

            # 3. Riordiniamo per data e salviamo!
            master_df = master_df.sort_values(by='date').reset_index(drop=True)
            master_df.to_csv(CSV_OUTPUT, index=False)
            
            print(f"✅ File CSV aggiornato con successo! Totale operazioni: {len(master_df)}\n")
        else:
            print("Nessun dato estratto da nessuno dei PDF.\n")