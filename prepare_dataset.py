"""Prepare the authentic ULB Credit Card Fraud Detection demo dataset.

Downloads the public ULB Credit Card Fraud Detection dataset (284,807 rows,
492 fraudulent transactions, 31 columns: Time, V1-V28, Amount, Class) and creates
a reproducible 10% stratified, chronologically ordered demo sample at
``data/raw/creditcard_demo.csv``.

If network access is unavailable, place Kaggle's ``creditcard.csv`` in
``data/raw/creditcard.csv`` and re-run this script.
"""

from __future__ import annotations

import argparse
import sys
import urllib.request
from pathlib import Path

import pandas as pd

HF_ULB_URL = (
    "https://huggingface.co/Fikireyt/deep-learning-fraud-detection/resolve/"
    "9fc39a48ae1496ccd2e3d7d773a6dfe8eacbcbe5/dataset/creditcard.csv"
)
OPENML_CSV_URL = "https://www.openml.org/data/get_csv/1673544/phpKo8OWT"
KAGGLE_URL = "https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud"


def _download_with_progress(url: str, dest: Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": "HCL-Fraud-Analytics/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp, dest.open("wb") as fh:
        while True:
            chunk = resp.read(1024 * 256)
            if not chunk:
                break
            fh.write(chunk)


def _print_manual_instructions(target_path: Path) -> None:
    print(
        "\n[MANUAL DOWNLOAD INSTRUCTIONS]\n"
        f"1. Visit {KAGGLE_URL} (sign in to Kaggle).\n"
        "2. Download the dataset archive and extract 'creditcard.csv'.\n"
        f"3. Place 'creditcard.csv' at: {target_path}\n"
        "4. Re-run: python prepare_dataset.py\n",
        file=sys.stderr,
    )


def _validate_ulb_columns(df: pd.DataFrame) -> None:
    expected = {"Time", "Amount", "Class"} | {f"V{i}" for i in range(1, 29)}
    missing = sorted(expected - set(df.columns))
    if missing:
        raise ValueError(f"Dataset is missing expected ULB columns: {missing}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare ULB Credit Card Fraud demo dataset.")
    parser.add_argument("--full", action="store_true", help="Keep the full 284,807-row CSV locally.")
    parser.add_argument("--sample-frac", type=float, default=0.10, help="Stratified fraction for demo CSV.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducible sampling.")
    args = parser.parse_args()

    if not (0.0 < args.sample_frac <= 1.0):
        raise ValueError("--sample-frac must be in (0.0, 1.0].")

    root_dir = Path(__file__).resolve().parent
    raw_dir = root_dir / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    kaggle_path = raw_dir / "creditcard.csv"
    full_path = raw_dir / "creditcard_full.csv"
    demo_path = raw_dir / "creditcard_demo.csv"

    source_path: Path | None = None
    downloaded_temp = False

    if kaggle_path.exists():
        source_path = kaggle_path
        print(f"Using local Kaggle dataset at {kaggle_path}", flush=True)
    elif full_path.exists():
        source_path = full_path
        print(f"Using local full dataset at {full_path}", flush=True)
    else:
        print("Downloading authentic ULB Credit Card Fraud dataset...", flush=True)
        try:
            _download_with_progress(HF_ULB_URL, full_path)
            source_path = full_path
            downloaded_temp = True
        except Exception as hf_exc:
            print(f"Primary mirror failed ({hf_exc}); trying OpenML mirror...", flush=True)
            try:
                _download_with_progress(OPENML_CSV_URL, full_path)
                source_path = full_path
                downloaded_temp = True
            except Exception as oml_exc:
                if full_path.exists():
                    full_path.unlink()
                print(f"Automatic download failed ({oml_exc}).", file=sys.stderr)
                _print_manual_instructions(kaggle_path)
                sys.exit(1)

    print(f"Loading raw CSV from {source_path}...", flush=True)
    df = pd.read_csv(source_path)
    _validate_ulb_columns(df)
    df["Class"] = (
        df["Class"].astype(str).str.strip().str.replace("'", "", regex=False).astype(float).astype(int)
    )

    total_rows = len(df)
    total_frauds = int((df["Class"] == 1).sum())
    print(
        f"Full dataset loaded: {total_rows:,} rows, {len(df.columns)} columns, "
        f"{total_frauds:,} fraud cases ({total_frauds / total_rows * 100:.4f}%).",
        flush=True,
    )

    fraud_df = df[df["Class"] == 1]
    legit_df = df[df["Class"] == 0]

    fraud_sample = fraud_df.sample(frac=args.sample_frac, random_state=args.seed)
    legit_sample = legit_df.sample(frac=args.sample_frac, random_state=args.seed)

    demo_df = (
        pd.concat([fraud_sample, legit_sample], axis=0)
        .sort_values("Time", kind="mergesort")
        .reset_index(drop=True)
    )

    v_cols = [f"V{i}" for i in range(1, 29)]
    for col in v_cols:
        demo_df[col] = demo_df[col].round(6)
    demo_df["Amount"] = demo_df["Amount"].round(2)
    demo_df["Time"] = demo_df["Time"].round(1)

    demo_df.to_csv(demo_path, index=False)
    size_mb = demo_path.stat().st_size / (1024 * 1024)
    print(
        f"Saved stratified demo dataset to {demo_path} "
        f"({len(demo_df):,} rows, {size_mb:.2f} MB, {int(demo_df['Class'].sum())} fraud cases, "
        f"{demo_df['Class'].mean() * 100:.4f}% fraud rate, seed={args.seed}).",
        flush=True,
    )

    if downloaded_temp and not args.full and full_path.exists():
        full_path.unlink()
        print("Removed temporary full CSV to keep repository lightweight (use --full to retain).", flush=True)


if __name__ == "__main__":
    main()
