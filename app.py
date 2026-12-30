"""
Fuel Cost Calculator — Interactive Streamlit Application
Summary:
    A clean, open-source Python web app for calculating trip fuel costs,
    comparing vehicles side-by-side, estimating CO2 emissions, splitting costs
    among passengers, and forecasting monthly/annual fuel budgets with
    interactive Plotly visualizations and CSV export.
"""

import json
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# --- Page Configuration ---
st.set_page_config(
    page_title="Fuel Cost Calculator",
    page_icon="⛽",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


@st.cache_data
def load_vehicles() -> pd.DataFrame:
    """Load sample vehicle efficiency presets from CSV."""
    path = os.path.join(DATA_DIR, "vehicles.csv")
    return pd.read_csv(path)


@st.cache_data
def load_fuel_config() -> dict:
    """Load default fuel prices by currency and CO2 emission factors."""
    path = os.path.join(DATA_DIR, "fuel_prices.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def load_sample_trips() -> pd.DataFrame:
    """Load sample trip history dataset for analytics."""
    path = os.path.join(DATA_DIR, "sample_trip_history.csv")
    df = pd.read_csv(path)
    df["Date"] = pd.to_datetime(df["Date"])
    return df


def convert_distance_to_km(distance: float, unit: str) -> float:
    return distance if unit == "km" else distance * 1.60934


def convert_efficiency_to_km_per_unit(efficiency: float, unit_system: str) -> float:
    """Convert mpg (US) or L/100km to km/L."""
    if unit_system == "km/L (or km/kWh)":
        return efficiency
    elif unit_system == "MPG (US)":
        return efficiency * 0.425144
    else:  # L/100km
        return 100.0 / efficiency if efficiency > 0 else 0.0


# --- Load Assets ---
vehicles_df = load_vehicles()
fuel_config = load_fuel_config()
sample_trips_df = load_sample_trips()

# --- Sidebar Controls ---
st.sidebar.title("⚙️ Trip & Fuel Settings")

currency_choice = st.sidebar.selectbox(
    "Currency",
    list(fuel_config["currency_presets"].keys()),
    index=0,
)
currency_data = fuel_config["currency_presets"][currency_choice]
sym = currency_data["symbol"]

distance_unit = st.sidebar.radio("Distance Unit", ["km", "miles"], horizontal=True)
efficiency_unit = st.sidebar.selectbox(
    "Efficiency Unit",
    ["km/L (or km/kWh)", "MPG (US)", "L/100km"],
)

st.sidebar.divider()
st.sidebar.subheader("🚘 Vehicle Preset")
use_preset = st.sidebar.checkbox("Use a sample vehicle preset", value=True)

if use_preset:
    selected_vehicle = st.sidebar.selectbox("Select Vehicle", vehicles_df["Vehicle"].tolist())
    v_row = vehicles_df[vehicles_df["Vehicle"] == selected_vehicle].iloc[0]
    default_fuel_type = v_row["Fuel_Type"]
    base_eff_km_l = float(v_row["Efficiency_km_per_L"])
    default_tank = float(v_row["Tank_Capacity_L"])
else:
    selected_vehicle = "Custom Vehicle"
    default_fuel_type = "Petrol"
    base_eff_km_l = 15.0
    default_tank = 45.0

fuel_types = ["Petrol", "Diesel", "CNG", "Electric"]
fuel_type = st.sidebar.selectbox(
    "Fuel Type",
    fuel_types,
    index=fuel_types.index(default_fuel_type) if default_fuel_type in fuel_types else 0,
)
unit_label = "kWh" if fuel_type == "Electric" else ("kg" if fuel_type == "CNG" else "L")

# Compute default efficiency in selected unit
if efficiency_unit == "km/L (or km/kWh)":
    default_eff_display = round(base_eff_km_l, 2)
elif efficiency_unit == "MPG (US)":
    default_eff_display = round(base_eff_km_l / 0.425144, 2)
else:
    default_eff_display = round(100.0 / base_eff_km_l, 2) if base_eff_km_l > 0 else 6.0

fuel_efficiency_input = st.sidebar.number_input(
    f"Vehicle Efficiency ({efficiency_unit})",
    min_value=0.1,
    value=default_eff_display,
    step=0.5,
)
fuel_price = st.sidebar.number_input(
    f"Fuel Price ({sym} per {unit_label})",
    min_value=0.01,
    value=float(currency_data[fuel_type]),
    step=0.5,
)

# --- Main Header ---
st.title("⛽ Fuel Cost Calculator")
st.caption("Estimate trip expenses, split fuel bills, compare vehicles, and analyze fuel consumption trends.")

tab1, tab2, tab3, tab4 = st.tabs([
    "🧮 Trip Calculator",
    "📊 Vehicle Comparison",
    "📅 Budget Forecast",
    "🗂️ Trip History Analytics",
])

# ==============================================================================
# TAB 1: Trip Calculator
# ==============================================================================
with tab1:
    col_in1, col_in2, col_in3 = st.columns(3)
    with col_in1:
        trip_distance = st.number_input(
            f"One-Way Distance ({distance_unit})",
            min_value=1.0,
            value=150.0,
            step=10.0,
        )
    with col_in2:
        round_trip = st.toggle("Round Trip (x2 distance)", value=False)
    with col_in3:
        passengers = st.number_input("Split Cost Among (Passengers)", min_value=1, max_value=20, value=1)

    col_ex1, col_ex2 = st.columns(2)
    with col_ex1:
        toll_cost = st.number_input(f"Estimated Tolls ({sym})", min_value=0.0, value=0.0, step=10.0)
    with col_ex2:
        extra_cost = st.number_input(f"Parking / Misc ({sym})", min_value=0.0, value=0.0, step=10.0)

    total_distance_input = trip_distance * (2 if round_trip else 1)
    total_distance_km = convert_distance_to_km(total_distance_input, distance_unit)
    eff_km_per_unit = convert_efficiency_to_km_per_unit(fuel_efficiency_input, efficiency_unit)

    fuel_needed = total_distance_km / eff_km_per_unit if eff_km_per_unit > 0 else 0.0
    fuel_cost = fuel_needed * fuel_price
    grand_total = fuel_cost + toll_cost + extra_cost
    cost_per_person = grand_total / passengers
    cost_per_unit_dist = fuel_cost / total_distance_input if total_distance_input > 0 else 0.0

    co2_factor = fuel_config["co2_emission_factors_kg_per_unit"].get(fuel_type, 2.31)
    co2_kg = fuel_needed * co2_factor

    st.divider()
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Total Distance", f"{total_distance_input:,.1f} {distance_unit}")
    m2.metric(f"Fuel Needed ({unit_label})", f"{fuel_needed:,.2f} {unit_label}")
    m3.metric("Fuel Cost", f"{sym}{fuel_cost:,.2f}")
    m4.metric("Grand Total", f"{sym}{grand_total:,.2f}", f"{sym}{cost_per_person:,.2f} / person" if passengers > 1 else None)
    m5.metric("Est. CO₂ Emissions", f"{co2_kg:,.1f} kg")

    col_c1, col_c2 = st.columns([1.2, 1])
    with col_c1:
        breakdown_df = pd.DataFrame({
            "Category": ["Fuel", "Tolls", "Parking / Misc"],
            "Cost": [fuel_cost, toll_cost, extra_cost],
        })
        fig_pie = px.pie(
            breakdown_df,
            names="Category",
            values="Cost",
            hole=0.45,
            title="Trip Cost Breakdown",
            color_discrete_sequence=px.colors.qualitative.Set2,
        )
        fig_pie.update_layout(height=320, margin=dict(t=40, b=10, l=10, r=10))
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_c2:
        st.subheader("Quick Summary")
        summary_table = pd.DataFrame({
            "Metric": [
                "Vehicle",
                "Fuel Type",
                f"Fuel Cost per {distance_unit}",
                "Effective Efficiency (km/unit)",
                "Estimated Tanks Required",
                "Passengers",
            ],
            "Value": [
                selected_vehicle,
                fuel_type,
                f"{sym}{cost_per_unit_dist:,.2f}",
                f"{eff_km_per_unit:,.2f}",
                f"{(fuel_needed / default_tank):.2f} tanks" if default_tank > 0 else "N/A",
                str(passengers),
            ],
        })
        st.dataframe(summary_table, hide_index=True, use_container_width=True)

# ==============================================================================
# TAB 2: Vehicle Comparison
# ==============================================================================
with tab2:
    st.subheader("Compare Sample Vehicles for Your Trip")
    comp_dist = st.slider(
        f"Comparison Trip Distance ({distance_unit})",
        min_value=10,
        max_value=2000,
        value=500,
        step=10,
    )
    comp_dist_km = convert_distance_to_km(comp_dist, distance_unit)

    comp_rows = []
    for _, row in vehicles_df.iterrows():
        v_ft = row["Fuel_Type"]
        v_price = float(currency_data.get(v_ft, fuel_price))
        v_needed = comp_dist_km / float(row["Efficiency_km_per_L"])
        v_cost = v_needed * v_price
        v_co2 = v_needed * fuel_config["co2_emission_factors_kg_per_unit"].get(v_ft, 2.31)
        comp_rows.append({
            "Vehicle": row["Vehicle"],
            "Category": row["Category"],
            "Fuel Type": v_ft,
            "Efficiency (km/unit)": row["Efficiency_km_per_L"],
            "Fuel Needed": round(v_needed, 2),
            f"Est. Cost ({sym})": round(v_cost, 2),
            "CO₂ (kg)": round(v_co2, 1),
        })
    comp_df = pd.DataFrame(comp_rows).sort_values(f"Est. Cost ({sym})")

    fig_bar = px.bar(
        comp_df,
        x=f"Est. Cost ({sym})",
        y="Vehicle",
        color="Fuel Type",
        orientation="h",
        title=f"Estimated Fuel Cost for {comp_dist} {distance_unit}",
        color_discrete_sequence=px.colors.qualitative.Prism,
    )
    fig_bar.update_layout(yaxis={"categoryorder": "total ascending"}, height=380)
    st.plotly_chart(fig_bar, use_container_width=True)
    st.dataframe(comp_df, hide_index=True, use_container_width=True)

# ==============================================================================
# TAB 3: Budget Forecast
# ==============================================================================
with tab3:
    st.subheader("Monthly & Annual Fuel Budget Forecast")
    f_col1, f_col2, f_col3 = st.columns(3)
    with f_col1:
        daily_dist = st.number_input(f"Average Daily Commute ({distance_unit})", min_value=1.0, value=40.0, step=5.0)
    with f_col2:
        days_per_week = st.slider("Driving Days per Week", 1, 7, 5)
    with f_col3:
        price_change_pct = st.slider("Expected Annual Fuel Price Change (%)", -20, 40, 5)

    weekly_km = convert_distance_to_km(daily_dist * days_per_week, distance_unit)
    monthly_km = weekly_km * 4.33
    annual_km = weekly_km * 52

    monthly_fuel = monthly_km / eff_km_per_unit
    monthly_cost = monthly_fuel * fuel_price
    annual_cost = annual_km / eff_km_per_unit * fuel_price

    b1, b2, b3 = st.columns(3)
    b1.metric("Monthly Distance", f"{monthly_km:,.0f} km")
    b2.metric("Projected Monthly Cost", f"{sym}{monthly_cost:,.2f}")
    b3.metric("Projected Annual Cost", f"{sym}{annual_cost:,.2f}")

    # 12-month projection chart
    months = pd.date_range(start="2027-01-01", periods=12, freq="MS").strftime("%b %Y")
    monthly_rates = [fuel_price * ((1 + (price_change_pct / 100.0)) ** (i / 12.0)) for i in range(12)]
    proj_costs = [monthly_fuel * r for r in monthly_rates]
    proj_df = pd.DataFrame({
        "Month": months,
        f"Projected Cost ({sym})": [round(c, 2) for c in proj_costs],
        "Cumulative Cost": [round(sum(proj_costs[: i + 1]), 2) for i in range(12)],
    })

    fig_line = go.Figure()
    fig_line.add_trace(go.Bar(x=proj_df["Month"], y=proj_df[f"Projected Cost ({sym})"], name="Monthly Cost"))
    fig_line.add_trace(go.Scatter(x=proj_df["Month"], y=proj_df["Cumulative Cost"], name="Cumulative Cost", yaxis="y2", mode="lines+markers"))
    fig_line.update_layout(
        title="12-Month Fuel Spend Projection",
        yaxis=dict(title=f"Monthly ({sym})"),
        yaxis2=dict(title=f"Cumulative ({sym})", overlaying="y", side="right"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=380,
    )
    st.plotly_chart(fig_line, use_container_width=True)

# ==============================================================================
# TAB 4: Trip History Analytics
# ==============================================================================
with tab4:
    st.subheader("Sample Trip History Log & Analytics")
    st.write("Explore the bundled 30-day sample dataset or upload your own CSV with similar columns.")

    uploaded = st.file_uploader("Upload Custom Trip CSV (optional)", type=["csv"])
    trips_df = pd.read_csv(uploaded) if uploaded else sample_trips_df.copy()
    if "Date" in trips_df.columns:
        trips_df["Date"] = pd.to_datetime(trips_df["Date"])

    t_col1, t_col2 = st.columns(2)
    with t_col1:
        fig_hist = px.line(
            trips_df.sort_values("Date"),
            x="Date",
            y="Total_Cost",
            color="Fuel_Type",
            markers=True,
            title="Daily Fuel Spend Trend",
        )
        st.plotly_chart(fig_hist, use_container_width=True)
    with t_col2:
        route_summary = trips_df.groupby("Route", as_index=False)["Total_Cost"].sum()
        fig_route = px.bar(route_summary, x="Route", y="Total_Cost", title="Total Spend by Route", color="Route")
        st.plotly_chart(fig_route, use_container_width=True)

    st.dataframe(trips_df, hide_index=True, use_container_width=True)
    csv_bytes = trips_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Trip History CSV",
        data=csv_bytes,
        file_name="trip_history_export.csv",
        mime="text/csv",
    )
