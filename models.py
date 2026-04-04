import numpy as np
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from statsmodels.tsa.arima.model import ARIMA

try:
    from prophet import Prophet
except Exception:
    from fbprophet import Prophet   # fallback (older envs still use this)

from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense
from tensorflow.keras import Input


# ---------------- METRICS ----------------
def evaluate_model(actual, predicted):
    # converting to numpy just to be safe (sometimes pandas causes weird issues)
    actual = np.array(actual)
    predicted = np.array(predicted)

    # basic metrics
    mae_val = mean_absolute_error(actual, predicted)
    rmse_val = np.sqrt(mean_squared_error(actual, predicted))

    # adding tiny value in denominator to avoid division by zero (learned this the hard way)
    mape_val = np.mean(np.abs((actual - predicted) / (actual + 1e-10))) * 100

    r2_val = r2_score(actual, predicted)

    results = {
        "MAE": float(mae_val),
        "RMSE": float(rmse_val),
        "MAPE": float(mape_val),
        "R2": float(r2_val)
    }

    return results   # could return tuple but dict is easier to read


# ---------------- ARIMA ----------------
def arima_model(series_data):
    # simple train-test split
    split_idx = int(len(series_data) * 0.8)

    train_data = series_data[:split_idx]
    test_data = series_data[split_idx:]

    # NOTE: these params are kinda arbitrary, might need tuning later
    model = ARIMA(train_data, order=(5, 1, 0))
    fitted_model = model.fit()

    predictions = fitted_model.forecast(len(test_data))

    return evaluate_model(test_data, predictions)


# ---------------- PROPHET ----------------
def prophet_model(df):
    # Prophet expects specific column names (ds, y)
    temp_df = df[["Date", "Close"]].copy()
    temp_df.columns = ["ds", "y"]

    model = Prophet()

    # fitting on full data (maybe not ideal but keeping it simple)
    model.fit(temp_df)

    forecast = model.predict(temp_df)

    # just evaluating last 100 points (random choice tbh, but works okay)
    actual_vals = temp_df["y"][-100:]
    pred_vals = forecast["yhat"][-100:]

    return evaluate_model(actual_vals, pred_vals)


# ---------------- LSTM ----------------
def lstm_model(data):
    scaler = MinMaxScaler()

    # reshaping because keras expects 2D
    scaled_data = scaler.fit_transform(data.values.reshape(-1, 1))

    X_data, y_data = [], []

    # creating sequences (window size = 60)
    for i in range(60, len(scaled_data)):
        X_data.append(scaled_data[i - 60:i])
        y_data.append(scaled_data[i])

    X_data = np.array(X_data)
    y_data = np.array(y_data)

    # splitting
    split_point = int(len(X_data) * 0.8)

    X_train = X_data[:split_point]
    X_test = X_data[split_point:]

    y_train = y_data[:split_point]
    y_test = y_data[split_point:]

    # model definition
    # could probably experiment with layers but keeping it basic for now
    model = Sequential([
        Input(shape=(X_data.shape[1], 1)),
        LSTM(32, return_sequences=True),
        LSTM(32),
        Dense(1)
    ])

    model.compile(optimizer="adam", loss="mse")

    # only 2 epochs just for speed (not great for accuracy though)
    model.fit(X_train, y_train, epochs=2, batch_size=16, verbose=0)

    predictions = model.predict(X_test, verbose=0)

    # converting back to original scale
    predictions = scaler.inverse_transform(predictions)

    # NOTE: sometimes inverse_transform on y_test can be tricky
    y_test = scaler.inverse_transform(y_test)

    return evaluate_model(y_test, predictions)
