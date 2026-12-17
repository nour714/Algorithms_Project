"""Member 5: Statistical Analysis, Wilcoxon Signed-Rank Tests, and Publication-Quality Figures."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import wilcoxon

plt.rcParams.update({
    "figure.dpi": 200,
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "axes.grid": True,
    "grid.alpha": 0.3,
})


def analyze(csv_path: Path, out_dir: Path) -> None:
    df = pd.read_csv(csv_path)
    fig_dir = out_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    # 1. Decode overhead summary
    dec = df[df["mode"] == "decode"]
    if not dec.empty:
        dec_sum = dec.groupby("corpus", as_index=False).agg(
            text_MB=("text_bytes", lambda s: round(s.iloc[0] / (1024 * 1024), 2)),
            decode_med_ms=("time_us", lambda s: round(s.median() / 1000.0, 2)),
            decode_MB_s=("throughput_mb_s", lambda s: round(s.median(), 1)),
            utf32_MB=("memory_bytes", lambda s: round(s.iloc[0] / (1024 * 1024), 2)),
        )
        print("\n=== UTF-8 -> UTF-32 Decoding Overhead ===")
        print(dec_sum.to_string(index=False))
        dec_sum.to_csv(out_dir / "decode_summary.csv", index=False)

    # 2. Single-pattern per-pattern median across repetitions
    single = df[df["mode"] == "single"]
    per_pat = single.groupby(
        ["corpus", "lang", "diacritics", "algorithm", "pattern_id", "pat_chars"], as_index=False
    ).agg(
        time_us=("time_us", "median"),
        throughput_mb_s=("throughput_mb_s", "median"),
        comparisons=("comparisons", "median"),
        avg_shift=("avg_shift", "median"),
        memory_bytes=("memory_bytes", "first"),
    )

    rows = []
    for (corpus, lang, diac, alg), grp in per_pat.groupby(["corpus", "lang", "diacritics", "algorithm"]):
        q25, med, q75 = np.percentile(grp["throughput_mb_s"], [25, 50, 75])
        rows.append({
            "corpus": corpus,
            "lang": lang,
            "diacritics": diac,
            "algorithm": alg,
            "median_MB_s": round(med, 1),
            "iqr_MB_s": round(q75 - q25, 1),
            "median_time_ms": round(grp["time_us"].median() / 1000.0, 3),
            "median_avg_shift": round(grp["avg_shift"].median(), 2),
        })
    summary = pd.DataFrame(rows).sort_values(["corpus", "median_MB_s"], ascending=[True, False])
    print("\n=== Single-Pattern Ranking (Median Throughput MB/s & IQR) ===")
    print(summary.to_string(index=False))
    summary.to_csv(out_dir / "summary_single.csv", index=False)

    # 3. Wilcoxon signed-rank tests
    wilc_rows = []
    print("\n=== Paired Wilcoxon Signed-Rank Tests ===")
    for (corpus, diac), gdf in per_pat.groupby(["corpus", "diacritics"]):
        pairs = [
            ("BMH_Bytes", "BMH_CodePoints"),
            ("KMP_Bytes", "KMP_CodePoints"),
            ("KMP_Bytes", "BMH_Bytes"),
            ("STL_find", "BMH_Bytes"),
            ("Naive_Bytes", "KMP_Bytes"),
        ]
        for a_name, b_name in pairs:
            ga = gdf[gdf["algorithm"] == a_name].sort_values("pattern_id")
            gb = gdf[gdf["algorithm"] == b_name].sort_values("pattern_id")
            common = set(ga["pattern_id"]).intersection(set(gb["pattern_id"]))
            if len(common) < 5:
                continue
            ga = ga[ga["pattern_id"].isin(common)].sort_values("pattern_id")
            gb = gb[gb["pattern_id"].isin(common)].sort_values("pattern_id")
            a = ga["time_us"].values
            b = gb["time_us"].values
            ratio = np.median(a) / np.median(b) if np.median(b) > 0 else float("inf")
            stat, pval = wilcoxon(a, b)
            wilc_rows.append({
                "corpus": corpus, "pair": f"{a_name} vs {b_name}",
                "n_patterns": len(common), "speedup_b_over_a": round(ratio, 3),
                "W_stat": round(float(stat), 1), "p_value": f"{pval:.3e}",
                "significant_0.05": pval < 0.05,
            })
            print(f"  [{corpus:18s}] {a_name:14s} vs {b_name:14s} | speedup={ratio:5.2f}x | p={pval:.3e}")
    pd.DataFrame(wilc_rows).to_csv(out_dir / "wilcoxon_tests.csv", index=False)

    # 4. Figure 1: Throughput comparison across main corpora
    algs_order = ["STL_find", "STL_BMH", "BMH_Bytes", "BMH_CodePoints", "KMP_Bytes", "KMP_CodePoints", "Naive_Bytes"]
    main_corpora = [c for c in ["quran_clean", "quran_diacritized", "english_sahih"] if c in summary["corpus"].values]
    if main_corpora:
        fig, ax = plt.subplots(figsize=(9, 4.5))
        x = np.arange(len(algs_order))
        w = 0.26
        for idx, corp in enumerate(main_corpora):
            sub = summary[summary["corpus"] == corp].set_index("algorithm")
            vals = [sub.loc[a, "median_MB_s"] if a in sub.index else 0 for a in algs_order]
            errs = [sub.loc[a, "iqr_MB_s"] / 2.0 if a in sub.index else 0 for a in algs_order]
            ax.bar(x + (idx - (len(main_corpora) - 1) / 2) * w, vals, w, yerr=errs, capsize=3, label=corp)
        ax.set_xticks(x)
        ax.set_xticklabels(algs_order, rotation=20, ha="right")
        ax.set_ylabel("Median Throughput (MB/s)")
        ax.set_title("Single-Pattern Throughput: Arabic UTF-8 vs. English ASCII (error bars = IQR/2)")
        ax.legend()
        fig.tight_layout()
        fig.savefig(fig_dir / "fig1_throughput_ranking.png")
        plt.close(fig)

    # 5. Figure 2: Pattern-length effect on BMH & KMP (Bytes vs CodePoints) on quran_clean vs english_sahih
    len_corpora = [c for c in ["quran_clean", "english_sahih"] if c in per_pat["corpus"].values]
    if len_corpora:
        fig, axes = plt.subplots(1, len(len_corpora), figsize=(5 * len(len_corpora), 4), sharey=False)
        if len(len_corpora) == 1:
            axes = [axes]
        for ax, corp in zip(axes, len_corpora):
            sub = per_pat[per_pat["corpus"] == corp]
            for alg in ["STL_find", "BMH_Bytes", "BMH_CodePoints", "KMP_Bytes", "KMP_CodePoints"]:
                g = sub[sub["algorithm"] == alg].groupby("pat_chars")["throughput_mb_s"].median()
                if not g.empty:
                    ax.plot(g.index, g.values, marker="o", label=alg)
            ax.set_xlabel("Pattern Length (code points)")
            ax.set_ylabel("Median Throughput (MB/s)")
            ax.set_title(f"Pattern Length Effect — {corp}")
            ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(fig_dir / "fig2_pattern_length.png")
        plt.close(fig)

    # 6. Figure 3: BMH Average Shift Length (Bytes vs CodePoints)
    bmh_sub = per_pat[per_pat["algorithm"].isin(["BMH_Bytes", "BMH_CodePoints"])]
    if not bmh_sub.empty and main_corpora:
        fig, ax = plt.subplots(figsize=(7, 4))
        x = np.arange(len(main_corpora))
        w = 0.35
        b_vals = [bmh_sub[(bmh_sub["corpus"] == c) & (bmh_sub["algorithm"] == "BMH_Bytes")]["avg_shift"].median() for c in main_corpora]
        cp_vals = [bmh_sub[(bmh_sub["corpus"] == c) & (bmh_sub["algorithm"] == "BMH_CodePoints")]["avg_shift"].median() for c in main_corpora]
        ax.bar(x - w / 2, b_vals, w, label="BMH Bytes (avg bytes/shift)")
        ax.bar(x + w / 2, cp_vals, w, label="BMH CodePoints (avg chars/shift)")
        ax.set_xticks(x)
        ax.set_xticklabels(main_corpora)
        ax.set_ylabel("Median Average Shift Step")
        ax.set_title("BMH Bad-Character Shift Length: Impact of Arabic UTF-8 0xD8/0xD9 Skew")
        ax.legend()
        fig.tight_layout()
        fig.savefig(fig_dir / "fig3_bmh_shift.png")
        plt.close(fig)

    # 7. Multi-pattern Aho-Corasick summary & plot
    multi = df[df["mode"] == "multi"]
    if not multi.empty:
        msum = multi.groupby(["corpus", "algorithm", "pat_chars"], as_index=False).agg(
            median_MB_s=("throughput_mb_s", "median"),
            memory_KB=("memory_bytes", lambda s: round(s.iloc[0] / 1024.0, 1)),
            matches=("matches", "first"),
        )
        print("\n=== Multi-Pattern Aho-Corasick (Throughput & Memory vs k) ===")
        print(msum.to_string(index=False))
        msum.to_csv(out_dir / "summary_multi.csv", index=False)

        for corp in [c for c in ["quran_clean", "english_sahih"] if c in msum["corpus"].values]:
            sub = msum[msum["corpus"] == corp]
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 3.8))
            for alg in ["AC_Bytes", "AC_CodePoints"]:
                g = sub[sub["algorithm"] == alg].sort_values("pat_chars")
                if not g.empty:
                    ax1.plot(g["pat_chars"], g["median_MB_s"], marker="o", label=alg)
                    ax2.plot(g["pat_chars"], g["memory_KB"] / 1024.0, marker="s", label=alg)
            ax1.set_xscale("log"); ax1.set_xlabel("Number of Patterns (k)"); ax1.set_ylabel("Throughput (MB/s)")
            ax1.set_title(f"Aho-Corasick Speed ({corp})"); ax1.legend()
            ax2.set_xscale("log"); ax2.set_xlabel("Number of Patterns (k)"); ax2.set_ylabel("Automaton Memory (MB)")
            ax2.set_title(f"Aho-Corasick Memory ({corp})"); ax2.legend()
            fig.tight_layout()
            fig.savefig(fig_dir / f"fig4_ac_{corp}.png")
            plt.close(fig)

    # 8. Scaling log-log plot
    scal = df[df["mode"] == "scaling"]
    if not scal.empty:
        ssum = scal.groupby(["corpus", "algorithm", "text_bytes"], as_index=False).agg(
            median_ms=("time_us", lambda s: s.median() / 1000.0)
        )
        ssum.to_csv(out_dir / "summary_scaling.csv", index=False)
        for corp in ssum["corpus"].unique():
            sub = ssum[ssum["corpus"] == corp]
            fig, ax = plt.subplots(figsize=(6.5, 4.2))
            for alg in sub["algorithm"].unique():
                g = sub[sub["algorithm"] == alg].sort_values("text_bytes")
                ax.loglog(g["text_bytes"] / (1024 * 1024), g["median_ms"], marker="o", label=alg)
            # Reference linear O(n) slope line
            xs = np.sort(sub["text_bytes"].unique()) / (1024 * 1024)
            kmp_g = sub[sub["algorithm"] == "KMP_Bytes"].sort_values("text_bytes")
            if not kmp_g.empty:
                c_ref = kmp_g["median_ms"].iloc[0] / (kmp_g["text_bytes"].iloc[0] / (1024 * 1024))
                ax.loglog(xs, c_ref * xs, "--", color="gray", label="O(n) reference slope")
            ax.set_xlabel("Text Size (MB, log scale)")
            ax.set_ylabel("Median Search Time (ms, log scale)")
            ax.set_title(f"Log-Log Scaling vs. O(n) — {corp}")
            ax.legend(fontsize=8)
            fig.tight_layout()
            fig.savefig(fig_dir / f"fig5_scaling_{corp}.png")
            plt.close(fig)

    print(f"\n[Analyze] Saved tables to {out_dir} and figures to {fig_dir}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", type=Path)
    parser.add_argument("--out", type=Path, default=Path("results"))
    args = parser.parse_args()
    analyze(args.csv, args.out)


if __name__ == "__main__":
    main()
