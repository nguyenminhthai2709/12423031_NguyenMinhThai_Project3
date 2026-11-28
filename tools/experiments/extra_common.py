"""Công cụ dùng chung cho thí nghiệm bổ sung (tools/experiments/extra_common.py).

Tái sử dụng trực tiếp các hàm lõi trong `tools.experiments.common`, `utility.utility_train.posthoc`,
`utility.utility_train.group_evaluator` và `utility.utility_function.prototype`:
- `SEEDS`: `[42, 0, 1]` thống nhất với cấu hình K01.
- `EXTRA_KS`: `[10, 20, 100]` (bổ sung `@100` bên cạnh `@10, @20`).
- `load_frozen(model_name, seed, ...)`: nạp checkpoint đã huấn luyện và trích xuất vector đóng băng.
- `best_on_validation(dataset, options, ...)`: chọn tham số (ví dụ hệ số trộn g) trên Validation,
  mặc định theo `overall` `ndcg@10`, có quy tắc phá hòa tất định, không dùng Test.
- `measure(dataset, scores, split, extra_groups=None, ...)`: gọi `common.evaluate()` với `top_K = [10, 20, 100]`
  và `keep_per_user=True`, hỗ trợ nhóm `overall`, các nhóm giao thức G1 và các nhóm bổ sung (`extra_groups`).
- `Paired`: lưu kết quả `per_user` của từng phương pháp, gộp trung bình các bản lặp cây ngẫu nhiên trong cùng
  `(seed, user)` trước khi so sánh (không coi 10 cây ngẫu nhiên là 10 quan sát người dùng độc lập),
  tính chênh lệch ghép cặp trên tập user chung (`n_users`, `mean_diff`, `std_diff`, `improved_ratio`).
- `summarize(records, ...)`: tổng hợp `mean` và `sample SD (ddof=1)` theo phương pháp, nhóm và chỉ số,
  xuất CSV riêng cho thí nghiệm bổ sung và bảo vệ không ghi đè các tệp CSV chính thức.
"""

from collections import namedtuple
import csv
import json
from pathlib import Path
import sys

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config_path.config_path import DATASET_NAME, RESULT_DIR, relative_to_project  # noqa: E402
from tools.experiments import common  # noqa: E402
from utility.utility_train import posthoc  # noqa: E402

SEEDS = [42, 0, 1]
EXTRA_KS = [10, 20, 100]
DEFAULT_METRICS = (
    "recall@10",
    "ndcg@10",
    "recall@20",
    "ndcg@20",
    "recall@100",
    "ndcg@100",
    "precision@10",
    "precision@20",
    "precision@100",
)

# Danh sách các tệp CSV chính thức tuyệt đối không được ghi đè từ thí nghiệm bổ sung
PROTECTED_CSV_NAMES = frozenset({
    "K01_validation.csv",
    "K01_test.csv",
    "K01_tree_coverage.csv",
    "K01_node_support.csv",
})

_FrozenBase = namedtuple("FrozenData", ["dataset", "users", "items", "labels", "names", "counts"])
ValidationSelection = namedtuple("ValidationSelection", ["best_g", "best_score", "best_measurement", "history"])


class FrozenData(_FrozenBase):
    """Dữ liệu đóng băng trích xuất từ checkpoint mô hình nền.

    Hỗ trợ cả giải nén tuple 6 phần tử:
        dataset, users, items, labels, names, counts = load_frozen("BPRMF", 42)
    lẫn truy cập thuộc tính mở rộng: `.bundle`, `.config`, `.seed`, `.checkpoint`.
    """

    def __new__(cls, dataset, users, items, labels, names, counts, bundle=None, config=None, seed=None, checkpoint=None):
        instance = super().__new__(cls, dataset, users, items, labels, names, counts)
        instance.bundle = bundle
        instance.config = config
        instance.seed = seed
        instance.checkpoint = checkpoint
        return instance


class Measurement(dict):
    """Kết quả đánh giá từ `measure()`, kế thừa `dict` (cấu trúc `result` của `common.evaluate`).

    - Truy cập như dict chuẩn: `m["overall"]["ndcg"]["10"]`, `m["overall"]["per_user"][u]["ndcg@10"]`.
    - Thuộc tính tiện ích:
        + `m.result`: dict kết quả theo từng nhóm.
        + `m.definitions`: dict mô tả tên nhóm từ `common.evaluate`.
        + `m.config`: dict cấu hình đã dùng để đánh giá.
        + `m.per_user`: `{group: {user_id: {metric_name: float}}}`.
    - Phương thức:
        + `m.metric_value(metric="ndcg@10", group="overall")`: lấy giá trị float của chỉ số tổng hợp.
        + `m.to_rows(**extra)`: chuyển thành danh sách dòng phẳng qua `common.rows(...)`.
    """

    def __init__(self, result, definitions, config):
        super().__init__(result)
        self.result = result
        self.definitions = definitions
        self.config = dict(config)
        self.per_user = {
            group: dict(values.get("per_user", {}))
            for group, values in result.items()
        }

    def metric_value(self, metric="ndcg@10", group="overall"):
        if group not in self:
            raise KeyError("Nhóm {!r} không có trong kết quả đánh giá".format(group))
        metric_name, k_str = _split_metric_name(metric)
        return float(self[group][metric_name][k_str])

    def to_rows(self, **extra):
        return common.rows(self, self.definitions, self.config, **extra)


def _split_metric_name(metric):
    text = str(metric).strip().lower()
    if "@" not in text:
        raise ValueError("Tên chỉ số phải có dạng '<metric>@<K>' (ví dụ 'ndcg@10'), nhận được: {!r}".format(metric))
    name, k_str = text.split("@", 1)
    if name not in ("recall", "ndcg", "precision") or not k_str.isdigit():
        raise ValueError("Chỉ số không hợp lệ: {!r}".format(metric))
    return name, str(int(k_str))


def _resolve_score_fn(scores):
    """Chuyển đổi `scores` sang hàm `score_fn(batch)` tương thích với `common.evaluate`."""
    if callable(scores):
        return scores
    if isinstance(scores, tuple) and len(scores) == 2:
        user_vectors, item_vectors = scores
        return common.dot_scores(user_vectors, item_vectors)
    arr = np.asarray(scores, dtype=np.float64)
    if arr.ndim == 2:
        return common.matrix_scores(arr)
    raise ValueError("scores phải là hàm score_fn(batch), cặp (user_vectors, item_vectors) hoặc ma trận 2D [users x items]")


def _build_eval_config(dataset, config=None, ks=EXTRA_KS):
    base = {}
    if getattr(dataset, "config", None):
        base.update(dataset.config)
    if config:
        base.update(config)
    base.setdefault("dataset", getattr(dataset, "dataset_name", DATASET_NAME))
    base.setdefault("tiebreak_seed", 12345)
    base.setdefault("test_batch_size", 1024)
    base.setdefault("candidate_policy", "all")
    ks_list = [int(k) for k in ks]
    for required_k in (10, 20, 100):
        if required_k not in ks_list:
            ks_list.append(required_k)
    ks_list = sorted(set(ks_list))
    base["top_K"] = json.dumps(ks_list)
    return base


def load_frozen(model_name="BPRMF", seed=42, tag="base", dataset_name=DATASET_NAME):
    """Nạp checkpoint mô hình nền đã huấn luyện và trích xuất vector đóng băng cùng nhãn thể loại.

    Không huấn luyện lại mô hình. Trả về `FrozenData(dataset, users, items, labels, names, counts)`.
    """
    bundle = common.load_base(model_name, seed, tag=tag, dataset_name=dataset_name)
    dataset = bundle.dataset
    users, items = posthoc.frozen_embeddings(bundle)
    resolved_ds_name = bundle.config.get("dataset", dataset_name)
    labels, names = common.item_labels(dataset, dataset_name=resolved_ds_name)
    counts = dataset.item_train_counts()
    return FrozenData(
        dataset=dataset,
        users=users,
        items=items,
        labels=labels,
        names=names,
        counts=counts,
        bundle=bundle,
        config=dict(bundle.config),
        seed=int(seed),
        checkpoint=str(bundle.run_dir),
    )


def rare_popular_leaf_groups(item_labels, train_counts, rare_max_support=30, popular_min_support=100):
    """Tạo từ điển `extra_groups` cho `measure()` phân loại phim theo kích thước hỗ trợ của nhãn lá.

    - `rare_leaf`: phim có ít nhất một nhãn lá hiếm (`0 < support <= rare_max_support`).
    - `popular_leaf`: phim không có nhãn lá hiếm và có ít nhất một nhãn lá phổ biến (`support >= popular_min_support`).
    """
    labels = np.asarray(item_labels, dtype=bool)
    active_train = (np.asarray(train_counts) > 0)[:, None]
    support = (labels & active_train).sum(axis=0).astype(np.int64)

    rare_leaf_mask = (support > 0) & (support <= int(rare_max_support))
    popular_leaf_mask = support >= int(popular_min_support)

    item_has_rare = (labels & rare_leaf_mask[None, :]).any(axis=1)
    item_has_popular_only = (~item_has_rare) & (labels & popular_leaf_mask[None, :]).any(axis=1)

    return {
        "rare_leaf": lambda item_id: bool(item_has_rare[int(item_id)]),
        "popular_leaf": lambda item_id: bool(item_has_popular_only[int(item_id)]),
    }


def measure(dataset, scores, split, extra_groups=None, config=None, ks=EXTRA_KS):
    """Đánh giá `scores` trên `split` bằng `common.evaluate()` với `top_K = [10, 20, 100]` và `keep_per_user=True`.

    Tham số:
    - `dataset`: đối tượng `Data` (hoặc đối tượng tương thích với `common.evaluate`).
    - `scores`: hàm `score_fn(batch)`, cặp `(user_vectors, item_vectors)`, hoặc ma trận 2D `[users x items]`.
    - `split`: `"validation"` hoặc `"test"`.
    - `extra_groups`: từ điển `{group_name: predicate(item_id) -> bool}` để đánh giá thêm nhóm nhãn hiếm/phổ biến.
    - `config`: từ điển cấu hình tùy chọn.
    - `ks`: danh sách ngưỡng K (mặc định đảm bảo có `[10, 20, 100]`).

    Trả về đối tượng `Measurement` chứa cả chỉ số tổng hợp và `per_user` cho từng nhóm.
    """
    if split not in ("validation", "test"):
        raise ValueError("split phải là 'validation' hoặc 'test', nhận được: {!r}".format(split))
    eval_config = _build_eval_config(dataset, config=config, ks=ks)
    score_fn = _resolve_score_fn(scores)
    result, definitions = common.evaluate(
        dataset,
        eval_config,
        score_fn,
        split,
        keep_per_user=True,
        extra_groups=extra_groups,
    )
    return Measurement(result, definitions, eval_config)


def best_on_validation(dataset, options, metric="ndcg@10", group="overall", tie_preference=0.5,
                       extra_groups=None, config=None, tolerance=1e-12):
    """Đánh giá các phương án tham số (ví dụ hệ số trộn `g`) trên tập Validation.

    Quy tắc:
    - Chỉ đánh giá trên `split = "validation"` (tuyệt đối không chạm vào Test).
    - Mặc định chọn theo `overall` `ndcg@10`.
    - Quy tắc phá hòa khi nhiều giá trị `g` bằng điểm nhau (chênh lệch <= `tolerance`):
      1. Ưu tiên giá trị `g` gần với `tie_preference` (mặc định `0.5` theo chuẩn G2) nhất.
      2. Nếu vẫn bằng nhau, ưu tiên giá trị `g` nhỏ hơn.

    Tham số `options`:
    - Có thể là `dict` `{g: scores}` hoặc danh sách/iterable các cặp `(g, scores)`.

    Trả về `ValidationSelection(best_g, best_score, best_measurement, history)`.
    """
    items = list(options.items()) if isinstance(options, dict) else list(options)
    if not items:
        raise ValueError("options không được rỗng")

    history = []
    best_entry = None

    for g_val, candidate_scores in items:
        measurement = candidate_scores if isinstance(candidate_scores, Measurement) else measure(
            dataset, candidate_scores, "validation", extra_groups=extra_groups, config=config
        )
        score = measurement.metric_value(metric=metric, group=group)
        entry = {"g": g_val, "score": float(score), "measurement": measurement}
        history.append(entry)

        if best_entry is None:
            best_entry = entry
            continue

        diff = entry["score"] - best_entry["score"]
        if diff > tolerance:
            best_entry = entry
        elif abs(diff) <= tolerance:
            if _tie_break_key(entry["g"], tie_preference) < _tie_break_key(best_entry["g"], tie_preference):
                best_entry = entry

    return ValidationSelection(
        best_g=best_entry["g"],
        best_score=best_entry["score"],
        best_measurement=best_entry["measurement"],
        history=history,
    )


def _tie_break_key(candidate_g, tie_preference=0.5):
    try:
        g_float = float(candidate_g)
        pref_float = float(tie_preference) if tie_preference is not None else 0.5
        return (0, round(abs(g_float - pref_float), 12), g_float)
    except (TypeError, ValueError):
        return (1, 0.0, str(candidate_g))


class Paired:
    """Lưu trữ kết quả `per_user` của các phương pháp và tính chênh lệch ghép cặp trên tập user chung.

    Nguyên tắc thống kê bắt buộc:
    - Nếu một phương pháp được chạy lặp trên nhiều cây ngẫu nhiên (ví dụ 10 cây ngẫu nhiên cho mỗi seed),
      điểm của từng user trong cùng `(method, seed)` được lấy trung bình qua 10 cây trước khi so sánh.
      Tuyệt đối KHÔNG coi 10 cây ngẫu nhiên là 10 quan sát người dùng độc lập.
    - Khi so sánh trên một seed cụ thể (`seed=k`) hoặc gộp trung bình mỗi user qua các seed (`seed=None`),
      đơn vị phân tích độc lập là từng người dùng vật lý u thuộc U_common (`n_users = len(common_users)`).
    - Chỉ thực hiện kiểm định thống kê ghép cặp khi đơn vị so sánh là người dùng độc lập và `n_users >= min_users_for_test`.
    """

    def __init__(self, min_users_for_test=30):
        self.min_users_for_test = int(min_users_for_test)
        # _store[method][group][seed][user_id][metric] -> list các giá trị (qua các replicate/cây ngẫu nhiên)
        self._store = {}

    def add(self, method, measurement_or_per_user, seed=0, replicate=None, group=None):
        """Thêm kết quả `per_user` của một phương pháp.

        `measurement_or_per_user` có thể là:
        - Đối tượng `Measurement` hoặc dict `result` trả về từ `common.evaluate(..., keep_per_user=True)`.
        - Dict `{group: {user_id: {metric: value}}}`.
        - Dict `{user_id: {metric: value}}` (khi truyền kèm tham số `group`, mặc định `"overall"`).
        """
        _ = replicate  # các replicate trong cùng (method, group, seed, user) được gom vào danh sách để lấy trung bình
        per_group = _extract_per_group_user_metrics(measurement_or_per_user, default_group=group or "overall")
        method_bucket = self._store.setdefault(str(method), {})
        for grp, users_dict in per_group.items():
            seed_bucket = method_bucket.setdefault(str(grp), {}).setdefault(seed, {})
            for user_id, metric_dict in users_dict.items():
                user_bucket = seed_bucket.setdefault(int(user_id), {})
                for metric_name, val in metric_dict.items():
                    user_bucket.setdefault(str(metric_name).lower(), []).append(float(val))

    def user_scores(self, method, group="overall", metric="ndcg@10", seed=None, require_all_seeds=False):
        """Trả về `{user_id: float}` sau khi đã lấy trung bình các bản lặp (ví dụ 10 cây ngẫu nhiên).

        - Nếu `seed is not None`: trả về điểm của từng user tại `seed` đó.
        - Nếu `seed is None`: lấy trung bình điểm của từng user qua các seed hiện có.
        """
        method = str(method)
        group = str(group)
        metric = str(metric).lower()
        if method not in self._store or group not in self._store[method]:
            raise KeyError("Chưa có dữ liệu per-user cho method={!r}, group={!r}".format(method, group))

        by_seed = self._store[method][group]
        if seed is not None:
            if seed not in by_seed:
                raise KeyError("Chưa có dữ liệu cho method={!r}, group={!r}, seed={!r}".format(method, group, seed))
            return {
                u: float(np.mean(m_dict[metric]))
                for u, m_dict in by_seed[seed].items()
                if metric in m_dict and len(m_dict[metric]) > 0
            }

        # Gộp trung bình theo từng user qua các seed (sau khi đã gộp trung bình các cây ngẫu nhiên trong từng seed)
        all_seeds = list(by_seed.keys())
        per_user_seed_means = {}
        for s in all_seeds:
            for u, m_dict in by_seed[s].items():
                if metric in m_dict and len(m_dict[metric]) > 0:
                    per_user_seed_means.setdefault(u, []).append(float(np.mean(m_dict[metric])))

        if require_all_seeds:
            num_seeds = len(all_seeds)
            return {u: float(np.mean(vals)) for u, vals in per_user_seed_means.items() if len(vals) == num_seeds}
        return {u: float(np.mean(vals)) for u, vals in per_user_seed_means.items() if vals}

    def compare(self, method_a, method_b, group="overall", metric="ndcg@10", seed=None,
                require_all_seeds=False, run_statistical_test=True, eps=1e-12):
        """So sánh ghép cặp `method_a - method_b` trên tập người dùng chung `U_common`.

        Trả về từ điển gồm:
        - `method_a`, `method_b`, `group`, `metric`, `seed`, `comparison_unit` (`"user"`)
        - `n_users`: số lượng người dùng vật lý chung
        - `mean_a`, `mean_b`
        - `mean_diff`: trung bình của `(score_a[u] - score_b[u])`
        - `std_diff`: độ lệch chuẩn mẫu (`ddof=1`) của hiệu số ghép cặp
        - `se_diff`: sai số chuẩn của hiệu số trung bình
        - `improved_users`, `worsened_users`, `tied_users`
        - `improved_ratio`, `worsened_ratio`, `tied_ratio`
        - `t_stat`, `p_value` (chỉ tính khi `run_statistical_test=True` và `n_users >= min_users_for_test`)
        """
        scores_a = self.user_scores(method_a, group=group, metric=metric, seed=seed, require_all_seeds=require_all_seeds)
        scores_b = self.user_scores(method_b, group=group, metric=metric, seed=seed, require_all_seeds=require_all_seeds)
        common_users = sorted(set(scores_a).intersection(scores_b))
        if not common_users:
            raise ValueError("Không có user chung giữa {!r} và {!r} trên nhóm {!r}".format(method_a, method_b, group))

        arr_a = np.array([scores_a[u] for u in common_users], dtype=np.float64)
        arr_b = np.array([scores_b[u] for u in common_users], dtype=np.float64)
        diffs = arr_a - arr_b
        n_users = len(common_users)

        mean_diff = float(np.mean(diffs))
        std_diff = float(np.std(diffs, ddof=1)) if n_users >= 2 else 0.0
        se_diff = float(std_diff / np.sqrt(n_users)) if n_users >= 2 else 0.0

        improved = int(np.sum(diffs > eps))
        worsened = int(np.sum(diffs < -eps))
        tied = int(n_users - improved - worsened)

        t_stat, p_val = None, None
        if run_statistical_test and n_users >= self.min_users_for_test and std_diff > 0.0:
            res = stats.ttest_1samp(diffs, popmean=0.0)
            t_stat = float(res.statistic)
            p_val = float(res.pvalue)

        return {
            "method_a": str(method_a),
            "method_b": str(method_b),
            "group": str(group),
            "metric": str(metric).lower(),
            "seed": "all_seeds_mean" if seed is None else seed,
            "comparison_unit": "user",
            "n_users": n_users,
            "mean_a": float(np.mean(arr_a)),
            "mean_b": float(np.mean(arr_b)),
            "mean_diff": mean_diff,
            "std_diff": std_diff,
            "se_diff": se_diff,
            "improved_users": improved,
            "worsened_users": worsened,
            "tied_users": tied,
            "improved_ratio": float(improved / n_users),
            "worsened_ratio": float(worsened / n_users),
            "tied_ratio": float(tied / n_users),
            "t_stat": t_stat,
            "p_value": p_val,
        }


def _extract_per_group_user_metrics(obj, default_group="overall"):
    if isinstance(obj, Measurement):
        return obj.per_user
    if not isinstance(obj, dict):
        raise ValueError("Dữ liệu per-user phải là Measurement hoặc dict")
    if not obj:
        return {}
    first_val = next(iter(obj.values()))
    # Trường hợp 1: dict kết quả từ common.evaluate(..., keep_per_user=True) có khóa "per_user" bên trong từng group
    if isinstance(first_val, dict) and "per_user" in first_val:
        return {grp: dict(val["per_user"]) for grp, val in obj.items() if "per_user" in val}
    # Trường hợp 2: dict {user_id (int): {metric_str: float}}
    first_key = next(iter(obj.keys()))
    if isinstance(first_key, (int, np.integer)) or (isinstance(first_key, str) and first_key.isdigit()):
        return {str(default_group): {int(u): dict(m) for u, m in obj.items()}}
    # Trường hợp 3: dict {group_str: {user_id: {metric_str: float}}}
    return {
        str(grp): {int(u): dict(m) for u, m in users_dict.items()}
        for grp, users_dict in obj.items()
    }


def write_extra_csv(name, records):
    """Ghi tệp CSV của thí nghiệm bổ sung vào `RESULT_DIR / name`, bảo vệ tuyệt đối các tệp CSV chính thức."""
    clean_name = Path(name).name
    if clean_name in PROTECTED_CSV_NAMES:
        raise ValueError("Không được ghi đè tệp CSV chính thức đã khóa: {!r}".format(clean_name))
    if not records:
        raise ValueError("Không có dòng nào để ghi vào {}".format(name))
    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    path = RESULT_DIR / name
    path.parent.mkdir(parents=True, exist_ok=True)
    columns = []
    for record in records:
        for key in record:
            if key not in columns:
                columns.append(key)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(records)
    print("Đã ghi", relative_to_project(path), "({} dòng)".format(len(records)))
    return path


def summarize(records, group_keys=("method", "group"), metrics=None, seed_key="seed",
              replicate_key="tree_id", out_csv=None):
    """Tổng hợp kết quả theo phương pháp, nhóm và chỉ số (`mean` và `sample SD, ddof=1`).

    Quy tắc xử lý quan sát độc lập:
    - Nếu trong cùng một `(method, group, seed)` có nhiều bản lặp `replicate_key` (ví dụ 10 cây ngẫu nhiên),
      hàm tính trung bình và SD giữa các cây trong từng seed (`within_seed_std_mean`), đồng thời lấy trung bình
      của từng seed để tính `mean` và `sample SD (ddof=1)` qua các seed độc lập (`num_observations = num_seeds`).
    - Nếu `out_csv` được cung cấp, tự động ghi tệp CSV thông qua `write_extra_csv(out_csv, summary_rows)`.
    """
    if not records:
        raise ValueError("records không được rỗng")

    if metrics is None:
        sample = records[0]
        metrics = [m for m in DEFAULT_METRICS if m in sample]
        if not metrics:
            metrics = [
                k for k in sample.keys()
                if "@" in str(k) and str(k).split("@", 1)[0] in ("recall", "ndcg", "precision")
            ]
    metrics = list(metrics)

    # Gom nhóm theo group_keys
    buckets = {}
    for row in records:
        key = tuple(row.get(k) for k in group_keys)
        buckets.setdefault(key, []).append(row)

    summary_rows = []
    for key, sub_rows in buckets.items():
        first = sub_rows[0]
        out = {k: first.get(k) for k in group_keys}
        for meta_col in ("label", "g", "users", "targets", "items", "exploratory"):
            if meta_col in first and meta_col not in out:
                vals_meta = {r.get(meta_col) for r in sub_rows}
                if len(vals_meta) == 1:
                    out[meta_col] = first.get(meta_col)

        has_seed = all((seed_key in r and r[seed_key] is not None) for r in sub_rows)
        has_replicate = any((replicate_key in r and r[replicate_key] is not None) for r in sub_rows)

        if has_seed:
            seeds_present = []
            for r in sub_rows:
                s = r[seed_key]
                if s not in seeds_present:
                    seeds_present.append(s)
            out["num_seeds"] = len(seeds_present)
            if has_replicate:
                replicates_per_seed = [
                    len([r for r in sub_rows if r[seed_key] == s])
                    for s in seeds_present
                ]
                out["replicates_per_seed"] = int(np.mean(replicates_per_seed))
        else:
            out["num_observations"] = len(sub_rows)

        for met in metrics:
            if has_seed and has_replicate:
                seed_means = []
                within_seed_stds = []
                for s in seeds_present:
                    s_vals = np.array([float(r[met]) for r in sub_rows if r[seed_key] == s], dtype=np.float64)
                    seed_means.append(float(np.mean(s_vals)))
                    if len(s_vals) >= 2:
                        within_seed_stds.append(float(np.std(s_vals, ddof=1)))
                arr = np.array(seed_means, dtype=np.float64)
                out[f"{met}_mean"] = float(np.mean(arr))
                out[f"{met}_std"] = float(np.std(arr, ddof=1)) if len(arr) >= 2 else 0.0
                if within_seed_stds:
                    out[f"{met}_tree_std_mean"] = float(np.mean(within_seed_stds))
            elif has_seed:
                seed_means = [
                    float(np.mean([float(r[met]) for r in sub_rows if r[seed_key] == s]))
                    for s in seeds_present
                ]
                arr = np.array(seed_means, dtype=np.float64)
                out[f"{met}_mean"] = float(np.mean(arr))
                out[f"{met}_std"] = float(np.std(arr, ddof=1)) if len(arr) >= 2 else 0.0
            else:
                arr = np.array([float(r[met]) for r in sub_rows], dtype=np.float64)
                out[f"{met}_mean"] = float(np.mean(arr))
                out[f"{met}_std"] = float(np.std(arr, ddof=1)) if len(arr) >= 2 else 0.0

        summary_rows.append(out)

    if out_csv is not None:
        write_extra_csv(out_csv, summary_rows)

    return summary_rows
