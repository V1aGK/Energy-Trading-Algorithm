from xgboost import XGBRegressor
import pandas as pd
import os

from src.config import PROCESSED , RESULTS
from src.evaluation import walk_forward

df_merged = pd.read_parquet(PROCESSED / "merged_data.parquet")
df_xgboost = df_merged[["wind_onshore_mw", "wind_offshore_mw", "temperature_forecast", "load_forecast_mw", "SpotPriceEUR", "Hour", "DayOfWeek", "Month", "is_holiday", "ttf_gas_price"]]
df_xgboost["wind_penetration"] = (df_xgboost["wind_onshore_mw"] + df_xgboost["wind_offshore_mw"]) / df_xgboost["load_forecast_mw"]
# Create lag features for the target variable
df_xgboost["SpotPriceEUR_lag_24h"] = df_xgboost["SpotPriceEUR"].shift(24)
df_xgboost["SpotPriceEUR_lag_48h"] = df_xgboost["SpotPriceEUR"].shift(48)
df_xgboost["SpotPriceEUR_lag_72h"] = df_xgboost["SpotPriceEUR"].shift(72)
df_xgboost["SpotPriceEUR_lag_96h"] = df_xgboost["SpotPriceEUR"].shift(96)
df_xgboost["SpotPriceEUR_lag_120h"] = df_xgboost["SpotPriceEUR"].shift(120)
df_xgboost["SpotPriceEUR_lag_168h"] = df_xgboost["SpotPriceEUR"].shift(168)

# Create a rolling mean features
df_xgboost["Rolling_Mean_7d"] = df_xgboost["SpotPriceEUR"].shift(24).rolling(window=168).mean()
df_xgboost["Rolling_Mean_30d"] = df_xgboost["SpotPriceEUR"].shift(24).rolling(window=720).mean()
df_xgboost["Rolling_std_7d"] = df_xgboost["SpotPriceEUR"].shift(24).rolling(window=168).std()

# Convert the 'is_holiday' column to integer type
df_xgboost["is_holiday"] = df_xgboost["is_holiday"].astype(int)
# Drop rows with NaN values resulting from the lag features
df_xgboost = df_xgboost.dropna()

# Define the features and target variable for training
features = ["wind_onshore_mw", "wind_offshore_mw", "temperature_forecast", "load_forecast_mw", "wind_penetration", "Hour", "DayOfWeek", "Month", "is_holiday", "SpotPriceEUR_lag_24h", 
            "SpotPriceEUR_lag_168h", "SpotPriceEUR_lag_48h", "SpotPriceEUR_lag_72h", "SpotPriceEUR_lag_96h", "SpotPriceEUR_lag_120h", "Rolling_Mean_7d", "Rolling_Mean_30d", "Rolling_std_7d", "ttf_gas_price"]
target = "SpotPriceEUR"

XGB_results = walk_forward(df_xgboost, features=features, target=target, make_model=lambda: XGBRegressor(objective="reg:squarederror", n_estimators=1000, learning_rate=0.01, max_depth=3, subsample=0.7, colsample_bytree=0.7, random_state=42), years=[2021, 2022, 2023, 2024])
    
os.makedirs(RESULTS, exist_ok=True)
results_df = pd.DataFrame(XGB_results).T
results_df.to_csv(RESULTS / "xgboost_regression_results.csv")

