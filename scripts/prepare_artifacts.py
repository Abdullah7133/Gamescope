"""Execute the existing notebooks without modifying their tracked contents."""
import argparse
import os
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/Video_Games_Sales_as_at_22_Dec_2016.csv"
DATA = ROOT / "data/processed/cleaned_video_games.csv"
MODEL = ROOT / "backend/ml/game_sales_model.joblib"


def present(path):
    return path.is_file() and path.stat().st_size > 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="Regenerate both artifacts")
    args = parser.parse_args()
    if not args.force and present(DATA) and present(MODEL):
        print("Existing artifacts found; skipping preparation.")
        return
    if not args.force and (DATA.exists() or MODEL.exists()):
        parser.exit(1, "Incomplete artifacts. Back up both outputs before using --force.\n")
    if not present(RAW):
        parser.exit(1, f"Missing dataset: {RAW}\nDownload it from https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings\n")
    os.environ.setdefault("MPLBACKEND", "Agg")
    for path in (DATA, MODEL):
        path.parent.mkdir(parents=True, exist_ok=True)
    for name in ("02_data_cleaning.ipynb", "04_machine_learning.ipynb"):
        path = ROOT / "notebooks" / name
        print(f"Executing {name} ...", flush=True)
        notebook = nbformat.read(path, as_version=4)
        NotebookClient(notebook, timeout=1800, kernel_name="python3",
                       resources={"metadata": {"path": str(path.parent)}}).execute()
    if not all(map(present, (DATA, MODEL))):
        raise RuntimeError("Notebook execution did not produce both expected artifacts.")
    print("Dataset and model prepared successfully.")


if __name__ == "__main__":
    main()
