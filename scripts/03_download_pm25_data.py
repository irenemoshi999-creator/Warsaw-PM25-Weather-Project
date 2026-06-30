import json
from pathlib import Path

import pandas as pd
import requests


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"

GIOS_ARCHIVAL_URL_TEMPLATE = (
    "https://api.gios.gov.pl/pjp-api/v1/rest/archivalData/getDataBySensor/{sensor_id}"
)

DATE_FROM = "2024-01-01 00:00"
DATE_TO = "2024-03-31 23:00"
PAGE_SIZE = 500

PM25_SENSORS = {
    3585: {
        "station_id": 530,
        "station_name": "Warszawa, Al. Niepodległości",
    },
    18198: {
        "station_id": 10956,
        "station_name": "Warszawa, ul. Bajkowa",
    },
}


def download_sensor_page(sensor_id: int, page: int = 0, size: int = PAGE_SIZE) -> dict:
    """Download one page of archival measurements for a GIOŚ sensor."""
    url = GIOS_ARCHIVAL_URL_TEMPLATE.format(sensor_id=sensor_id)

    response = requests.get(
        url,
        params={
            "dateFrom": DATE_FROM,
            "dateTo": DATE_TO,
            "page": page,
            "size": size,
        },
        timeout=60,
    )

    print(f"Sensor {sensor_id}, page {page}, status code: {response.status_code}")
    response.raise_for_status()

    return response.json()


def extract_measurement_rows(data: dict) -> list[dict]:
    """Extract measurement rows from a GIOŚ JSON-LD response."""
    preferred_words = ["pomiar", "danych", "wynik"]

    candidate_lists = []

    for key, value in data.items():
        if isinstance(value, list) and value and isinstance(value[0], dict):
            key_lower = key.lower()
            score = sum(word in key_lower for word in preferred_words)
            candidate_lists.append((score, len(value), key, value))

    if not candidate_lists:
        return []

    candidate_lists.sort(reverse=True)
    selected_key = candidate_lists[0][2]
    selected_rows = candidate_lists[0][3]

    print(f"Using measurement list key: {selected_key}")

    return selected_rows


def download_all_pages_for_sensor(sensor_id: int) -> tuple[list[dict], list[dict]]:
    """Download all available pages for one sensor."""
    all_rows = []
    raw_pages = []

    page = 0
    total_pages = None

    while True:
        data = download_sensor_page(sensor_id=sensor_id, page=page)
        raw_pages.append(data)

        rows = extract_measurement_rows(data)
        all_rows.extend(rows)

        if total_pages is None:
            total_pages = data.get("totalPages")

        if total_pages is not None:
            if page >= int(total_pages) - 1:
                break
        else:
            if not rows:
                break

        page += 1

    return all_rows, raw_pages


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    all_measurement_rows = []

    for sensor_id, metadata in PM25_SENSORS.items():
        print(f"\nDownloading PM2.5 data for sensor {sensor_id}: {metadata['station_name']}")

        rows, raw_pages = download_all_pages_for_sensor(sensor_id)

        raw_json_path = RAW_DIR / f"gios_pm25_sensor_{sensor_id}_raw.json"
        with open(raw_json_path, "w", encoding="utf-8") as file:
            json.dump(raw_pages, file, ensure_ascii=False, indent=2)

        print(f"Saved raw JSON pages to: {raw_json_path}")
        print(f"Measurement rows downloaded for sensor {sensor_id}: {len(rows)}")

        for row in rows:
            row["sensor_id"] = sensor_id
            row["station_id"] = metadata["station_id"]
            row["station_name"] = metadata["station_name"]
            all_measurement_rows.append(row)

    if not all_measurement_rows:
        raise ValueError("No PM2.5 measurement rows were downloaded.")

    pm25_df = pd.DataFrame(all_measurement_rows)

    raw_csv_path = RAW_DIR / "gios_pm25_selected_stations_hourly_raw.csv"
    pm25_df.to_csv(raw_csv_path, index=False, encoding="utf-8-sig")

    print(f"\nSaved combined PM2.5 raw CSV to: {raw_csv_path}")
    print(f"Total PM2.5 rows downloaded: {len(pm25_df)}")

    print("\nColumns found:")
    print(list(pm25_df.columns))

    print("\nFirst rows:")
    print(pm25_df.head(10).to_string(index=False))


if __name__ == "__main__":
    main()