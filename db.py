"""
Database handling module for Vahan data caching.
"""
import sqlite3
import pandas as pd
from typing import Optional
import os

DB_PATH = "vahan_cache.db"


def init_db():
    """Initialize the SQLite database with required tables."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create category_monthly table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS category_monthly (
            month TEXT PRIMARY KEY,
            vehicle_category TEXT,
            registrations INTEGER
        )
    ''')
    
    # Create manufacturer_monthly table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS manufacturer_monthly (
            month TEXT,
            manufacturer TEXT,
            vehicle_category TEXT,
            registrations INTEGER,
            PRIMARY KEY (month, manufacturer, vehicle_category)
        )
    ''')
    
    conn.commit()
    conn.close()


def save_category_data(df: pd.DataFrame):
    """Save category monthly data to database."""
    conn = sqlite3.connect(DB_PATH)
    df.to_sql('category_monthly', conn, if_exists='replace', index=False)
    conn.close()


def save_manufacturer_data(df: pd.DataFrame):
    """Save manufacturer monthly data to database."""
    conn = sqlite3.connect(DB_PATH)
    df.to_sql('manufacturer_monthly', conn, if_exists='replace', index=False)
    conn.close()


def load_category_data() -> Optional[pd.DataFrame]:
    """Load category monthly data from database."""
    if not os.path.exists(DB_PATH):
        return None
    
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql('SELECT * FROM category_monthly', conn)
        return df if not df.empty else None
    except:
        return None
    finally:
        conn.close()


def load_manufacturer_data() -> Optional[pd.DataFrame]:
    """Load manufacturer monthly data from database."""
    if not os.path.exists(DB_PATH):
        return None
    
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql('SELECT * FROM manufacturer_monthly', conn)
        return df if not df.empty else None
    except:
        return None
    finally:
        conn.close()