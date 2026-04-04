# ---------------- TECHNICAL INDICATORS ----------------
# adding all indicators in one place (might split later if this grows too much)

def add_indicators(df):
    # --- Moving Averages ---
    df["SMA50"] = df["Close"].rolling(window=50).mean()
    df["SMA200"] = df["Close"].rolling(window=200).mean()

    # EMA (faster reaction than SMA)
    df["EMA20"] = df["Close"].ewm(span=20, adjust=False).mean()

    # --- RSI ---
    # basic RSI calculation (not using any library here)
    delta = df["Close"].diff()

    gains = delta.clip(lower=0)
    losses = -delta.clip(upper=0)

    avg_gain = gains.rolling(window=14).mean()
    avg_loss = losses.rolling(window=14).mean()

    # adding small value to avoid division by zero (important!)
    rs = avg_gain / (avg_loss + 1e-10)

    df["RSI"] = 100 - (100 / (1 + rs))

    # --- MACD ---
    ema_fast = df["Close"].ewm(span=12, adjust=False).mean()
    ema_slow = df["Close"].ewm(span=26, adjust=False).mean()

    df["MACD"] = ema_fast - ema_slow
    df["Signal"] = df["MACD"].ewm(span=9, adjust=False).mean()

    # --- Bollinger Bands ---
    middle_band = df["Close"].rolling(window=20).mean()
    std_dev = df["Close"].rolling(window=20).std()

    df["BB_MIDDLE"] = middle_band
    df["BB_STD"] = std_dev  # not always needed but keeping it for debugging

    df["BB_UPPER"] = middle_band + (2 * std_dev)
    df["BB_LOWER"] = middle_band - (2 * std_dev)

    # NOTE: not handling NaNs here, assuming caller will clean it
    return df
