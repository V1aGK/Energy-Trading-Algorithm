import pandas as pd
import numpy as np
import os 

from src.config import PROCESSED, RESULTS
from src.evaluation import compute_metrics, split_year, walk_forward

class NaiveModel:
    def __init__(self, column):
        self.column = column          # which lag column to use

    def fit(self, X, y):
        return self                   # nothing to learn

    def predict(self, X):
        return X[self.column].values
    
df_naive = pd.read_parquet(PROCESSED / "merged_data.parquet")
# Create naive forecasts by shifting the actual spot price by 24 hours and 168 hours (1 week)
df_naive["Naive_Forecast_24h"] = df_naive["SpotPriceEUR"].shift(24)
df_naive["Naive_Forecast_168h"] = df_naive["SpotPriceEUR"].shift(168)

# Drop rows with NaN values resulting from the shifts
df_naive = df_naive.dropna()

years = [2021, 2022, 2023, 2024]
# Compute metrics for the naive forecasts using walk-forward validation
print("Naive Forecast 24h:")
results_24h = walk_forward(df_naive, features=["Naive_Forecast_24h"], target="SpotPriceEUR", make_model=lambda: NaiveModel("Naive_Forecast_24h"), years=years)
print("Naive Forecast 168h:")
results_168h = walk_forward(df_naive, features=["Naive_Forecast_168h"], target="SpotPriceEUR", make_model=lambda: NaiveModel("Naive_Forecast_168h"), years=years)

os.makedirs(RESULTS, exist_ok=True)
results_df = pd.concat({"Naive_24h": pd.DataFrame(results_24h).T,
                        "Naive_168h": pd.DataFrame(results_168h).T})
results_df.to_csv(RESULTS / "naive_forecast_results.csv")
