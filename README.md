# Fuel Cost Calculator

An interactive, open-source Python web application built with **Streamlit** and **Plotly** to calculate trip fuel expenses, compare vehicle efficiency side-by-side, estimate CO₂ emissions, split costs among passengers, and forecast monthly/annual fuel budgets.

## Features
- **Trip Cost Calculator**: Supports one-way or round trips, km/miles conversion, km/L, MPG (US), and L/100km efficiency units, tolls/parking extras, cost splitting, and CO₂ emission estimates.
- **Multi-Currency Presets**: Built-in fuel price presets for INR (`₹`), USD (`$`), EUR (`€`), and GBP (`£`).
- **Vehicle Comparison**: Visually compare fuel costs and emissions across bundled sample vehicles (sedans, hatchbacks, SUVs, trucks, motorcycles, and EV reference).
- **Budget Forecast**: Project monthly and 12-month cumulative fuel spending with adjustable annual fuel price change scenarios.
- **Trip History Analytics**: Analyze the bundled 30-day sample trip log or upload your own CSV and export filtered data.

## Tech Stack
- **Python 3.10+**
- **Streamlit** (interactive web UI)
- **Pandas** (data manipulation and CSV handling)
- **Plotly** (interactive charts and dashboards)

## Project Structure
```text
fuel_cost_calculator/
├── app.py                        # Main Streamlit application
├── requirements.txt              # Open-source Python dependencies
├── README.md                     # Project documentation
└── data/
    ├── vehicles.csv              # Sample vehicle efficiency presets
    ├── fuel_prices.json          # Currency presets & CO2 emission factors
    └── sample_trip_history.csv   # 30-day synthetic trip history log
```

## Setup & Run Locally
1. Extract the `.zip` archive and navigate into the project directory:
   ```bash
   cd fuel_cost_calculator
   ```
2. (Optional) Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate      # macOS/Linux
   venv\Scripts\activate         # Windows
   ```
3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Launch the Streamlit app:
   ```bash
   streamlit run app.py
   ```
