"""下載專題所需的公開原始資料到 data/raw/。

執行：python scripts/00_download_data.py （在 Final_project/ 底下）
已存在的檔案會略過；加 --force 重新下載。
"""
import sys
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"

FILES = {
    # ASHRAE Global Thermal Comfort Database II v2.1.0
    "ashrae/db_measurements_v2.1.0.csv.gz":
        "https://raw.githubusercontent.com/CenterForTheBuiltEnvironment/ashrae-db-II/master/v2.1.0/db_measurements_v2.1.0.csv.gz",
    "ashrae/db_metadata.csv":
        "https://raw.githubusercontent.com/CenterForTheBuiltEnvironment/ashrae-db-II/master/v2.1.0/db_metadata.csv",
    # Chinese Thermal Comfort Dataset (OSF d465n)
    "chinese/CN_ClassI.csv": "https://osf.io/download/c5sft/",
    "chinese/CN_ClassII.csv": "https://osf.io/download/whg9v/",
    "chinese/CN_ClassIII.csv": "https://osf.io/download/c8ku2/",
    "chinese/Subjective_questionnaire.pdf": "https://osf.io/download/kf82p/",
    # The Scales Project (OSF 9p2gq)
    "scales/FinalDataset_2019-04-30.csv": "https://osf.io/download/ydm6x/",
    "scales/Codebook_ScalesStudy.xlsx": "https://osf.io/download/yqsrj/",
}


def main(force: bool = False) -> None:
    for rel, url in FILES.items():
        dest = RAW / rel
        if dest.exists() and not force:
            print(f"skip  {rel}")
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "python-urllib"})
        with urllib.request.urlopen(req) as r, open(dest, "wb") as f:
            f.write(r.read())
        print(f"saved {rel} ({dest.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main(force="--force" in sys.argv)
