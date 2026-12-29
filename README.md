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
| Open-Meteo Previous Runs API | Temperature forecast for Aarhus (JMA GSM model), made 48 h before each hour | Hourly | `temperature_data.py` |
| Yahoo Finance (`TTF=F`) | TTF gas closing price | Daily, repeated for each hour | `ttf_gas_prices.py` |

The ENTSO-E scripts need an API token. Put it in a `.env` file in the repo root, which is ignored by git and must never be committed:

```
ENTSOE_API_KEY=your-token
```

## Repository structure

```
src/
  config.py      Shared paths to the data and results folders
  evaluation.py  Yearly train/test split, metrics and walk_forward()
  data/          Download scripts and the merge into one dataset
  features/      Calendar features (hour, weekday, season, holidays)
  models/        Naive, linear regression, XGBoost and XGBoost tuning
data/            Raw and processed parquet files (not in git)
results/         Model metrics as CSV (not in git)
notebooks/       Exploratory analysis, not part of the pipeline
DEVLOG.md        Development diary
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

**PRELIMINARY. These numbers contain known look-ahead (see the known issues below).**

All models are evaluated with `walk_forward()` in `src/evaluation.py`. For each test year, a new model is trained on all earlier data from 2018 onwards and tested on that full year, split on Danish time. The best score in each column is in bold, and the average is the mean of the four yearly scores.

**MAE (EUR/MWh)**

| Model | 2021 | 2022 | 2023 | 2024 | Average |
|---|---|---|---|---|---|
| Naive, same hour 24 h earlier | 26.59 | 59.63 | 29.98 | 28.89 | 36.28 |
| Naive, same hour 168 h earlier | 33.79 | 91.64 | 38.58 | 37.75 | 50.44 |
| Linear regression | **21.75** | **57.16** | 21.57 | 22.07 | **30.64** |
| XGBoost | 34.12 | 87.61 | **21.27** | **21.50** | 41.12 |

**RMSE (EUR/MWh)**

| Model | 2021 | 2022 | 2023 | 2024 | Average |
|---|---|---|---|---|---|
| Naive, same hour 24 h earlier | 46.29 | 84.75 | 43.25 | 44.49 | 54.69 |
| Naive, same hour 168 h earlier | 58.73 | 121.59 | 53.65 | 58.98 | 73.24 |
| Linear regression | **37.55** | **75.38** | 30.31 | 33.35 | **44.14** |
| XGBoost | 61.96 | 128.54 | **29.65** | **32.28** | 63.11 |

**sMAPE**

| Model | 2021 | 2022 | 2023 | 2024 | Average |
|---|---|---|---|---|---|
| Naive, same hour 24 h earlier | 34.7% | 41.2% | 53.1% | 58.2% | 46.8% |
| Naive, same hour 168 h earlier | 42.1% | 54.3% | 61.2% | 69.2% | 56.7% |
| Linear regression | **26.0%** | **35.3%** | 41.1% | 45.6% | **37.0%** |
| XGBoost | 38.6% | 48.8% | **38.1%** | **43.2%** | 42.2% |

- The linear regression has the lowest average MAE and is the only model that beats the 24-hour naive forecast on MAE in every year.
- XGBoost has the lowest MAE in 2023 and 2024, by a small margin over the regression, but does worse than the 24-hour naive forecast in 2021 and 2022, when prices rose far above most of its training data.
- sMAPE is unreliable when prices are close to zero or negative, as they sometimes are in DK1, so MAE is the main metric.

Known issues:

- **Gap filling:** gaps in the wind and load data are interpolated in the download scripts using later values.
- **Wind forecasts** may have been published after 12:00 on D-1. This has not been checked.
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
- [x] No `bfill` in the merge
- [ ] No two-sided interpolation in the download scripts
- [x] Temperature forecasts instead of observations
- [ ] Check wind forecast publication time against the 12:00 gate closure
- [x] One `walk_forward()` function for every model, with the same test period and metrics (MAE, RMSE, sMAPE)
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