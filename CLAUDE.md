# Energy-Trading-Algorithm

Day-ahead electricity price forecasting for DK1 (Nord Pool), with a
battery-trading backtest. I am learning: I write the code myself.

## How to help me
- Review my code and explain; do not rewrite whole files unless I ask.
- Always point out look-ahead bias: a forecast for day D may only use
  information available before 12:00 on D-1 (gas/CO2 at d-2, weather
  as forecasts, not observations).
- Prefer small, simple functions. Explain anything non-obvious.

## Plan
1. Fix data pipeline (load.parquet vs loadst.parquet, bfill, gas shift(2)).
2. One walk_forward() evaluation for all models, same test period.
3. Models: naive (d-1/d-7), LEAR (epftoolbox), LightGBM + fundamentals
   (main), DNN later. Metrics: MAE, RMSE, sMAPE, Diebold-Mariano.
4. Battery profit in EUR using each forecast.

## Conventions
- Relative paths only. Data in data/, code in src/, results in results/.