"""Member 4: Arabic & English Corpus Downloader and Pattern Set Generator.
Downloads Tanzil Quran (with & without diacritics) and generates stratified pattern sets
by character length (4, 8, 16, 32, 64) for reproducible benchmarking.
"""
import argparse
import random
import urllib.request
from pathlib import Path

TANZIL_SIMPLE = "https://tanzil.net/pub/download/index.php?quranType=simple&outType=txt-2&agree=true"
TANZIL_CLEAN = "https://tanzil.net/pub/download/index.php?quranType=simple-clean&outType=txt-2&agree=true"
# Parallel English translations from Tanzil (exact verse-level alignment with Arabic Quran)
TANZIL_EN_SAHIH = "https://tanzil.net/trans/en.sahih"
TANZIL_EN_YUSUFALI = "https://tanzil.net/trans/en.yusufali"


def download_file(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        print(f"[skip] Already exists: {dest}")
        return
    print(f"[download] {url} -> {dest}")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as resp, open(dest, "wb") as out:
        out.write(resp.read())


def generate_patterns(corpus_path: Path, out_path: Path, lengths=(4, 8, 16, 32), per_len=20, seed=42) -> None:
    text = corpus_path.read_text(encoding="utf-8")
    rng = random.Random(seed)
    patterns = []
    n = len(text)
    for m in lengths:
        found = 0
        attempts = 0
        while found < per_len and attempts < per_len * 50:
            attempts += 1
            pos = rng.randint(0, max(0, n - m - 1))
            sub = text[pos : pos + m]
            if "\n" not in sub and "\r" not in sub and len(sub.strip()) == m:
                patterns.append(sub)
                found += 1
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(patterns) + "\n", encoding="utf-8")
    print(f"[patterns] Wrote {len(patterns)} patterns to {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Download Arabic corpora and sample patterns.")
    parser.add_argument("--out", type=Path, default=Path("data"), help="Output data directory")
    parser.add_argument("--tanzil", action="store_true", help="Download Tanzil Quran (plain + diacritized)")
    parser.add_argument("--english", action="store_true", help="Download English control corpora (Project Gutenberg)")
    parser.add_argument("--sample-from", type=Path, help="Generate patterns from an existing UTF-8 corpus file")
    parser.add_argument("--patterns-out", type=Path, default=Path("data/patterns.txt"))
    args = parser.parse_args()

    if args.tanzil:
        download_file(TANZIL_SIMPLE, args.out / "arabic" / "quran_diacritized.txt")
        download_file(TANZIL_CLEAN, args.out / "arabic" / "quran_clean.txt")

    if args.english:
        download_file(TANZIL_EN_SAHIH, args.out / "english" / "quran_en_sahih.txt")
        download_file(TANZIL_EN_YUSUFALI, args.out / "english" / "quran_en_yusufali.txt")

    if args.sample_from:
        generate_patterns(args.sample_from, args.patterns_out)


if __name__ == "__main__":
    main()
