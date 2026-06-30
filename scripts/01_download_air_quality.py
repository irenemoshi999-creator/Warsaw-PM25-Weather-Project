import json
from pathlib import Path

import pandas as pd
import requests


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"

GIOS_STATIONS_URL = "https://api.gios.gov.pl/pjp-api/v1/rest/station/findAll"


def download_station_page(page: int = 0, size: int = 500) -> dict:
    """Download one page of station metadata from the GIOŚ API."""
    response = requests.get(
        GIOS_STATIONS_URL,
        params={"page": page, "size": size},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    print("Downloading station metadata from GIOŚ...")

    data = download_station_page(page=0, size=500)

    raw_json_path = RAW_DIR / "gios_station_findAll_raw.json"
    with open(raw_json_path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)

    print(f"Saved raw station response to: {raw_json_path}")

    stations = data.get("Lista stacji pomiarowych", [])

    if not stations:
        raise ValueError("No stations found in the GIOŚ response.")

    stations_df = pd.DataFrame(stations)

    all_stations_path = RAW_DIR / "gios_all_stations.csv"
    stations_df.to_csv(all_stations_path, index=False, encoding="utf-8-sig")

    warsaw_df = stations_df[
        stations_df["Nazwa miasta"].astype(str).str.contains("Warszawa", case=False, na=False)
    ].copy()

    warsaw_path = RAW_DIR / "gios_warsaw_stations.csv"
    warsaw_df.to_csv(warsaw_path, index=False, encoding="utf-8-sig")

    print(f"Total stations downloaded: {len(stations_df)}")
    print(f"Warsaw stations found: {len(warsaw_df)}")
    print(f"Saved all stations to: {all_stations_path}")
    print(f"Saved Warsaw stations to: {warsaw_path}")

    columns_to_show = [
        "Identyfikator stacji",
        "Kod stacji",
        "Nazwa stacji",
        "Nazwa miasta",
        "Ulica",
        "WGS84 φ N",
        "WGS84 λ E",
    ]

    print("\nWarsaw stations:")
    print(warsaw_df[columns_to_show].to_string(index=False))


if __name__ == "__main__":
    main()