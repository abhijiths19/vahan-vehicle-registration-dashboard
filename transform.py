"""
Data transformation module for Vahan vehicle registration data.
"""
import pandas as pd
from typing import Tuple
import datetime


def convert_month_column(df: pd.DataFrame) -> pd.DataFrame:
    """Convert month column to datetime."""
    df = df.copy()
    df['month'] = pd.to_datetime(df['month'])
    return df


def calculate_yoy_growth(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate Year-over-Year growth for each category/manufacturer.
    
    Args:
        df: DataFrame with month, registrations columns
        
    Returns:
        DataFrame with additional yoy_growth column
    """
    df = df.copy()
    df = df.sort_values('month')
    
    # Calculate YoY growth
    df['prev_year'] = df['month'] - pd.DateOffset(years=1)
    df_merged = df.merge(
        df[['month', 'registrations']].rename(columns={'registrations': 'prev_registrations', 'month': 'prev_year'}),
        on='prev_year',
        how='left'
    )
    
    df_merged['yoy_growth'] = ((df_merged['registrations'] - df_merged['prev_registrations']) / df_merged['prev_registrations']) * 100
    df_merged = df_merged.drop(columns=['prev_year'])
    
    return df_merged


def calculate_qoq_growth(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate Quarter-over-Quarter growth for each category/manufacturer.
    
    Args:
        df: DataFrame with month, registrations columns
        
    Returns:
        DataFrame with additional qoq_growth column
    """
    df = df.copy()
    df = df.sort_values('month')
    
    # Determine grouping columns
    group_cols = ['vehicle_category'] if 'vehicle_category' in df.columns else ['manufacturer']
    
    # Calculate 3-month rolling average
    df['rolling_avg'] = df.groupby(group_cols)['registrations'].rolling(window=3).mean().reset_index(0, drop=True)
    
    # Shift to get previous quarter average
    df['prev_q_avg'] = df.groupby(group_cols)['rolling_avg'].shift(3)
    
    # Calculate QoQ growth
    df['qoq_growth'] = ((df['rolling_avg'] - df['prev_q_avg']) / df['prev_q_avg']) * 100
    
    return df


def transform_category_data(df: pd.DataFrame) -> pd.DataFrame:
    """Transform category monthly data."""
    df = convert_month_column(df)
    df = calculate_yoy_growth(df)
    df = calculate_qoq_growth(df)
    return df


def transform_manufacturer_data(df: pd.DataFrame) -> pd.DataFrame:
    """Transform manufacturer monthly data."""
    df = convert_month_column(df)
    df = calculate_yoy_growth(df)
    df = calculate_qoq_growth(df)
    return df