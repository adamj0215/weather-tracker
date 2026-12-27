import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title = "Temperature Dashboard", layout = "wide")

header_left, header_right = st.columns([3, 1])

with header_left:
    st.title("Temperature Dashboard")

with header_right:
    st.iframe(
        r"""
        <div id="clock" style="
            text-align: right;
            font-family: sans-serif;
            padding-top: 14px;
            line-height: 1.4;
        "></div>
        <script>
            function applyThemeColor() {
                const clockEl = document.getElementById('clock');
                let isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
                try {
                    const parentBg = window.parent.getComputedStyle(window.parent.document.body).backgroundColor;
                    const rgb = parentBg.match(/\d+/g);
                    if (rgb && rgb.length >= 3) {
                        const brightness = (Number(rgb[0]) * 299 + Number(rgb[1]) * 587 + Number(rgb[2]) * 114) / 1000;
                        isDark = brightness < 128;
                    }
                } catch (e) {}
                clockEl.style.color = isDark ? '#FAFAFA' : '#111111';
            }

            function updateClock() {
                applyThemeColor();
                const now = new Date();
                const dateStr = now.toLocaleDateString('en-US', {
                    weekday: 'long',
                    year: 'numeric',
                    month: 'long',
                    day: 'numeric'
                });
                const timeStr = now.toLocaleTimeString('en-US', {
                    hour: '2-digit',
                    minute: '2-digit',
                    second: '2-digit',
                    hour12: true,
                    timeZoneName: 'short'
                });
                document.getElementById('clock').innerHTML =
                    '<div style="font-size: 14px; font-weight: 600;">' + dateStr + '</div>' +
                    '<div style="font-size: 16px; font-weight: 700;">' + timeStr + '</div>';
            }

            updateClock();
            setInterval(updateClock, 1000);
        </script>
        """,
        height = 65
    )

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
hot = tcol1.slider(":red[Hot Alert (°F)]", min_value = 60, max_value = 110, value = 80)
cold = tcol2.slider(":blue[Cold Alert (°F)]", min_value = 20, max_value = 65, value = 45)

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
forecast_df["month_day"] = forecast_df["dt"].dt.strftime("%m-%d")
forecast_df["max_f"] = (forecast_df["max_temp"] * 9 / 5 + 32).round(1)
forecast_df["min_f"] = (forecast_df["min_temp"] * 9 / 5 + 32).round(1)

hist_df["dt"] = pd.to_datetime(hist_df["date"])
hist_df["month_day"] = hist_df["dt"].dt.strftime("%m-%d")
hist_df["max_f"] = hist_df["max_temp"] * 9 / 5 + 32
hist_df["min_f"] = hist_df["min_temp"] * 9 / 5 + 32

daily_hist_avg = hist_df.groupby("month_day")[["max_f", "min_f"]].mean()

today_date = pd.Timestamp.now(tz = "America/Chicago").date()
cols = st.columns(len(forecast_df))

for i, row in forecast_df.iterrows():
    if row["dt"].date() == today_date:
        day_name = f"TODAY ({row['dt'].strftime('%a').upper()})"
    else:
        day_name = row["dt"].strftime("%a").upper()

    date_label = row["dt"].strftime("%b %d")
    md = row["month_day"]

    if md in daily_hist_avg.index:
        day_avg_high = daily_hist_avg.loc[md, "max_f"]
        day_avg_low = daily_hist_avg.loc[md, "min_f"]
    else:
        day_avg_high = hist_df["max_f"].mean()
        day_avg_low = hist_df["min_f"].mean()

    pct_high = ((row["max_f"] - day_avg_high) / day_avg_high) * 100
    pct_low = ((row["min_f"] - day_avg_low) / day_avg_low) * 100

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

st.divider()
st.markdown(
    "<div style='text-align: center; color: gray; font-size: 14px;'>"
    "Created by adamj0215 | <a href='https://github.com/adamj0215/weather-tracker' target='_blank'>Follow adamj0215 on GitHub</a>"
    "</div>",
    unsafe_allow_html = True
)