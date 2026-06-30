import json
from pathlib import Path

import pandas as pd
import requests


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"

GIOS_SENSORS_URL_TEMPLATE = "https://api.gios.gov.pl/pjp-api/v1/rest/station/sensors/{station_id}"

SELECTED_STATIONS = {
    530: "Warszawa, Al. Niepodległości",
    10956: "Warszawa, ul. Bajkowa",
}


def download_station_sensors(station_id: int) -> dict:
    """Download sensor metadata for one GIOŚ monitoring station."""
    url = GIOS_SENSORS_URL_TEMPLATE.format(station_id=station_id)
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    all_sensor_rows = []

    for station_id, station_name in SELECTED_STATIONS.items():
        print(f"Downloading sensors for station {station_id}: {station_name}")

        data = download_station_sensors(station_id)

        raw_json_path = RAW_DIR / f"gios_sensors_station_{station_id}.json"
        with open(raw_json_path, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)

        sensors = data.get("Lista stanowisk pomiarowych dla podanej stacji", [])

        if not sensors:
            print(f"No sensors found for station {station_id}. Inspect {raw_json_path}")
            continue

        for sensor in sensors:
            sensor["station_id"] = station_id
            sensor["station_name"] = station_name
            all_sensor_rows.append(sensor)

    if not all_sensor_rows:
        raise ValueError("No sensor records were found for the selected stations.")

    sensors_df = pd.DataFrame(all_sensor_rows)

    all_sensors_path = RAW_DIR / "gios_selected_station_sensors.csv"
    sensors_df.to_csv(all_sensors_path, index=False, encoding="utf-8-sig")

    print(f"\nSaved selected station sensors to: {all_sensors_path}")

    print("\nAll sensors for selected stations:")
    print(sensors_df.to_string(index=False))

    pm25_mask = sensors_df.astype(str).apply(
        lambda row: row.str.contains("PM2.5|PM2,5", case=False, na=False).any(),
        axis=1,
    )

    pm25_df = sensors_df[pm25_mask].copy()

    pm25_path = RAW_DIR / "gios_selected_pm25_sensors.csv"
    pm25_df.to_csv(pm25_path, index=False, encoding="utf-8-sig")

    print(f"\nPM2.5 sensors found: {len(pm25_df)}")
    print(f"Saved PM2.5 sensors to: {pm25_path}")

    print("\nPM2.5 sensor rows:")
    print(pm25_df.to_string(index=False))


if __name__ == "__main__":
    main()