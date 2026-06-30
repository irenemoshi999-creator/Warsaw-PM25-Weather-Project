from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import pandas as pd
import requests


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"

IMGW_BASE_URL = (
    "https://danepubliczne.imgw.pl/data/dane_pomiarowo_obserwacyjne/"
    "dane_meteorologiczne/terminowe/synop"
)

IMGW_WEATHER_ZIP_URL = f"{IMGW_BASE_URL}/2024/2024_375_s.zip"
IMGW_HEADER_URL = f"{IMGW_BASE_URL}/s_t_nag%C5%82%C3%B3wek.csv"
IMGW_FORMAT_URL = f"{IMGW_BASE_URL}/s_t_format.txt"

DATE_FROM = "2024-01-01 00:00:00"
DATE_TO = "2024-03-31 23:00:00"


def download_bytes(url: str) -> bytes:
    """Download binary content from a URL."""
    response = requests.get(url, timeout=60)
    print(f"Downloaded {url}")
    print(f"Status code: {response.status_code}")
    response.raise_for_status()
    return response.content


def decode_text(content: bytes) -> str:
    """Decode IMGW text content using common Polish encodings."""
    for encoding in ["utf-8-sig", "cp1250", "iso-8859-2"]:
        try:
            return content.decode(encoding)
        except UnicodeDecodeError:
            continue

    raise ValueError("Unable to decode IMGW text file.")


def read_imgw_csv_from_zip(zip_content: bytes, header_columns: list[str]) -> pd.DataFrame:
    """Read the first CSV file inside an IMGW ZIP archive."""
    with ZipFile(BytesIO(zip_content)) as zip_file:
        csv_files = [name for name in zip_file.namelist() if name.lower().endswith(".csv")]

        if not csv_files:
            raise ValueError("No CSV file found inside IMGW ZIP archive.")

        csv_name = csv_files[0]
        print(f"Reading CSV file inside ZIP: {csv_name}")

        csv_content = zip_file.read(csv_name)

    data_text = decode_text(csv_content)

    df = pd.read_csv(
        BytesIO(data_text.encode("utf-8")),
        header=None,
        names=header_columns,
        dtype=str,
        low_memory=False,
    )

    return df


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    weather_zip_content = download_bytes(IMGW_WEATHER_ZIP_URL)
    header_content = download_bytes(IMGW_HEADER_URL)
    format_content = download_bytes(IMGW_FORMAT_URL)

    weather_zip_path = RAW_DIR / "imgw_2024_375_s.zip"
    header_path = RAW_DIR / "imgw_synop_hourly_header.csv"
    format_path = RAW_DIR / "imgw_synop_hourly_format.txt"

    weather_zip_path.write_bytes(weather_zip_content)
    header_path.write_bytes(header_content)
    format_path.write_bytes(format_content)

    print(f"Saved IMGW ZIP file to: {weather_zip_path}")
    print(f"Saved IMGW header file to: {header_path}")
    print(f"Saved IMGW format file to: {format_path}")

    header_text = decode_text(header_content)
    header_columns = [column.strip() for column in header_text.strip().split(",")]

    weather_df = read_imgw_csv_from_zip(weather_zip_content, header_columns)

    raw_csv_path = RAW_DIR / "imgw_warsaw_weather_2024_hourly_raw.csv"
    weather_df.to_csv(raw_csv_path, index=False, encoding="utf-8-sig")

    print(f"Saved raw weather CSV to: {raw_csv_path}")
    print(f"Raw weather rows: {len(weather_df)}")

    required_columns = [
        "NSP",
        "POST",
        "ROK",
        "MC",
        "DZ",
        "GG",
        "TEMP",
        "FWR",
        "WLGW",
        "PPPS",
        "PPPM",
        "WO6G",
    ]

    missing_columns = [column for column in required_columns if column not in weather_df.columns]

    if missing_columns:
        raise ValueError(f"Missing expected IMGW columns: {missing_columns}")

    year = pd.to_numeric(weather_df["ROK"], errors="coerce")
    month = pd.to_numeric(weather_df["MC"], errors="coerce")
    day = pd.to_numeric(weather_df["DZ"], errors="coerce")
    hour = pd.to_numeric(weather_df["GG"], errors="coerce")

    datetime_base = pd.to_datetime(
        {
            "year": year,
            "month": month,
            "day": day,
        },
        errors="coerce",
    )

    datetime_values = datetime_base + pd.to_timedelta(hour, unit="h")

    cleaned_weather_df = pd.DataFrame(
        {
            "datetime": datetime_values,
            "station_code": weather_df["NSP"].astype(str).str.strip(),
            "station_name": weather_df["POST"].astype(str).str.strip(),
            "temperature_c": pd.to_numeric(weather_df["TEMP"], errors="coerce"),
            "wind_speed_m_s": pd.to_numeric(weather_df["FWR"], errors="coerce"),
            "relative_humidity_percent": pd.to_numeric(weather_df["WLGW"], errors="coerce"),
            "station_pressure_hpa": pd.to_numeric(weather_df["PPPS"], errors="coerce"),
            "sea_level_pressure_hpa": pd.to_numeric(weather_df["PPPM"], errors="coerce"),
            "precipitation_6h_mm": pd.to_numeric(weather_df["WO6G"], errors="coerce"),
        }
    )

    cleaned_weather_df = cleaned_weather_df[
        (cleaned_weather_df["datetime"] >= DATE_FROM)
        & (cleaned_weather_df["datetime"] <= DATE_TO)
    ].copy()

    cleaned_weather_path = RAW_DIR / "imgw_warsaw_weather_jan_mar_2024_hourly_selected.csv"
    cleaned_weather_df.to_csv(cleaned_weather_path, index=False, encoding="utf-8-sig")

    print(f"\nSaved selected Jan-Mar 2024 weather CSV to: {cleaned_weather_path}")
    print(f"Selected weather rows: {len(cleaned_weather_df)}")

    print("\nFirst selected weather rows:")
    print(cleaned_weather_df.head(10).to_string(index=False))

    print("\nMissing values by column:")
    print(cleaned_weather_df.isna().sum().to_string())


if __name__ == "__main__":
    main()