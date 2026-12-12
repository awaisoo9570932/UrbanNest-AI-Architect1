"""Small SQLite persistence layer for projects, rates and verified transactions."""
import sqlite3
from pathlib import Path
import pandas as pd
from config import SETTINGS, DEFAULT_CONSTRUCTION_RATES

def connect():
    conn = sqlite3.connect(SETTINGS.database_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            society TEXT NOT NULL, block_name TEXT, marla REAL NOT NULL,
            price_pkr REAL NOT NULL, corner INTEGER DEFAULT 0,
            main_boulevard INTEGER DEFAULT 0, park_facing INTEGER DEFAULT 0,
            road_width_ft REAL, transaction_date TEXT, source TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS construction_rates (
            standard TEXT PRIMARY KEY, rate_per_sqft REAL NOT NULL,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP, source TEXT
        );
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT, customer TEXT, society TEXT,
            plot_marla REAL, covered_area_sqft REAL, floors INTEGER,
            budget_lakh REAL, estimated_land_value REAL,
            estimated_build_cost REAL, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        """)
        count = con.execute("SELECT COUNT(*) FROM construction_rates").fetchone()[0]
        if count == 0:
            for name, rate in DEFAULT_CONSTRUCTION_RATES.items():
                con.execute(
                    "INSERT INTO construction_rates(standard, rate_per_sqft, source) VALUES(?,?,?)",
                    (name, rate, "Initial editable demo assumption")
                )

def load_transactions():
    with connect() as con:
        return pd.read_sql_query("SELECT * FROM transactions", con)

def add_transactions(df: pd.DataFrame):
    required = {"society", "marla", "price_pkr", "source"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")
    clean = df.copy()
    for col in ["block_name", "corner", "main_boulevard", "park_facing", "road_width_ft", "transaction_date"]:
        if col not in clean:
            clean[col] = None
    clean = clean[["society","block_name","marla","price_pkr","corner","main_boulevard",
                   "park_facing","road_width_ft","transaction_date","source"]]
    with connect() as con:
        clean.to_sql("transactions", con, if_exists="append", index=False)

def load_rates():
    with connect() as con:
        return pd.read_sql_query("SELECT * FROM construction_rates ORDER BY standard", con)

def save_rate(standard, rate, source="Admin updated"):
    if rate <= 0:
        raise ValueError("Rate must be greater than zero.")
    with connect() as con:
        con.execute("""INSERT INTO construction_rates(standard, rate_per_sqft, source, updated_at)
        VALUES(?,?,?,CURRENT_TIMESTAMP)
        ON CONFLICT(standard) DO UPDATE SET rate_per_sqft=excluded.rate_per_sqft,
        source=excluded.source, updated_at=CURRENT_TIMESTAMP""", (standard, float(rate), source))

def save_project(data):
    cols = ["customer","society","plot_marla","covered_area_sqft","floors","budget_lakh",
            "estimated_land_value","estimated_build_cost"]
    with connect() as con:
        con.execute(
            f"INSERT INTO projects ({','.join(cols)}) VALUES ({','.join(['?']*len(cols))})",
            [data.get(c) for c in cols]
        )
