import requests
import pandas as pd
import plotly.graph_objects as go
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
import time
import os

# Camping location
LATITUDE = 29.327815
LONGITUDE = -103.205956
LOCATION_NAME = "Chisos Basin Campground, Big Bend National Park"

# Prepares the values
def generate_dashboard(df):
    max_idx = df["temp_f"].idxmax()
    min_idx = df["temp_f"].idxmin()

    fig = go.Figure()

    fig.add_scatter(
        x = df["datetime"], y = df["temp_f"],
        mode = "lines+markers", name = "Temperature (°F)"
    )

    fig.add_scatter(
        x = [df.loc[max_idx, "datetime"]],
        y = [df.loc[max_idx, "temp_f"]],
        mode = "markers+text",
        marker = dict(color = "red", size = 14, symbol = "star"),
        text = [f"Max: {round(df.loc[max_idx, 'temp_f'], 1)}°F"],
        textposition = "top right", name = "Maximum Temperature"
    )

    fig.add_scatter(
        x = [df.loc[min_idx, "datetime"]],
        y = [df.loc[min_idx, "temp_f"]],
        mode = "markers+text",
        marker = dict(color = "royalblue", size = 14, symbol = "star"),
        text = [f"Min: {round(df.loc[min_idx, 'temp_f'], 1)}°F"],
        textposition = "bottom right", name = "Minimum Temperature"
    )

    fig.update_layout(
        title = f"Temperature Log for {LOCATION_NAME}",
        xaxis_title = "Date and Time",
        yaxis_title = "Temperature (°F)"
    )

    fig.write_html("dashboard.html", include_plotlyjs = "cdn")
    print("Dashboard saved to dashboard.html")

def get_historical_weather(lat, lon, start_date, end_date):
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start_date,
        "end_date": end_date,
        "daily": "temperature_2m_max,temperature_2m_min",
        "timezone": "America/Chicago"
    }
    response = requests.get(url, params = params, timeout = 60)

    return response.json()

def get_forecast(lat, lon):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": "temperature_2m_max,temperature_2m_min",
        "timezone": "America/Chicago",
        "forecast_days": 7
    }
    response = requests.get(url, params = params, timeout = 30)

    return response.json()

# Retrieves the current air temperature for a given latitude and longitude
def get_current_weather(lat, lon):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m",
        "timezone": "America/Chicago"
    }
    response = requests.get(url, params = params)
    return response.json()

today = datetime.now(ZoneInfo("America/Chicago")).date()
current_year = today.year

# Collects historical data for the last 5 years
try:
    hist_start = today.replace(year = current_year - 5)
except ValueError:
    hist_start = today.replace(year = current_year - 5, day = 28)

hist_end = today - timedelta(days = 1)
hist_data = get_historical_weather(LATITUDE, LONGITUDE, hist_start, hist_end)

if "daily" not in hist_data:
    raise RuntimeError(f"Open-Meteo historical error: {hist_data}")

full_hist_df = pd.DataFrame({
    "date": hist_data["daily"]["time"],
    "max_temp": hist_data["daily"]["temperature_2m_max"],
    "min_temp": hist_data["daily"]["temperature_2m_min"]
})

target_days = {(today + timedelta(days = d)).strftime("%m-%d") for d in range(7)}
full_hist_df["month_day"] = pd.to_datetime(full_hist_df["date"]).dt.strftime("%m-%d")
historical_df = full_hist_df[full_hist_df["month_day"].isin(target_days)].drop(columns = ["month_day"]).reset_index(drop = True)
print(f"Fetched {len(historical_df)} historical days from {hist_start} to {hist_end}")

# Gets the 7-day forecast
forecast_data = get_forecast(LATITUDE, LONGITUDE)

forecast_df = pd.DataFrame({
    "date": forecast_data["daily"]["time"],
    "max_temp": forecast_data["daily"]["temperature_2m_max"],
    "min_temp": forecast_data["daily"]["temperature_2m_min"]
})

current_data = get_current_weather(LATITUDE, LONGITUDE)
current_temp = current_data["current"]["temperature_2m"]
current_time = current_data["current"]["time"]

temp_c = current_temp
temp_f = round(temp_c * 9/5 + 32, 1)

log_df = pd.DataFrame({
    "date": [str(today)],
    "time": [current_time],
    "temperature_2m": [temp_c],
    "temp_f": [temp_f]
})

log_file = "daily_log.csv"
log_df.to_csv(log_file, mode = "a", header = not os.path.isfile(log_file), index = False)
print(f"Logged current temperature: {current_temp} °C at {current_time}")

# Prints results
print(f"Weather analysis for {LOCATION_NAME}")
print("=" * 40)

print("\n--- Historical Averages (last 5 years, your camping dates) ---")
print(historical_df)
print(f"\nAverage High: {historical_df['max_temp'].mean():.1f}°C")
print(f"Average Low: {historical_df['min_temp'].mean():.1f}°C")

print("\n--- 7-Day Forecast ---")
print(forecast_df)

# Saves to CSV files
historical_df.to_csv("historical_weather.csv", index = False)
forecast_df.to_csv("forecast_weather.csv", index = False)
print("\nData saved to CSV files.")

df = pd.read_csv(log_file)
df["datetime"] = pd.to_datetime(df["time"])
df = df.sort_values("datetime")

generate_dashboard(df)