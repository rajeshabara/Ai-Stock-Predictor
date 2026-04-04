import tkinter as tk
from tkinter import ttk
import threading

from data import fetch_data, clean_data
from indicators import add_indicators
from models import arima_model, prophet_model, lstm_model
from advisor import ai_advisor
from plotter import plot_chart


# ================= STOCK LIST =================
stocks = [
    "AAPL", "MSFT", "GOOG", "AMZN", "TSLA",
    "META", "NVDA", "NFLX", "INFY.NS", "RELIANCE.NS"
]

# ================= ROOT =================
root = tk.Tk()
root.title("IntelliTrade AI FINAL 🚀")
root.geometry("1400x850")
root.configure(bg="#121212")

# ================= FUNCTIONS =================
def ui_set(var, value):
    root.after(0, lambda: var.set(value))


def update_result(text):
    result_text.config(state="normal")
    result_text.delete("1.0", "end")
    result_text.insert("1.0", text)
    result_text.config(state="disabled")


# ================= DASHBOARD =================
def make_card(parent, title):
    frame = tk.Frame(parent, bg="#1e1e1e", bd=1, relief="solid")
    frame.pack(fill="x", padx=20, pady=8)

    tk.Label(frame, text=title, bg="#1e1e1e",
             fg="gray", font=("Arial", 10)).pack(anchor="w", padx=10)

    value = tk.Label(frame, text="—", bg="#1e1e1e",
                     fg="white", font=("Arial", 14, "bold"))
    value.pack(anchor="w", padx=10, pady=5)

    return value


def update_dashboard(df, stock, best, signal, metric):
    price = df["Close"].iloc[-1]
    rsi = df["RSI"].iloc[-1]
    macd = df["MACD"].iloc[-1]

    trend = "Uptrend 📈" if df["SMA50"].iloc[-1] > df["SMA200"].iloc[-1] else "Downtrend 📉"

    stock_lbl.config(text=stock)
    price_lbl.config(text=f"{price:.2f}")
    metric_lbl.config(text=metric)
    model_lbl.config(text=best)
    signal_lbl.config(text=signal)
    rsi_lbl.config(text=f"{rsi:.2f}")
    macd_lbl.config(text=f"{macd:.2f}")
    trend_lbl.config(text=trend)


# ================= PROCESS =================
def process():
    try:
        stock = stock_var.get()
        selected_metric = metric_var.get()

        ui_set(status_var, f"Processing {stock}...")

        df = fetch_data(stock)
        df = clean_data(df)
        df = add_indicators(df)
        df.dropna(inplace=True)

        a = arima_model(df["Close"])
        p = prophet_model(df)
        l = lstm_model(df["Close"])

        signal, reason = ai_advisor(df)

        model_scores = {
            "ARIMA": a[selected_metric],
            "PROPHET": p[selected_metric],
            "LSTM": l[selected_metric]
        }

        if selected_metric == "R2":
            best = max(model_scores, key=model_scores.get)
        else:
            best = min(model_scores, key=model_scores.get)

        result = f"""
📌 {stock}

ARIMA → RMSE:{a['RMSE']:.2f}, MAE:{a['MAE']:.2f}, MAPE:{a['MAPE']:.2f}, R2:{a['R2']:.2f}
PROPHET → RMSE:{p['RMSE']:.2f}, MAE:{p['MAE']:.2f}, MAPE:{p['MAPE']:.2f}, R2:{p['R2']:.2f}
LSTM → RMSE:{l['RMSE']:.2f}, MAE:{l['MAE']:.2f}, MAPE:{l['MAPE']:.2f}, R2:{l['R2']:.2f}

📊 Selected Metric: {selected_metric}
🏆 Best Model: {best}

🤖 AI Signal: {signal}
Reason: {reason}
"""

        update_result(result)
        update_dashboard(df, stock, best, signal, selected_metric)

        ui_set(status_var, "Done ✅")

    except Exception as e:
        ui_set(status_var, f"Error: {str(e)}")


def run():
    threading.Thread(target=process).start()


def show_chart():
    stock = stock_var.get()

    df = fetch_data(stock)
    df = clean_data(df)
    df = add_indicators(df)
    df.dropna(inplace=True)

    plot_chart(df, stock)


# ================= UI =================
main_frame = tk.Frame(root, bg="#121212")
main_frame.pack(fill="both", expand=True)

# LEFT PANEL
left = tk.Frame(main_frame, bg="#1e1e1e", width=400)
left.pack(side="left", fill="y")

tk.Label(left, text="IntelliTrade AI", bg="#1e1e1e",
         fg="cyan", font=("Arial", 20, "bold")).pack(pady=10)

stock_var = tk.StringVar(value="META")
stock_box = ttk.Combobox(left, textvariable=stock_var, values=stocks, state="readonly")
stock_box.pack(pady=6, padx=10, fill="x")

# METRIC DROPDOWN
metric_var = tk.StringVar(value="RMSE")
metric_box = ttk.Combobox(
    left,
    textvariable=metric_var,
    values=["RMSE", "MAE", "MAPE", "R2"],
    state="readonly"
)
metric_box.pack(pady=6, padx=10, fill="x")

tk.Button(left, text="Run 🚀", command=run).pack(pady=6, padx=10, fill="x")
tk.Button(left, text="Show Chart 📊", command=show_chart).pack(pady=6, padx=10, fill="x")

status_var = tk.StringVar(value="Idle")
tk.Label(left, textvariable=status_var, bg="#1e1e1e",
         fg="yellow").pack(pady=6)

result_text = tk.Text(left, height=30, bg="#1e1e1e",
                      fg="white", insertbackground="white")
result_text.pack(fill="both", expand=True, padx=10, pady=10)

result_text.insert("1.0", "Results will appear here.")
result_text.config(state="disabled")

# RIGHT DASHBOARD
right = tk.Frame(main_frame, bg="#121212")
right.pack(side="right", fill="both", expand=True)

tk.Label(
    right,
    text="📊 Live Dashboard",
    bg="#121212",
    fg="cyan",
    font=("Arial", 22, "bold")
).pack(pady=20)

stock_lbl = make_card(right, "Stock")
price_lbl = make_card(right, "Close Price")
metric_lbl = make_card(right, "Selected Metric")
model_lbl = make_card(right, "Best Model")
signal_lbl = make_card(right, "AI Signal")
rsi_lbl = make_card(right, "RSI")
macd_lbl = make_card(right, "MACD")
trend_lbl = make_card(right, "Trend")

root.mainloop()