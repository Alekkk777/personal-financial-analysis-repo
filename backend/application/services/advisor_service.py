import pandas as pd
from pathlib import Path
import ollama
import time # Aggiungiamo il timer per vedere quanto ci mette
from backend.domain.models import Category_of_outcome, Category_of_income

class LocalAICategorizer:
    # NOTA: Se è ancora lento, passeremo al modello "llama3.2:1b" (molto più leggero)
    def __init__(self, model_name="llama3.2:1b"):
        self.model_name = model_name
        self.allowed_categories = [cat.value for cat in Category_of_outcome] + [cat.value for cat in Category_of_income]

    def ask_ai_fast_batch(self, descriptions: list) -> list:
        testo_input = "\n".join([f"{i+1}. {desc}" for i, desc in enumerate(descriptions)])
        prompt = f"""Classifica queste {len(descriptions)} transazioni scegliendo SOLO tra: {', '.join(self.allowed_categories)}.
REGOLE:
- "Sumup", "Satispay", "POS", Ristoranti -> Usa 'Svago' o 'Alimentari'.
- "Canone", "Bollo" -> Usa 'Non Categorizzato'.
- Rispondi SOLO con una lista numerata esatta.

Transazioni:
{testo_input}
Risposte:"""

        print(f"\n🧠 [DEBUG] Inviando {len(descriptions)} transazioni all'AI...")
        start_time = time.time() # Facciamo partire il cronometro
        
        try:
            response = ollama.chat(
                model=self.model_name, 
                messages=[{'role': 'user', 'content': prompt}],
                options={"temperature": 0.0, "num_predict": 100} 
            )
            
            elapsed_time = time.time() - start_time
            raw_text = response['message']['content'].strip()
            
            # STAMPIAMO COSA HA SCRITTO DAVVERO L'AI
            print(f"⏱️ [DEBUG] L'AI ha risposto in {elapsed_time:.1f} secondi.")
            print(f"📝 [DEBUG] Testo grezzo generato:\n{raw_text}\n" + "-"*40)
            
            linee = raw_text.split('\n')
            risultati = []
            
            for linea in linee:
                trovata = "Non Categorizzato"
                for cat in self.allowed_categories:
                    if cat.lower() in linea.lower():
                        trovata = cat
                        break
                risultati.append(trovata)
            
            while len(risultati) < len(descriptions):
                risultati.append("Non Categorizzato")
                
            return risultati[:len(descriptions)]
            
        except Exception as e:
            print(f"⚠️ Errore Ollama: {e}")
            return ["Non Categorizzato"] * len(descriptions)

    def enrich_csv(self, csv_path: str):
        path = Path(csv_path)
        if not path.exists(): return
            
        df = pd.read_csv(path)
        mask = df['category'] == "Non Categorizzato"
        righe_da_processare = df[mask]
        
        if righe_da_processare.empty: return

        descrizioni_uniche = righe_da_processare['description'].unique().tolist()
        print(f"⚡ Risveglio l'AI per {len(descrizioni_uniche)} voci uniche...\n")
        
        batch_size = 5 # Abbassato a 5 per non farlo "soffocare"
        
        for i in range(0, len(descrizioni_uniche), batch_size):
            batch = descrizioni_uniche[i:i + batch_size]
            print(f"\n📦 Processo batch {i//batch_size + 1} di {(len(descrizioni_uniche) - 1)//batch_size + 1}...")
            
            risultati_batch = self.ask_ai_fast_batch(batch)
            
            for desc, nuova_cat in zip(batch, risultati_batch):
                df.loc[(df['description'] == desc) & mask, 'category'] = nuova_cat

        df.to_csv(path, index=False)
        print("\n✅ Arricchimento AI completato e salvato nel CSV.")

if __name__ == "__main__":
    BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
    CSV_FILE = BASE_DIR / "data" / "processed" / "conto_unico.csv"
    ai_service = LocalAICategorizer()
    ai_service.enrich_csv(str(CSV_FILE))