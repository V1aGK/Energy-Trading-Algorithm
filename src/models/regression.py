from src.evaluation import walk_forward
from sklearn.linear_model import LinearRegression
import pandas as pd

import os

from src.config import PROCESSED, RESULTS

df_merged = pd.read_parquet(PROCESSED / "merged_data.parquet")
df_linear = df_merged[["wind_onshore_mw", "wind_offshore_mw", "temperature_forecast", "load_forecast_mw", "SpotPriceEUR", "Hour", "DayOfWeek", "Month", "is_holiday", "ttf_gas_price"]]
# Create lag features for the target variable
df_linear["SpotPriceEUR_lag_24h"] = df_linear["SpotPriceEUR"].shift(24)
df_linear["SpotPriceEUR_lag_168h"] = df_linear["SpotPriceEUR"].shift(168)
# Drop rows with NaN values resulting from the lag features
df_linear = df_linear.dropna()


# Define the features and target variable for training
features = ["wind_onshore_mw", "wind_offshore_mw", "temperature_forecast", "load_forecast_mw", "Hour", "DayOfWeek", "Month", "is_holiday", "SpotPriceEUR_lag_24h", "SpotPriceEUR_lag_168h", "ttf_gas_price"]
target = "SpotPriceEUR"
results_RegressionModel = walk_forward(df_linear, features=features, target=target, make_model=lambda: LinearRegression(), years=[2021, 2022, 2023, 2024])

os.makedirs(RESULTS, exist_ok=True)
results_df = pd.DataFrame(results_RegressionModel).T
results_df.to_csv(RESULTS / "linear_regression_results.csv")

              
