import pandas as pd
import yfinance as yf


# ---------------- DATA FETCH ----------------
def fetch_data(stock_symbol):
    # pulling data from Yahoo Finance
    # (sometimes this can be slow depending on network)
    data = yf.download(
        stock_symbol,
        period="5y",
        interval="1d",
        progress=False
    )

    # basic validation
    if data.empty:
        raise ValueError(f"No data found for {stock_symbol}")

    # sometimes columns come as MultiIndex (annoying...)
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    data = data.reset_index()

    return data


# ---------------- CLEANING ----------------
def clean_data(df):
    # removing duplicate rows just in case
    df = df.drop_duplicates()

    numeric_cols = ["Open", "High", "Low", "Close", "Adj Close", "Volume"]

    for col in numeric_cols:
        if col in df.columns:
            # converting to numeric (coerce errors to NaN)
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # filling missing values (not perfect but works for now)
    df = df.ffill().bfill()

    # final cleanup
    df = df.dropna()

    # resetting index because things can get messy after drops
    df = df.reset_index(drop=True)

    return df
