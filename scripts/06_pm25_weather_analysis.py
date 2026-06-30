from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
FIGURES_DIR = PROJECT_ROOT / "figures"

MERGED_DAILY_PATH = PROCESSED_DIR / "pm25_weather_daily_merged.csv"
PM25_DAILY_BY_STATION_PATH = PROCESSED_DIR / "pm25_daily_by_station.csv"

PM25_COLUMN = "selected_station_pm25_mean_ug_m3"


def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load processed daily PM2.5 and weather datasets."""
    merged_daily = pd.read_csv(MERGED_DAILY_PATH)
    pm25_by_station = pd.read_csv(PM25_DAILY_BY_STATION_PATH)

    merged_daily["date"] = pd.to_datetime(merged_daily["date"])
    pm25_by_station["date"] = pd.to_datetime(pm25_by_station["date"])

    return merged_daily, pm25_by_station


def save_daily_pm25_chart(merged_daily: pd.DataFrame) -> None:
    """Save line chart of selected-station daily mean PM2.5."""
    plt.figure(figsize=(12, 6))
    plt.plot(
        merged_daily["date"],
        merged_daily[PM25_COLUMN],
        marker="o",
        linewidth=1,
    )
    plt.title("Daily PM2.5 Mean from Two Selected Warsaw Stations, Jan-Mar 2024")
    plt.xlabel("Date")
    plt.ylabel("PM2.5 concentration (µg/m³)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "daily_pm25_selected_station_mean.png", dpi=300)
    plt.close()


def save_pm25_by_station_chart(pm25_by_station: pd.DataFrame) -> None:
    """Save line chart of daily PM2.5 by monitoring station."""
    pivot_df = pm25_by_station.pivot(
        index="date",
        columns="station_name",
        values="pm25_daily_mean_ug_m3",
    )

    plt.figure(figsize=(12, 6))

    for station_name in pivot_df.columns:
        plt.plot(
            pivot_df.index,
            pivot_df[station_name],
            marker="o",
            linewidth=1,
            label=station_name,
        )

    plt.title("Daily PM2.5 by Selected Warsaw Monitoring Station, Jan-Mar 2024")
    plt.xlabel("Date")
    plt.ylabel("PM2.5 concentration (µg/m³)")
    plt.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "daily_pm25_by_station.png", dpi=300)
    plt.close()


def save_pm25_vs_wind_scatter(merged_daily: pd.DataFrame) -> None:
    """Save scatter plot comparing PM2.5 and wind speed."""
    plt.figure(figsize=(8, 6))
    plt.scatter(
        merged_daily["wind_speed_daily_mean_m_s"],
        merged_daily[PM25_COLUMN],
    )
    plt.title("PM2.5 vs Daily Mean Wind Speed")
    plt.xlabel("Daily mean wind speed (m/s)")
    plt.ylabel("Selected-station PM2.5 mean (µg/m³)")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "pm25_vs_wind_speed.png", dpi=300)
    plt.close()


def save_pm25_vs_temperature_scatter(merged_daily: pd.DataFrame) -> None:
    """Save scatter plot comparing PM2.5 and temperature."""
    plt.figure(figsize=(8, 6))
    plt.scatter(
        merged_daily["temperature_daily_mean_c"],
        merged_daily[PM25_COLUMN],
    )
    plt.title("PM2.5 vs Daily Mean Temperature")
    plt.xlabel("Daily mean temperature (°C)")
    plt.ylabel("Selected-station PM2.5 mean (µg/m³)")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "pm25_vs_temperature.png", dpi=300)
    plt.close()


def save_pm25_and_wind_time_series(merged_daily: pd.DataFrame) -> None:
    """Save dual-axis time-series chart for PM2.5 and wind speed."""
    fig, ax1 = plt.subplots(figsize=(12, 6))

    ax1.plot(
        merged_daily["date"],
        merged_daily[PM25_COLUMN],
        marker="o",
        linewidth=1,
        label="PM2.5",
    )
    ax1.set_xlabel("Date")
    ax1.set_ylabel("Selected-station PM2.5 mean (µg/m³)")

    ax2 = ax1.twinx()
    ax2.plot(
        merged_daily["date"],
        merged_daily["wind_speed_daily_mean_m_s"],
        marker="x",
        linewidth=1,
        linestyle="--",
        label="Wind speed",
    )
    ax2.set_ylabel("Daily mean wind speed (m/s)")

    plt.title("Daily PM2.5 and Wind Speed, Jan-Mar 2024")
    fig.autofmt_xdate()
    fig.tight_layout()
    plt.savefig(FIGURES_DIR / "pm25_and_wind_time_series.png", dpi=300)
    plt.close()


def calculate_correlations(merged_daily: pd.DataFrame) -> pd.DataFrame:
    """Calculate exploratory Pearson correlations between PM2.5 and weather variables."""
    weather_columns = [
        "temperature_daily_mean_c",
        "wind_speed_daily_mean_m_s",
        "relative_humidity_daily_mean_percent",
        "station_pressure_daily_mean_hpa",
        "sea_level_pressure_daily_mean_hpa",
        "precipitation_6h_total_mm",
    ]

    rows = []

    for column in weather_columns:
        correlation = merged_daily[[PM25_COLUMN, column]].corr().iloc[0, 1]

        rows.append(
            {
                "pm25_variable": PM25_COLUMN,
                "weather_variable": column,
                "pearson_correlation": round(correlation, 3),
                "note": "Exploratory correlation only; does not prove causation.",
            }
        )

    correlation_df = pd.DataFrame(rows)
    correlation_df = correlation_df.sort_values(
        by="pearson_correlation",
        key=lambda series: series.abs(),
        ascending=False,
    )

    return correlation_df


def save_high_pm25_days(merged_daily: pd.DataFrame) -> pd.DataFrame:
    """Save table of the 10 highest daily PM2.5 values."""
    high_pm25_days = merged_daily.sort_values(
        PM25_COLUMN,
        ascending=False,
    ).head(10)

    columns_to_keep = [
        "date",
        PM25_COLUMN,
        "temperature_daily_mean_c",
        "wind_speed_daily_mean_m_s",
        "relative_humidity_daily_mean_percent",
        "station_pressure_daily_mean_hpa",
        "precipitation_6h_total_mm",
        "pm25_mean_note",
    ]

    high_pm25_days = high_pm25_days[columns_to_keep].copy()

    high_pm25_days.to_csv(
        PROCESSED_DIR / "high_pm25_days_top10.csv",
        index=False,
        encoding="utf-8-sig",
    )

    return high_pm25_days


def print_results(correlation_df: pd.DataFrame, high_pm25_days: pd.DataFrame) -> None:
    """Print summary outputs for review."""
    print("\nTop 10 daily PM2.5 days:")
    print(high_pm25_days.to_string(index=False))

    print("\nExploratory Pearson correlations:")
    print(correlation_df.to_string(index=False))

    print("\nInterpretation rule:")
    print("These results show associations only. They do not prove that weather caused PM2.5 changes.")
    print("The PM2.5 value is a mean of two selected monitoring stations, not a city-wide Warsaw average.")


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    merged_daily, pm25_by_station = load_data()

    save_daily_pm25_chart(merged_daily)
    save_pm25_by_station_chart(pm25_by_station)
    save_pm25_vs_wind_scatter(merged_daily)
    save_pm25_vs_temperature_scatter(merged_daily)
    save_pm25_and_wind_time_series(merged_daily)

    correlation_df = calculate_correlations(merged_daily)
    correlation_df.to_csv(
        PROCESSED_DIR / "pm25_weather_correlations.csv",
        index=False,
        encoding="utf-8-sig",
    )

    high_pm25_days = save_high_pm25_days(merged_daily)

    print_results(correlation_df, high_pm25_days)

    print("\nSaved charts to figures/")
    print("Saved analysis tables to data/processed/")


if __name__ == "__main__":
    main()