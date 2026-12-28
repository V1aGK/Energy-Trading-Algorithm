import pandas as pd
import os
from src.config import RAW, PROCESSED
#Read the data from all parquets we have created so far
df_calendar = pd.read_parquet(RAW / "calendar_features.parquet")
df_prices = pd.read_parquet(RAW / "prices.parquet")
df_loadst=pd.read_parquet(RAW / "load.parquet")
df_temperature = pd.read_parquet(RAW / "temperature.parquet")
df_wind_offshore = pd.read_parquet(RAW / "wind_offshore.parquet")
df_wind_onshore = pd.read_parquet(RAW / "wind_onshore.parquet")
df_gas_prices = pd.read_parquet(PROCESSED / "ttf_gas_prices.parquet")

df_prices = df_prices.set_index("HourUTC")

df_prices.index = df_prices.index.tz_localize("UTC")
df_calendar.index = df_calendar.index.tz_localize("UTC")
# Ensure all dataframes have their timestamp index in UTC timezone
df_loadst= df_loadst.tz_convert("UTC")
df_wind_offshore = df_wind_offshore.tz_convert("UTC")
df_wind_onshore = df_wind_onshore.tz_convert("UTC")

df_loadst=df_loadst.interpolate(method="linear").ffill().bfill()
df_temperature=df_temperature.interpolate(method="linear").ffill().bfill()
# Merge all dataframes on the UTC timestamp index
df_merged = df_prices.join(df_calendar, how="left").join(df_loadst, how="left").join(df_temperature, how="left").join(df_wind_offshore, how="left").join(df_wind_onshore, how="left").join(df_gas_prices, how="left")
df_merged = df_merged.drop(columns=["HourDK", "PriceArea", "SpotPriceDKK"])
df_merged = df_merged.ffill().bfill()
#Save the merged dataframe to a new parquet file
os.makedirs(PROCESSED, exist_ok=True)
df_merged.to_parquet(PROCESSED / "merged_data.parquet")
