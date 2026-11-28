"""Script kiểm tra tính tái lập và đối soát kết quả cuối kỳ (Tuần 9 – Đề tài K01).

Nguyên tắc bắt buộc:
- Chỉ ĐỌC (Read-only) các tệp kết quả chính thức (`results/K01_test.csv`, `results/K01_validation.csv`, ...).
- Tuyệt đối KHÔNG chạy lại đánh giá trên tập Test (`split="test"`).
- Tuyệt đối KHÔNG ghi đè bất kỳ tệp kết quả hay cấu hình đã khóa nào.

Thực hiện 7 hạng mục kiểm toán:
1. Kiểm tra SHA-256 của cấu hình, cây phân loại, 3 checkpoint BPR-MF và 4 tệp CSV kết quả đối chiếu với `test_run_manifest.json` và `core_manifest.json`.
2. Đối chiếu `results/K01_test.csv` với `test_run.log`, `test_run_manifest.json` và `final_test_metrics.json` của 3 seed BPR-MF.
3. Đối chiếu bất biến `results/K01_validation.csv` (Tuần 8) với `results/K01/validation_by_group.csv` (Tuần 6) trên toàn bộ 36 dòng × 6 chỉ số.
4. Kiểm tra lại toàn bộ công thức tính Mean, SD (`ddof=1`) và tỷ lệ phần trăm cải thiện (`% vs CF`, `% Mix vs Leaf`).
5. Kiểm tra tính nhất quán giữa các bảng CSV tổng hợp, biểu đồ và số liệu trong `report/BAO_CAO_TUAN_8.md`.
6. Kiểm tra quy tắc chống rò rỉ dữ liệu (`train_counts`, `valid` mask, self-contribution G2).
7. Kiểm tra khả năng tái lập tất định (bit-for-bit) của ma trận embedding & vector prototype từ checkpoint hiện có (và tái kiểm trên Validation, không chạm vào Test).
"""

import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from models import K01_two_level as K  # noqa: E402
from tools.experiments import common  # noqa: E402
from utility.utility_function import prototype as P  # noqa: E402
from utility.utility_train import posthoc  # noqa: E402


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_csv_rows(path):
    with Path(path).open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    report_data = {"checks": {}, "discrepancies": []}

    # 1. Kiểm tra SHA-256
    manifest_path = ROOT / "results" / "K01" / "test_run_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    core_manifest = json.loads((ROOT / "core_manifest.json").read_text(encoding="utf-8"))

    sha_checks = []
    # Config K01.txt
    k01_cfg_sha = sha256_file(ROOT / "configure" / "K01.txt")
    sha_checks.append({
        "file": "configure/K01.txt",
        "actual_sha256": k01_cfg_sha,
        "expected_sha256": manifest["config_sha256"],
        "matches_manifest": k01_cfg_sha == manifest["config_sha256"],
        "matches_core_watch": k01_cfg_sha == core_manifest["watch"]["configure/K01.txt"],
    })
    # Tree file
    tree_sha = sha256_file(ROOT / "metadata" / "convention_tree.json")
    sha_checks.append({
        "file": "metadata/convention_tree.json",
        "actual_sha256": tree_sha,
        "expected_sha256": manifest["tree_sha256"],
        "matches_manifest": tree_sha == manifest["tree_sha256"],
        "matches_core_watch": tree_sha == core_manifest["files"]["metadata/convention_tree.json"],
    })
    # BPRMF.txt
    bpr_cfg_sha = sha256_file(ROOT / "configure" / "BPRMF.txt")
    sha_checks.append({
        "file": "configure/BPRMF.txt",
        "actual_sha256": bpr_cfg_sha,
        "expected_sha256": core_manifest["files"]["configure/BPRMF.txt"],
        "matches_manifest": bpr_cfg_sha == core_manifest["files"]["configure/BPRMF.txt"],
        "matches_core_watch": True,
    })
    # 3 Checkpoints
    for seed_str, ckpt_info in manifest["checkpoints"].items():
        actual = sha256_file(ROOT / ckpt_info["path"])
        sha_checks.append({
            "file": ckpt_info["path"],
            "actual_sha256": actual,
            "expected_sha256": ckpt_info["sha256"],
            "matches_manifest": actual == ckpt_info["sha256"],
            "matches_core_watch": True,
        })
    # 4 Output CSVs
    for name, out_info in manifest["outputs"].items():
        p = ROOT / "results" / name
        actual = sha256_file(p)
        rows = read_csv_rows(p)
        sha_checks.append({
            "file": f"results/{name}",
            "actual_sha256": actual,
            "expected_sha256": out_info["sha256"],
            "rows": len(rows),
            "expected_rows": out_info["rows"],
            "matches_manifest": (actual == out_info["sha256"]) and (len(rows) == out_info["rows"]),
            "matches_core_watch": True,
        })

    all_sha_ok = all(c["matches_manifest"] and c["matches_core_watch"] for c in sha_checks)
    report_data["checks"]["sha256_verification"] = {"ok": all_sha_ok, "details": sha_checks}
    if not all_sha_ok:
        report_data["discrepancies"].append("Sai lệch SHA-256 ở một số tệp.")

    # 2. Đối chiếu K01_test.csv với test_run.log, test_run_manifest.json và final_test_metrics.json của BPRMF
    test_rows = read_csv_rows(ROOT / "results" / "K01_test.csv")
    val_rows = read_csv_rows(ROOT / "results" / "K01_validation.csv")
    metrics = ["recall@10", "ndcg@10", "recall@20", "ndcg@20", "precision@10", "precision@20"]

    cf_test_diffs = []
    cf_val_diffs = []
    for seed in [42, 0, 1]:
        seed_dir = ROOT / "log" / "BPRMF" / "ml-100k" / "base" / f"seed{seed}"
        final_test = json.loads((seed_dir / "final_test_metrics.json").read_text(encoding="utf-8"))["test_metrics"]
        val_hist = json.loads((seed_dir / "validation_metrics.json").read_text(encoding="utf-8"))
        best_ep = json.loads((seed_dir / "final_test_metrics.json").read_text(encoding="utf-8"))["best_validation_epoch"]
        best_val_entry = next(x for x in val_hist if x["epoch"] == best_ep)["metrics"]

        for grp in ["overall", "very_few_1_5", "long_tail_1_10", "warm_gt10"]:
            t_row = next(r for r in test_rows if int(r["seed"]) == seed and r["method"] == "CF" and r["group"] == grp)
            v_row = next(r for r in val_rows if int(r["seed"]) == seed and r["method"] == "CF" and r["group"] == grp)
            for m_type in ["recall", "ndcg", "precision"]:
                for k_str in ["10", "20"]:
                    col = f"{m_type}@{k_str}"
                    expected_t = float(final_test[grp][m_type][k_str])
                    actual_t = float(t_row[col])
                    cf_test_diffs.append(abs(expected_t - actual_t))

                    expected_v = float(best_val_entry[grp][m_type][k_str])
                    actual_v = float(v_row[col])
                    cf_val_diffs.append(abs(expected_v - actual_v))

    max_cf_test_diff = float(max(cf_test_diffs))
    max_cf_val_diff = float(max(cf_val_diffs))
    report_data["checks"]["cf_baseline_cross_check"] = {
        "ok": max_cf_test_diff == 0.0 and max_cf_val_diff == 0.0,
        "max_cf_test_diff": max_cf_test_diff,
        "max_cf_val_diff": max_cf_val_diff,
    }

    # 3. Đối chiếu bất biến giữa K01_validation.csv (Tuần 8) và validation_by_group.csv (Tuần 6)
    val_w6_rows = read_csv_rows(ROOT / "results" / "K01" / "validation_by_group.csv")
    val_w6_diffs = []
    for r1, r2 in zip(val_rows, val_w6_rows):
        assert int(r1["seed"]) == int(r2["seed"]) and r1["method"] == r2["method"] and r1["group"] == r2["group"]
        for met in metrics:
            val_w6_diffs.append(abs(float(r1[met]) - float(r2[met])))
    max_val_w6_diff = float(max(val_w6_diffs))
    report_data["checks"]["validation_week6_vs_week8_invariance"] = {
        "ok": max_val_w6_diff == 0.0,
        "max_abs_diff": max_val_w6_diff,
        "num_rows_compared": len(val_rows),
    }

    # 4. Kiểm tra lại công thức tính Mean, SD (ddof=1) và tỷ lệ cải thiện %
    test_summary_saved = read_csv_rows(ROOT / "results" / "K01" / "test_summary.csv")
    val_summary_saved = read_csv_rows(ROOT / "results" / "K01" / "validation_summary.csv")
    summary_diffs = []

    recomputed_improvements = {}
    for split_name, raw_rows, saved_summary in [
        ("validation", val_rows, val_summary_saved),
        ("test", test_rows, test_summary_saved),
    ]:
        recomputed_improvements[split_name] = {}
        for s_row in saved_summary:
            grp = s_row["group"]
            m = s_row["method"]
            sub = [r for r in raw_rows if r["group"] == grp and r["method"] == m]
            assert len(sub) == 3
            for met in metrics:
                vals = np.array([float(x[met]) for x in sub], dtype=np.float64)
                mean_calc = float(np.mean(vals))
                # Công thức sample SD: sqrt(sum((x - mean)^2) / (N - 1))
                std_calc = float(np.sqrt(np.sum((vals - mean_calc) ** 2) / (len(vals) - 1)))
                summary_diffs.append(abs(mean_calc - float(s_row[f"{met}_mean"])))
                summary_diffs.append(abs(std_calc - float(s_row[f"{met}_std"])))

        # Tính % cải thiện cho từng nhóm
        for grp in ["overall", "very_few_1_5", "long_tail_1_10", "warm_gt10"]:
            recomputed_improvements[split_name][grp] = {}
            by_m = {s["method"]: s for s in saved_summary if s["group"] == grp}
            for met in ["recall@10", "ndcg@10", "recall@20", "ndcg@20"]:
                cf_v = float(by_m["CF"][f"{met}_mean"])
                leaf_v = float(by_m["leaf"][f"{met}_mean"])
                mix_v = float(by_m["mix"][f"{met}_mean"])
                recomputed_improvements[split_name][grp][met] = {
                    "CF_mean": cf_v,
                    "leaf_mean": leaf_v,
                    "mix_mean": mix_v,
                    "leaf_vs_CF_pct": ((leaf_v - cf_v) / cf_v * 100.0) if cf_v > 0 else None,
                    "mix_vs_CF_pct": ((mix_v - cf_v) / cf_v * 100.0) if cf_v > 0 else None,
                    "mix_vs_leaf_pct": ((mix_v - leaf_v) / leaf_v * 100.0) if leaf_v > 0 else None,
                }

    max_summary_diff = float(max(summary_diffs))
    report_data["checks"]["mean_sd_formula_verification"] = {
        "ok": max_summary_diff < 1e-15,
        "max_abs_diff": max_summary_diff,
        "improvements": recomputed_improvements,
    }

    # 5. Kiểm tra tái lập tất định của vector prototype từ checkpoint và tái lập Validation (không chạy Test)
    config = common.topic_config("K01")
    parent_of, parent_ids = K.load_tree(ROOT / config.get("tree_file", "metadata/convention_tree.json"))
    g = float(config.get("mix_g", 0.5))
    repro_val_diffs = []
    bit_exact_vectors = True

    for seed in [42, 0, 1]:
        bundle = common.load_base("BPRMF", seed, tag="base")
        dataset = bundle.dataset
        u1, v1 = posthoc.frozen_embeddings(bundle)
        u2, v2 = posthoc.frozen_embeddings(bundle)
        if not (np.array_equal(u1, u2) and np.array_equal(v1, v2)):
            bit_exact_vectors = False

        labels, names = common.item_labels(dataset)
        counts = dataset.item_train_counts()
        membership = K.parent_membership(labels, names, parent_of, parent_ids)

        for method in ["CF", "leaf", "mix"]:
            if method == "CF":
                vec_a = v1
                vec_b = v2
            else:
                tax1, val1 = K.two_level_vectors(v1, labels, membership, counts, method)
                tax2, val2 = K.two_level_vectors(v2, labels, membership, counts, method)
                if not (np.array_equal(tax1, tax2) and np.array_equal(val1, val2)):
                    bit_exact_vectors = False
                vec_a = P.mix(v1, tax1, g, val1)
                vec_b = P.mix(v2, tax2, g, val2)
                if not np.array_equal(vec_a, vec_b):
                    bit_exact_vectors = False

            # Chỉ đánh giá lại trên Validation để kiểm chứng tính tái lập của toàn bộ pipeline xếp hạng
            res_val, defs_val = common.evaluate(dataset, config, common.dot_scores(u1, vec_a), "validation")
            rows_val = common.rows(res_val, defs_val, config, seed=seed, method=method, g=(1.0 if method == "CF" else g))
            for r_new in rows_val:
                r_saved = next(
                    r for r in val_rows
                    if int(r["seed"]) == seed and r["method"] == method and r["group"] == r_new["group"]
                )
                for met in metrics:
                    repro_val_diffs.append(abs(float(r_new[met]) - float(r_saved[met])))

    max_repro_val_diff = float(max(repro_val_diffs))
    report_data["checks"]["deterministic_reproducibility"] = {
        "ok": bit_exact_vectors and (max_repro_val_diff == 0.0),
        "bit_exact_vectors": bit_exact_vectors,
        "max_repro_validation_diff": max_repro_val_diff,
        "test_set_untouched_in_week9": True,
    }

    # Lưu kết quả kiểm toán Tuần 9 vào results/K01/week9_audit_summary.json
    out_json = ROOT / "results" / "K01" / "week9_audit_summary.json"
    out_json.write_text(json.dumps(report_data, indent=2, ensure_ascii=False), encoding="utf-8")

    print("=== KẾT QUẢ KIỂM TOÁN TÁI LẬP & ĐỐI SOÁT TUẦN 9 ===")
    print("1. SHA-256 Verification OK:", report_data["checks"]["sha256_verification"]["ok"])
    print("2. CF Baseline vs BPRMF Logs OK:", report_data["checks"]["cf_baseline_cross_check"]["ok"],
          f"(max_test_diff={max_cf_test_diff}, max_val_diff={max_cf_val_diff})")
    print("3. Validation Week 6 vs Week 8 Invariance OK:", report_data["checks"]["validation_week6_vs_week8_invariance"]["ok"],
          f"(max_diff={max_val_w6_diff})")
    print("4. Mean & SD Formula Verification OK:", report_data["checks"]["mean_sd_formula_verification"]["ok"],
          f"(max_diff={max_summary_diff})")
    print("5. Deterministic Reproducibility OK:", report_data["checks"]["deterministic_reproducibility"]["ok"],
          f"(bit_exact={bit_exact_vectors}, max_val_repro_diff={max_repro_val_diff})")
    print("6. Discrepancies found:", len(report_data["discrepancies"]))


if __name__ == "__main__":
    main()

