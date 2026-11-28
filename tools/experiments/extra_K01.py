"""Thí nghiệm bổ sung cho đề tài K01 (tools/experiments/extra_K01.py).

Thực hiện 6 nội dung thí nghiệm mở rộng trên vector đóng băng BPR-MF (3 seeds: 42, 0, 1):
1. So sánh đầy đủ 3 mức phân cấp: `leaf`, `parent`, `mix` (cùng `CF` nền) ở hệ số cố định `g = 0.5`.
2. Quét hệ số trộn `g` trên tập Validation với lưới `G_GRID = [0.25, 0.5, 0.75, 0.9, 0.95]` cho cả 3 mức
   `leaf`, `parent`, `mix` bằng `extra_common.best_on_validation()` (chọn theo `overall` `ndcg@10`).
3. Sinh 10 cây phân loại ngẫu nhiên cho mỗi seed (`tree_id = 0..9`) bằng `np.random.default_rng(seed + 400)`,
   hoán vị nhãn cha của 18 lá để giữ nguyên số lượng lá trong từng nhóm cha `[4, 3, 2, 7, 2]`,
   đánh giá `mix` ở `g = 0.5` và đếm số cây ngẫu nhiên có `overall` `ndcg@10` cao hơn cây quy ước ở cùng seed.
4. Phân tích nhóm phim có nhãn lá hiếm (`rare_leaf`) và nhãn lá phổ biến (`popular_leaf`) theo đúng định nghĩa:
       rare = (labels & (support < median(support[support > 0]))[None, :]).any(axis=1)
       popular = ~rare
5. Đánh giá các chỉ số `Recall@10`, `NDCG@10`, `Recall@20`, `NDCG@20`, `Recall@100`, `NDCG@100`
   (bao gồm Tail Recall@100 trên nhóm `long_tail_1_10` và `very_few_1_5`).
6. Kiểm định ghép cặp trên từng user bằng `extra_common.Paired` (lấy trung bình 10 cây ngẫu nhiên trong cùng
   seed cho mỗi user trước khi so sánh, không coi 10 cây là 10 quan sát user độc lập).

Đầu ra (ghi vào `results/` cho ML-100K hoặc `results/ml-1m/` khi `P3_DATASET=ml-1m`, không ghi đè CSV chính thức):
- Khi `split == "validation"`:
  + `K01_extra_validation.csv` và `K01_extra_validation_summary.csv`
  + `K01_extra_g_sweep.csv` và `K01_extra_g_sweep_summary.csv`
  + `K01_extra_random_trees.csv` và `K01_extra_random_trees_summary.csv`
  + `K01_extra_paired.csv`
  + `K01_extra_metadata.json`
- Khi `split == "test"` (đọc 9 giá trị g* đã khóa từ `K01_extra_metadata.json`, không gọi `best_on_validation()`,
  bảo vệ tuyệt đối toàn bộ 8 file Validation đã khóa):
  + `K01_extra_test.csv` và `K01_extra_test_summary.csv`
  + `K01_extra_test_random_trees.csv` và `K01_extra_test_random_trees_summary.csv`
  + `K01_extra_test_paired.csv`
  + `K01_extra_test_metadata.json`
"""

import argparse
import json
import math
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config_path.config_path import DATASET_NAME, PROJECT_ROOT, relative_to_project, resolve_dataset  # noqa: E402
from models import K01_two_level as K  # noqa: E402
from tools.experiments import common, extra_common as E  # noqa: E402
from utility.utility_function import prototype as P  # noqa: E402

MODEL_NAME = "BPRMF"
SEEDS = list(E.SEEDS)  # [42, 0, 1]
LEVELS = ("leaf", "parent", "mix")
FIXED_G = 0.5
G_GRID = (0.25, 0.5, 0.75, 0.9, 0.95)
NUM_RANDOM_TREES = 10
RANDOM_TREE_SEED_OFFSET = 400

PAIRED_METRICS = ("ndcg@10", "recall@10", "recall@20", "ndcg@20", "recall@100")
PAIRED_GROUPS = ("overall", "long_tail_1_10", "very_few_1_5", "warm_gt10", "rare_leaf", "popular_leaf")

VALIDATION_LOCKED_FILES = frozenset({
    "K01_extra_validation.csv",
    "K01_extra_validation_summary.csv",
    "K01_extra_g_sweep.csv",
    "K01_extra_g_sweep_summary.csv",
    "K01_extra_random_trees.csv",
    "K01_extra_random_trees_summary.csv",
    "K01_extra_paired.csv",
    "K01_extra_metadata.json",
})


def result_dir_for_dataset(dataset_name=DATASET_NAME):
    """Trả về thư mục kết quả cho `dataset_name` (`results/` cho `ml-100k`, `results/<dataset>/` cho dataset khác)."""
    resolved = resolve_dataset(dataset_name)
    return PROJECT_ROOT / "results" if resolved == "ml-100k" else PROJECT_ROOT / "results" / resolved


def output_filenames_for_split(split):
    """Trả về từ điển tên file đầu ra cho từng `split`, tách biệt tuyệt đối giữa Validation và Test."""
    if split == "validation":
        return {
            "main_csv": "K01_extra_validation.csv",
            "main_summary_csv": "K01_extra_validation_summary.csv",
            "g_sweep_csv": "K01_extra_g_sweep.csv",
            "g_sweep_summary_csv": "K01_extra_g_sweep_summary.csv",
            "random_trees_csv": "K01_extra_random_trees.csv",
            "random_trees_summary_csv": "K01_extra_random_trees_summary.csv",
            "paired_csv": "K01_extra_paired.csv",
            "metadata_json": "K01_extra_metadata.json",
        }
    if split == "test":
        return {
            "main_csv": "K01_extra_test.csv",
            "main_summary_csv": "K01_extra_test_summary.csv",
            "g_sweep_csv": None,
            "g_sweep_summary_csv": None,
            "random_trees_csv": "K01_extra_test_random_trees.csv",
            "random_trees_summary_csv": "K01_extra_test_random_trees_summary.csv",
            "paired_csv": "K01_extra_test_paired.csv",
            "metadata_json": "K01_extra_test_metadata.json",
        }
    raise ValueError("split không hợp lệ: {!r}".format(split))


def load_locked_g_from_metadata(meta_path, expected_seeds=SEEDS, expected_levels=LEVELS, valid_g_grid=G_GRID):
    """Đọc và xác thực 9 giá trị g* đã khóa trên Validation từ `K01_extra_metadata.json`.

    Quy tắc nghiêm ngặt:
    - Tệp `meta_path` phải tồn tại và là JSON hợp lệ.
    - Cấu trúc bắt buộc khớp với `K01_extra_metadata.json`:
      `data["by_split"]["validation"]["by_seed"][str(seed)]["selected_g_on_validation"][level]["best_g"]`.
    - Phải có đủ tất cả các seed trong `expected_seeds` (`[42, 0, 1]`) và tất cả các phương pháp trong
      `expected_levels` (`["leaf", "parent", "mix"]`) — tổng cộng đủ 9 giá trị g*.
    - Mỗi `best_g` phải là số thực hữu hạn thuộc `(0.0, 1.0]` và nằm trong `valid_g_grid` (nếu được cung cấp).
    - Nếu thiếu tệp, thiếu bất kỳ khóa nào hoặc giá trị không hợp lệ, lập tức ném lỗi rõ ràng, tuyệt đối
      không fallback sang tính lại g*.
    """
    path = Path(meta_path)
    if not path.is_file():
        raise FileNotFoundError(
            "Không tìm thấy metadata Validation đã khóa tại {!r}. "
            "Bắt buộc phải có K01_extra_metadata.json trước khi chạy Test.".format(str(path))
        )
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise ValueError("Không thể đọc JSON từ {!r}: {}".format(str(path), exc)) from exc

    if not isinstance(raw, dict):
        raise ValueError("Nội dung metadata trong {!r} phải là một JSON object".format(str(path)))

    by_split = raw.get("by_split")
    if not isinstance(by_split, dict) or "validation" not in by_split or not isinstance(by_split["validation"], dict):
        raise ValueError(
            "Metadata {!r} thiếu nhánh 'by_split.validation' chứa kết quả khóa từ Validation".format(str(path))
        )

    by_seed = by_split["validation"].get("by_seed")
    if not isinstance(by_seed, dict):
        raise ValueError(
            "Metadata {!r} thiếu nhánh 'by_split.validation.by_seed'".format(str(path))
        )

    expected_seeds_tuple = tuple(int(s) for s in expected_seeds)
    expected_levels_tuple = tuple(str(lv) for lv in expected_levels)
    valid_g_set = {float(x) for x in valid_g_grid} if valid_g_grid is not None else None

    locked_by_seed = {}
    total_count = 0

    for seed in expected_seeds_tuple:
        seed_key = str(seed)
        if seed_key not in by_seed or not isinstance(by_seed[seed_key], dict):
            raise ValueError(
                "Metadata {!r} thiếu thông tin khóa cho seed {!r} trong 'by_split.validation.by_seed'".format(
                    str(path), seed_key
                )
            )
        sel_block = by_seed[seed_key].get("selected_g_on_validation")
        if not isinstance(sel_block, dict):
            raise ValueError(
                "Metadata {!r} thiếu khóa 'selected_g_on_validation' cho seed {!r}".format(str(path), seed_key)
            )

        locked_by_seed[seed] = {}
        for level in expected_levels_tuple:
            if level not in sel_block or not isinstance(sel_block[level], dict):
                raise ValueError(
                    "Metadata {!r} thiếu phương pháp {!r} trong 'selected_g_on_validation' của seed {!r}".format(
                        str(path), level, seed_key
                    )
                )
            entry = sel_block[level]
            if "best_g" not in entry or entry["best_g"] is None or isinstance(entry["best_g"], bool):
                raise ValueError(
                    "Metadata {!r} thiếu giá trị 'best_g' cho seed={!r}, level={!r}".format(str(path), seed_key, level)
                )
            try:
                best_g_val = float(entry["best_g"])
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    "Giá trị 'best_g' không hợp lệ cho seed={!r}, level={!r}: {!r}".format(
                        seed_key, level, entry["best_g"]
                    )
                ) from exc

            if not math.isfinite(best_g_val) or not (0.0 < best_g_val <= 1.0):
                raise ValueError(
                    "Giá trị 'best_g' ngoài miền hợp lệ (0, 1] cho seed={!r}, level={!r}: {!r}".format(
                        seed_key, level, best_g_val
                    )
                )
            if valid_g_set is not None and not any(abs(best_g_val - g_cand) <= 1e-12 for g_cand in valid_g_set):
                raise ValueError(
                    "Giá trị 'best_g' ({!r}) của seed={!r}, level={!r} không thuộc lưới G_GRID đã khóa {!r}".format(
                        best_g_val, seed_key, level, sorted(valid_g_set)
                    )
                )

            val_ndcg10 = entry.get("best_validation_ndcg@10")
            val_ndcg10_float = None
            if val_ndcg10 is not None and not isinstance(val_ndcg10, bool):
                val_ndcg10_float = float(val_ndcg10)
                if not math.isfinite(val_ndcg10_float):
                    raise ValueError(
                        "Giá trị 'best_validation_ndcg@10' không hợp lệ cho seed={!r}, level={!r}".format(
                            seed_key, level
                        )
                    )

            locked_by_seed[seed][level] = {
                "best_g": best_g_val,
                "best_validation_ndcg@10": val_ndcg10_float,
            }
            total_count += 1

    expected_total = len(expected_seeds_tuple) * len(expected_levels_tuple)
    if total_count != expected_total:
        raise ValueError(
            "Số lượng giá trị g* đọc từ {!r} không đủ: nhận được {}, yêu cầu {}".format(
                str(path), total_count, expected_total
            )
        )
    return locked_by_seed


def generate_random_trees(leaf_names, parent_of, parent_ids, seed, num_trees=NUM_RANDOM_TREES,
                          seed_offset=RANDOM_TREE_SEED_OFFSET):
    """Sinh `num_trees` cây phân loại ngẫu nhiên cho một `seed` bằng cách hoán vị mảng gán cha của 18 lá.

    Bảo toàn chính xác số lượng nhãn lá của từng nhóm cha như trong cây quy ước (`[4, 3, 2, 7, 2]`).
    Sử dụng bộ sinh `np.random.default_rng(int(seed) + int(seed_offset))`.

    Trả về danh sách các từ điển:
        `[{"tree_id": t, "parent_of": {leaf: parent_id}, "parent_counts": {parent_id: count}}, ...]`
    """
    leaf_names = list(leaf_names)
    parent_ids = list(parent_ids)
    base_assignments = np.array([parent_of[leaf] for leaf in leaf_names], dtype=object)
    expected_counts = {pid: int(np.sum(base_assignments == pid)) for pid in parent_ids}

    rng = np.random.default_rng(int(seed) + int(seed_offset))
    trees = []
    for tree_id in range(int(num_trees)):
        permuted = rng.permutation(base_assignments)
        rand_parent_of = {leaf: str(pid) for leaf, pid in zip(leaf_names, permuted)}
        actual_counts = {pid: int(np.sum(permuted == pid)) for pid in parent_ids}
        if actual_counts != expected_counts:
            raise AssertionError("Số lá mỗi cha không khớp: {} != {}".format(actual_counts, expected_counts))
        trees.append({
            "tree_id": int(tree_id),
            "parent_of": rand_parent_of,
            "parent_counts": actual_counts,
        })
    return trees


def build_rare_popular_groups(item_labels, train_counts, genre_names=None):
    """Xây dựng nhóm `rare_leaf` và `popular_leaf` theo đúng định nghĩa chuẩn của tài liệu thí nghiệm:

        rare = (labels & (support < median(support[support > 0]))[None, :]).any(axis=1)
        popular = ~rare

    Trong đó `support` là số phim có `train_counts > 0` của từng nhãn lá.
    Trả về `(extra_groups_dict, metadata_dict)`.
    """
    labels = np.asarray(item_labels, dtype=bool)
    active_train = (np.asarray(train_counts) > 0)[:, None]
    support = (labels & active_train).sum(axis=0).astype(np.int64)
    positive_support = support[support > 0]
    if len(positive_support) == 0:
        raise ValueError("Không có nhãn lá nào có support > 0")

    median_support = float(np.median(positive_support))
    rare_leaf_mask = support < median_support
    rare = (labels & rare_leaf_mask[None, :]).any(axis=1)
    popular = ~rare

    extra_groups = {
        "rare_leaf": lambda item_id: bool(rare[int(item_id)]),
        "popular_leaf": lambda item_id: bool(popular[int(item_id)]),
    }

    metadata = {
        "rare_definition": "rare = (labels & (support < median(support[support > 0]))[None, :]).any(axis=1)",
        "popular_definition": "popular = ~rare (complement of rare_leaf across all catalog items)",
        "median_leaf_support": median_support,
        "num_rare_leaves": int(rare_leaf_mask.sum()),
        "num_popular_or_equal_leaves": int((~rare_leaf_mask).sum()),
        "rare_items_count": int(rare.sum()),
        "popular_items_count": int(popular.sum()),
    }
    if genre_names is not None:
        names_list = list(genre_names)
        metadata["rare_leaf_names"] = [names_list[i] for i in np.flatnonzero(rare_leaf_mask)]
        metadata["non_rare_leaf_names"] = [names_list[i] for i in np.flatnonzero(~rare_leaf_mask)]
        metadata["leaf_supports"] = {names_list[i]: int(support[i]) for i in range(len(names_list))}
    return extra_groups, metadata


def evaluate_seed(seed, split, parent_of, parent_ids, base_tag="base", dataset_name=DATASET_NAME,
                  g_grid=G_GRID, fixed_g=FIXED_G, num_random_trees=NUM_RANDOM_TREES,
                  locked_g_for_seed=None):
    """Chạy toàn bộ các thí nghiệm bổ sung K01 cho một `seed` trên `split` được chọn.

    - Khi `split == "validation"`: quét `g_grid` bằng `E.best_on_validation()` để chọn `best_g`.
    - Khi `split == "test"`: bắt buộc sử dụng `locked_g_for_seed` đã đọc từ `K01_extra_metadata.json`,
      tuyệt đối không gọi `E.best_on_validation()` và không sinh `g_sweep_rows`.
    """
    if split not in ("validation", "test"):
        raise ValueError("split phải là 'validation' hoặc 'test', nhận được: {!r}".format(split))
    if split == "test" and not isinstance(locked_g_for_seed, dict):
        raise ValueError(
            "Khi chạy split='test', bắt buộc phải cung cấp locked_g_for_seed đọc từ K01_extra_metadata.json "
            "(seed={!r}). Tuyệt đối không tính lại g*.".format(seed)
        )

    frozen = E.load_frozen(MODEL_NAME, seed, tag=base_tag, dataset_name=dataset_name)
    dataset, users, items, labels, names, counts = frozen
    membership = K.parent_membership(labels, names, parent_of, parent_ids)
    extra_groups, group_meta = build_rare_popular_groups(labels, counts, genre_names=names)

    # 1. Tính taxonomy vectors cho 3 mức: leaf, parent, mix trên cây quy ước
    taxonomy_by_level = {}
    for level in LEVELS:
        tax_vec, valid_mask = K.two_level_vectors(items, labels, membership, counts, level)
        taxonomy_by_level[level] = (tax_vec, valid_mask)

    # 2. Đánh giá CF gốc (g = 1.0)
    cf_m = E.measure(dataset, common.dot_scores(users, items), split, extra_groups=extra_groups, config=frozen.config)
    main_rows = cf_m.to_rows(
        seed=seed,
        method="CF",
        level="none",
        g=1.0,
        g_mode="fixed",
        split=split,
        checkpoint=frozen.checkpoint,
    )

    # 3. Đánh giá leaf, parent, mix ở g = 0.5 và g*
    g_sweep_rows = []
    selected_g_by_level = {}
    fixed_measurements = {"CF": cf_m}
    selected_measurements = {}

    for level in LEVELS:
        tax_vec, valid_mask = taxonomy_by_level[level]
        val_by_g = {}

        if split == "validation":
            val_options = {}
            for g_val in g_grid:
                mixed_vec = P.mix(items, tax_vec, float(g_val), valid_mask)
                val_options[float(g_val)] = common.dot_scores(users, mixed_vec)

            selection = E.best_on_validation(
                dataset,
                val_options,
                metric="ndcg@10",
                group="overall",
                tie_preference=fixed_g,
                extra_groups=extra_groups,
                config=frozen.config,
            )
            best_g = float(selection.best_g)
            selected_g_by_level[level] = {
                "best_g": best_g,
                "best_validation_ndcg@10": float(selection.best_score),
            }

            for entry in selection.history:
                g_cand = float(entry["g"])
                m_val = entry["measurement"]
                g_sweep_rows.extend(
                    m_val.to_rows(
                        seed=seed,
                        method=level,
                        level=level,
                        g=g_cand,
                        is_best_g=int(abs(g_cand - best_g) <= 1e-12),
                        split="validation",
                        checkpoint=frozen.checkpoint,
                    )
                )
            val_by_g = {float(entry["g"]): entry["measurement"] for entry in selection.history}
        else:
            if level not in locked_g_for_seed or not isinstance(locked_g_for_seed[level], dict):
                raise ValueError(
                    "Thiếu thông tin g* đã khóa cho seed={!r}, level={!r}".format(seed, level)
                )
            best_g = float(locked_g_for_seed[level]["best_g"])
            selected_g_by_level[level] = {
                "best_g": best_g,
                "best_validation_ndcg@10": locked_g_for_seed[level].get("best_validation_ndcg@10"),
            }

        # Lấy kết quả g = 0.5 trên split đang xét
        if split == "validation" and float(fixed_g) in val_by_g:
            m_fixed = val_by_g[float(fixed_g)]
        else:
            vec_fixed = P.mix(items, tax_vec, float(fixed_g), valid_mask)
            m_fixed = E.measure(
                dataset,
                common.dot_scores(users, vec_fixed),
                split,
                extra_groups=extra_groups,
                config=frozen.config,
            )
        fixed_measurements[level] = m_fixed
        main_rows.extend(
            m_fixed.to_rows(
                seed=seed,
                method=level,
                level=level,
                g=float(fixed_g),
                g_mode="fixed",
                split=split,
                checkpoint=frozen.checkpoint,
            )
        )

        # Lấy kết quả tại g* (được khóa trên Validation) trên split đang xét
        if split == "validation" and best_g in val_by_g:
            m_best = val_by_g[best_g]
        elif abs(best_g - float(fixed_g)) <= 1e-12:
            m_best = m_fixed
        else:
            vec_best = P.mix(items, tax_vec, best_g, valid_mask)
            m_best = E.measure(
                dataset,
                common.dot_scores(users, vec_best),
                split,
                extra_groups=extra_groups,
                config=frozen.config,
            )
        selected_measurements[level] = m_best
        main_rows.extend(
            m_best.to_rows(
                seed=seed,
                method=f"{level}_best_g",
                level=level,
                g=best_g,
                g_mode="best_on_validation",
                split=split,
                checkpoint=frozen.checkpoint,
            )
        )

    # 4. Đánh giá 10 cây ngẫu nhiên cho seed hiện tại (mix với g = 0.5)
    random_trees = generate_random_trees(names, parent_of, parent_ids, seed=seed, num_trees=num_random_trees)
    conv_mix_ndcg10 = fixed_measurements["mix"].metric_value("ndcg@10", "overall")
    random_tree_rows = []
    random_tree_measurements = []
    num_beating_convention = 0

    for tree_info in random_trees:
        tree_id = tree_info["tree_id"]
        rand_membership = K.parent_membership(labels, names, tree_info["parent_of"], parent_ids)
        rand_tax, rand_valid = K.two_level_vectors(items, labels, rand_membership, counts, "mix")
        rand_vec = P.mix(items, rand_tax, float(fixed_g), rand_valid)
        rand_m = E.measure(
            dataset,
            common.dot_scores(users, rand_vec),
            split,
            extra_groups=extra_groups,
            config=frozen.config,
        )
        rand_ndcg10 = rand_m.metric_value("ndcg@10", "overall")
        beats_conv = int(rand_ndcg10 > conv_mix_ndcg10)
        num_beating_convention += beats_conv
        random_tree_measurements.append((tree_id, rand_m))
        random_tree_rows.extend(
            rand_m.to_rows(
                seed=seed,
                tree_id=tree_id,
                method="random_tree_mix",
                level="mix",
                g=float(fixed_g),
                convention_overall_ndcg10=conv_mix_ndcg10,
                beats_convention_overall_ndcg10=beats_conv,
                split=split,
                checkpoint=frozen.checkpoint,
            )
        )

    return {
        "seed": int(seed),
        "split": split,
        "checkpoint": frozen.checkpoint,
        "group_meta": group_meta,
        "selected_g_by_level": selected_g_by_level,
        "convention_mix_overall_ndcg10": conv_mix_ndcg10,
        "num_random_trees": len(random_trees),
        "num_random_trees_beating_convention": int(num_beating_convention),
        "random_tree_parent_counts": random_trees[0]["parent_counts"] if random_trees else {},
        "main_rows": main_rows,
        "g_sweep_rows": g_sweep_rows,
        "random_tree_rows": random_tree_rows,
        "fixed_measurements": fixed_measurements,
        "selected_measurements": selected_measurements,
        "random_tree_measurements": random_tree_measurements,
    }


def compute_paired_comparisons(seed_bundles, split):
    """Thực hiện kiểm định ghép cặp trên từng user bằng `extra_common.Paired`."""
    paired = E.Paired(min_users_for_test=30)

    for sb in seed_bundles:
        seed = sb["seed"]
        for method_name, m_obj in sb["fixed_measurements"].items():
            paired.add(method_name, m_obj, seed=seed)
        for level_name, m_obj in sb["selected_measurements"].items():
            paired.add(f"{level_name}_best_g", m_obj, seed=seed)
        for tree_id, rand_m in sb["random_tree_measurements"]:
            paired.add("random_tree_mix", rand_m, seed=seed, replicate=tree_id)

    comparison_pairs = [
        ("mix", "leaf", "Mix (g=0.5) vs Leaf (g=0.5)"),
        ("mix", "random_tree_mix", "Mix (g=0.5, convention tree) vs Random Tree Mix (g=0.5, 10-tree user mean)"),
        ("mix_best_g", "CF", "Mix (best g on validation) vs CF (g=1.0)"),
        ("mix", "parent", "Mix (g=0.5) vs Parent (g=0.5)"),
        ("parent", "leaf", "Parent (g=0.5) vs Leaf (g=0.5)"),
        ("mix", "CF", "Mix (g=0.5) vs CF (g=1.0)"),
    ]

    paired_rows = []
    seed_options = [sb["seed"] for sb in seed_bundles] + [None]
    for method_a, method_b, description in comparison_pairs:
        for grp in PAIRED_GROUPS:
            for met in PAIRED_METRICS:
                for seed_opt in seed_options:
                    res = paired.compare(method_a, method_b, group=grp, metric=met, seed=seed_opt)
                    row = {"split": split, "comparison": description}
                    row.update(res)
                    paired_rows.append(row)
    return paired_rows


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--split",
        "--splits",
        dest="splits",
        nargs="+",
        choices=("validation", "test"),
        default=["validation"],
        help="Chọn split cần đánh giá (mặc định: chỉ chạy validation để bảo vệ tập test)",
    )
    parser.add_argument(
        "--seeds",
        nargs="+",
        type=int,
        default=SEEDS,
        help="Danh sách seeds (mặc định: 42 0 1)",
    )
    parser.add_argument(
        "--num-random-trees",
        type=int,
        default=NUM_RANDOM_TREES,
        help="Số cây ngẫu nhiên cho mỗi seed (mặc định: 10)",
    )
    return parser.parse_args(argv)


def _write_split_csv(out_dir, filename, records, split):
    """Ghi CSV đầu ra của `split` vào `out_dir / filename`, chặn tuyệt đối việc ghi đè file Validation khi chạy Test."""
    clean_name = Path(filename).name
    if split == "test" and clean_name in VALIDATION_LOCKED_FILES:
        raise ValueError(
            "Chặn ghi đè tệp Validation đã khóa khi chạy split='test': {!r}".format(clean_name)
        )
    old_result_dir = E.RESULT_DIR
    try:
        E.RESULT_DIR = Path(out_dir)
        return E.write_extra_csv(clean_name, records)
    finally:
        E.RESULT_DIR = old_result_dir


def _summarize_split_csv(out_dir, filename, records, split, **kwargs):
    """Tổng hợp và ghi CSV summary của `split` vào `out_dir / filename`, bảo vệ tuyệt đối file Validation khi chạy Test."""
    clean_name = Path(filename).name
    if split == "test" and clean_name in VALIDATION_LOCKED_FILES:
        raise ValueError(
            "Chặn ghi đè tệp Validation đã khóa khi chạy split='test': {!r}".format(clean_name)
        )
    old_result_dir = E.RESULT_DIR
    try:
        E.RESULT_DIR = Path(out_dir)
        return E.summarize(records, out_csv=clean_name, **kwargs)
    finally:
        E.RESULT_DIR = old_result_dir


def main(argv=None, result_dir=None):
    args = parse_args(argv)
    active_splits = tuple(dict.fromkeys(args.splits))
    active_seeds = tuple(dict.fromkeys(args.seeds))

    config = common.topic_config("K01")
    tree_path = PROJECT_ROOT / config.get("tree_file", "metadata/convention_tree.json")
    parent_of, parent_ids = K.load_tree(tree_path)
    base_tag = config.get("base_tag", "base")
    dataset_name = resolve_dataset(config.get("dataset", DATASET_NAME))
    target_result_dir = Path(result_dir) if result_dir is not None else result_dir_for_dataset(dataset_name)

    for split in active_splits:
        out_names = output_filenames_for_split(split)
        locked_g_by_seed = None
        val_meta_path = target_result_dir / "K01_extra_metadata.json"

        if split == "test":
            locked_g_by_seed = load_locked_g_from_metadata(
                val_meta_path,
                expected_seeds=active_seeds,
                expected_levels=LEVELS,
                valid_g_grid=G_GRID,
            )

        seed_bundles = []
        split_main_rows = []
        split_g_sweep_rows = []
        split_random_tree_rows = []

        for seed in active_seeds:
            sb = evaluate_seed(
                seed=seed,
                split=split,
                parent_of=parent_of,
                parent_ids=parent_ids,
                base_tag=base_tag,
                dataset_name=dataset_name,
                g_grid=G_GRID,
                fixed_g=FIXED_G,
                num_random_trees=int(args.num_random_trees),
                locked_g_for_seed=locked_g_by_seed[int(seed)] if locked_g_by_seed is not None else None,
            )
            seed_bundles.append(sb)
            split_main_rows.extend(sb["main_rows"])
            if split == "validation":
                split_g_sweep_rows.extend(sb["g_sweep_rows"])
            split_random_tree_rows.extend(sb["random_tree_rows"])

        split_paired_rows = compute_paired_comparisons(seed_bundles, split=split)

        # 1. Ghi CSV kết quả chính của split (CF, leaf, parent, mix ở g=0.5 và ở best_g)
        _write_split_csv(target_result_dir, out_names["main_csv"], split_main_rows, split=split)
        _summarize_split_csv(
            target_result_dir,
            out_names["main_summary_csv"],
            split_main_rows,
            split=split,
            group_keys=("method", "g_mode", "group"),
        )

        # 2. Chỉ ghi CSV g_sweep khi split == "validation" (tuyệt đối không tạo/ghi g_sweep khi chạy Test)
        if split == "validation" and split_g_sweep_rows:
            unique_g_rows = []
            seen_g_keys = set()
            for r in split_g_sweep_rows:
                k = (r["seed"], r["method"], r["g"], r["group"])
                if k not in seen_g_keys:
                    seen_g_keys.add(k)
                    unique_g_rows.append(r)
            _write_split_csv(target_result_dir, out_names["g_sweep_csv"], unique_g_rows, split=split)
            _summarize_split_csv(
                target_result_dir,
                out_names["g_sweep_summary_csv"],
                unique_g_rows,
                split=split,
                group_keys=("method", "g", "group"),
            )

        # 3. Ghi CSV 10 cây ngẫu nhiên × seeds vào tệp riêng của split
        if split_random_tree_rows:
            _write_split_csv(target_result_dir, out_names["random_trees_csv"], split_random_tree_rows, split=split)
            _summarize_split_csv(
                target_result_dir,
                out_names["random_trees_summary_csv"],
                split_random_tree_rows,
                split=split,
                group_keys=("split", "method", "group"),
                seed_key="seed",
                replicate_key="tree_id",
            )

        # 4. Ghi CSV kiểm định ghép cặp vào tệp riêng của split
        if split_paired_rows:
            _write_split_csv(target_result_dir, out_names["paired_csv"], split_paired_rows, split=split)

        # 5. Ghi JSON metadata vào tệp riêng của split (K01_extra_metadata.json hoặc K01_extra_test_metadata.json)
        meta_filename = out_names["metadata_json"]
        if split == "test" and meta_filename in VALIDATION_LOCKED_FILES:
            raise ValueError(
                "Chặn ghi đè metadata Validation đã khóa khi chạy split='test': {!r}".format(meta_filename)
            )
        metadata_out = {
            "dataset": dataset_name,
            "model": MODEL_NAME,
            "seeds": list(active_seeds),
            "splits": [split],
            "fixed_g": FIXED_G,
            "g_grid": list(G_GRID),
            "num_random_trees_per_seed": int(args.num_random_trees),
            "random_tree_seed_formula": "np.random.default_rng(seed + 400)",
            "paired_statistical_note": (
                "10 cây ngẫu nhiên trong cùng một seed được lấy trung bình trên từng user trước khi so sánh ghép cặp; "
                "đơn vị quan sát là từng user vật lý (n_users), tuyệt đối không nhân 10 số lượng quan sát."
            ),
            "by_split": {
                split: {
                    "group_definitions": seed_bundles[0]["group_meta"] if seed_bundles else {},
                    "random_tree_parent_counts": seed_bundles[0]["random_tree_parent_counts"] if seed_bundles else {},
                    "by_seed": {
                        str(sb["seed"]): {
                            "checkpoint": sb["checkpoint"],
                            "selected_g_on_validation": sb["selected_g_by_level"],
                            "convention_mix_overall_ndcg10": sb["convention_mix_overall_ndcg10"],
                            "num_random_trees": sb["num_random_trees"],
                            "num_random_trees_beating_convention": sb["num_random_trees_beating_convention"],
                        }
                        for sb in seed_bundles
                    },
                }
            },
        }
        if split == "test":
            metadata_out["locked_validation_metadata_source"] = relative_to_project(val_meta_path)

        target_result_dir.mkdir(parents=True, exist_ok=True)
        meta_path = target_result_dir / meta_filename
        meta_path.write_text(json.dumps(metadata_out, indent=2, ensure_ascii=False), encoding="utf-8")
        print("Đã ghi", relative_to_project(meta_path))

    return 0


if __name__ == "__main__":
    sys.exit(main())
