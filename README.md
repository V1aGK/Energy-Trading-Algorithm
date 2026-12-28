# Energy Trading Algorithm: DK1 Day-Ahead Prices

Forecasting hourly day-ahead electricity prices for the DK1 bidding zone (western Denmark, Nord Pool), as the basis for trading decisions such as long/short signals and battery arbitrage. The repository currently contains the data pipeline and three forecasting models. The trading layer is planned but not yet built.

## Research question

> Do physical fundamentals (residual load, wind, neighbouring prices, gas) improve day-ahead price forecasts over the standard benchmarks from the literature, and does that make more money in a trading backtest?

Wind, load and gas are already used as inputs. Residual load, neighbouring prices, the literature benchmarks and the backtest are on the roadmap.

## Data

The dataset is hourly and covers January 2018 to September 2025.

| Source | Provides | Resolution | Script in `src/data/` |
|---|---|---|---|
| Energinet (Energi Data Service) | DK1 spot prices | Hourly | `EnergiData_SpotPrices.py` |
| ENTSO-E | Load: day-ahead forecast and actual | Hourly | `load_actual_and_forecast.py` |
| ENTSO-E | Day-ahead onshore and offshore wind forecasts | Hourly, 15-minute in later data; averaged to hourly | `Wind_Forecast_Data.py` |
| Open-Meteo archive | Observed temperature in Aarhus | Hourly | `temperature_data.py` |
| Yahoo Finance (`TTF=F`) | TTF gas closing price | Daily, repeated for each hour | `ttf_gas_prices.py` |

The ENTSO-E scripts need an API token. Put it in a `.env` file in the repo root, which is ignored by git and must never be committed:

```
ENTSOE_API_KEY=your-token
```

## Repository structure

```
src/
  config.py    Shared paths to the data and results folders
  data/        Download scripts and the merge into one dataset
  features/    Calendar features (hour, weekday, season, holidays)
  models/      Naive, linear regression, XGBoost and XGBoost tuning
data/          Raw and processed parquet files (not in git)
results/       Model metrics as CSV (not in git)
notebooks/     Exploratory analysis, not part of the pipeline
DEVLOG.md      Development diary
```

## How to run

Run everything from the repo root.

```bash
# 1. Set up the environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Download the data
python3 -m src.data.EnergiData_SpotPrices
python3 -m src.data.load_actual_and_forecast
python3 -m src.data.Wind_Forecast_Data
python3 -m src.data.temperature_data
python3 -m src.data.ttf_gas_prices

# 3. Build the features and merge
python3 -m src.features.calendar_features
python3 -m src.data.merged_data

# 4. Run the models
python3 -m src.models.naive
python3 -m src.models.regression
python3 -m src.models.XGBoost
```

The ENTSO-E downloads take several minutes. `python3 -m src.models.XGBoost_tuning` is optional: it prints the best parameters but does not save them.

## Current results

**PRELIMINARY. These numbers contain known look-ahead and are not directly comparable between models.**

| Model | Test period | MAE (EUR/MWh) | RMSE (EUR/MWh) | Direction accuracy |
|---|---|---|---|---|
| Naive, same hour 24 h earlier | Jan 2023 - Sep 2025 | 29.47 | 44.04 | 76.2% |
| Naive, same hour 168 h earlier | Jan 2023 - Sep 2025 | 38.04 | 56.03 | 76.5% |
| Linear regression | Jan 2023 - Sep 2025 | 22.47 | 32.56 | 78.0% |
| XGBoost | 2021 | 34.37 | 62.29 | 73.5% |
| XGBoost | 2022 | 84.50 | 124.46 | 68.9% |
| XGBoost | 2023 | 21.13 | 29.54 | 75.6% |
| XGBoost | 2024 | 21.45 | 32.26 | 77.5% |

Direction accuracy is the share of hours in which the forecast correctly predicts whether the price rises from the previous hour.

Known issues:

- **Temperature** is observed, not forecast.
- **Gap filling:** the merge uses backward filling (`bfill`), and gaps are interpolated using later values.
- **Wind forecasts** may have been published after 12:00 on D-1. This has not been checked.
- **Different splits:** the regression is trained once on data before 2023, while XGBoost is retrained for each test year.
- **XGBoost tuning** searches data that includes the test years.

## Roadmap

**Milestone 1 - Clean pipeline**
- [x] `src/` structure
- [x] Central `config.py`
- [x] Relative paths
- [ ] Downloads skip existing files
- [ ] One command rebuilds the dataset

**Milestone 2 - Honest evaluation**
- [x] Gas price at D-2
- [ ] No `bfill` or two-sided interpolation
- [ ] Temperature forecasts instead of observations
- [ ] Check wind forecast publication time against the 12:00 gate closure
- [ ] One `walk_forward()` function for every model, with the same test period and metrics (MAE, RMSE, sMAPE)
- [ ] Daily recalibration

**Milestone 3 - Trading layer**
- [ ] Rule-based long/short signal from the forecasts
- [ ] Battery schedule optimised on the forecast and settled at real prices, valued in EUR
- [ ] Comparison with perfect foresight and the naive forecast

**Milestone 4 - Literature benchmarks** (Lago et al., 2021, via `epftoolbox`)
- [ ] Naive: same hour on D-7 for Monday, Saturday and Sunday, D-1 otherwise
- [ ] LEAR, replacing the plain linear regression: 24 hourly Lasso models, 247 inputs, asinh-median scaling, recalibrated daily on 56/84/1092/1456-day windows, forecasts averaged
- [ ] DNN (optional, last, expensive): multilayer perceptron with 24 outputs, hyperparameters tuned with TPE

**Milestone 5 - Main model** (must beat the benchmarks)
- [ ] LightGBM with residual load, wind forecast, neighbouring zone prices, gas and CO2 at D-2, and calendar features
- [ ] Asinh-transformed target
- [ ] One model with hour as a feature vs 24 hourly models
- [ ] Quantile forecasts
- [ ] Ensemble of LightGBM and LEAR
- [ ] Optional: one-sided long-term seasonal decomposition

**Milestone 6 - Statistical and economic comparison**
- [ ] Diebold-Mariano tests between all models
- [ ] Error by year, e.g. 2022 vs calmer years
- [ ] EUR value of each forecast in the battery backtest

**Later**
- [ ] Own wind index from weather data (`windpowerlib`)
- [ ] Data past September 2025, using Energinet's new 15-minute dataset

## References

- Lago, J., Marcjasz, G., De Schutter, B., & Weron, R. (2021). Forecasting day-ahead electricity prices: A review of state-of-the-art algorithms, best practices and an open-access benchmark. *Applied Energy*, 293, 116983. [arXiv:2008.08004](https://arxiv.org/abs/2008.08004)
- epftoolbox: https://github.com/jeslago/epftoolbox