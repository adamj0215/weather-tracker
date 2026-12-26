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

st.plotly_chart(fig, use_container_width = True, theme = None)

st.divider()
st.subheader("Data Log")

log = df[["datetime", "temperature_2m", "temp_f"]].copy()
log = log.sort_values("datetime", ascending = False)
log.columns = ["Date / Time", "Temp (°C)", "Temp (°F)"]

log["Temp (°F)"] = log["Temp (°F)"].round(1)
log["Temp (°C)"] = log["Temp (°C)"].round(1)
log["Date / Time"] = log["Date / Time"].dt.strftime("%b %d, %Y, %H:%M")

styled_log = log.style.set_properties(**{"color": "black", "background-color": "white"})
st.dataframe(styled_log,
             use_container_width = True,
             hide_index = True,
             column_config = {
                 "Temp (°C)": st.column_config.NumberColumn(format = "%.1f"),
                 "Temp (°F)": st.column_config.NumberColumn(format = "%.1f")
                 })