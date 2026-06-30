# Warsaw PM2.5 and Weather Analysis

## Project overview

This project compares PM2.5 air pollution measurements from two selected Warsaw monitoring stations with weather data from the IMGW Warszawa-Okęcie meteorological station.

The analysis focuses on January to March 2024 and explores whether high PM2.5 days were associated with selected weather conditions, especially wind speed and temperature.

## Research question

Were higher daily PM2.5 concentrations associated with lower wind speed and colder temperatures during the study period?

## Study scope

- Location: Warsaw, Poland
- Period: January 1 to March 31, 2024
- Air pollutant: PM2.5
- Air-quality source: GIOŚ air-quality API
- Weather source: IMGW public meteorological data
- Air-quality stations:
  - Warszawa, Al. Niepodległości
  - Warszawa, ul. Bajkowa
- Weather station:
  - Warszawa-Okęcie

## Important limitation

This project identifies associations only. It does not prove that weather caused PM2.5 changes.

The PM2.5 average used in the main analysis is a mean from two selected monitoring stations. It should not be described as a city-wide Warsaw average.

## Project structure

```text
data/
  raw/
  processed/
figures/
report/
scripts/
notebooks/
README.md
requirements.txt
```

## Main outputs

- Cleaned hourly PM2.5 data
- Cleaned hourly weather data
- Daily PM2.5 averages
- Daily weather summaries
- Merged daily PM2.5-weather dataset
- Charts comparing PM2.5 with wind speed and temperature
- Correlation table
- Top high-PM2.5 days table

## Reproducibility

Create and activate a virtual environment, then install packages:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Run scripts in this order:

```powershell
python scripts/01_download_air_quality.py
python scripts/02_check_pm25_sensors.py
python scripts/03_download_pm25_data.py
python scripts/04_download_weather_data.py
python scripts/05_clean_and_merge.py
python scripts/06_pm25_weather_analysis.py
```

## Interpretation rule


The analysis should be interpreted as exploratory. Correlations and visual patterns describe associations in the selected dataset, but they do not prove causation.

For example, the results may show that higher PM2.5 values tended to occur on lower-wind days, but this does not prove that wind speed alone caused the PM2.5 changes.