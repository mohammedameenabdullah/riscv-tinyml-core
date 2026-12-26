"""Write the data-memory image for the FPGA build: the KWS program's data image (int8
build) with one recording's 490 input bytes merged in at kws_input (0x1000_F000).

    python fpga/make_mem.py [recording]      # default tst_000007_Yes_9 ("Yes")

writes fpga/mem/kws_int8_dmem_<recording>.hex: 16384 words (64 KiB), one per line. In
simulation the input is loaded separately (+INPUT); the FPGA has only its preload.
Download the recordings first: python single_cycle/kws/ref/fetch_eembc.py
"""
import struct
import sys
from pathlib import Path

FPGA = Path(__file__).resolve().parent
KWS = FPGA.parent / "single_cycle" / "kws"
WORDS = 16384                                   # DMEM_WORDS of top_kws
INPUT_WORD = (0x1000_F000 >> 2) & (WORDS - 1)   # the memory has no decoder: low address bits


def words(path):
    return [int(l, 16) for l in path.read_text().split() if l.strip()]


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "tst_000007_Yes_9"
    mem = [0] * WORDS
    image = words(KWS / "gen" / "kws_int8.dmem.hex")
    mem[:len(image)] = image
    recording = KWS / "inputs" / "real" / f"{name}.bin"
    if not recording.exists():
        sys.exit(f"{recording} is missing: run single_cycle/kws/ref/fetch_eembc.py")
    data = struct.unpack("<123I", recording.read_bytes() + bytes(2))    # 490 bytes, padded to words
    assert INPUT_WORD + len(data) <= WORDS and not any(mem[INPUT_WORD:INPUT_WORD + len(data)])
    mem[INPUT_WORD:INPUT_WORD + len(data)] = data
    out = FPGA / "mem" / f"kws_int8_dmem_{name}.hex"
    out.parent.mkdir(exist_ok=True)
    out.write_text("".join(f"{w:08x}\n" for w in mem), newline="\n")
    print(f"wrote {out}: {len(image)} image words, {len(data)} input words at word {INPUT_WORD:#x}")


if __name__ == "__main__":
    main()
