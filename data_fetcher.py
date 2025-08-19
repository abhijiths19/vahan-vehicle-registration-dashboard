"""
Data fetching module for Vahan vehicle registration data.
"""
import pandas as pd
from typing import Tuple, Optional
import os
from db import init_db, load_category_data, load_manufacturer_data, save_category_data, save_manufacturer_data


def load_sample_data() -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Load sample data from CSV files."""
    category_df = pd.read_csv('sample_data/category_monthly.csv')
    manufacturer_df = pd.read_csv('sample_data/manufacturer_monthly.csv')
    return category_df, manufacturer_df


def scrape_vahan_data() -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Scrape data from Vahan portal.
    
    TODO: Implement actual scraping logic when needed.
    This is a stub function that should be replaced with real scraping code.
    
    Returns:
        Tuple of (category_monthly_df, manufacturer_monthly_df)
    """
    return load_sample_data()


def load_data(force_reload: bool = False) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Load data from cache or source.
    
    Args:
        force_reload: If True, bypass cache and reload from source
        
    Returns:
        Tuple of (category_monthly_df, manufacturer_monthly_df)
    """
    # Initialize database
    init_db()
    
    # Try to load from cache if not forcing reload
    if not force_reload:
        category_df = load_category_data()
        manufacturer_df = load_manufacturer_data()
        
        if category_df is not None and manufacturer_df is not None:
            return category_df, manufacturer_df
    
    # Load from scraped source
    try:
        category_df, manufacturer_df = scrape_vahan_data()
    except:
        # Fallback to sample data
        category_df, manufacturer_df = load_sample_data()
    
    # Save to cache
    save_category_data(category_df)
    save_manufacturer_data(manufacturer_df)
    
    return category_df, manufacturer_df