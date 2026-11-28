"""Kiểm thử đơn vị Tuần 4–5 cho đề tài K01 (models/K01_two_level.py):
1. Prototype lá bằng ví dụ tính tay.
2. Prototype cha bằng trung bình trực tiếp các phim con phân biệt.
3. Phim có hai nhãn lá cùng cha không bị đếm hai lần (cả khi tính prototype cha lẫn khi gộp vector cha của phim).
4. Prototype hỗn hợp đúng công thức 0.5 * pooled_leaf + 0.5 * pooled_parent rồi mới cân thang G2 một lần.
5. Phim thiếu metadata (hàng nhãn toàn 0) trả về vector 0, valid = False, và quay về CF khi trộn P.mix.
6. Node lá hoặc node cha không có phim hỗ trợ train (support = 0) được bỏ qua an toàn, không chia cho 0.
7. Không phát sinh NaN hoặc Inf (trên dữ liệu giả lập và trên vector đóng băng BPR-MF thực tế).
8. Shape và kiểu dữ liệu đầu ra chính xác.
9. Không làm thay đổi item_vectors, item_labels, membership, train_counts đầu vào và giữ nguyên thứ tự mã phim.
10. Kiểm tra tính đúng đắn của mảng boolean valid mask và bắt lỗi ValueError khi level không hợp lệ.
"""

import numpy as np
import pytest

from config_path.config_path import PROJECT_ROOT
from models import K01_two_level as K
from tools.experiments import common
from utility.utility_function import prototype as P
from utility.utility_train import posthoc


def _hand_example_data():
    """Ví dụ nhỏ 4 phim, 3 nhãn lá (A, B cùng thuộc cha p; C thuộc cha q), không gian 2 chiều:
    - Phim 0: vector [3, 0], nhãn {A, B} (2 lá cùng cha p), count = 2 (> 0)
    - Phim 1: vector [0, 3], nhãn {A}, count = 1 (> 0)
    - Phim 2: vector [3, 3], nhãn {B, C} (thuộc cả cha p và cha q), count = 3 (> 0)
    - Phim 3: vector [1, 1], không có nhãn {}, count = 1 (> 0)
    """
    names = ["A", "B", "C"]
    parent_of = {"A": "p", "B": "p", "C": "q"}
    parent_ids = ["p", "q"]
    items = np.array([
        [3.0, 0.0],
        [0.0, 3.0],
        [3.0, 3.0],
        [1.0, 1.0],
    ], dtype=np.float64)
    labels = np.array([
        [True, True, False],   # Phim 0: A, B
        [True, False, False],  # Phim 1: A
        [False, True, True],   # Phim 2: B, C
        [False, False, False], # Phim 3: thiếu metadata
    ], dtype=bool)
    counts = np.array([2, 1, 3, 1], dtype=np.int64)
    membership = K.parent_membership(labels, names, parent_of, parent_ids)
    return items, labels, membership, counts, names, parent_of, parent_ids


def test_1_leaf_prototype_hand_calculated():
    """1. Kiểm tra vector taxonomy cấp lá ('leaf') bằng ví dụ tính tay từng bước."""
    items, labels, membership, counts, _, _, _ = _hand_example_data()
    # Tính tay:
    # - Lá A có phim train {0, 1} -> proto_A = ([3, 0] + [0, 3]) / 2 = [1.5, 1.5]
    # - Lá B có phim train {0, 2} -> proto_B = ([3, 0] + [3, 3]) / 2 = [3.0, 1.5]
    # - Lá C có phim train {2}    -> proto_C = [3.0, 3.0]
    # Gộp đều các lá hợp lệ của từng phim (pooled_leaf):
    # - Phim 0 (A, B): 0.5 * [1.5, 1.5] + 0.5 * [3.0, 1.5] = [2.25, 1.5]
    # - Phim 1 (A):    [1.5, 1.5]
    # - Phim 2 (B, C): 0.5 * [3.0, 1.5] + 0.5 * [3.0, 3.0] = [3.0, 2.25]
    # - Phim 3 (-):    [0.0, 0.0]
    expected_pooled_leaf = np.array([
        [2.25, 1.5],
        [1.5, 1.5],
        [3.0, 2.25],
        [0.0, 0.0],
    ], dtype=np.float64)
    expected_scaled, expected_valid = P.scale_like_items(expected_pooled_leaf, items, counts)

    leaf_vec, valid = K.two_level_vectors(items, labels, membership, counts, "leaf")
    assert valid.tolist() == [True, True, True, False]
    assert valid.tolist() == expected_valid.tolist()
    assert np.allclose(leaf_vec, expected_scaled, atol=1e-12)


def test_2_parent_prototype_direct_mean_of_children():
    """2. Kiểm tra vector taxonomy cấp cha ('parent') tính trực tiếp từ tập phim con phân biệt."""
    items, labels, membership, counts, _, _, _ = _hand_example_data()
    # Tính tay:
    # - Cha p có tập phim con phân biệt {0, 1, 2} -> proto_p = ([3, 0] + [0, 3] + [3, 3]) / 3 = [2.0, 2.0]
    #   (Lưu ý: trung bình đều 2 tâm lá A và B sẽ là 0.5*[1.5, 1.5] + 0.5*[3.0, 1.5] = [2.25, 1.5] != [2.0, 2.0])
    # - Cha q có tập phim con phân biệt {2} -> proto_q = [3.0, 3.0]
    # Gộp đều các cha phân biệt của từng phim (pooled_parent):
    # - Phim 0 (thuộc p):    [2.0, 2.0]
    # - Phim 1 (thuộc p):    [2.0, 2.0]
    # - Phim 2 (thuộc p, q): 0.5 * [2.0, 2.0] + 0.5 * [3.0, 3.0] = [2.5, 2.5]
    # - Phim 3 (-):          [0.0, 0.0]
    expected_pooled_parent = np.array([
        [2.0, 2.0],
        [2.0, 2.0],
        [2.5, 2.5],
        [0.0, 0.0],
    ], dtype=np.float64)
    expected_scaled, expected_valid = P.scale_like_items(expected_pooled_parent, items, counts)

    parent_vec, valid = K.two_level_vectors(items, labels, membership, counts, "parent")
    assert valid.tolist() == [True, True, True, False]
    assert valid.tolist() == expected_valid.tolist()
    assert np.allclose(parent_vec, expected_scaled, atol=1e-12)


def test_3_multi_leaf_same_parent_no_double_counting():
    """3. Phim có 2 nhãn lá cùng thuộc 1 cha (Phim 0 có cả A và B thuộc p, và giả sử thêm lá D thuộc q):
    Khi gộp ở cấp cha, cha p chỉ được tính trọng số 1 lần (chia đều cho các cha phân biệt p và q, tức 0.5 - 0.5),
    chứ không phải 2/3 cho p và 1/3 cho q.
    """
    names = ["A", "B", "D"]
    parent_of = {"A": "p", "B": "p", "D": "q"}
    parent_ids = ["p", "q"]
    # Phim 0 có cả A, B (cùng cha p) và D (cha q)
    labels = np.array([
        [True, True, True],
        [True, False, False],
        [False, False, True],
    ], dtype=bool)
    items = np.array([
        [2.0, 0.0],
        [4.0, 0.0],
        [0.0, 6.0],
    ], dtype=np.float64)
    counts = np.array([1, 1, 1], dtype=np.int64)
    membership = K.parent_membership(labels, names, parent_of, parent_ids)
    # Phim 0 thuộc cha p (1 lần) và cha q (1 lần) -> membership[0] = [True, True]
    assert membership[0].tolist() == [True, True]
    # proto_p = trung bình phim {0, 1} = [3.0, 0.0]
    # proto_q = trung bình phim {0, 2} = [1.0, 3.0]
    # Phim 0 gộp đều 2 cha phân biệt p và q: 0.5 * [3.0, 0.0] + 0.5 * [1.0, 3.0] = [2.0, 1.5]
    # (Nếu đếm lặp p 2 lần thì ra (2/3)*[3,0] + (1/3)*[1,3] = [7/3, 1.0] -> SAI)
    parent_vec, valid = K.two_level_vectors(items, labels, membership, counts, "parent")
    expected_pooled = np.array([
        [2.0, 1.5],
        [3.0, 0.0],
        [1.0, 3.0],
    ], dtype=np.float64)
    expected_scaled, _ = P.scale_like_items(expected_pooled, items, counts)
    assert valid.tolist() == [True, True, True]
    assert np.allclose(parent_vec, expected_scaled, atol=1e-12)


def test_4_mix_prototype_formula_and_single_scaling():
    """4. Prototype hỗn hợp ('mix') bằng đúng cân thang G2 của (0.5 * pooled_leaf + 0.5 * pooled_parent),
    KHÔNG cân thang riêng từng nhánh trước khi cộng.
    """
    items, labels, membership, counts, _, _, _ = _hand_example_data()
    # Từ test 1 và test 2:
    # pooled_leaf[0]   = [2.25, 1.5] (độ dài = 2.704163)
    # pooled_parent[0] = [2.0, 2.0]  (độ dài = 2.828427)
    # pooled_mix[0]    = 0.5 * [2.25, 1.5] + 0.5 * [2.0, 2.0] = [2.125, 1.75]
    expected_pooled_mix = np.array([
        [2.125, 1.75],
        [1.75, 1.75],
        [2.75, 2.375],
        [0.0, 0.0],
    ], dtype=np.float64)
    expected_mix, _ = P.scale_like_items(expected_pooled_mix, items, counts)

    mix_vec, valid = K.two_level_vectors(items, labels, membership, counts, "mix")
    assert valid.tolist() == [True, True, True, False]
    assert np.allclose(mix_vec, expected_mix, atol=1e-12)

    # Chứng minh khác biệt với việc cân thang riêng từng cấp trước khi trung bình:
    leaf_scaled, _ = K.two_level_vectors(items, labels, membership, counts, "leaf")
    parent_scaled, _ = K.two_level_vectors(items, labels, membership, counts, "parent")
    wrong_pre_scaled, _ = P.scale_like_items(0.5 * leaf_scaled + 0.5 * parent_scaled, items, counts)
    assert not np.allclose(mix_vec[0], wrong_pre_scaled[0])


def test_5_missing_metadata_fallback_to_cf():
    """5. Phim thiếu metadata (không có nhãn lá nào) có vector taxonomy = 0, valid = False,
    và khi đi qua P.mix(items, taxonomy, g=0.5, valid) giữ nguyên 100% vector CF gốc.
    """
    items, labels, membership, counts, _, _, _ = _hand_example_data()
    for level in ("leaf", "parent", "mix"):
        tax, valid = K.two_level_vectors(items, labels, membership, counts, level)
        assert valid[3] == False  # noqa: E712
        assert np.allclose(tax[3], [0.0, 0.0])
        mixed = P.mix(items, tax, 0.5, valid)
        assert np.allclose(mixed[3], items[3], atol=1e-12)


def test_6_zero_support_node_handling():
    """6. Khi một nhãn lá hoặc node cha không có phim train hỗ trợ (train_counts = 0 cho mọi phim thuộc nhãn đó),
    hệ thống không chia cho 0, bỏ qua nhãn rỗng khi gộp, và nếu phim chỉ có nhãn rỗng thì valid = False.
    """
    # 3 lá: L0 (có train), L1 (không có phim train nào), L2 (không có phim train nào)
    # Cha P0 gồm {L0, L1}, Cha P1 gồm {L2} (P1 không có phim train nào)
    items = np.array([
        [4.0, 0.0],  # Phim 0: count = 5, thuộc L0
        [0.0, 4.0],  # Phim 1: count = 0 (chưa có tương tác train), thuộc L0 và L1
        [2.0, 2.0],  # Phim 2: count = 0, chỉ thuộc L2 (nút cha P1 có support = 0)
    ], dtype=np.float64)
    labels = np.array([
        [True, False, False],
        [True, True, False],
        [False, False, True],
    ], dtype=bool)
    membership = np.array([
        [True, False],
        [True, False],
        [False, True],
    ], dtype=bool)
    counts = np.array([5, 0, 0], dtype=np.int64)

    for level in ("leaf", "parent", "mix"):
        vec, valid = K.two_level_vectors(items, labels, membership, counts, level)
        assert np.isfinite(vec).all()
        # Phim 0 và Phim 1 vẫn có nhãn hợp lệ L0 (support=1) và cha P0 (support=1) -> valid = True
        # Phim 2 chỉ thuộc L2 (support=0) và P1 (support=0) -> không có nhãn hợp lệ -> valid = False
        assert valid.tolist() == [True, True, False]
        assert np.allclose(vec[2], [0.0, 0.0])


def test_7_no_nan_or_inf_including_real_bprmf_embeddings():
    """7. Kiểm tra không phát sinh NaN hoặc Inf trên cả dữ liệu biên và dữ liệu thực tế MovieLens 100K (3 seed)."""
    parent_of, parent_ids = K.load_tree(PROJECT_ROOT / "metadata" / "convention_tree.json")
    for seed in (42, 0, 1):
        bundle = common.load_base("BPRMF", seed, tag="base")
        _, items = posthoc.frozen_embeddings(bundle)
        labels, names = common.item_labels(bundle.dataset)
        counts = bundle.dataset.item_train_counts()
        membership = K.parent_membership(labels, names, parent_of, parent_ids)
        med_norm = P.median_train_norm(items, counts)
        for level in ("leaf", "parent", "mix"):
            tax, valid = K.two_level_vectors(items, labels, membership, counts, level)
            assert np.isfinite(tax).all(), f"NaN/Inf ở seed={seed}, level={level}"
            # Có đúng 1 phim không có nhãn thể loại trên ML-100K -> 1007 phim True, 1 phim False
            assert int(valid.sum()) == 1007
            assert int((~valid).sum()) == 1
            # Độ lớn của mọi phim hợp lệ phải xấp xỉ trung vị độ lớn phim train
            norms = np.linalg.norm(tax[valid], axis=1)
            assert np.allclose(norms, med_norm, rtol=1e-5, atol=1e-6)
            assert np.allclose(tax[~valid], 0.0)


def test_8_output_shapes_and_dtypes():
    """8. Kiểm tra shape và dtype của đầu ra khớp chính xác với số phim và số chiều của item_vectors."""
    rng = np.random.RandomState(42)
    num_items, dim, num_leaves, num_parents = 25, 16, 8, 3
    items = rng.randn(num_items, dim).astype(np.float32)
    labels = rng.randint(0, 2, size=(num_items, num_leaves)).astype(bool)
    membership = rng.randint(0, 2, size=(num_items, num_parents)).astype(bool)
    counts = rng.randint(1, 10, size=num_items)

    for level in ("leaf", "parent", "mix"):
        vec, valid = K.two_level_vectors(items, labels, membership, counts, level)
        assert isinstance(vec, np.ndarray)
        assert isinstance(valid, np.ndarray)
        assert vec.shape == (num_items, dim)
        assert valid.shape == (num_items,)
        assert vec.dtype == np.float64
        assert valid.dtype == np.bool_


def test_9_input_immutability_and_item_order():
    """9. Kiểm tra hàm không làm thay đổi các mảng đầu vào và bảo toàn thứ tự mã phim."""
    items, labels, membership, counts, _, _, _ = _hand_example_data()
    items_copy = items.copy()
    labels_copy = labels.copy()
    membership_copy = membership.copy()
    counts_copy = counts.copy()

    for level in ("leaf", "parent", "mix"):
        vec, valid = K.two_level_vectors(items, labels, membership, counts, level)
        assert np.array_equal(items, items_copy)
        assert np.array_equal(labels, labels_copy)
        assert np.array_equal(membership, membership_copy)
        assert np.array_equal(counts, counts_copy)

        # Kiểm tra hoán vị hàng đầu vào thì đầu ra cũng hoán vị đúng theo thứ tự mã phim đó
        perm = np.array([2, 0, 3, 1])
        vec_perm, valid_perm = K.two_level_vectors(
            items[perm], labels[perm], membership[perm], counts[perm], level
        )
        assert np.allclose(vec_perm, vec[perm], atol=1e-12)
        assert np.array_equal(valid_perm, valid[perm])


def test_10_valid_mask_and_invalid_level_error():
    """10. Kiểm tra tính đúng đắn của valid mask trong các trường hợp đặc biệt và bắt lỗi ValueError khi level sai."""
    items, labels, membership, counts, _, _, _ = _hand_example_data()
    with pytest.raises(ValueError):
        K.two_level_vectors(items, labels, membership, counts, "root")
    with pytest.raises(ValueError):
        K.two_level_vectors(items, labels, membership, counts, "invalid_level")

    # Trường hợp 2 prototype đối xứng triệt tiêu nhau về [0, 0] -> norm = 0 <= EPSILON -> valid phải là False
    # Phim 0 (count=1) tạo proto lá 0 = [1, 0]; Phim 1 (count=1) tạo proto lá 1 = [-1, 0];
    # Phim 2 (count=0) thuộc cả lá 0 và lá 1 -> trung bình 2 proto = [0, 0] -> valid = False
    cancel_items = np.array([[1.0, 0.0], [-1.0, 0.0], [0.0, 2.0]], dtype=np.float64)
    cancel_labels = np.array([
        [True, False],
        [False, True],
        [True, True],
    ], dtype=bool)
    cancel_membership = np.array([[True], [True], [True]], dtype=bool)
    cancel_counts = np.array([1, 1, 0], dtype=np.int64)
    leaf_vec, leaf_valid = K.two_level_vectors(
        cancel_items, cancel_labels, cancel_membership, cancel_counts, "leaf"
    )
    assert leaf_valid.tolist() == [True, True, False]
    assert np.allclose(leaf_vec[2], [0.0, 0.0])
