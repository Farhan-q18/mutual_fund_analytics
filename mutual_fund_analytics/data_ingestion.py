import pandas as pd
import os
import glob

RAW_DIR = "data/raw"
PROCESSED_DIR = "data/processed"

os.makedirs(PROCESSED_DIR, exist_ok=True)


def analyze_dataframe(df: pd.DataFrame, filename: str):
    print(f"\n{'='*55}")
    print(f"File: {filename}")
    print(f"{'='*55}")
    print(f"Shape: {df.shape}  ({df.shape[0]} rows x {df.shape[1]} cols)")

    print("\n--- dtypes ---")
    print(df.dtypes.to_string())

    print("\n--- head(3) ---")
    print(df.head(3).to_string())

    print("\n--- anomalies ---")
    anomalies = []

    null_cols = df.isnull().sum()
    null_cols = null_cols[null_cols > 0]
    if not null_cols.empty:
        for col, count in null_cols.items():
            pct = round(count / len(df) * 100, 1)
            anomalies.append(f"  Nulls in '{col}': {count} ({pct}%)")

    dup_count = df.duplicated().sum()
    if dup_count > 0:
        anomalies.append(f"  Duplicate rows: {dup_count}")

    for col in df.select_dtypes(include=["object"]).columns:
        if df[col].str.strip().ne(df[col]).any():
            anomalies.append(f"  Leading/trailing whitespace in '{col}'")

    if anomalies:
        for a in anomalies:
            print(a)
    else:
        print("  None detected.")


def load_all_csvs(directory: str) -> dict:
    pattern = os.path.join(directory, "*.csv")
    csv_files = sorted(glob.glob(pattern))

    if not csv_files:
        print(f"No CSV files found in '{directory}'.")
        print("Add your dataset CSVs to data/raw/ and re-run.")
        return {}

    print(f"Found {len(csv_files)} CSV file(s) in '{directory}'\n")
    datasets = {}

    for filepath in csv_files:
        filename = os.path.basename(filepath)
        try:
            df = pd.read_csv(filepath)
            datasets[filename] = df
            analyze_dataframe(df, filename)
        except Exception as e:
            print(f"\nERROR loading {filename}: {e}")

    return datasets


def data_quality_summary(datasets: dict):
    print(f"\n{'='*55}")
    print("DATA QUALITY SUMMARY")
    print(f"{'='*55}")
    print(f"{'File':<40} {'Rows':>7} {'Cols':>5} {'Nulls':>7} {'Dups':>6}")
    print("-" * 55)
    for fname, df in datasets.items():
        total_nulls = df.isnull().sum().sum()
        dups = df.duplicated().sum()
        print(f"{fname:<40} {df.shape[0]:>7} {df.shape[1]:>5} {total_nulls:>7} {dups:>6}")


def main():
    print("Mutual Fund Analytics — Data Ingestion")
    print("=" * 55)

    datasets = load_all_csvs(RAW_DIR)

    if datasets:
        data_quality_summary(datasets)
        print(f"\nAll datasets loaded successfully: {len(datasets)} files.")
    else:
        print("\nWaiting for datasets. Place CSVs in data/raw/ and re-run.")


if __name__ == "__main__":
    main()