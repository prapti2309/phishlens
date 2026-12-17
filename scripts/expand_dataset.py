"""Dataset expansion and manifest generation for PhishLens Phase 3.

Acquires the public Smishing_Dataset (Combined-Labeled-Dataset.csv),
verifies its schema and labels, merges it with UCI SMS Spam Collection
while tracking source provenance, deduplicates on cleaned_text, and
creates stratified expanded train/val/test splits without modifying
the original UCI benchmark splits.
"""

import json
from pathlib import Path
import sys

import pandas as pd
import requests
from sklearn.model_selection import train_test_split

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import DATA_DIR, PROCESSED_DATA_DIR, RANDOM_SEED, RAW_DATA_DIR
from src.preprocessing import clean_text

SMISHING_CSV_URL = (
    "https://raw.githubusercontent.com/shaghayegh-hp/Smishing_Dataset/main/Combined-Labeled-Dataset.csv"
)


def download_smishing_dataset(raw_dir: Path) -> Path:
    raw_dir.mkdir(parents=True, exist_ok=True)
    out_path = raw_dir / "Smishing_Combined.csv"
    if out_path.exists():
        print(f"Using existing {out_path}")
        return out_path
    print(f"Downloading {SMISHING_CSV_URL} ...")
    resp = requests.get(SMISHING_CSV_URL, timeout=30)
    resp.raise_for_status()
    out_path.write_bytes(resp.content)
    print(f"Saved to {out_path}")
    return out_path


def build_expanded_dataset() -> dict:
    smishing_path = download_smishing_dataset(RAW_DATA_DIR)
    sm_df = pd.read_csv(smishing_path, encoding="utf-8", on_bad_lines="skip")
    print("Smishing_Combined columns:", list(sm_df.columns))
    print("Smishing_Combined shape:", sm_df.shape)

    # Identify text and label columns robustly
    text_col = next((c for c in sm_df.columns if c.lower() in {"text", "message", "sms", "body"}), sm_df.columns[0])
    # Prefer smishing/spam binary label column
    label_col = next(
        (c for c in sm_df.columns if "smish" in c.lower() or "label" in c.lower() or "spam" in c.lower()),
        sm_df.columns[-1],
    )

    sm_clean = pd.DataFrame(
        {
            "text": sm_df[text_col].astype(str).str.strip(),
            "raw_label": sm_df[label_col],
            "source": "smishing_dataset",
        }
    )
    sm_clean = sm_clean.dropna(subset=["text", "raw_label"])
    sm_clean = sm_clean[sm_clean["text"].str.len() > 0]
    # Map 0/1 or ham/spam/smishing
    def _map_label(val) -> int:
        s = str(val).strip().lower()
        if s in {"1", "1.0", "spam", "smishing", "phishing", "scam"}:
            return 1
        return 0

    sm_clean["label"] = sm_clean["raw_label"].apply(_map_label)

    # Load original UCI raw dataset
    uci_path = RAW_DATA_DIR / "SMSSpamCollection.tsv"
    uci_df = pd.read_csv(
        uci_path, sep="\t", header=None, names=["raw_label", "text"], encoding="utf-8", on_bad_lines="skip"
    )
    uci_df = uci_df.dropna(subset=["raw_label", "text"]).copy()
    uci_df["text"] = uci_df["text"].astype(str).str.strip()
    uci_df["label"] = uci_df["raw_label"].str.lower().str.strip().map({"ham": 0, "spam": 1})
    uci_df = uci_df.dropna(subset=["label"]).copy()
    uci_df["label"] = uci_df["label"].astype(int)
    uci_df["source"] = "uci_sms"

    combined = pd.concat(
        [uci_df[["text", "label", "source"]], sm_clean[["text", "label", "source"]]],
        ignore_index=True,
    )
    combined["cleaned_text"] = combined["text"].apply(clean_text)
    combined = combined[combined["cleaned_text"].str.len() > 0]

    before_dedup = len(combined)
    combined = combined.drop_duplicates(subset=["cleaned_text"], keep="first").reset_index(drop=True)
    after_dedup = len(combined)

    # Stratified split by (source + label) to ensure source-aware balance
    strat_key = combined["source"] + "_" + combined["label"].astype(str)
    train_df, temp_df = train_test_split(
        combined, test_size=0.30, stratify=strat_key, random_state=RANDOM_SEED
    )
    temp_strat = temp_df["source"] + "_" + temp_df["label"].astype(str)
    val_df, test_df = train_test_split(
        temp_df, test_size=0.50, stratify=temp_strat, random_state=RANDOM_SEED
    )

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    train_df.to_csv(PROCESSED_DATA_DIR / "expanded_train.csv", index=False)
    val_df.to_csv(PROCESSED_DATA_DIR / "expanded_val.csv", index=False)
    test_df.to_csv(PROCESSED_DATA_DIR / "expanded_test.csv", index=False)

    manifest = {
        "datasets": [
            {
                "name": "UCI SMS Spam Collection v.1",
                "source": "https://archive.ics.uci.edu/ml/datasets/SMS+Spam+Collection",
                "licence": "CC BY 4.0",
                "label_mapping": {"ham": 0, "spam": 1},
            },
            {
                "name": "Smishing_Dataset (Combined-Labeled-Dataset.csv)",
                "source": SMISHING_CSV_URL,
                "licence": "Public GitHub Research Repository",
                "label_mapping": {"0 (non-smishing/ham)": 0, "1 (smishing/spam)": 1},
            },
        ],
        "before_dedup": int(before_dedup),
        "after_dedup": int(after_dedup),
        "class_distribution": {
            "legitimate_0": int((combined["label"] == 0).sum()),
            "phishing_scam_1": int((combined["label"] == 1).sum()),
        },
        "splits": {
            "train": int(len(train_df)),
            "val": int(len(val_df)),
            "test": int(len(test_df)),
        },
    }
    (DATA_DIR / "dataset_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("Expanded dataset manifest:", json.dumps(manifest, indent=2))
    return manifest


if __name__ == "__main__":
    build_expanded_dataset()
