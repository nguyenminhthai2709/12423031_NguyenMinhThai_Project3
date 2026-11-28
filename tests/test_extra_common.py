"""Unit test cho tools/experiments/extra_common.py sử dụng 100% dữ liệu giả (synthetic data).

Không nạp checkpoint thật, không mở tập Test thật và không ghi đè bất kỳ tệp CSV chính thức nào.
"""

from pathlib import Path

import numpy as np
import pytest

from tools.experiments import extra_common as E


class DummyDataset:
    """Dataset giả lập tối thiểu tương thích với `common.evaluate` và `batch_test.compute_rankings`."""

    def __init__(self, protocol_dir_path):
        self.num_users = 4
        self.num_items = 6
        self.config = {
            "dataset": "dummy",
            "evaluation_protocol_path": str(protocol_dir_path),
            "tiebreak_seed": 12345,
            "test_batch_size": 16,
            "candidate_policy": "all",
        }
        # Các mục đã tương tác trong train (sẽ bị loại khỏi bảng xếp hạng)
        self._train_pos = {0: [0], 1: [1], 2: [2], 3: [3]}
        self.validation_dict = {0: [1, 2], 1: [2], 2: [3], 3: [4, 5]}
        self.test_dict = {0: [3], 1: [4], 2: [5], 3: [0]}
        self._counts = np.array([25, 15, 8, 4, 2, 1], dtype=np.int64)

    def item_train_counts(self):
        return self._counts.copy()

    def get_user_pos_items_for_evaluation(self, users, split):
        _ = split
        return [np.asarray(self._train_pos.get(int(u), []), dtype=np.int64) for u in users]


@pytest.fixture()
def dummy_env(tmp_path):
    import json
    proto_dir = tmp_path / "protocol"
    proto_dir.mkdir(parents=True, exist_ok=True)
    definitions = {
        "overall": {"label": "overall"},
        "long_tail_1_10": {"label": "Ít / long-tail (1–10)"},
        "warm_gt10": {"label": "Nhiều hơn (> 10)"},
    }
    val_targets = {
        "overall": {"0": [1, 2], "1": [2], "2": [3], "3": [4, 5]},
        "long_tail_1_10": {"0": [2], "1": [2], "2": [3], "3": [4, 5]},
        "warm_gt10": {"0": [1]},
    }
    (proto_dir / "group_definitions.json").write_text(json.dumps(definitions), encoding="utf-8")
    (proto_dir / "validation_targets_by_group.json").write_text(json.dumps(val_targets), encoding="utf-8")
    return DummyDataset(proto_dir)


def test_seeds_and_constants():
    assert list(E.SEEDS) == [42, 0, 1]
    assert list(E.EXTRA_KS) == [10, 20, 100]
    assert "K01_test.csv" in E.PROTECTED_CSV_NAMES
    assert "K01_validation.csv" in E.PROTECTED_CSV_NAMES


def test_measure_top_k_10_20_100_and_extra_groups(dummy_env):
    users = np.array([
        [1.0, 0.0],
        [0.8, 0.2],
        [0.2, 0.8],
        [0.0, 1.0],
    ], dtype=np.float64)
    items = np.array([
        [1.0, 0.0],
        [0.9, 0.1],
        [0.7, 0.3],
        [0.4, 0.6],
        [0.2, 0.8],
        [0.1, 0.9],
    ], dtype=np.float64)
    # 6 items, 3 leaf genres: leaf 0 (items 0, 1 -> support=2), leaf 1 (items 2, 3 -> support=2), leaf 2 (items 4, 5 -> support=2)
    item_labels = np.array([
        [1, 0, 0],
        [1, 0, 0],
        [0, 1, 0],
        [0, 1, 0],
        [0, 0, 1],
        [0, 0, 1],
    ], dtype=bool)
    extra_groups = E.rare_popular_leaf_groups(item_labels, dummy_env.item_train_counts(), rare_max_support=2, popular_min_support=5)
    m = E.measure(dummy_env, (users, items), "validation", extra_groups=extra_groups)

    # Kiểm tra có đủ K = 10, 20, 100
    for k_str in ("10", "20", "100"):
        assert k_str in m["overall"]["recall"]
        assert k_str in m["overall"]["ndcg"]
        assert k_str in m["overall"]["precision"]

    # Kiểm tra per_user và extra_groups
    assert "rare_leaf" in m and "popular_leaf" in m
    assert set(m.per_user["overall"].keys()) == {0, 1, 2, 3}
    assert "recall@100" in m.per_user["overall"][0]
    rows = m.to_rows(seed=42, method="CF")
    assert any(r["group"] == "rare_leaf" and "recall@100" in r for r in rows)


def test_best_on_validation_tie_breaking(dummy_env):
    # Ba phương án g = 0.2, 0.5, 0.8 cho cùng một ma trận điểm -> phải chọn g = 0.5 (gần tie_preference=0.5 nhất)
    same_scores = np.ones((4, 6), dtype=np.float64)
    sel = E.best_on_validation(dummy_env, {0.2: same_scores, 0.5: same_scores, 0.8: same_scores})
    assert sel.best_g == 0.5
    assert len(sel.history) == 3

    # Hai phương án cách đều 0.5 (0.3 và 0.7) -> chọn g nhỏ hơn (0.3)
    sel2 = E.best_on_validation(dummy_env, {0.7: same_scores, 0.3: same_scores})
    assert sel2.best_g == 0.3


def test_paired_does_not_inflate_random_trees():
    paired = E.Paired(min_users_for_test=3)
    # Phương pháp A có 1 bản chạy cho 4 user
    paired.add("mix", {0: {"ndcg@10": 0.5}, 1: {"ndcg@10": 0.4}, 2: {"ndcg@10": 0.3}, 3: {"ndcg@10": 0.2}}, seed=42)
    # Phương pháp B là 10 cây ngẫu nhiên cho cùng 4 user đó
    for tree_id in range(10):
        paired.add(
            "random_tree",
            {
                0: {"ndcg@10": 0.3 + 0.01 * tree_id},
                1: {"ndcg@10": 0.2 + 0.01 * tree_id},
                2: {"ndcg@10": 0.3 + 0.01 * tree_id},
                3: {"ndcg@10": 0.1 + 0.01 * tree_id},
            },
            seed=42,
            replicate=tree_id,
        )
    comp = paired.compare("mix", "random_tree", group="overall", metric="ndcg@10", seed=42)
    # Số user độc lập bắt buộc phải là 4, tuyệt đối không phải 40!
    assert comp["n_users"] == 4
    assert comp["comparison_unit"] == "user"
    # Trung bình của 0.01 * (0..9) là 0.045 -> điểm random_tree của 4 user là [0.345, 0.245, 0.345, 0.145]
    # diffs = [0.155, 0.155, -0.045, 0.055] -> 3 user cải thiện, 1 user giảm
    assert comp["improved_users"] == 3
    assert comp["worsened_users"] == 1
    assert np.isclose(comp["improved_ratio"], 0.75)
    assert np.isclose(comp["mean_diff"], np.mean([0.155, 0.155, -0.045, 0.055]))


def test_summarize_and_protected_csv_guard():
    records = []
    for seed, offset in [(42, 0.10), (0, 0.20), (1, 0.30)]:
        for tree_id in range(10):
            records.append({
                "seed": seed,
                "tree_id": tree_id,
                "method": "rand_mix",
                "group": "overall",
                "recall@10": offset + 0.001 * tree_id,
                "ndcg@10": offset * 0.5,
            })
    summary = E.summarize(records)
    assert len(summary) == 1
    row = summary[0]
    assert row["num_seeds"] == 3
    assert row["replicates_per_seed"] == 10
    # Trung bình mỗi seed: [0.1045, 0.2045, 0.3045] -> mean = 0.2045, std(ddof=1) = 0.1
    assert np.isclose(row["recall@10_mean"], 0.2045)
    assert np.isclose(row["recall@10_std"], 0.1)

    with pytest.raises(ValueError, match="Không được ghi đè"):
        E.write_extra_csv("K01_test.csv", summary)


def test_extra_k01_random_trees_preserve_parent_cardinalities():
    from config_path.config_path import PROJECT_ROOT
    from models import K01_two_level as K
    from tools.experiments import extra_K01 as EK

    parent_of, parent_ids = K.load_tree(PROJECT_ROOT / "metadata" / "convention_tree.json")
    leaf_names = sorted(parent_of.keys())
    assert len(leaf_names) == 18 and len(parent_ids) == 5

    for seed in [42, 0, 1]:
        trees_a = EK.generate_random_trees(leaf_names, parent_of, parent_ids, seed=seed, num_trees=10)
        trees_b = EK.generate_random_trees(leaf_names, parent_of, parent_ids, seed=seed, num_trees=10)
        assert len(trees_a) == 10
        # Tái lập tất định với cùng seed
        assert [t["parent_of"] for t in trees_a] == [t["parent_of"] for t in trees_b]
        for idx, t in enumerate(trees_a):
            assert t["tree_id"] == idx
            # Giữ nguyên số lá của từng nhóm cha [4, 3, 2, 7, 2]
            counts = [t["parent_counts"][pid] for pid in parent_ids]
            assert counts == [4, 3, 2, 7, 2]


def test_extra_k01_rare_popular_median_definition_and_cli_args():
    from tools.experiments import extra_K01 as EK

    # 4 nhãn lá với support lần lượt là [10, 20, 40, 80] -> median = 30.0
    # Lá hiếm (< 30): lá 0 (10) và lá 1 (20); lá phổ biến (>= 30): lá 2 (40) và lá 3 (80)
    # Tạo 5 phim với nhãn lá để kiểm tra công thức:
    # Phim 0: chỉ lá 0 (hiếm) -> rare=True, popular=False
    # Phim 1: lá 1 (hiếm) + lá 3 (phổ biến) -> rare=True, popular=False
    # Phim 2: chỉ lá 2 (phổ biến) -> rare=False, popular=True
    # Phim 3: chỉ lá 3 (phổ biến) -> rare=False, popular=True
    # Phim 4: không nhãn -> rare=False, popular=True (phần bù của rare)
    labels = np.zeros((80, 4), dtype=bool)
    labels[:10, 0] = True
    labels[:20, 1] = True
    labels[:40, 2] = True
    labels[:80, 3] = True
    counts = np.ones(80, dtype=np.int64)

    test_items = np.array([
        [1, 0, 0, 0],  # item 0: leaf 0 (support 10 < 30) -> rare
        [0, 1, 0, 1],  # item 1: leaf 1 (support 20 < 30) & leaf 3 -> rare
        [0, 0, 1, 0],  # item 2: leaf 2 (support 40 >= 30) -> popular
        [0, 0, 0, 1],  # item 3: leaf 3 (support 80 >= 30) -> popular
        [0, 0, 0, 0],  # item 4: no leaf -> popular (~rare)
    ], dtype=bool)
    full_labels = np.vstack([test_items, labels])
    full_counts = np.concatenate([np.zeros(5, dtype=np.int64), counts])

    groups, meta = EK.build_rare_popular_groups(full_labels, full_counts, genre_names=["G0", "G1", "G2", "G3"])
    assert np.isclose(meta["median_leaf_support"], 30.0)
    assert meta["rare_leaf_names"] == ["G0", "G1"]
    assert [groups["rare_leaf"](i) for i in range(5)] == [True, True, False, False, False]
    assert [groups["popular_leaf"](i) for i in range(5)] == [False, False, True, True, True]

    # Kiểm tra CLI parser hỗ trợ cả --split validation và --split test
    args_val = EK.parse_args(["--split", "validation"])
    assert args_val.splits == ["validation"]
    args_test = EK.parse_args(["--split", "test"])
    assert args_test.splits == ["test"]
    args_both = EK.parse_args(["--splits", "validation", "test"])
    assert args_both.splits == ["validation", "test"]


def _make_locked_validation_metadata(dataset="ml-100k", g_map=None):
    """Tạo cấu trúc JSON metadata Validation chuẩn khớp 100% với K01_extra_metadata.json thực tế."""
    if g_map is None:
        g_map = {
            42: {"leaf": 0.95, "parent": 0.95, "mix": 0.95},
            0: {"leaf": 0.95, "parent": 0.95, "mix": 0.95},
            1: {"leaf": 0.90, "parent": 0.90, "mix": 0.95},
        }
    by_seed = {}
    for seed, level_dict in g_map.items():
        by_seed[str(seed)] = {
            "checkpoint": f"dummy_checkpoint_seed{seed}",
            "selected_g_on_validation": {
                lv: {"best_g": g_val, "best_validation_ndcg@10": 0.155 + 0.001 * idx}
                for idx, (lv, g_val) in enumerate(level_dict.items())
            },
            "convention_mix_overall_ndcg10": 0.135,
            "num_random_trees": 10,
            "num_random_trees_beating_convention": 3,
        }
    return {
        "dataset": dataset,
        "model": "BPRMF",
        "seeds": [42, 0, 1],
        "splits": ["validation"],
        "fixed_g": 0.5,
        "g_grid": [0.25, 0.5, 0.75, 0.9, 0.95],
        "num_random_trees_per_seed": 10,
        "random_tree_seed_formula": "np.random.default_rng(seed + 400)",
        "by_split": {
            "validation": {
                "group_definitions": {"median_leaf_support": 65.0},
                "random_tree_parent_counts": {
                    "action_adventure": 4,
                    "comedy_family": 3,
                    "drama_romance": 2,
                    "mystery_fantasy": 7,
                    "music_documentary": 2,
                },
                "by_seed": by_seed,
            }
        },
    }


def test_load_locked_g_from_real_and_synthetic_metadata(tmp_path):
    """Điều kiện 1 & 2: Đọc đúng 9 giá trị g* từ metadata thực tế (ML-100K & ML-1M) và báo lỗi khi thiếu/sai."""
    import json
    from config_path.config_path import PROJECT_ROOT
    from tools.experiments import extra_K01 as EK

    # 1. Kiểm tra đọc trực tiếp từ 2 file K01_extra_metadata.json thực tế đã khóa (Read-Only)
    meta_100k = PROJECT_ROOT / "results" / "K01_extra_metadata.json"
    locked_100k = EK.load_locked_g_from_metadata(meta_100k)
    assert set(locked_100k.keys()) == {42, 0, 1}
    for s in (42, 0, 1):
        assert set(locked_100k[s].keys()) == {"leaf", "parent", "mix"}
    assert locked_100k[42]["leaf"]["best_g"] == 0.95
    assert locked_100k[1]["leaf"]["best_g"] == 0.90
    assert locked_100k[1]["parent"]["best_g"] == 0.90
    assert locked_100k[1]["mix"]["best_g"] == 0.95

    meta_1m = PROJECT_ROOT / "results" / "ml-1m" / "K01_extra_metadata.json"
    locked_1m = EK.load_locked_g_from_metadata(meta_1m)
    assert set(locked_1m.keys()) == {42, 0, 1}
    for s in (42, 0, 1):
        for lv in ("leaf", "parent", "mix"):
            assert locked_1m[s][lv]["best_g"] == 0.95

    # 2. Kiểm tra dừng an toàn khi file metadata không tồn tại
    with pytest.raises(FileNotFoundError, match="Không tìm thấy metadata Validation"):
        EK.load_locked_g_from_metadata(tmp_path / "non_existent_metadata.json")

    # 3. Kiểm tra dừng an toàn khi thiếu nhánh by_split.validation
    bad_meta_path = tmp_path / "bad_meta.json"
    bad_meta_path.write_text(json.dumps({"by_split": {}}), encoding="utf-8")
    with pytest.raises(ValueError, match="by_split.validation"):
        EK.load_locked_g_from_metadata(bad_meta_path)

    # 4. Kiểm tra dừng an toàn khi thiếu 1 seed (chỉ có seed 42 và 0, thiếu seed 1)
    incomplete_seed = _make_locked_validation_metadata()
    del incomplete_seed["by_split"]["validation"]["by_seed"]["1"]
    bad_meta_path.write_text(json.dumps(incomplete_seed), encoding="utf-8")
    with pytest.raises(ValueError, match="seed '1'"):
        EK.load_locked_g_from_metadata(bad_meta_path)

    # 5. Kiểm tra dừng an toàn khi thiếu 1 phương pháp (thiếu 'parent' ở seed 0)
    incomplete_level = _make_locked_validation_metadata()
    del incomplete_level["by_split"]["validation"]["by_seed"]["0"]["selected_g_on_validation"]["parent"]
    bad_meta_path.write_text(json.dumps(incomplete_level), encoding="utf-8")
    with pytest.raises(ValueError, match="'parent'"):
        EK.load_locked_g_from_metadata(bad_meta_path)

    # 6. Kiểm tra dừng an toàn khi giá trị best_g là None, NaN, ngoài (0, 1] hoặc không thuộc G_GRID
    invalid_g = _make_locked_validation_metadata()
    invalid_g["by_split"]["validation"]["by_seed"]["42"]["selected_g_on_validation"]["mix"]["best_g"] = None
    bad_meta_path.write_text(json.dumps(invalid_g), encoding="utf-8")
    with pytest.raises(ValueError, match="best_g"):
        EK.load_locked_g_from_metadata(bad_meta_path)

    out_of_grid_g = _make_locked_validation_metadata()
    out_of_grid_g["by_split"]["validation"]["by_seed"]["42"]["selected_g_on_validation"]["mix"]["best_g"] = 0.88
    bad_meta_path.write_text(json.dumps(out_of_grid_g), encoding="utf-8")
    with pytest.raises(ValueError, match="G_GRID"):
        EK.load_locked_g_from_metadata(bad_meta_path)


def test_output_filenames_and_dataset_result_dirs():
    """Điều kiện 4, 5, 8: Kiểm tra tách biệt tên file Validation vs Test và thư mục kết quả ML-100K vs ML-1M."""
    from config_path.config_path import PROJECT_ROOT
    from tools.experiments import extra_K01 as EK

    val_files = EK.output_filenames_for_split("validation")
    test_files = EK.output_filenames_for_split("test")

    assert val_files == {
        "main_csv": "K01_extra_validation.csv",
        "main_summary_csv": "K01_extra_validation_summary.csv",
        "g_sweep_csv": "K01_extra_g_sweep.csv",
        "g_sweep_summary_csv": "K01_extra_g_sweep_summary.csv",
        "random_trees_csv": "K01_extra_random_trees.csv",
        "random_trees_summary_csv": "K01_extra_random_trees_summary.csv",
        "paired_csv": "K01_extra_paired.csv",
        "metadata_json": "K01_extra_metadata.json",
    }
    assert test_files == {
        "main_csv": "K01_extra_test.csv",
        "main_summary_csv": "K01_extra_test_summary.csv",
        "g_sweep_csv": None,
        "g_sweep_summary_csv": None,
        "random_trees_csv": "K01_extra_test_random_trees.csv",
        "random_trees_summary_csv": "K01_extra_test_random_trees_summary.csv",
        "paired_csv": "K01_extra_test_paired.csv",
        "metadata_json": "K01_extra_test_metadata.json",
    }

    # Không có bất kỳ tên file Test nào trùng với 8 file Validation đã khóa
    active_test_filenames = {v for v in test_files.values() if v is not None}
    assert active_test_filenames.isdisjoint(EK.VALIDATION_LOCKED_FILES)

    # Kiểm tra chốt chặn _write_split_csv không cho phép ghi vào bất kỳ file Validation nào khi split="test"
    for locked_name in EK.VALIDATION_LOCKED_FILES:
        with pytest.raises(ValueError, match="Chặn ghi đè tệp Validation đã khóa"):
            EK._write_split_csv(PROJECT_ROOT / "results", locked_name, [{"a": 1}], split="test")

    # Kiểm tra thư mục kết quả cho ml-100k và ml-1m
    assert EK.result_dir_for_dataset("ml-100k") == PROJECT_ROOT / "results"
    assert EK.result_dir_for_dataset("ml-1m") == PROJECT_ROOT / "results" / "ml-1m"


def test_test_and_validation_branches_with_synthetic_env(tmp_path, monkeypatch):
    """Điều kiện 3, 4, 5, 6, 7: Chạy toàn bộ pipeline trên môi trường giả lập trong tmp_path.

    Chứng minh:
    - Nhánh Validation hoạt động đúng như trước và tạo đủ 8 file Validation.
    - Nhánh Test không gọi best_on_validation(), đọc đúng 9 g* từ K01_extra_metadata.json,
      tạo đúng 6 file Test riêng và giữ nguyên 100% SHA-256 của cả 8 file Validation.
    """
    import hashlib
    import json
    from config_path.config_path import PROJECT_ROOT
    from models import K01_two_level as K
    from tools.experiments import extra_K01 as EK

    # Chuẩn bị protocol giả lập có cả validation_targets_by_group.json và test_targets_by_group.json
    # (Lưu ý: cả hai đều là dữ liệu giả lập 4 users x 6 items, hoàn toàn không chạm tới Test dataset thật!)
    proto_dir = tmp_path / "protocol"
    proto_dir.mkdir(parents=True, exist_ok=True)
    definitions = {
        "overall": {"label": "overall"},
        "long_tail_1_10": {"label": "Ít / long-tail (1–10)"},
        "very_few_1_5": {"label": "Rất ít (1–5)"},
        "warm_gt10": {"label": "Nhiều hơn (> 10)"},
    }
    synthetic_targets = {
        "overall": {"0": [1, 2], "1": [2], "2": [3], "3": [4, 5]},
        "long_tail_1_10": {"0": [2], "1": [2], "2": [3], "3": [4, 5]},
        "very_few_1_5": {"2": [3], "3": [4, 5]},
        "warm_gt10": {"0": [1]},
    }
    (proto_dir / "group_definitions.json").write_text(json.dumps(definitions), encoding="utf-8")
    (proto_dir / "validation_targets_by_group.json").write_text(json.dumps(synthetic_targets), encoding="utf-8")
    (proto_dir / "test_targets_by_group.json").write_text(json.dumps(synthetic_targets), encoding="utf-8")

    dummy_ds = DummyDataset(proto_dir)
    _, parent_ids = K.load_tree(PROJECT_ROOT / "metadata" / "convention_tree.json")
    genre_names = [
        "Action", "Adventure", "Animation", "Children's", "Comedy", "Crime",
        "Documentary", "Drama", "Fantasy", "Film-Noir", "Horror", "Musical",
        "Mystery", "Romance", "Sci-Fi", "Thriller", "War", "Western",
    ]
    assert len(parent_ids) == 5 and len(genre_names) == 18

    # Tạo dữ liệu đóng băng giả lập cho 3 seeds (4 users, 6 items, d=4, 18 genres)
    # Gán nhãn sao cho có cả nhãn support=2 (phổ biến) và support=1 (hiếm < median=1.5),
    # đảm bảo cả rare_leaf và popular_leaf đều có target users
    def fake_load_frozen(model_name="BPRMF", seed=42, tag="base", dataset_name="dummy"):
        rng = np.random.default_rng(int(seed) + 100)
        users = rng.normal(size=(4, 4)).astype(np.float64)
        items = rng.normal(size=(6, 4)).astype(np.float64)
        labels = np.zeros((6, 18), dtype=bool)
        # Genres 0, 1, 2 xuất hiện ở 2 items (support = 2 >= median 1.5 -> popular)
        labels[0, 0] = True
        labels[1, 0] = True
        labels[2, 1] = True
        labels[3, 1] = True
        labels[4, 2] = True
        labels[5, 2] = True
        # Genres 3, 4, 5 mỗi genre chỉ xuất hiện ở 1 item (support = 1 < median 1.5 -> rare)
        labels[1, 3] = True
        labels[3, 4] = True
        labels[5, 5] = True
        return E.FrozenData(
            dataset=dummy_ds,
            users=users,
            items=items,
            labels=labels,
            names=list(genre_names),
            counts=dummy_ds.item_train_counts(),
            bundle=None,
            config=dict(dummy_ds.config),
            seed=int(seed),
            checkpoint=f"synthetic_ckpt_seed_{seed}",
        )

    monkeypatch.setattr(E, "load_frozen", fake_load_frozen)

    out_dir = tmp_path / "results_synthetic"

    # Bước A: Chạy nhánh Validation vào out_dir
    rc_val = EK.main(["--split", "validation", "--num-random-trees", "2"], result_dir=out_dir)
    assert rc_val == 0

    # Kiểm tra đủ 8 file Validation đã được tạo và ghi lại SHA-256 của từng file
    val_hashes_before = {}
    for fname in EK.VALIDATION_LOCKED_FILES:
        fpath = out_dir / fname
        assert fpath.is_file(), f"Thiếu file Validation: {fname}"
        val_hashes_before[fname] = hashlib.sha256(fpath.read_bytes()).hexdigest()

    # Ghi đè các giá trị g* đặc trưng khác nhau vào K01_extra_metadata.json để kiểm chứng nhánh Test đọc đúng 9 g*
    custom_g_map = {
        42: {"leaf": 0.25, "parent": 0.75, "mix": 0.90},
        0: {"leaf": 0.75, "parent": 0.90, "mix": 0.95},
        1: {"leaf": 0.90, "parent": 0.95, "mix": 0.25},
    }
    meta_path = out_dir / "K01_extra_metadata.json"
    meta_data = json.loads(meta_path.read_text(encoding="utf-8"))
    for seed_int, lv_map in custom_g_map.items():
        for lv, g_val in lv_map.items():
            meta_data["by_split"]["validation"]["by_seed"][str(seed_int)]["selected_g_on_validation"][lv]["best_g"] = g_val
    meta_path.write_text(json.dumps(meta_data, indent=2, ensure_ascii=False), encoding="utf-8")
    val_hashes_before["K01_extra_metadata.json"] = hashlib.sha256(meta_path.read_bytes()).hexdigest()

    # Bước B: Cài bẫy vào E.best_on_validation -> nếu nhánh Test gọi best_on_validation sẽ nổ lỗi ngay lập tức
    def forbidden_best_on_validation(*args, **kwargs):
        raise AssertionError("Tuyệt đối không được gọi best_on_validation() khi chạy --split test!")

    monkeypatch.setattr(E, "best_on_validation", forbidden_best_on_validation)

    # Chạy nhánh Test trong cùng out_dir
    rc_test = EK.main(["--split", "test", "--num-random-trees", "2"], result_dir=out_dir)
    assert rc_test == 0

    # Kiểm tra 1: Toàn bộ 8 file Validation trong out_dir giữ nguyên tuyệt đối 100% SHA-256
    for fname, expected_hash in val_hashes_before.items():
        actual_hash = hashlib.sha256((out_dir / fname).read_bytes()).hexdigest()
        assert actual_hash == expected_hash, f"File Validation {fname} đã bị thay đổi khi chạy Test!"

    # Kiểm tra 2: Đủ 6 file đầu ra Test riêng biệt được tạo
    expected_test_files = [
        "K01_extra_test.csv",
        "K01_extra_test_summary.csv",
        "K01_extra_test_random_trees.csv",
        "K01_extra_test_random_trees_summary.csv",
        "K01_extra_test_paired.csv",
        "K01_extra_test_metadata.json",
    ]
    for tf in expected_test_files:
        assert (out_dir / tf).is_file(), f"Thiếu file đầu ra Test: {tf}"

    # Kiểm tra 3: K01_extra_test.csv và K01_extra_test_metadata.json sử dụng đúng 9 giá trị g* đã khóa
    test_meta = json.loads((out_dir / "K01_extra_test_metadata.json").read_text(encoding="utf-8"))
    assert test_meta["splits"] == ["test"]
    for seed_int, lv_map in custom_g_map.items():
        for lv, expected_g in lv_map.items():
            recorded_g = test_meta["by_split"]["test"]["by_seed"][str(seed_int)]["selected_g_on_validation"][lv]["best_g"]
            assert recorded_g == expected_g

    import csv
    with (out_dir / "K01_extra_test.csv").open("r", encoding="utf-8") as f:
        test_rows = list(csv.DictReader(f))
    best_g_rows = [r for r in test_rows if r["g_mode"] == "best_on_validation"]
    assert len(best_g_rows) > 0
    for r in best_g_rows:
        s_int = int(r["seed"])
        lv = r["level"]
        assert float(r["g"]) == custom_g_map[s_int][lv]
        assert r["split"] == "test"

