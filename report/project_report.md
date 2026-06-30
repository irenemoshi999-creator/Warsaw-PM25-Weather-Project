# Warsaw PM2.5 and Weather Analysis

## 1. Introduction

This project compares PM2.5 air-pollution measurements from two selected Warsaw monitoring stations with weather data from the IMGW Warszawa-Okęcie meteorological station.

The goal is to explore whether higher PM2.5 days during January to March 2024 were associated with selected weather conditions, especially wind speed and temperature.

This analysis is exploratory. It does not prove that weather caused PM2.5 changes.

## 2. Study scope

- City: Warsaw, Poland
- Study period: January 1 to March 31, 2024
- Air pollutant: PM2.5
- Air-quality source: GIOŚ air-quality API
- Weather source: IMGW public meteorological data
- Air-quality stations:
  - Warszawa, Al. Niepodległości
  - Warszawa, ul. Bajkowa
- Weather station:
  - Warszawa-Okęcie

## 3. Data and methods

Hourly PM2.5 measurements were downloaded for two selected GIOŚ monitoring stations. Hourly meteorological data were downloaded from the IMGW Warszawa-Okęcie synoptic station.

The hourly datasets were cleaned, checked for missing values, and converted into daily summaries.

Daily PM2.5 values were calculated separately for each air-quality station. A selected-station daily PM2.5 mean was then calculated using the two selected stations. This value should not be interpreted as a city-wide Warsaw average.

Daily weather summaries included:

- Mean temperature
- Mean wind speed
- Mean relative humidity
- Mean station pressure
- Mean sea-level pressure
- 6-hour precipitation total, treated cautiously because the precipitation field had many missing hourly values

The PM2.5 and weather datasets were merged by date.

## 4. Data quality checks

The final cleaned dataset included:

- 4,368 hourly PM2.5 rows
- 2 PM2.5 monitoring stations
- 2,184 hourly weather rows
- 182 daily PM2.5 station records
- 91 merged daily rows

The daily merged dataset covered the full January to March 2024 period.

All PM2.5 daily station records were classified as valid using the project threshold of at least 18 hourly measurements per day.

## 5. Results

### 5.1 Highest PM2.5 days

The highest selected-station daily PM2.5 value occurred on January 10, 2024, with a daily mean of 60.54 µg/m³.

The second-highest value occurred on January 9, 2024, with a daily mean of 50.70 µg/m³.

Several of the highest PM2.5 days occurred during colder conditions, but this pattern should be described as an association, not proof of cause.

### 5.2 PM2.5 and wind speed

The Pearson correlation between selected-station daily PM2.5 mean and daily mean wind speed was:

```text
-0.393
```

This indicates a moderate negative association in the selected dataset. In simple terms, PM2.5 tended to be higher on lower-wind days.

This does not prove that low wind caused PM2.5 peaks.

### 5.3 PM2.5 and temperature

The Pearson correlation between selected-station daily PM2.5 mean and daily mean temperature was:

```text
-0.248
```

This indicates a weak-to-moderate negative association. In simple terms, colder days tended to have somewhat higher PM2.5 values, but the relationship was weaker than the wind-speed relationship.

This does not prove that cold weather caused PM2.5 peaks.

### 5.4 Other weather variables

PM2.5 also showed positive correlations with station pressure and sea-level pressure. These relationships may reflect broader atmospheric conditions, but this project does not test atmospheric mechanisms directly.

Relative humidity showed a very weak relationship with PM2.5 in this dataset.

Precipitation results should be interpreted cautiously because the precipitation variable represented 6-hour precipitation and had many missing hourly values before daily aggregation.

## 6. Charts

The project produced the following charts:

- Daily PM2.5 mean from two selected Warsaw stations
- Daily PM2.5 by selected monitoring station
- PM2.5 versus wind speed scatter plot
- PM2.5 versus temperature scatter plot
- PM2.5 and wind speed time-series chart

These charts are stored in the `figures/` folder.

### Figure 1. Daily PM2.5 mean from two selected Warsaw stations

![Daily PM2.5 mean](../figures/daily_pm25_selected_station_mean.png)

This chart shows how the selected-station daily PM2.5 mean changed during January to March 2024.

### Figure 2. Daily PM2.5 by selected monitoring station

![Daily PM2.5 by station](../figures/daily_pm25_by_station.png)

This chart compares daily PM2.5 values at the two selected GIOŚ monitoring stations.

### Figure 3. PM2.5 versus wind speed

![PM2.5 versus wind speed](../figures/pm25_vs_wind_speed.png)

This scatter plot compares selected-station daily PM2.5 mean with daily mean wind speed.

The pattern suggests that higher PM2.5 values often occurred on lower-wind days, but this does not prove causation.

### Figure 4. PM2.5 versus temperature

![PM2.5 versus temperature](../figures/pm25_vs_temperature.png)

This scatter plot compares selected-station daily PM2.5 mean with daily mean temperature.

The relationship is weaker than the wind-speed relationship, but colder days tended to have somewhat higher PM2.5 values.

### Figure 5. PM2.5 and wind speed time-series chart

![PM2.5 and wind speed](../figures/pm25_and_wind_time_series.png)

This chart compares daily PM2.5 and daily mean wind speed over time.

It helps show whether PM2.5 peaks occurred near lower-wind periods.

## 7. Limitations

This project has several important limitations.

First, the PM2.5 analysis uses two selected air-quality stations only. The results should not be described as a full city-wide Warsaw average.

Second, the weather data come from the IMGW Warszawa-Okęcie station. This station is useful for Warsaw weather context, but it is not located directly beside both air-quality stations.

Third, the study period covers only January to March 2024. This is enough for an exploratory winter-to-early-spring analysis, but not enough for broad seasonal conclusions.

Fourth, correlation does not prove causation. Weather variables may help explain pollution patterns, but emissions, traffic, heating, atmospheric stability, and regional pollution transport may also affect PM2.5.

Fifth, precipitation should be interpreted carefully because the available variable was a 6-hour precipitation field with many missing hourly values.

## 8. Conclusion

During January to March 2024, daily PM2.5 averages from two selected Warsaw monitoring stations were moderately negatively associated with daily mean wind speed and weakly to moderately negatively associated with daily mean temperature.

The results suggest that higher PM2.5 days often occurred during lower-wind and colder conditions in the selected dataset. However, the analysis does not prove that weather caused the PM2.5 changes.

A stronger future analysis would include more monitoring stations, a longer study period, additional pollutants, and more detailed atmospheric and emissions data.