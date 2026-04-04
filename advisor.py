def ai_advisor(df):
    try:
        rsi = float(df["RSI"].iloc[-1])
        macd = float(df["MACD"].iloc[-1])
        signal_line = float(df["Signal"].iloc[-1])
        price = float(df["Close"].iloc[-1])
        sma50 = float(df["SMA50"].iloc[-1])
        sma200 = float(df["SMA200"].iloc[-1])

        upper = float(df["BB_UPPER"].iloc[-1]) if "BB_UPPER" in df.columns else None
        lower = float(df["BB_LOWER"].iloc[-1]) if "BB_LOWER" in df.columns else None

        score = 0
        reasons = []

        if rsi < 30:
            score += 2
            reasons.append("RSI Oversold")
        elif rsi > 70:
            score -= 2
            reasons.append("RSI Overbought")

        if macd > signal_line:
            score += 1
            reasons.append("MACD Bullish")
        else:
            score -= 1
            reasons.append("MACD Bearish")

        if sma50 > sma200:
            score += 1
            reasons.append("Uptrend")
        else:
            score -= 1
            reasons.append("Downtrend")

        if upper is not None and lower is not None:
            if price < lower:
                score += 1
                reasons.append("Below Lower Band")
            elif price > upper:
                score -= 1
                reasons.append("Above Upper Band")

        if score >= 3:
            return "STRONG BUY 🚀", ", ".join(reasons)
        elif score == 2:
            return "BUY 📈", ", ".join(reasons)
        elif score == 1:
            return "WEAK BUY ⚠️", ", ".join(reasons)
        elif score == 0:
            return "HOLD ⚖️", ", ".join(reasons)
        elif score == -1:
            return "WEAK SELL ⚠️", ", ".join(reasons)
        elif score == -2:
            return "SELL 📉", ", ".join(reasons)
        else:
            return "STRONG SELL 🔻", ", ".join(reasons)

    except Exception:
        return "HOLD ⚖️", "Insufficient data"