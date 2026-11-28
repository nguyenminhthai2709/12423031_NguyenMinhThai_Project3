"""Script tổng hợp bảng kết quả Validation Tuần 6 (Mốc 2) và vẽ biểu đồ so sánh từ results/K01_validation.csv.

Sinh các tệp:
- results/K01/validation_results.csv (Bảng kết quả overall theo từng seed và phương pháp)
- results/K01/validation_summary.csv (Trung bình và độ lệch chuẩn trên 3 seed cho từng phương pháp & từng nhóm)
- results/K01/validation_by_group.csv (Bảng chi tiết theo nhóm hỗ trợ phim trên cả 3 seed)
- report/figures/week6_validation_comparison.png (Biểu đồ so sánh Recall@10, NDCG@10 trên Validation)
"""

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
VAL_CSV = ROOT / "results" / "K01_validation.csv"
OUT_DIR = ROOT / "results" / "K01"
FIG_DIR = ROOT / "report" / "figures"


def load_validation_rows():
    with VAL_CSV.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, fieldnames, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main():
    rows = load_validation_rows()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    # 1. validation_results.csv (overall cho từng seed 42, 0, 1 và method CF, leaf, mix)
    overall_rows = [r for r in rows if r["group"] == "overall"]
    val_results = []
    for r in overall_rows:
        val_results.append({
            "seed": int(r["seed"]),
            "method": r["method"],
            "g": float(r["g"]),
            "users": int(r["users"]),
            "targets": int(r["targets"]),
            "recall@10": float(r["recall@10"]),
            "ndcg@10": float(r["ndcg@10"]),
            "recall@20": float(r["recall@20"]),
            "ndcg@20": float(r["ndcg@20"]),
            "precision@10": float(r["precision@10"]),
            "precision@20": float(r["precision@20"]),
        })
    write_csv(
        OUT_DIR / "validation_results.csv",
        ["seed", "method", "g", "users", "targets", "recall@10", "ndcg@10", "recall@20", "ndcg@20", "precision@10", "precision@20"],
        val_results,
    )

    # 2. validation_by_group.csv (toàn bộ 36 dòng của K01_validation.csv với các cột chuẩn hóa)
    by_group_rows = []
    for r in rows:
        by_group_rows.append({
            "seed": int(r["seed"]),
            "method": r["method"],
            "g": float(r["g"]),
            "group": r["group"],
            "label": r["label"],
            "users": int(r["users"]),
            "targets": int(r["targets"]),
            "items": int(r["items"]),
            "exploratory": int(r["exploratory"]),
            "recall@10": float(r["recall@10"]),
            "ndcg@10": float(r["ndcg@10"]),
            "recall@20": float(r["recall@20"]),
            "ndcg@20": float(r["ndcg@20"]),
            "precision@10": float(r["precision@10"]),
            "precision@20": float(r["precision@20"]),
        })
    write_csv(
        OUT_DIR / "validation_by_group.csv",
        ["seed", "method", "g", "group", "label", "users", "targets", "items", "exploratory",
         "recall@10", "ndcg@10", "recall@20", "ndcg@20", "precision@10", "precision@20"],
        by_group_rows,
    )

    # 3. validation_summary.csv (Mean & Std ddof=1 trên 3 seed cho mỗi (group, method))
    groups = ["overall", "very_few_1_5", "long_tail_1_10", "warm_gt10"]
    methods = ["CF", "leaf", "mix"]
    metrics = ["recall@10", "ndcg@10", "recall@20", "ndcg@20", "precision@10", "precision@20"]
    summary_rows = []
    for grp in groups:
        for m in methods:
            sub = [r for r in rows if r["group"] == grp and r["method"] == m]
            item = {
                "group": grp,
                "label": sub[0]["label"],
                "method": m,
                "g": float(sub[0]["g"]),
                "num_seeds": len(sub),
                "users": int(sub[0]["users"]),
                "targets": int(sub[0]["targets"]),
                "items": int(sub[0]["items"]),
                "exploratory": int(sub[0]["exploratory"]),
            }
            for met in metrics:
                vals = np.array([float(x[met]) for x in sub], dtype=np.float64)
                item[f"{met}_mean"] = float(np.mean(vals))
                item[f"{met}_std"] = float(np.std(vals, ddof=1))
            summary_rows.append(item)

    summary_fields = ["group", "label", "method", "g", "num_seeds", "users", "targets", "items", "exploratory"]
    for met in metrics:
        summary_fields.extend([f"{met}_mean", f"{met}_std"])
    write_csv(OUT_DIR / "validation_summary.csv", summary_fields, summary_rows)

    # 4. Vẽ biểu đồ so sánh Validation
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), dpi=150)
    method_labels = ["CF (g=1.0)", "Leaf (g=0.5)", "Mix (g=0.5)"]
    colors = ["#2b5c8f", "#d95f02", "#2ca02c"]

    # Panel A: Overall Recall@10 & NDCG@10
    ax = axes[0]
    x = np.arange(len(methods))
    width = 0.35
    r10_means = [next(s["recall@10_mean"] for s in summary_rows if s["group"] == "overall" and s["method"] == m) for m in methods]
    r10_stds = [next(s["recall@10_std"] for s in summary_rows if s["group"] == "overall" and s["method"] == m) for m in methods]
    n10_means = [next(s["ndcg@10_mean"] for s in summary_rows if s["group"] == "overall" and s["method"] == m) for m in methods]
    n10_stds = [next(s["ndcg@10_std"] for s in summary_rows if s["group"] == "overall" and s["method"] == m) for m in methods]

    bars1 = ax.bar(x - width / 2, r10_means, width, yerr=r10_stds, capsize=4, label="Recall@10", color="#3182bd", alpha=0.9)
    bars2 = ax.bar(x + width / 2, n10_means, width, yerr=n10_stds, capsize=4, label="NDCG@10", color="#e6550d", alpha=0.9)
    ax.set_title("Validation Overall: Recall@10 & NDCG@10 (Mean ± SD, 3 seeds)", fontsize=11, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(method_labels)
    ax.set_ylim(0, 0.23)
    ax.set_ylabel("Giá trị chỉ số")
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    ax.legend()
    for b in bars1:
        ax.annotate(f"{b.get_height():.4f}", (b.get_x() + b.get_width() / 2, b.get_height()),
                    ha="center", va="bottom", fontsize=8, xytext=(0, 4), textcoords="offset points")
    for b in bars2:
        ax.annotate(f"{b.get_height():.4f}", (b.get_x() + b.get_width() / 2, b.get_height()),
                    ha="center", va="bottom", fontsize=8, xytext=(0, 4), textcoords="offset points")

    # Panel B: Long-tail (1-10) Recall@10 & Recall@20
    ax2 = axes[1]
    lt_r10_means = [next(s["recall@10_mean"] for s in summary_rows if s["group"] == "long_tail_1_10" and s["method"] == m) for m in methods]
    lt_r10_stds = [next(s["recall@10_std"] for s in summary_rows if s["group"] == "long_tail_1_10" and s["method"] == m) for m in methods]
    lt_r20_means = [next(s["recall@20_mean"] for s in summary_rows if s["group"] == "long_tail_1_10" and s["method"] == m) for m in methods]
    lt_r20_stds = [next(s["recall@20_std"] for s in summary_rows if s["group"] == "long_tail_1_10" and s["method"] == m) for m in methods]

    bars3 = ax2.bar(x - width / 2, lt_r10_means, width, yerr=lt_r10_stds, capsize=4, label="Recall@10 (long_tail_1_10)", color="#31a354", alpha=0.9)
    bars4 = ax2.bar(x + width / 2, lt_r20_means, width, yerr=lt_r20_stds, capsize=4, label="Recall@20 (long_tail_1_10)", color="#756bb1", alpha=0.9)
    ax2.set_title("Validation Long-Tail (1–10): Recall@10 & Recall@20", fontsize=11, fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(method_labels)
    ax2.set_ylim(0, 0.028)
    ax2.set_ylabel("Giá trị chỉ số")
    ax2.grid(axis="y", linestyle="--", alpha=0.5)
    ax2.legend()
    for b in bars3:
        ax2.annotate(f"{b.get_height():.4f}", (b.get_x() + b.get_width() / 2, b.get_height()),
                     ha="center", va="bottom", fontsize=8, xytext=(0, 4), textcoords="offset points")
    for b in bars4:
        ax2.annotate(f"{b.get_height():.4f}", (b.get_x() + b.get_width() / 2, b.get_height()),
                     ha="center", va="bottom", fontsize=8, xytext=(0, 4), textcoords="offset points")

    plt.tight_layout()
    fig_path = FIG_DIR / "week6_validation_comparison.png"
    plt.savefig(fig_path)
    plt.close(fig)

    print("Đã xuất:", OUT_DIR / "validation_results.csv")
    print("Đã xuất:", OUT_DIR / "validation_by_group.csv")
    print("Đã xuất:", OUT_DIR / "validation_summary.csv")
    print("Đã xuất:", fig_path)
    for s in summary_rows:
        print(f"[{s['group']:14s} | {s['method']:4s}] "
              f"R@10={s['recall@10_mean']:.6f}±{s['recall@10_std']:.6f} | "
              f"N@10={s['ndcg@10_mean']:.6f}±{s['ndcg@10_std']:.6f} | "
              f"R@20={s['recall@20_mean']:.6f}±{s['recall@20_std']:.6f} | "
              f"N@20={s['ndcg@20_mean']:.6f}±{s['ndcg@20_std']:.6f}")


if __name__ == "__main__":
    main()

