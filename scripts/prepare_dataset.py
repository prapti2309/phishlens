"""Dataset acquisition, cleaning, and reproducible splitting for PhishLens.

Downloads the public UCI SMS Spam Collection dataset, verifies integrity,
removes duplicates and missing values, standardises labels, and produces
stratified train/validation/test splits without data leakage.
"""

import io
import zipfile
from pathlib import Path
import sys

import pandas as pd
import requests
from sklearn.model_selection import train_test_split

# Allow running as a standalone script
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import PROCESSED_DATA_DIR, RANDOM_SEED, RAW_DATA_DIR
from src.preprocessing import clean_text

UCI_SMS_URL = (
    "https://archive.ics.uci.edu/ml/machine-learning-databases/00228/smsspamcollection.zip"
)
FALLBACK_TSV_URL = (
    "https://raw.githubusercontent.com/justmarkham/pycon-2016-tutorial/master/data/sms.tsv"
)


def download_raw_dataset(raw_dir: Path) -> Path:
    """Download the UCI SMS Spam Collection dataset to raw_dir."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    raw_tsv = raw_dir / "SMSSpamCollection.tsv"
    if raw_tsv.exists():
        print(f"Using existing raw dataset: {raw_tsv}")
        return raw_tsv

    print(f"Downloading dataset from {UCI_SMS_URL} ...")
    try:
        resp = requests.get(UCI_SMS_URL, timeout=30)
        resp.raise_for_status()
        with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
            with zf.open("SMSSpamCollection") as src, open(raw_tsv, "wb") as dst:
                dst.write(src.read())
        print(f"Saved raw dataset to {raw_tsv}")
        return raw_tsv
    except Exception as exc:
        print(f"Primary UCI URL failed ({exc}); trying fallback mirror...")
        resp = requests.get(FALLBACK_TSV_URL, timeout=30)
        resp.raise_for_status()
        raw_tsv.write_bytes(resp.content)
        print(f"Saved raw dataset from fallback mirror to {raw_tsv}")
        return raw_tsv


def prepare_splits(raw_tsv: Path, processed_dir: Path) -> None:
    """Clean, deduplicate, standardise labels, and split into train/val/test."""
    processed_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(
        raw_tsv,
        sep="\t",
        header=None,
        names=["raw_label", "text"],
        encoding="utf-8",
        on_bad_lines="skip",
    )

    initial_count = len(df)
    df = df.dropna(subset=["raw_label", "text"]).copy()
    df["text"] = df["text"].astype(str).str.strip()
    df = df[df["text"].str.len() > 0]

    # Standardise labels: ham -> 0 (Legitimate), spam -> 1 (Phishing / Scam / Unsolicited)
    label_map = {"ham": 0, "spam": 1}
    df["raw_label"] = df["raw_label"].str.lower().str.strip()
    df = df[df["raw_label"].isin(label_map.keys())].copy()
    df["label"] = df["raw_label"].map(label_map)

    # Clean text for deduplication and modeling
    df["cleaned_text"] = df["text"].apply(clean_text)
    df = df[df["cleaned_text"].str.len() > 0]

    # Remove exact duplicates on cleaned_text to prevent train/val/test leakage
    before_dedup = len(df)
    df = df.drop_duplicates(subset=["cleaned_text"], keep="first").reset_index(drop=True)
    after_dedup = len(df)

    print(f"Initial rows: {initial_count}")
    print(f"After cleaning & missing-value removal: {before_dedup}")
    print(f"After deduplication (leakage prevention): {after_dedup}")
    print("Class distribution:")
    print(df["label"].value_counts().rename({0: "Legitimate (0)", 1: "Spam/Scam (1)"}))

    # Stratified split: 70% train, 15% validation, 15% test
    train_df, temp_df = train_test_split(
        df,
        test_size=0.30,
        stratify=df["label"],
        random_state=RANDOM_SEED,
    )
    val_df, test_df = train_test_split(
        temp_df,
        test_size=0.50,
        stratify=temp_df["label"],
        random_state=RANDOM_SEED,
    )

    train_df.to_csv(processed_dir / "train.csv", index=False)
    val_df.to_csv(processed_dir / "val.csv", index=False)
    test_df.to_csv(processed_dir / "test.csv", index=False)

    print(
        f"Saved splits to {processed_dir}: "
        f"train={len(train_df)}, val={len(val_df)}, test={len(test_df)}"
    )


if __name__ == "__main__":
    raw_file = download_raw_dataset(RAW_DATA_DIR)
    prepare_splits(raw_file, PROCESSED_DATA_DIR)
