import requests
import pandas as pd
import os
from datetime import datetime

SCHEMES = {
    "HDFC_Top100_Direct": 125497,
    "SBI_Bluechip": 119551,
    "ICICI_Bluechip": 120503,
    "Nippon_LargeCap": 118632,
    "Axis_Bluechip": 119092,
    "Kotak_Bluechip": 120841,
}

BASE_URL = "https://api.mfapi.in/mf/{}"
OUTPUT_DIR = "data/raw"

os.makedirs(OUTPUT_DIR, exist_ok=True)


def fetch_nav(scheme_code: int, scheme_name: str) -> pd.DataFrame:
    url = BASE_URL.format(scheme_code)
    response = requests.get(url, timeout=10)
    response.raise_for_status()

    data = response.json()

    meta = data.get("meta", {})
    nav_records = data.get("data", [])

    df = pd.DataFrame(nav_records)
    df["scheme_code"] = scheme_code
    df["scheme_name"] = meta.get("scheme_name", scheme_name)
    df["fund_house"] = meta.get("fund_house", "")
    df["scheme_category"] = meta.get("scheme_category", "")
    df["scheme_type"] = meta.get("scheme_type", "")
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
    df = df.sort_values("date").reset_index(drop=True)

    print(f"  {scheme_name} ({scheme_code}): {len(df)} NAV records fetched")
    print(f"    Latest NAV: {df.iloc[-1]['nav']} on {df.iloc[-1]['date'].date()}")

    return df


def main():
    print("=" * 55)
    print("Live NAV Fetch — mfapi.in")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 55)

    all_dfs = []

    for name, code in SCHEMES.items():
        try:
            df = fetch_nav(code, name)
            filepath = os.path.join(OUTPUT_DIR, f"nav_{name}_{code}.csv")
            df.to_csv(filepath, index=False)
            all_dfs.append(df)
        except requests.exceptions.RequestException as e:
            print(f"  ERROR fetching {name} ({code}): {e}")

    if all_dfs:
        combined = pd.concat(all_dfs, ignore_index=True)
        combined_path = os.path.join(OUTPUT_DIR, "nav_all_schemes_combined.csv")
        combined.to_csv(combined_path, index=False)
        print(f"\nCombined CSV saved: {combined_path}")
        print(f"Total records: {len(combined)}")
        print(f"Schemes fetched: {combined['scheme_name'].nunique()}")

    print("\nDone.")


if __name__ == "__main__":
    main()