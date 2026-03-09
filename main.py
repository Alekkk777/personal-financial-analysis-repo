import subprocess
import sys
import time
import os
from pathlib import Path

def print_banner(text):
    print(f"\n{'='*60}")
    print(f"🚀 {text}")
    print(f"{'='*60}\n")

def run_pipeline():
    try:
        python_bin = sys.executable
        
        project_root = Path(__file__).resolve().parent
        my_env = os.environ.copy()
        my_env["PYTHONPATH"] = f"{project_root}:{my_env.get('PYTHONPATH', '')}"

        # --- STEP 1: ETL (Estrazione) ---
        print_banner("STEP 1: Estrazione dati dai PDF (ETL)")
        subprocess.run([python_bin, "etl/script.py"], env=my_env, check=True)
        time.sleep(1)

        # --- STEP 2: ARRICCHIMENTO AI ---
        print_banner("STEP 2: Arricchimento dati con AI Locale (Ollama)")
        subprocess.run([python_bin, "backend/application/services/advisor_service.py"], env=my_env, check=True)
        time.sleep(1)

        # --- STEP 3: DASHBOARD STREAMLIT ---
        print_banner("STEP 3: Avvio della Dashboard...")
        print("💡 Il browser si aprirà automaticamente. Per fermare tutto, premi Ctrl+C nel terminale.")
        subprocess.run([python_bin, "-m", "streamlit", "run", "frontend/streamlit_app.py"], env=my_env, check=True)

    except subprocess.CalledProcessError as e:
        print(f"\n❌ ERRORE CRITICO: La pipeline si è interrotta.")
        print(f"Dettaglio errore: Il comando {e.cmd} ha restituito il codice {e.returncode}")
    except KeyboardInterrupt:
        print("\n\n🛑 Chiusura manuale della Dashboard. A presto!")

if __name__ == "__main__":
    run_pipeline()  # <-- MAIN DEVE SOLO FARE QUESTO!