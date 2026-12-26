# Big Bend Weather Tracker

---

This project analyzes temperature variations at the Chisos Basin Campground (29.2759° N, 103.3024° W) in Big Bend National Park, Texas.

## Features
* **(`weather.py`):** Pulls current conditions, a 7-day forecast, and 5-year historical camping window averages (August 1 – 14) from the Open-Meteo API.
* **Scheduled Logging (GitHub Actions):** Runs automatically to add new readings to `daily_log.csv` and update `forecast_weather.csv`, `historical_weather.csv`, and `dashboard.html`.
* **Interactive Dashboard (`app.py`):** A Streamlit web app displaying latest, maximum, and minimum temperature metrics, customizable hot/cold alert threshold sliders, a Plotly time-series chart, and a searchable data log.

## Project Files
* `app.py` — Streamlit interactive dashboard
* `weather.py` — Data collection, logging, and HTML chart generator
* `daily_log.csv` — Timestamped temperature log (°C and °F)
* `forecast_weather.csv` & `historical_weather.csv` — 7-day forecast and 5-year August averages, respectively
* `requirements.txt` — Python dependencies (`streamlit`, `pandas`, `plotly`, `requests`)

## Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
