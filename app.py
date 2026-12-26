import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title = "Temperature Dashboard", layout = "wide")

st.title("Temperature Dashboard")

df = pd.read_csv("daily_log.csv", skipinitialspace = True)
df["datetime"] = pd.to_datetime(df["time"])
df = df.sort_values("datetime")

max_idx = df["temp_f"].idxmax()
min_idx = df["temp_f"].idxmin()

col1, col2, col3 = st.columns(3)
col1.metric("Latest Reading", f"{round(df['temp_f'].iloc[-1], 1)}°F")
col2.metric("All-Time Maximum", f"{round(df.loc[max_idx, 'temp_f'], 1)}°F")
col3.metric("All-Time Minimum", f"{round(df.loc[min_idx, 'temp_f'], 1)}°F")

st.divider()
st.subheader("Alert Thresholds")

tcol1, tcol2 = st.columns(2)
hot = tcol1.slider("Hot Alert (°F)", min_value = 60, max_value = 110, value = 80)
cold = tcol2.slider("Cold Alert (°F)", min_value = 20, max_value = 65, value = 45)

st.divider()

fig = go.Figure()

fig.add_scatter(
    x = df["datetime"], y = df["temp_f"],
    mode = "lines+markers", name = "Temperature (°F)",
    line = dict(color = "steelblue", width = 2),
    marker = dict(size = 6),
    hovertemplate = "Temperature (°F): %{y:.1f}<extra></extra>"
)

fig.add_scatter(
    x = [df.loc[max_idx, "datetime"]],
    y = [df.loc[max_idx, "temp_f"]],
    mode = "markers+text",
    marker = dict(color = "red", size = 14, symbol = "star"),
    text = [f"Maximum: {round(df.loc[max_idx, 'temp_f'], 1)}°F"],
    textposition = "top right", name = "Maximum",
    hoverinfo = "skip"
)

fig.add_scatter(
    x = [df.loc[min_idx, "datetime"]],
    y = [df.loc[min_idx, "temp_f"]],
    mode = "markers+text",
    marker = dict(color = "royalblue", size = 14, symbol = "star"),
    text = [f"Minimum: {round(df.loc[min_idx, 'temp_f'], 1)}°F"],
    textposition = "bottom right", name = "Minimum",
    hoverinfo = "skip"
)

fig.add_hline(
    y = hot, line_dash = "dash", line_color = "red", line_width = 1.5,
    annotation_text = f"Hot: {hot}°F", annotation_position = "top right",
    annotation_font_color = "red"
)

fig.add_hline(
    y = cold, line_dash = "dash", line_color = "royalblue", line_width = 1.5,
    annotation_text = f"Cold: {cold}°F", annotation_position = "bottom right",
    annotation_font_color = "royalblue"
)

fig.update_layout(
    yaxis_title = "Temperature (°F)",
    xaxis_title = "Date / Time",
    hovermode = "x unified",
    plot_bgcolor = "white",
    paper_bgcolor = "white",
    font = dict(color = "black"),
    xaxis = dict(gridcolor = "lightgray", tickfont = dict(color = "black"), tickformat = "%b %d, %Y"),
    yaxis = dict(gridcolor = "lightgray", tickfont = dict(color = "black"))
)

st.plotly_chart(fig, width = "stretch", theme = None)

st.divider()
st.subheader("7-Day Forecast")

forecast_df = pd.read_csv("forecast_weather.csv", skipinitialspace = True)
hist_df = pd.read_csv("historical_weather.csv", skipinitialspace = True)

forecast_df["dt"] = pd.to_datetime(forecast_df["date"])
forecast_df["max_f"] = (forecast_df["max_temp"] * 9 / 5 + 32).round(1)
forecast_df["min_f"] = (forecast_df["min_temp"] * 9 / 5 + 32).round(1)

hist_avg_high = (hist_df["max_temp"] * 9 / 5 + 32).mean()
hist_avg_low = (hist_df["min_temp"] * 9 / 5 + 32).mean()

cols = st.columns(len(forecast_df))

for i, row in forecast_df.iterrows():
    day_name = f"TODAY ({row['dt'].strftime('%a').upper()})" if i == 0 else row["dt"].strftime("%a").upper()
    date_label = row["dt"].strftime("%b %d")

    pct_high = ((row["max_f"] - hist_avg_high) / hist_avg_high) * 100
    pct_low = ((row["min_f"] - hist_avg_low) / hist_avg_low) * 100

    with cols[i]:
        with st.container(border = True):
            st.markdown(f"**{day_name}**")
            st.caption(date_label)
            st.metric(
                label = "High",
                value = f"{row['max_f']:.0f}°F",
                delta = f"{pct_high:+.1f}%"
            )
            st.metric(
                label = "Low",
                value = f"{row['min_f']:.0f}°F",
                delta = f"{pct_low:+.1f}%"
            )
