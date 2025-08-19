# Vahan Vehicle Registration Dashboard

This project is an investor-focused interactive dashboard that visualizes India’s vehicle registration trends using public data from the Vahan portal. The dashboard enables comparison of vehicle category trends and manufacturer performances, supporting investment decisions and market analysis.


## Features

Flexible Date Range Picker: Focus on any period for your analysis.

Category & Manufacturer Filters: Instantly drill down by vehicle type (2W/3W/4W) or select makes.

Live KPIs:

Total Registrations

Year-over-Year Growth (%)

Quarter-over-Quarter Growth (%)

Insightful Charts:

Line: Total registrations over time

Line: Compare 2W/3W/4W categories

Bar: Top manufacturers (latest month)

Tabs: Manufacturer-wise YoY %, QoQ %, absolute registrations


## Setup & Running the Dashboard

# 1. Create a virtual environment

python -m venv vahan_dashboard_env

# 2. Activate the environment
# Windows:
vahan_dashboard_env\Scripts\activate
# macOS/Linux:
source vahan_dashboard_env/bin/activate

# 3. Install required dependencies
pip install -r requirements.txt

# 4. Start the Streamlit app
streamlit run streamlit_app.py

Then open the link (http://localhost:8501) that appears in your terminal after launching Streamlit.


## Project Data Structure

The app uses two key data tables:

1. Category Monthly Data

month	                                   First day of the month (datetime)

vehicle_category	                       2W, 3W, or 4W (vehicle type)

registrations	                          Number of new registrations in that category/month

2. Manufacturer Monthly Data

month	                                   First day of the month

manufacturer	                          Brand name

vehicle_category	                       2W/3W/4W

registrations	                          Number for the brand/category/month

Note:

These tables are pre-scraped from https://vahan.parivahan.gov.in/vahan4dashboard/vahan/view/reportview.xhtml


## Data Loading & Caching

The function load_data(force_reload=False) automatically loads these tables, using cache for speed.

Data loads from local sample_data CSVs by default, but is modular for easy real-data integration.

## Data Source & Assumptions

Source: https://vahan.parivahan.gov.in/vahan4dashboard/vahan/view/reportview.xhtml

Collected Via:

Python script (see scrape_vahan_data() in data_fetcher.py)

Category and manufacturer tables scraped and cleaned manually.

Coverage:

Only states/UTs reporting to Vahan at time of scrape.

Gaps may exist for years, months, or RTOs not reporting.

Purpose: Analysis, research, and demo only—not for production or commercial use.

## Adding or Updating the Scraper

Want to refresh data?

Simply implement your scraping logic in scrape_vahan_data() inside data_fetcher.py:

def scrape_vahan_data() -> Tuple[pd.DataFrame, pd.DataFrame]:

    # Your code to fetch and parse Vahan portal data

    # Return (category_df, manufacturer_df)

    pass

Replace the stub, then re-run the app.


## Technical Stack

- **Python 3.10+**

- **Streamlit** for the web interface

- **Pandas** for data manipulation

- **Plotly** for interactive charts

- **SQLite** for caching
