from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

PM25_RAW_PATH = RAW_DIR / "gios_pm25_selected_stations_hourly_raw.csv"
WEATHER_RAW_PATH = RAW_DIR / "imgw_warsaw_weather_jan_mar_2024_hourly_selected.csv"

MIN_HOURLY_VALUES_PER_DAY = 18


def clean_pm25_hourly() -> pd.DataFrame:
    """Clean hourly PM2.5 data from selected GIOŚ monitoring stations."""
    pm25_df = pd.read_csv(PM25_RAW_PATH)

    pm25_clean = pm25_df.rename(
        columns={
            "Data": "datetime",
            "Wartość": "pm25_ug_m3",
            "Kod stanowiska": "sensor_code",
            "Nazwa stacji": "gios_station_name_original",
        }
    ).copy()

    pm25_clean["datetime"] = pd.to_datetime(pm25_clean["datetime"], errors="coerce")
    pm25_clean["date"] = pm25_clean["datetime"].dt.date

    pm25_clean["pm25_ug_m3"] = pd.to_numeric(pm25_clean["pm25_ug_m3"], errors="coerce")

    columns_to_keep = [
        "datetime",
        "date",
        "station_id",
        "station_name",
        "sensor_id",
        "sensor_code",
        "pm25_ug_m3",
    ]

    pm25_clean = pm25_clean[columns_to_keep].sort_values(
        ["station_id", "datetime"]
    )

    return pm25_clean


def calculate_pm25_daily(pm25_clean: pd.DataFrame) -> pd.DataFrame:
    """Calculate daily PM2.5 averages by monitoring station."""
    pm25_daily = (
        pm25_clean.groupby(["date", "station_id", "station_name"], as_index=False)
        .agg(
            pm25_daily_mean_ug_m3=("pm25_ug_m3", "mean"),
            pm25_valid_hour_count=("pm25_ug_m3", "count"),
        )
    )

    pm25_daily["pm25_daily_mean_ug_m3"] = pm25_daily["pm25_daily_mean_ug_m3"].round(2)

    pm25_daily["pm25_day_quality"] = pm25_daily["pm25_valid_hour_count"].apply(
        lambda count: "valid" if count >= MIN_HOURLY_VALUES_PER_DAY else "limited"
    )

    return pm25_daily


def calculate_selected_station_mean(pm25_daily: pd.DataFrame) -> pd.DataFrame:
    """Calculate a daily mean across the two selected PM2.5 stations."""
    valid_daily = pm25_daily[pm25_daily["pm25_day_quality"] == "valid"].copy()

    selected_mean = (
        valid_daily.groupby("date", as_index=False)
        .agg(
            selected_station_pm25_mean_ug_m3=("pm25_daily_mean_ug_m3", "mean"),
            pm25_station_count=("station_id", "nunique"),
        )
    )

    selected_mean["selected_station_pm25_mean_ug_m3"] = selected_mean[
        "selected_station_pm25_mean_ug_m3"
    ].round(2)

    selected_mean["pm25_mean_note"] = selected_mean["pm25_station_count"].apply(
        lambda count: "mean of two selected stations"
        if count == 2
        else "mean based on fewer than two selected stations"
    )

    return selected_mean


def clean_weather_hourly() -> pd.DataFrame:
    """Clean hourly weather data from the IMGW Warsaw synoptic station."""
    weather_df = pd.read_csv(WEATHER_RAW_PATH)

    weather_df["datetime"] = pd.to_datetime(weather_df["datetime"], errors="coerce")
    weather_df["date"] = weather_df["datetime"].dt.date

    numeric_columns = [
        "temperature_c",
        "wind_speed_m_s",
        "relative_humidity_percent",
        "station_pressure_hpa",
        "sea_level_pressure_hpa",
        "precipitation_6h_mm",
    ]

    for column in numeric_columns:
        if column in weather_df.columns:
            weather_df[column] = pd.to_numeric(weather_df[column], errors="coerce")

    weather_clean = weather_df.sort_values("datetime").copy()

    return weather_clean


def calculate_weather_daily(weather_clean: pd.DataFrame) -> pd.DataFrame:
    """Calculate daily weather summaries."""
    aggregation = {
        "temperature_c": "mean",
        "wind_speed_m_s": "mean",
        "relative_humidity_percent": "mean",
        "station_pressure_hpa": "mean",
        "sea_level_pressure_hpa": "mean",
    }

    if "precipitation_6h_mm" in weather_clean.columns:
        aggregation["precipitation_6h_mm"] = "sum"

    weather_daily = (
        weather_clean.groupby("date", as_index=False)
        .agg(aggregation)
    )

    weather_daily = weather_daily.rename(
        columns={
            "temperature_c": "temperature_daily_mean_c",
            "wind_speed_m_s": "wind_speed_daily_mean_m_s",
            "relative_humidity_percent": "relative_humidity_daily_mean_percent",
            "station_pressure_hpa": "station_pressure_daily_mean_hpa",
            "sea_level_pressure_hpa": "sea_level_pressure_daily_mean_hpa",
            "precipitation_6h_mm": "precipitation_6h_total_mm",
        }
    )

    weather_counts = (
        weather_clean.groupby("date", as_index=False)
        .agg(weather_valid_hour_count=("temperature_c", "count"))
    )

    weather_daily = weather_daily.merge(weather_counts, on="date", how="left")

    numeric_columns = weather_daily.select_dtypes(include="number").columns
    weather_daily[numeric_columns] = weather_daily[numeric_columns].round(2)

    return weather_daily


def print_quality_checks(
    pm25_clean: pd.DataFrame,
    pm25_daily: pd.DataFrame,
    weather_clean: pd.DataFrame,
    weather_daily: pd.DataFrame,
    merged_daily: pd.DataFrame,
) -> None:
    """Print basic quality checks for the cleaned and merged datasets."""
    print("\nPM2.5 hourly rows:", len(pm25_clean))
    print("PM2.5 stations:", pm25_clean["station_name"].nunique())
    print("PM2.5 missing values:")
    print(pm25_clean.isna().sum().to_string())

    print("\nPM2.5 daily rows:", len(pm25_daily))
    print("PM2.5 daily quality counts:")
    print(pm25_daily["pm25_day_quality"].value_counts().to_string())

    print("\nWeather hourly rows:", len(weather_clean))
    print("Weather missing values:")
    print(weather_clean.isna().sum().to_string())

    print("\nWeather daily rows:", len(weather_daily))

    print("\nMerged daily rows:", len(merged_daily))
    print("Merged missing values:")
    print(merged_daily.isna().sum().to_string())

    print("\nFirst merged rows:")
    print(merged_daily.head(10).to_string(index=False))


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    pm25_clean = clean_pm25_hourly()
    pm25_daily = calculate_pm25_daily(pm25_clean)
    selected_station_mean = calculate_selected_station_mean(pm25_daily)

    weather_clean = clean_weather_hourly()
    weather_daily = calculate_weather_daily(weather_clean)

    merged_daily = selected_station_mean.merge(
        weather_daily,
        on="date",
        how="inner",
    )

    pm25_clean.to_csv(
        PROCESSED_DIR / "pm25_hourly_clean.csv",
        index=False,
        encoding="utf-8-sig",
    )

    pm25_daily.to_csv(
        PROCESSED_DIR / "pm25_daily_by_station.csv",
        index=False,
        encoding="utf-8-sig",
    )

    selected_station_mean.to_csv(
        PROCESSED_DIR / "pm25_daily_selected_station_mean.csv",
        index=False,
        encoding="utf-8-sig",
    )

    weather_clean.to_csv(
        PROCESSED_DIR / "weather_hourly_clean.csv",
        index=False,
        encoding="utf-8-sig",
    )

    weather_daily.to_csv(
        PROCESSED_DIR / "weather_daily.csv",
        index=False,
        encoding="utf-8-sig",
    )

    merged_daily.to_csv(
        PROCESSED_DIR / "pm25_weather_daily_merged.csv",
        index=False,
        encoding="utf-8-sig",
    )

    print_quality_checks(
        pm25_clean=pm25_clean,
        pm25_daily=pm25_daily,
        weather_clean=weather_clean,
        weather_daily=weather_daily,
        merged_daily=merged_daily,
    )

    print("\nSaved cleaned and merged files to data/processed.")


if __name__ == "__main__":
    main()