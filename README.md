🏦 AI Personal Finance Dashboard
An Open Source dashboard for personal finance management, built with Python and Streamlit.
It uses Artificial Intelligence to read bank statements (PDFs) and automatically categorize transactions.

✨ Features
Automatic ETL: Data extraction from bank PDFs using AI.

Smart Dashboard: Interactive charts with Plotly (Expense and income analysis, time delta comparison).

Budget & Forecasting: Fixed vs. variable expenses management and "Survival Fund" (Emergency Fund) calculation.

AI Data Editing: Correct the categories assigned by the AI directly from the UI.

🚀 Getting Started
Clone the repository:

Bash
git clone https://github.com/YOUR-NAME/your-repo.git
cd your-repo
Download the Model:

Bash
ollama run llama3.2

financial-analisi
├─ README.md
├─ account
│  └─ account1
│     └─ pdf.pdf
├─ backend
│  ├─ application
│  │  ├─ dtos
│  │  │  ├─ analysis_request.py
│  │  │  └─ finance_dto.py
│  │  ├─ porte
│  │  │  ├─ advisor_port.py
│  │  │  └─ repository_port.py
│  │  └─ services
│  │     ├─ advisor_service.py
│  │     └─ finance_service.py
│  ├─ domain
│  │  ├─ ai_models.py
│  │  └─ models.py
│  └─ infrastructure
│     ├─ connectors
│     │  ├─ multi_csv_repo.py
│     │  └─ schemas.py
│     └─ repositories
│        └─ csv_repository.py
├─ data
│  └─ processed
│     └─ conto_unico.csv
├─ etl
│  └─ script.py
├─ frontend
│  └─ streamlit_app.py
├─ main.py
└─ requirements.txt

