
# PULSE — Personal Expense Tracker

A dark, modern personal finance dashboard built with Python, Streamlit, SQLite, Pandas and Plotly.

## Run on Windows
1. Install Python 3.10+ and VS Code.
2. Extract this folder and open it in VS Code.
3. Open Terminal → New Terminal.
4. Run these commands:

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Your browser opens at the local Streamlit address (usually http://localhost:8501).

## Features
- Income, expense and balance overview
- Add, edit, delete and filter transactions
- Category spending breakdown
- Monthly income/expense chart
- Date-filtered insights and CSV export
- SQLite local storage (`expenses.db` is created automatically)

## Academic project title
Personal Expense Tracker — Smart Money Management System
Product / UI name: PULSE

This is a local single-user prototype. It does not connect to bank accounts or provide financial advice.
