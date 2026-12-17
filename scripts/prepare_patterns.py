"""Member 4: Clean Tanzil corpora, compute UTF-8 byte-skew stats, and sample stratified patterns."""
import pathlib
import random
from collections import Counter

PUNCT = '.,;:!?"()[]|'


def strip_header(path: pathlib.Path) -> str:
    lines = [
        ln for ln in path.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.startswith("#")
    ]
    return "\n".join(lines)


def main() -> None:
    pairs = [
        ("data/arabic/quran_clean.txt", "data/quran_clean.txt"),
        ("data/arabic/quran_diacritized.txt", "data/quran_diacritized.txt"),
        ("data/english/quran_en_sahih.txt", "data/english_sahih.txt"),
        ("data/english/quran_en_yusufali.txt", "data/english_yusufali.txt"),
    ]
    for src, dst in pairs:
        txt = strip_header(pathlib.Path(src))
        pathlib.Path(dst).write_text(txt, encoding="utf-8")
        b = txt.encode("utf-8")
        d89 = sum(1 for x in b if x in (0xD8, 0xD9))
        print(
            f"{dst:28s} | bytes={len(b):8d} | chars={len(txt):7d} | "
            f"B/char={len(b)/len(txt):.2f} | 0xD8/D9={100*d89/len(b):5.2f}%"
        )

    def gen_sets(corpus_path: str, single_out: str, multi_out: str, seed: int = 42) -> None:
        txt = pathlib.Path(corpus_path).read_text(encoding="utf-8")
        rng = random.Random(seed)
        pats = []
        for m in (4, 8, 16, 32):
            seen = set()
            att = 0
            while len(seen) < 25 and att < 30000:
                att += 1
                i = rng.randint(0, len(txt) - m - 1)
                s = txt[i : i + m]
                if "\n" not in s and "\r" not in s and "|" not in s and len(s.strip()) == m:
                    seen.add(s)
            pats.extend(sorted(seen))
        pathlib.Path(single_out).write_text("\n".join(pats) + "\n", encoding="utf-8")

        words = [w.strip(PUNCT) for w in txt.split() if len(w.strip(PUNCT)) >= 3]
        top_words = [w for w, _ in Counter(words).most_common(1200)][:1000]
        pathlib.Path(multi_out).write_text("\n".join(top_words) + "\n", encoding="utf-8")
        print(f"  -> single={len(pats)} ({single_out}), multi={len(top_words)} ({multi_out})")

    gen_sets("data/quran_clean.txt", "data/pats_ar_clean.txt", "data/multi_ar_clean.txt", 42)
    gen_sets("data/quran_diacritized.txt", "data/pats_ar_diac.txt", "data/multi_ar_diac.txt", 42)
    gen_sets("data/english_sahih.txt", "data/pats_en_sahih.txt", "data/multi_en_sahih.txt", 42)


if __name__ == "__main__":
    main()
