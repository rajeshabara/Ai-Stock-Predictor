import os
from datetime import datetime

import pandas as pd


# ---------------- REPORT GENERATION ----------------
def save_report(df, stock, model_results=None, advisor_result=None):
    try:
        # making a copy so we don't accidentally mess original df
        report_df = df.copy()

        # adding some metadata
        report_df["Stock"] = stock
        report_df["Generated_On"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # --- model results ---
        if model_results:
            # assuming dict like {"ARIMA": val, ...}
            for model_name, value in model_results.items():
                # NOTE: only storing RMSE for now (might expand later)
                report_df[f"{model_name}_RMSE"] = value

        # --- advisor output ---
        if advisor_result:
            signal, reason = advisor_result
            report_df["AI_Signal"] = signal
            report_df["AI_Reason"] = reason

        # filenames with timestamp (avoids overwrite issues)
        now_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        csv_name = f"{stock}_report_{now_str}.csv"
        xlsx_name = f"{stock}_report_{now_str}.xlsx"

        # saving files
        report_df.to_csv(csv_name, index=False)
        report_df.to_excel(xlsx_name, index=False)

        # try opening excel automatically (Windows)
        try:
            os.startfile(os.path.abspath(xlsx_name))
        except Exception as e:
            # ignore if not supported (e.g., Linux/Mac)
            # might add cross-platform later
            pass

        return xlsx_name

    except Exception as err:
        # basic error handling
        print("Report Error:", err)
        return None
