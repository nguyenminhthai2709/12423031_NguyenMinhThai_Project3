"""Kiểm thử bổ sung Tuần 2 cho đề tài K01:
1. Ví dụ tính tay Recall@10 và NDCG@10 với tập đích và danh sách top-10 đã biết.
2. Xử lý trường hợp không có phim đích hợp lệ (user không có đích trong nhóm hoặc nhóm rỗng).
3. Quy tắc loại phim đã tương tác dương (validation loại dương train; test loại dương train + validation, giữ đích test).
4. Quy tắc phá hòa cố định bằng hoán vị tie_break_permutation (seed=12345).
5. Đánh giá theo nhóm hỗ trợ giữ nguyên thứ tự bảng xếp hạng toàn bộ danh mục.
6. Khóa cây quy ước K01 (18 lá -> 5 cha) và kiểm thử parent_membership (bao gồm bắt lỗi ValueError và thống kê thực tế trên ML-100K).
"""

import math
import numpy as np
import pytest
import torch

from config_path.config_path import PROJECT_ROOT, verified_dataset_dir
from models import K01_two_level as K
from tools.experiments import common
from utility.utility_data.data_loader import Data
from utility.utility_train.batch_test import compute_rankings, rank_top_k, tie_break_permutation
from utility.utility_train.group_evaluator import evaluate_rankings, evaluate_slice, user_ndcg, user_recall


def test_hand_calculated_recall_at_10_and_ndcg_at_10():
    """Ví dụ tính tay Recall@10 và NDCG@10 với tập đích và danh sách top-10 đã biết.

    Giả sử danh sách top-10 của user u là: [10, 25, 3, 41, 7, 18, 99, 52, 8, 60] (vị trí 0..9, tức hạng 1..10).
    Tập đích thực tế của user u là T = {25, 7, 60, 120} (|T| = 4 phim đích).
    - Các phim đích xuất hiện trong top-10:
      + Phim 25 ở index 1 (hạng r = 2) -> đóng góp DCG = 1 / log2(2 + 1) = 1 / log2(3)
      + Phim 7  ở index 4 (hạng r = 5) -> đóng góp DCG = 1 / log2(5 + 1) = 1 / log2(6)
      + Phim 60 ở index 9 (hạng r = 10) -> đóng góp DCG = 1 / log2(10 + 1) = 1 / log2(11)
      + Phim 120 không nằm trong top-10 -> đóng góp 0
    - Recall@10 = 3 / 4 = 0.75
    - DCG@10 = 1/log2(3) + 1/log2(6) + 1/log2(11)
    - IDCG@10 (với min(|T|, 10) = 4 vị trí đầu): 1/log2(2) + 1/log2(3) + 1/log2(4) + 1/log2(5)
    - NDCG@10 = DCG@10 / IDCG@10
    """
    ranking_top10 = [10, 25, 3, 41, 7, 18, 99, 52, 8, 60]
    targets = [25, 7, 60, 120]

    expected_recall_10 = 3.0 / 4.0
    expected_dcg_10 = (1.0 / math.log2(3)) + (1.0 / math.log2(6)) + (1.0 / math.log2(11))
    expected_idcg_10 = (1.0 / math.log2(2)) + (1.0 / math.log2(3)) + (1.0 / math.log2(4)) + (1.0 / math.log2(5))
    expected_ndcg_10 = expected_dcg_10 / expected_idcg_10

    assert user_recall(ranking_top10, targets, 10) == pytest.approx(expected_recall_10, abs=1e-12)
    assert user_ndcg(ranking_top10, targets, 10) == pytest.approx(expected_ndcg_10, abs=1e-12)


def test_empty_targets_handling():
    """Kiểm tra xử lý khi không có phim đích hợp lệ:
    - Nếu một nhóm không có bất kỳ user nào có đích hợp lệ (targets rỗng), evaluate_slice trả về 0.0 cho mọi chỉ số,
      support = {'users': 0, 'targets': 0, 'items': 0} và exploratory = True.
    - Nếu một user có danh sách đích rỗng trong nhóm, user đó được loại khỏi mẫu số trung bình của nhóm.
    """
    rankings = {0: list(range(10)), 1: list(range(10, 20))}
    empty_slice = evaluate_slice(rankings, {0: [], 1: []}, ks=(10,))
    assert empty_slice["support"] == {"users": 0, "targets": 0, "items": 0}
    assert empty_slice["exploratory"] is True
    assert empty_slice["recall"]["10"] == 0.0
    assert empty_slice["ndcg"]["10"] == 0.0

    # User 0 có đích [0] (hạng 1 -> Recall@10 = 1.0, NDCG@10 = 1.0), User 1 không có đích trong nhóm
    partial_slice = evaluate_slice(rankings, {0: [0], 1: []}, ks=(10,))
    assert partial_slice["support"]["users"] == 1
    assert partial_slice["recall"]["10"] == 1.0
    assert partial_slice["ndcg"]["10"] == 1.0


def test_candidate_masking_rules_g1(tmp_path):
    """Kiểm tra quy tắc loại phim đã tương tác dương trên giao thức G1:
    - Validation: loại các phim dương trong train của user; KHÔNG loại đích validation hay đích test.
    - Test: loại các phim dương trong train VÀ validation của user; KHÔNG loại đích test.
    """
    (tmp_path / "train.txt").write_text("0 0 1 2\n1 3 4 5\n", encoding="utf-8")
    (tmp_path / "validation.txt").write_text("0 6 7\n1 8\n", encoding="utf-8")
    (tmp_path / "test.txt").write_text("0 8 9\n1 9\n", encoding="utf-8")

    data = Data(str(tmp_path), {"num_worker": 1})
    val_excluded_u0 = set(data.get_user_pos_items_for_evaluation(np.array([0]), "validation")[0])
    test_excluded_u0 = set(data.get_user_pos_items_for_evaluation(np.array([0]), "test")[0])

    # Validation của user 0 chỉ loại train {0, 1, 2}
    assert val_excluded_u0 == {0, 1, 2}
    # Test của user 0 loại train {0, 1, 2} hợp với validation {6, 7}, và không chứa đích test {8, 9}
    assert test_excluded_u0 == {0, 1, 2, 6, 7}
    assert not (test_excluded_u0 & {8, 9})

    # Cho điểm các phim bị loại cực cao (100.0), kiểm tra chúng không bao giờ lọt vào bảng xếp hạng
    def high_masked_scores(users):
        s = torch.zeros((len(users), data.num_items), dtype=torch.float32)
        s[:, [0, 1, 2, 6, 7]] = 100.0
        s[:, 8] = 5.0
        s[:, 9] = 4.0
        return s

    test_rankings = compute_rankings(data, high_masked_scores, "test", k=5, batch_size=2, tiebreak_seed=12345)
    assert test_rankings[0][:2] == [8, 9]
    assert set(test_rankings[0]).isdisjoint({0, 1, 2, 6, 7})


def test_fixed_tie_break_across_runs_and_scores():
    """Khi nhiều phim có điểm bằng nhau, thứ tự phá hòa tuân theo đúng tie_break_permutation(num_items, 12345)."""
    num_items = 15
    perm = tie_break_permutation(num_items, 12345)
    # Điểm bằng nhau cho mọi phim ứng viên, trừ phim 0 và 1 bị loại
    scores = torch.full((1, num_items), 3.14, dtype=torch.float32)
    top10_run1 = rank_top_k(scores, [np.array([0, 1])], 10, perm)[0].tolist()
    top10_run2 = rank_top_k(scores, [np.array([0, 1])], 10, tie_break_permutation(num_items, 12345))[0].tolist()

    expected_order = [int(item) for item in perm if item not in {0, 1}][:10]
    assert top10_run1 == expected_order
    assert top10_run2 == expected_order


def test_group_evaluation_preserves_full_catalog_ranking():
    """Đánh giá theo nhóm giữ nguyên bảng xếp hạng toàn bộ danh mục, chỉ thay tập đích của từng nhóm."""
    # Bảng xếp hạng cố định toàn danh mục cho user 0: [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
    full_ranking = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
    rankings = {0: list(full_ranking)}
    # Đích toàn bộ: {20 (hạng 2), 50 (hạng 5)}; Nhóm very_few_1_5 chỉ có {50 (vẫn ở hạng 5 trên bảng xếp hạng gốc)}
    targets_by_group = {
        "overall": {0: [20, 50]},
        "very_few_1_5": {0: [50]},
        "warm_gt10": {0: [20]},
    }
    res = evaluate_rankings(rankings, targets_by_group, ks=(10,))
    # Bảng xếp hạng gốc không bị thay đổi sau khi gọi evaluate_rankings
    assert rankings[0] == full_ranking

    # Với very_few_1_5, phim 50 vẫn tính ở hạng 5 (index 4 -> DCG = 1/log2(6)), IDCG = 1/log2(2) = 1.0
    # (Nếu xếp hạng lại chỉ trong nhóm very_few_1_5 thì NDCG đã bị thổi phồng, ở đây giữ nguyên hạng 5 trên toàn danh mục)
    assert res["very_few_1_5"]["recall"]["10"] == 1.0
    assert res["very_few_1_5"]["ndcg"]["10"] == pytest.approx(1.0 / math.log2(6), abs=1e-12)

    # Với warm_gt10, phim 20 vẫn tính ở hạng 2 (index 1 -> DCG = 1/log2(3)), IDCG = 1.0
    assert res["warm_gt10"]["recall"]["10"] == 1.0
    assert res["warm_gt10"]["ndcg"]["10"] == pytest.approx(1.0 / math.log2(3), abs=1e-12)


def test_k01_parent_membership_validation_and_ml100k_tree_stats():
    """Kiểm tra hàm parent_membership của K01:
    - Báo lỗi ValueError nếu có tên lá không thuộc cây quy ước.
    - Thống kê thực tế trên tập MovieLens 100K (1.008 phim, 18 lá -> 5 cha).
    """
    parent_of, parent_ids = K.load_tree(PROJECT_ROOT / "metadata" / "convention_tree.json")
    with pytest.raises(ValueError):
        K.parent_membership(np.zeros((2, 2), dtype=bool), ["Action", "UnknownLeaf"], parent_of, parent_ids)

    data = Data(str(verified_dataset_dir("ml-100k")), {"num_worker": 1})
    labels, names = common.item_labels(data)
    membership = K.parent_membership(labels, names, parent_of, parent_ids)

    assert labels.shape == (1008, 18)
    assert membership.shape == (1008, 5)
    assert membership.dtype == np.bool_
    # Phim không có nhãn lá nào thì cũng không thuộc nút cha nào
    items_without_leaf = int((labels.sum(axis=1) == 0).sum())
    items_without_parent = int((membership.sum(axis=1) == 0).sum())
    assert items_without_leaf == 1
    assert items_without_parent == 1
    # Số phim có từ 2 lá trở lên cùng thuộc 1 cha (ví dụ Action + Adventure cùng thuộc action_adventure)
    same_parent_overlap = int((labels.sum(axis=1) > membership.sum(axis=1)).sum())
    assert same_parent_overlap > 0

