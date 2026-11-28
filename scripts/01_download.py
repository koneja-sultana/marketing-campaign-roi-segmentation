"""Download the Customer Personality Analysis dataset (idempotent).

Official source (Kaggle, "Customer Personality Analysis" by Akash Patel):
    https://www.kaggle.com/datasets/imakash3011/customer-personality-analysis
Licence as listed on Kaggle: CC0 (verify on the page; Kaggle is not reachable from every network).

Order of attempts:
  1. Use data/raw/marketing_campaign.csv if it already exists with 2,240 rows.
  2. Kaggle CLI (needs `pip install kaggle` and ~/.kaggle/kaggle.json).
  3. Public GitHub mirror (AhmedYousriSobhi/customer_segmentation) via raw.githubusercontent.com.
The file is tab-separated.
"""
import io
import subprocess
import sys
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "data" / "raw" / "marketing_campaign.csv"
KAGGLE_SLUG = "imakash3011/customer-personality-analysis"
MIRROR_URLS = [
    "https://raw.githubusercontent.com/AhmedYousriSobhi/customer_segmentation/main/data/raw/marketing_campaign.csv",
    "https://raw.githubusercontent.com/AhmedYousriSobhi/customer_segmentation/master/data/raw/marketing_campaign.csv",
]
EXPECTED = (2240, 29)


def valid(path: Path) -> bool:
    try:
        return pd.read_csv(path, sep="\t").shape == EXPECTED
    except Exception:
        return False


def try_kaggle() -> bool:
    try:
        subprocess.run(["kaggle", "datasets", "download", "-d", KAGGLE_SLUG, "-p", str(DEST.parent), "--unzip"],
                       check=True, capture_output=True, timeout=120)
        return DEST.exists()
    except Exception as e:
        print(f"Kaggle download not available ({type(e).__name__}); trying mirror.")
        return False


def try_mirror() -> bool:
    for url in MIRROR_URLS:
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                DEST.write_bytes(r.read())
            print("Fetched from mirror:", url)
            return True
        except Exception as e:
            print("Mirror failed:", url, e)
    return False


def main() -> int:
    DEST.parent.mkdir(parents=True, exist_ok=True)
    if DEST.exists() and valid(DEST):
        print(f"Already present: {DEST} {EXPECTED}. Nothing to do.")
        return 0
    if not (try_kaggle() or try_mirror()) or not valid(DEST):
        print("Could not obtain a valid file. Download it manually from the Kaggle page into data/raw/.")
        return 1
    print("Saved", DEST)
    return 0


if __name__ == "__main__":
    sys.exit(main())
