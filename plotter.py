import os
import subprocess

import plotly.graph_objects as go
from plotly.subplots import make_subplots


# ---------------- BROWSER OPEN ----------------
def _open_in_browser(file_path: str):
    # trying Chrome first (because... well, everyone uses it 😅)
    chrome_paths = [
        r"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
        r"C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
    ]

    # fallback to Edge if Chrome not found
    edge_paths = [
        r"C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe",
        r"C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
    ]

    all_paths = chrome_paths + edge_paths

    for browser_path in all_paths:
        if os.path.exists(browser_path):
            try:
                subprocess.Popen([browser_path, file_path])
                return
            except Exception as e:
                # not sure why this would fail, but just in case
                print("Browser launch failed:", e)

    # last fallback (Windows default)
    try:
        os.startfile(file_path)
    except Exception as e:
        print("Couldn't open file automatically:", e)


# ---------------- MAIN PLOT ----------------
def plot_chart(df, stock, frame=None):
    try:
        # creating subplots layout
        fig = make_subplots(
            rows=4,
            cols=1,
            shared_xaxes=True,
            vertical_spacing=0.03,
            row_heights=[0.5, 0.15, 0.2, 0.15]  # tweaked this a bit earlier, seems okay
        )

        # ---- PRICE (Candlestick) ----
        fig.add_trace(
            go.Candlestick(
                x=df["Date"],
                open=df["Open"],
                high=df["High"],
                low=df["Low"],
                close=df["Close"],
                name="Price"
            ),
            row=1, col=1
        )

        # moving averages & indicators (honestly a bit crowded but useful)
        fig.add_trace(go.Scatter(x=df["Date"], y=df["SMA50"], name="SMA50", line=dict(width=2)), row=1, col=1)
        fig.add_trace(go.Scatter(x=df["Date"], y=df["SMA200"], name="SMA200", line=dict(width=2)), row=1, col=1)

        # EMA (not always needed but keeping it)
        fig.add_trace(go.Scatter(x=df["Date"], y=df["EMA20"], name="EMA20", line=dict(width=2)), row=1, col=1)

        # Bollinger Bands
        fig.add_trace(go.Scatter(x=df["Date"], y=df["BB_UPPER"], name="BB Upper", line=dict(dash="dot")), row=1, col=1)
        fig.add_trace(go.Scatter(x=df["Date"], y=df["BB_LOWER"], name="BB Lower", line=dict(dash="dot")), row=1, col=1)

        # ---- RSI ----
        fig.add_trace(
            go.Scatter(
                x=df["Date"],
                y=df["RSI"],
                name="RSI",
                line=dict(width=2)
            ),
            row=2, col=1
        )

        # ---- MACD ----
        fig.add_trace(go.Scatter(x=df["Date"], y=df["MACD"], name="MACD", line=dict(width=2)), row=3, col=1)
        fig.add_trace(go.Scatter(x=df["Date"], y=df["Signal"], name="Signal", line=dict(width=2)), row=3, col=1)

        # ---- VOLUME ----
        fig.add_trace(
            go.Bar(
                x=df["Date"],
                y=df["Volume"],
                name="Volume",
                opacity=0.6
            ),
            row=4, col=1
        )

        # layout settings (might tweak styling later)
        fig.update_layout(
            title={
                "text": f"{stock} - Advanced Technical Analysis 📊",
                "x": 0.5,
                "font": dict(size=24)
            },
            template="plotly_dark",
            height=1000,
            xaxis_rangeslider_visible=True
        )

        # saving to html (could use temp file instead maybe?)
        file_path = os.path.abspath("chart.html")

        fig.write_html(
            file_path,
            include_plotlyjs="cdn",
            full_html=True
        )

        _open_in_browser(file_path)

    except Exception as err:
        # basic error logging (not very fancy)
        print("Plot Error:", err)
