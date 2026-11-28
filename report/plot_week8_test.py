"""Script tổng hợp kết quả Test Tuần 8 (từ tệp results/K01_test.csv đã chạy 1 lần duy nhất),
đối chiếu Validation vs Test, phân tích theo nhóm hỗ trợ phim & kích thước hỗ trợ cây phân loại,
và sinh biểu đồ phục vụ báo cáo Tuần 8.

Tuyệt đối KHÔNG chạy lại đánh giá trên tập Test. Chỉ đọc các tệp CSV kết quả đã lưu:
- results/K01_test.csv
- results/K01_validation.csv
- results/K01_node_support.csv
- results/K01_tree_coverage.csv

Sinh các tệp:
- results/K01/test_results.csv
- results/K01/test_by_group.csv
- results/K01/test_summary.csv
- results/K01/val_vs_test_summary.csv
- results/K01/node_support_analysis.csv
- results/K01/test_run_manifest.json
- report/figures/week8_test_comparison.png
- report/figures/week8_val_vs_test.png
- report/figures/week8_node_support.png
"""

import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TEST_CSV = ROOT / "results" / "K01_test.csv"
VAL_CSV = ROOT / "results" / "K01_validation.csv"
SUPPORT_CSV = ROOT / "results" / "K01_node_support.csv"
COVERAGE_CSV = ROOT / "results" / "K01_tree_coverage.csv"
OUT_DIR = ROOT / "results" / "K01"
FIG_DIR = ROOT / "report" / "figures"


def read_csv_rows(path):
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv_rows(path, fieldnames, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def sha256_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def summarize_split(rows):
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
    return summary_rows


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    test_rows = read_csv_rows(TEST_CSV)
    val_rows = read_csv_rows(VAL_CSV)
    support_rows = read_csv_rows(SUPPORT_CSV)
    coverage_rows = read_csv_rows(COVERAGE_CSV)

    # 1. test_results.csv (overall cho từng seed 42, 0, 1 và method CF, leaf, mix)
    overall_test = [r for r in test_rows if r["group"] == "overall"]
    test_results = []
    for r in overall_test:
        test_results.append({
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
    write_csv_rows(
        OUT_DIR / "test_results.csv",
        ["seed", "method", "g", "users", "targets", "recall@10", "ndcg@10", "recall@20", "ndcg@20", "precision@10", "precision@20"],
        test_results,
    )

    # 2. test_by_group.csv
    by_group_rows = []
    for r in test_rows:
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
    write_csv_rows(
        OUT_DIR / "test_by_group.csv",
        ["seed", "method", "g", "group", "label", "users", "targets", "items", "exploratory",
         "recall@10", "ndcg@10", "recall@20", "ndcg@20", "precision@10", "precision@20"],
        by_group_rows,
    )

    # 3. test_summary.csv
    metrics = ["recall@10", "ndcg@10", "recall@20", "ndcg@20", "precision@10", "precision@20"]
    test_summary = summarize_split(test_rows)
    val_summary = summarize_split(val_rows)
    summary_fields = ["group", "label", "method", "g", "num_seeds", "users", "targets", "items", "exploratory"]
    for met in metrics:
        summary_fields.extend([f"{met}_mean", f"{met}_std"])
    write_csv_rows(OUT_DIR / "test_summary.csv", summary_fields, test_summary)

    # 4. val_vs_test_summary.csv
    val_vs_test = []
    for v, t in zip(val_summary, test_summary):
        assert v["group"] == t["group"] and v["method"] == t["method"]
        val_vs_test.append({
            "group": t["group"],
            "label": t["label"],
            "method": t["method"],
            "g": t["g"],
            "val_users": v["users"],
            "val_targets": v["targets"],
            "test_users": t["users"],
            "test_targets": t["targets"],
            "val_recall@10_mean": v["recall@10_mean"],
            "val_recall@10_std": v["recall@10_std"],
            "test_recall@10_mean": t["recall@10_mean"],
            "test_recall@10_std": t["recall@10_std"],
            "val_ndcg@10_mean": v["ndcg@10_mean"],
            "val_ndcg@10_std": v["ndcg@10_std"],
            "test_ndcg@10_mean": t["ndcg@10_mean"],
            "test_ndcg@10_std": t["ndcg@10_std"],
            "val_recall@20_mean": v["recall@20_mean"],
            "val_recall@20_std": v["recall@20_std"],
            "test_recall@20_mean": t["recall@20_mean"],
            "test_recall@20_std": t["recall@20_std"],
            "val_ndcg@20_mean": v["ndcg@20_mean"],
            "val_ndcg@20_std": v["ndcg@20_std"],
            "test_ndcg@20_mean": t["ndcg@20_mean"],
            "test_ndcg@20_std": t["ndcg@20_std"],
        })
    write_csv_rows(
        OUT_DIR / "val_vs_test_summary.csv",
        list(val_vs_test[0].keys()),
        val_vs_test,
    )

    # 5. Phân tích kích thước hỗ trợ của các node lá so với node cha cha tương ứng
    parent_support_map = {
        r["node"]: int(r["train_items"])
        for r in support_rows if r["level"] == "parent"
    }
    node_analysis = []
    for r in support_rows:
        if r["level"] == "leaf":
            leaf_cnt = int(r["train_items"])
            p_name = r["parent"]
            p_cnt = parent_support_map[p_name]
            if leaf_cnt < 30:
                tier = "Nhỏ (<30 phim)"
            elif leaf_cnt <= 100:
                tier = "Trung bình (30–100 phim)"
            else:
                tier = "Lớn (>100 phim)"
            node_analysis.append({
                "leaf_node": r["node"],
                "leaf_train_items": leaf_cnt,
                "support_tier": tier,
                "parent_node": p_name,
                "parent_train_items": p_cnt,
                "support_expansion_ratio": round(p_cnt / max(1, leaf_cnt), 2),
            })
    node_analysis.sort(key=lambda x: x["leaf_train_items"])
    write_csv_rows(
        OUT_DIR / "node_support_analysis.csv",
        ["leaf_node", "leaf_train_items", "support_tier", "parent_node", "parent_train_items", "support_expansion_ratio"],
        node_analysis,
    )

    # 6. Lưu manifest & thông tin cấu hình của lần chạy Test duy nhất
    manifest = {
        "experiment": "K01",
        "option_locked": "Option A (methods = ['CF', 'leaf', 'mix'])",
        "single_test_run_completed": True,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "command": "python -m tools.experiments.run_K01",
        "config_file": "configure/K01.txt",
        "config_sha256": sha256_file(ROOT / "configure" / "K01.txt"),
        "tree_file": "metadata/convention_tree.json",
        "tree_sha256": sha256_file(ROOT / "metadata" / "convention_tree.json"),
        "seeds": [42, 0, 1],
        "methods": ["CF", "leaf", "mix"],
        "mix_g": 0.5,
        "tiebreak_seed": 12345,
        "checkpoints": {
            "42": {
                "path": "log/BPRMF/ml-100k/base/seed42/best_validation_model.pt",
                "sha256": sha256_file(ROOT / "log" / "BPRMF" / "ml-100k" / "base" / "seed42" / "best_validation_model.pt"),
            },
            "0": {
                "path": "log/BPRMF/ml-100k/base/seed0/best_validation_model.pt",
                "sha256": sha256_file(ROOT / "log" / "BPRMF" / "ml-100k" / "base" / "seed0" / "best_validation_model.pt"),
            },
            "1": {
                "path": "log/BPRMF/ml-100k/base/seed1/best_validation_model.pt",
                "sha256": sha256_file(ROOT / "log" / "BPRMF" / "ml-100k" / "base" / "seed1" / "best_validation_model.pt"),
            },
        },
        "outputs": {
            "K01_test.csv": {"rows": len(test_rows), "sha256": sha256_file(TEST_CSV)},
            "K01_validation.csv": {"rows": len(val_rows), "sha256": sha256_file(VAL_CSV)},
            "K01_tree_coverage.csv": {"rows": len(coverage_rows), "sha256": sha256_file(COVERAGE_CSV)},
            "K01_node_support.csv": {"rows": len(support_rows), "sha256": sha256_file(SUPPORT_CSV)},
        },
    }
    (OUT_DIR / "test_run_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    # 7. Vẽ biểu đồ 1: Kết quả Test Overall và Long-tail/Very-few
    methods = ["CF", "leaf", "mix"]
    method_labels = ["CF (g=1.0)", "Leaf (g=0.5)", "Mix (g=0.5)"]
    x = np.arange(len(methods))
    width = 0.35

    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.2), dpi=150)

    # Panel A: Test Overall Recall@10 & NDCG@10
    ax = axes[0]
    r10_m = [next(s["recall@10_mean"] for s in test_summary if s["group"] == "overall" and s["method"] == m) for m in methods]
    r10_s = [next(s["recall@10_std"] for s in test_summary if s["group"] == "overall" and s["method"] == m) for m in methods]
    n10_m = [next(s["ndcg@10_mean"] for s in test_summary if s["group"] == "overall" and s["method"] == m) for m in methods]
    n10_s = [next(s["ndcg@10_std"] for s in test_summary if s["group"] == "overall" and s["method"] == m) for m in methods]

    b1 = ax.bar(x - width / 2, r10_m, width, yerr=r10_s, capsize=4, label="Recall@10", color="#1f77b4", alpha=0.9)
    b2 = ax.bar(x + width / 2, n10_m, width, yerr=n10_s, capsize=4, label="NDCG@10", color="#ff7f0e", alpha=0.9)
    ax.set_title("Test Overall: Recall@10 & NDCG@10 (Mean ± SD, 3 seeds)", fontsize=11, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(method_labels)
    ax.set_ylim(0, 0.31)
    ax.set_ylabel("Giá trị chỉ số")
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    ax.legend()
    for b in list(b1) + list(b2):
        ax.annotate(f"{b.get_height():.4f}", (b.get_x() + b.get_width() / 2, b.get_height()),
                    ha="center", va="bottom", fontsize=8, xytext=(0, 4), textcoords="offset points")

    # Panel B: Test Long-tail (1-10) & Very-few (1-5) Recall@20
    ax2 = axes[1]
    vf_r20_m = [next(s["recall@20_mean"] for s in test_summary if s["group"] == "very_few_1_5" and s["method"] == m) for m in methods]
    vf_r20_s = [next(s["recall@20_std"] for s in test_summary if s["group"] == "very_few_1_5" and s["method"] == m) for m in methods]
    lt_r20_m = [next(s["recall@20_mean"] for s in test_summary if s["group"] == "long_tail_1_10" and s["method"] == m) for m in methods]
    lt_r20_s = [next(s["recall@20_std"] for s in test_summary if s["group"] == "long_tail_1_10" and s["method"] == m) for m in methods]

    b3 = ax2.bar(x - width / 2, vf_r20_m, width, yerr=vf_r20_s, capsize=4, label="Recall@20 (very_few_1_5)", color="#2ca02c", alpha=0.9)
    b4 = ax2.bar(x + width / 2, lt_r20_m, width, yerr=lt_r20_s, capsize=4, label="Recall@20 (long_tail_1_10)", color="#9467bd", alpha=0.9)
    ax2.set_title("Test Nhóm Phim Thưa (Very-Few & Long-Tail): Recall@20", fontsize=11, fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(method_labels)
    ax2.set_ylim(0, 0.022)
    ax2.set_ylabel("Giá trị chỉ số")
    ax2.grid(axis="y", linestyle="--", alpha=0.5)
    ax2.legend()
    for b in list(b3) + list(b4):
        ax2.annotate(f"{b.get_height():.4f}", (b.get_x() + b.get_width() / 2, b.get_height()),
                     ha="center", va="bottom", fontsize=8, xytext=(0, 4), textcoords="offset points")

    plt.tight_layout()
    plt.savefig(FIG_DIR / "week8_test_comparison.png")
    plt.close(fig)

    # 8. Vẽ biểu đồ 2: Đối chiếu Validation vs Test (Recall@10 và NDCG@10 Overall)
    fig2, axes2 = plt.subplots(1, 2, figsize=(12.5, 5.0), dpi=150)
    val_r10 = [next(s["recall@10_mean"] for s in val_summary if s["group"] == "overall" and s["method"] == m) for m in methods]
    val_r10_s = [next(s["recall@10_std"] for s in val_summary if s["group"] == "overall" and s["method"] == m) for m in methods]
    val_n10 = [next(s["ndcg@10_mean"] for s in val_summary if s["group"] == "overall" and s["method"] == m) for m in methods]
    val_n10_s = [next(s["ndcg@10_std"] for s in val_summary if s["group"] == "overall" and s["method"] == m) for m in methods]

    ax = axes2[0]
    bv1 = ax.bar(x - width / 2, val_r10, width, yerr=val_r10_s, capsize=4, label="Validation Recall@10", color="#6baed6")
    bt1 = ax.bar(x + width / 2, r10_m, width, yerr=r10_s, capsize=4, label="Test Recall@10", color="#08519c")
    ax.set_title("Đối chiếu Validation vs Test: Recall@10 (Overall)", fontsize=11, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(method_labels)
    ax.set_ylim(0, 0.27)
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    ax.legend()
    for b in list(bv1) + list(bt1):
        ax.annotate(f"{b.get_height():.4f}", (b.get_x() + b.get_width() / 2, b.get_height()),
                    ha="center", va="bottom", fontsize=8, xytext=(0, 4), textcoords="offset points")

    ax2 = axes2[1]
    bv2 = ax2.bar(x - width / 2, val_n10, width, yerr=val_n10_s, capsize=4, label="Validation NDCG@10", color="#fdae6b")
    bt2 = ax2.bar(x + width / 2, n10_m, width, yerr=n10_s, capsize=4, label="Test NDCG@10", color="#d94801")
    ax2.set_title("Đối chiếu Validation vs Test: NDCG@10 (Overall)", fontsize=11, fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(method_labels)
    ax2.set_ylim(0, 0.31)
    ax2.grid(axis="y", linestyle="--", alpha=0.5)
    ax2.legend()
    for b in list(bv2) + list(bt2):
        ax2.annotate(f"{b.get_height():.4f}", (b.get_x() + b.get_width() / 2, b.get_height()),
                     ha="center", va="bottom", fontsize=8, xytext=(0, 4), textcoords="offset points")

    plt.tight_layout()
    plt.savefig(FIG_DIR / "week8_val_vs_test.png")
    plt.close(fig2)

    # 9. Vẽ biểu đồ 3: Phân bố kích thước hỗ trợ của 18 nhãn lá và 5 nhóm cha
    fig3, axes3 = plt.subplots(1, 2, figsize=(13, 5.2), dpi=150)
    leaf_names = [r["leaf_node"] for r in node_analysis]
    leaf_cnts = [r["leaf_train_items"] for r in node_analysis]
    y_pos = np.arange(len(leaf_names))
    axes3[0].barh(y_pos, leaf_cnts, color="#3182bd", alpha=0.88)
    axes3[0].set_yticks(y_pos)
    axes3[0].set_yticklabels(leaf_names, fontsize=8.5)
    axes3[0].set_xlabel("Số phim Train hỗ trợ")
    axes3[0].set_title("Kích thước hỗ trợ của 18 nhãn lá (Level 1)", fontsize=11, fontweight="bold")
    axes3[0].grid(axis="x", linestyle="--", alpha=0.5)

    p_rows = sorted([r for r in support_rows if r["level"] == "parent"], key=lambda r: int(r["train_items"]))
    p_names = [r["node"] for r in p_rows]
    p_cnts = [int(r["train_items"]) for r in p_rows]
    y_p = np.arange(len(p_names))
    axes3[1].barh(y_p, p_cnts, color="#e6550d", alpha=0.88)
    axes3[1].set_yticks(y_p)
    axes3[1].set_yticklabels(p_names, fontsize=9)
    axes3[1].set_xlabel("Số phim Train phân biệt hỗ trợ")
    axes3[1].set_title("Kích thước hỗ trợ của 5 node cha (Level 2)", fontsize=11, fontweight="bold")
    axes3[1].grid(axis="x", linestyle="--", alpha=0.5)

    plt.tight_layout()
    plt.savefig(FIG_DIR / "week8_node_support.png")
    plt.close(fig3)

    print("=== TỔNG HỢP KẾT QUẢ TEST (MEAN ± SD TRÊN 3 SEED) ===")
    for s in test_summary:
        print(f"[{s['group']:14s} | {s['method']:4s}] "
              f"R@10={s['recall@10_mean']:.6f}±{s['recall@10_std']:.6f} | "
              f"N@10={s['ndcg@10_mean']:.6f}±{s['ndcg@10_std']:.6f} | "
              f"R@20={s['recall@20_mean']:.6f}±{s['recall@20_std']:.6f} | "
              f"N@20={s['ndcg@20_mean']:.6f}±{s['ndcg@20_std']:.6f}")


if __name__ == "__main__":
    main()

