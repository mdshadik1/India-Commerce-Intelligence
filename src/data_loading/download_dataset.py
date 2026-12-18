"""Download and store the raw Kaggle dataset safely into data/raw/.

Preserves original files without modifying them.
"""

import shutil
from pathlib import Path
import kagglehub

from src.config import KAGGLE_DATASET_ID, RAW_DATA_DIR
from src.logger import get_logger

logger = get_logger(__name__)


def download_and_preserve_raw_dataset(
    dataset_id: str = KAGGLE_DATASET_ID,
    target_dir: Path = RAW_DATA_DIR,
) -> Path:
    """Download dataset via KaggleHub and copy original files into data/raw/."""
    target_dir.mkdir(parents=True, exist_ok=True)
    logger.info("Downloading dataset '%s' via kagglehub...", dataset_id)

    try:
        cache_path = Path(kagglehub.dataset_download(dataset_id))
    except Exception as exc:
        logger.error(
            "Failed to download dataset via kagglehub: %s. "
            "If authentication is required, set KAGGLE_USERNAME & KAGGLE_KEY "
            "or place kaggle.json in ~/.kaggle/kaggle.json.",
            exc,
        )
        raise

    logger.info("KaggleHub cache path: %s", cache_path)

    copied_files = []
    for item in cache_path.rglob("*"):
        if item.is_file():
            rel_path = item.relative_to(cache_path)
            dest_path = target_dir / rel_path
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            if not dest_path.exists():
                shutil.copy2(item, dest_path)
                copied_files.append(dest_path)
                logger.info("Copied original file to %s", dest_path)
            else:
                logger.info("Original file already preserved at %s", dest_path)

    if not any(target_dir.rglob("*")):
        raise FileNotFoundError(f"No files found after downloading to {target_dir}")

    return target_dir


if __name__ == "__main__":
    out_dir = download_and_preserve_raw_dataset()
    print(f"Dataset files available in: {out_dir}")
