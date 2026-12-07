import pandas as pd
import sqlite3
from pathlib import Path

# ============================================================
# 1. SETUP & CONNECTION
# ============================================================
PROJECT_ROOT = Path(r"C:\Data\commercial-data-analyst-job-m-gas")
DB_PATH = PROJECT_ROOT / "data" / "mgas_warehouse.db"
EXPORT_DIR = PROJECT_ROOT / "data" / "powerbi_export"
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(str(DB_PATH))

# ============================================================
# 2. EXTRACT & TRANSFORM FOR STAR SCHEMA
# ============================================================

# --- Dim_Date ---
# Generate a comprehensive date table for Time Intelligence
date_range = pd.date_range(start='2026-01-01', end='2026-12-31')
dim_date = pd.DataFrame({'Date': date_range})
dim_date['Year'] = dim_date['Date'].dt.year
dim_date['Month'] = dim_date['Date'].dt.month
dim_date['MonthName'] = dim_date['Date'].dt.strftime('%b %Y')
dim_date['Quarter'] = dim_date['Date'].dt.quarter
dim_date['DayOfWeek'] = dim_date['Date'].dt.day_name()
dim_date.to_csv(EXPORT_DIR / 'dim_date.csv', index=False)

# --- Dim_Agent ---
dim_agent = pd.read_sql_query("SELECT * FROM Dim_Agent", conn)
dim_agent.to_csv(EXPORT_DIR / 'dim_agent.csv', index=False)

# --- Dim_Customer ---
dim_customer = pd.read_sql_query("""
    SELECT 
        c.customer_id,
        c.name,
        c.location,
        c.agent_id,
        c.signup_date,
        c.segment,
        a.name as agent_name,
        a.region as agent_region
    FROM Dim_Customer c
    LEFT JOIN Dim_Agent a ON c.agent_id = a.agent_id
""", conn)
dim_customer.to_csv(EXPORT_DIR / 'dim_customer.csv', index=False)

# --- Fact_Transactions ---
# Enrich transactions with date keys for proper relationships
fact_transactions = pd.read_sql_query("""
    SELECT 
        t.transaction_id,
        t.customer_id,
        t.transaction_date,
        t.amount_kes,
        t.status,
        CAST(STRFTIME('%Y%m%d', t.transaction_date) AS INTEGER) as date_key
    FROM Fact_Transactions t
    WHERE t.status = 'Success'
""", conn)
fact_transactions.to_csv(EXPORT_DIR / 'fact_transactions.csv', index=False)

print("✅ Successfully exported Star Schema to:", EXPORT_DIR)