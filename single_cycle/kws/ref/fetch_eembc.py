"""Download EEMBC's keyword-spotting feature files into kws/inputs/ (ignored by git).

    python kws/ref/fetch_eembc.py          # the 12 recordings the results use -> kws/inputs/real
    python kws/ref/fetch_eembc.py --all    # the whole test set, 1000 files -> kws/inputs/eembc_all

Each file is 490 INT8 values: the MFCC features of one Speech Commands v2 test
recording, from eembc/energyrunner (datasets/kws01). The file names give the word and
the label. The files are copyright EEMBC and carry no open licence, so they are not
redistributed here.
"""
import concurrent.futures
import sys
import urllib.request
from pathlib import Path

INPUTS = Path(__file__).resolve().parents[1] / "inputs"
INDEX = "https://raw.githubusercontent.com/mlcommons/tiny/master/benchmark/evaluation/datasets/kws01/y_labels.csv"
BASE = "https://raw.githubusercontent.com/eembc/energyrunner/main/datasets/kws01/"
TWELVE = ["tst_000000_Stop_7.bin", "tst_000001_Left_2.bin", "tst_000002_Right_6.bin", "tst_000003_Up_8.bin",
          "tst_000004_On_5.bin", "tst_000005_Down_0.bin", "tst_000007_Yes_9.bin", "tst_000008_Off_4.bin",
          "tst_000009_No_3.bin", "tst_000010_Unknown_11.bin", "tst_000012_Go_1.bin", "tst_000014_Silence_10.bin"]


def fetch(path):
    if path.exists() and path.stat().st_size == 490:
        return 0
    for attempt in range(5):
        try:
            data = urllib.request.urlopen(BASE + path.name, timeout=60).read()
            if len(data) != 490:
                raise IOError(f"{path.name}: {len(data)} bytes")
            path.write_bytes(data)
            return 1
        except OSError:
            if attempt == 4:
                raise


def main():
    if "--all" in sys.argv:
        out = INPUTS / "eembc_all"
        text = urllib.request.urlopen(INDEX, timeout=60).read().decode()
        names = [line.split(",")[0].strip() for line in text.splitlines() if line.strip()]
    else:
        out, names = INPUTS / "real", TWELVE
    out.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(16) as pool:
        got = sum(pool.map(fetch, [out / n for n in names]))
    print(f"{len(names)} files in {out}, {got} of them downloaded now")


if __name__ == "__main__":
    main()
