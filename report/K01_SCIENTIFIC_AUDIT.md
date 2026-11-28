# BÁO CÁO KIỂM TOÁN KHOA HỌC ĐỘC LẬP ĐỀ TÀI K01 (`K01_SCIENTIFIC_AUDIT.md`)

- **Đề tài:** K01 – So sánh prototype ở cấp phân loại rộng và hẹp
- **Sinh viên thực hiện:** Nguyễn Minh Thái (MSSV: 12423031 – Phương án 1 sinh viên)
- **Chế độ kiểm toán:** **CHỈ ĐỌC (READ-ONLY)** – Không sửa mã nguồn, không sửa cấu hình, không chạy lại thí nghiệm, không ghi đè CSV/checkpoint và không chỉnh sửa các báo cáo gốc.
- **Ngày kiểm toán:** 28/11/2026
- **Phạm vi đối soát:**
  1. Mã nguồn & Thuật toán: [`models/K01_two_level.py`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/models/K01_two_level.py), [`tools/experiments/run_K01.py`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/tools/experiments/run_K01.py), [`utility/utility_function/prototype.py`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/utility/utility_function/prototype.py), [`tools/experiments/common.py`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/tools/experiments/common.py).
  2. Cấu hình & Cây phân loại: [`configure/K01.txt`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/configure/K01.txt), [`configure/BPRMF.txt`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/configure/BPRMF.txt), [`metadata/convention_tree.json`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/metadata/convention_tree.json).
  3. Dữ liệu CSV chính thức (ML-100K & ML-1M): [`results/K01_validation.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01_validation.csv), [`results/K01_test.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01_test.csv), [`results/K01_tree_coverage.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01_tree_coverage.csv), [`results/K01_node_support.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01_node_support.csv) và bộ 4 tệp tương ứng trong `results/ml-1m/`.
  4. Checkpoints BPR-MF: `log/BPRMF/ml-100k/base/seed{42,0,1}/` và `log/BPRMF/ml-1m/base/seed{42,0,1}/`.
  5. Hai báo cáo tổng hợp kết quả thực nghiệm K01: [`report/K01_FINAL_EXPERIMENT_SUMMARY.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/K01_FINAL_EXPERIMENT_SUMMARY.md) và [`report/K01_FINAL_COMPARISON_TABLES.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/K01_FINAL_COMPARISON_TABLES.md) (kèm đối chiếu với các báo cáo tuần trước).

---

## 1. Tổng quan Kết quả Audit (Executive Summary)

| Tầng kiểm toán | Số tiêu chí kiểm tra | Kết quả | Đánh giá tổng quát |
| :--- | :---: | :---: | :--- |
| **A. Cấu hình thực nghiệm** | 7 / 7 | **ĐẠT 100%** | Khớp tuyệt đối giữa `configure/K01.txt`, `configure/BPRMF.txt`, `metadata/convention_tree.json` và mã nguồn. |
| **B. Thuật toán & Mã nguồn** | 8 / 8 | **ĐẠT 100%** | Không có lỗi thuật toán. Cài đặt trong `models/K01_two_level.py` và `utility/utility_function/prototype.py` tuân thủ đúng 100% đặc tả Giao thức G2. |
| **C. Dữ liệu CSV (ML-100K & ML-1M)** | 7 / 7 | **ĐẠT 100%** | Toàn bộ 144 dòng dữ liệu đánh giá (`4 tệp × 36 dòng`) đầy đủ, không thiếu, không `NaN`/`Inf`, không trùng lặp. Mọi số liệu `Mean`, `Sample SD (ddof=1)` và `% thay đổi` khớp chính xác với CSV gốc (`max_abs_diff = 0.0`). |
| **D. Checkpoints & Phân tách dữ liệu** | 4 / 4 | **ĐẠT 100%** | Đường dẫn checkpoint ghi trong từng dòng CSV khớp chính xác với `seed` và `dataset`; ML-100K và ML-1M tách biệt hoàn toàn. |
| **E. Báo cáo kết quả thực nghiệm** | 5 / 5 | **ĐẠT (có 3 lưu ý biên tập nhỏ)** | Số liệu trong hai báo cáo cuối kỳ khớp 100% với CSV gốc. Có 3 điểm nhỏ về cách trình bày lời văn / chú thích cột cần tinh chỉnh khi viết bản báo cáo tổng kết cuối cùng để đạt độ chặt chẽ học thuật tuyệt đối. |

---

## 2. Bảng Kiểm tra Chi tiết Từng Yêu cầu (Mục 2A – 2E)

### 2A. Kiểm tra Cấu hình (Configuration Audit)

| Mã | Nội dung cần xác minh | Bằng chứng trong Code & Tệp cấu hình | Kết luận |
| :---: | :--- | :--- | :---: |
| **A1** | Base model là `BPRMF` | Trong [`tools/experiments/run_K01.py:38`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/tools/experiments/run_K01.py#L38): `bundle = common.load_base("BPRMF", seed, tag=config.get("base_tag", "base"))`. | **ĐẠT** |
| **A2** | Seeds = `[42, 0, 1]` | Trong [`configure/K01.txt:8`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/configure/K01.txt#L8): `seeds = [42, 0, 1]`; `tiebreak_seed = 12345` (dòng 4). | **ĐẠT** |
| **A3** | Methods = `["CF", "leaf", "mix"]` | Trong [`configure/K01.txt:14`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/configure/K01.txt#L14): `methods = ["CF", "leaf", "mix"]`. | **ĐẠT** |
| **A4** | Hệ số trộn `mix_g = 0.5` | Trong [`configure/K01.txt:12`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/configure/K01.txt#L12): `mix_g = 0.5`. Trong `run_K01.py:67`, cột `g` ghi `1.0` cho `CF` và `0.5` cho `leaf`, `mix`. | **ĐẠT** |
| **A5** | Embedding size = `32` | Trong [`configure/BPRMF.txt:21`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/configure/BPRMF.txt#L21): `embedding_size = 32`. Mọi checkpoint đều có `U.shape[1] == V.shape[1] == 32`. | **ĐẠT** |
| **A6** | Đúng taxonomy 18 lá, 5 node cha | [`metadata/convention_tree.json`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/metadata/convention_tree.json) định nghĩa đúng 5 nhóm cha (`action_adventure`, `comedy_family`, `drama_romance`, `mystery_fantasy`, `music_documentary`) phân hoạch rời nhau đúng 18 nhãn lá chuẩn của MovieLens (bỏ `unknown`). | **ĐẠT** |
| **A7** | Không sử dụng root làm tín hiệu phân cấp | Trong `metadata/convention_tree.json` không có nút root; `K01_two_level.py` chỉ dùng 2 cấp (`leaf` 18 cột và `parent` 5 cột); `K01_tree_coverage.csv` ghi `root_used = 0`. | **ĐẠT** |

---

### 2B. Kiểm tra Thuật toán (Algorithm & Code Audit)

| Mã | Nội dung cần xác minh | Kiểm chứng trực tiếp trong `models/K01_two_level.py` & `utility/utility_function/prototype.py` | Kết luận |
| :---: | :--- | :--- | :---: |
| **B1** | Prototype lá tính trực tiếp từ vector phim train | Trong [`prototype.py:21-30`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/utility/utility_function/prototype.py#L21-L30), `label_prototypes(item_vectors, item_labels, train_counts)` lọc `labels = item_labels & (train_counts > 0)[:, None]`, tính `sums = labels.T @ item_vectors` và chia cho `support[active, None]`. | **ĐẠT** |
| **B2** | Prototype cha tính trực tiếp từ tập phim con phân biệt | Trong [`K01_two_level.py:61`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/models/K01_two_level.py#L61) và `64`, cấp cha gọi `_pooled_level(item_vectors, membership, train_counts)` $\to$ `P.label_prototypes(item_vectors, membership, train_counts)`, lấy trung bình trực tiếp trên các phim thuộc `membership[:, p] == True`, tuyệt đối không lấy trung bình của các tâm lá. | **ĐẠT** |
| **B3** | Phim có nhiều lá cùng cha chỉ được tính một lần ở cấp cha | Trong [`K01_two_level.py:37-42`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/models/K01_two_level.py#L37-L42), `membership` có kiểu `dtype=bool` và cập nhật bằng phép tuyển logic `membership[:, parent_idx] |= labels[:, leaf_idx]`. Do đó mỗi phần tử `membership[i, p]` chỉ nhận giá trị `True` (1) hoặc `False` (0). | **ĐẠT** |
| **B4** | Vector Leaf và Parent được gộp đều các nhãn hợp lệ theo từng phim | Trong [`prototype.py:33-43`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/utility/utility_function/prototype.py#L33-L43), `uniform_label_weights(binary_labels, support)` lọc `valid = binary_labels & (support > 0)` và chia đều `1 / counts` cho từng hàng có `counts > 0`, sau đó `pool_items(prototypes, weights)` nhân `weights @ prototypes`. | **ĐẠT** |
| **B5** | `Mix = 0.5 * Leaf + 0.5 * Parent` (trước khi cân thang G2) | Trong [`K01_two_level.py:62-68`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/models/K01_two_level.py#L62-L68):<br>`pooled_leaf = _pooled_level(item_vectors, item_labels, train_counts)`<br>`pooled_parent = _pooled_level(item_vectors, membership, train_counts)`<br>`pooled = 0.5 * pooled_leaf + 0.5 * pooled_parent`<br>`return P.scale_like_items(pooled, item_vectors, train_counts)`<br>Khớp chính xác 100% với docstring và bài test hợp đồng `TC2b`. | **ĐẠT** |
| **B6** | Cân thang theo giao thức G2 (`scale_like_items`) | Trong [`prototype.py:51-58`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/utility/utility_function/prototype.py#L51-L58), `has_valid = norms > 1e-8`, chuẩn hóa `vectors[has_valid] / (norms[has_valid, None] + 1e-8)` và nhân với `median_train_norm(item_vectors, train_counts)`. | **ĐẠT** |
| **B7** | Phim không có vector taxonomy hợp lệ quay về CF | Trong [`prototype.py:75`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/utility/utility_function/prototype.py#L75), `g[~np.asarray(has_valid, dtype=bool)] = 1.0`, dẫn tới `1.0 * item_vectors + 0.0 * taxonomy = item_vectors` (giữ nguyên vector CF). | **ĐẠT** |
| **B8** | Bộ trộn CF đúng công thức G2 | Trong [`prototype.py:69-76`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/utility/utility_function/prototype.py#L69-L76) và [`run_K01.py:62`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/tools/experiments/run_K01.py#L62): `vectors = P.mix(items, taxonomy, g, valid)` thực hiện đúng $\mathbf{e}'_i = g \cdot \mathbf{e}_i + (1 - g) \cdot \hat{\mathbf{v}}_i$. | **ĐẠT** |

---

### 2C. Kiểm tra Dữ liệu CSV (CSV Data Integrity & Recalculation Audit)

| Mã | Nội dung cần xác minh | Kết quả kiểm chứng trên 4 tệp CSV (`K01_validation.csv` & `K01_test.csv` của ML-100K và ML-1M) | Kết luận |
| :---: | :--- | :--- | :---: |
| **C1** | Đọc toàn bộ dữ liệu Validation và Test | Cả 4 tệp đều đọc thành công, định dạng UTF-8 chuẩn, mỗi tệp có đúng 1 dòng header + 36 dòng dữ liệu (16 cột). | **ĐẠT** |
| **C2** | Kiểm tra `seed`, `method`, `group` | Mỗi tệp gồm đúng tổ hợp Đề-các: `3 seeds (42, 0, 1) × 3 methods (CF, leaf, mix) × 4 groups (overall, very_few_1_5, long_tail_1_10, warm_gt10) = 36 dòng`. | **ĐẠT** |
| **C3** | Kiểm tra dòng trùng lặp và giá trị thiếu | Khóa `(seed, method, group)` là duy nhất tuyệt đối (`has_dup = False`); không có bất kỳ ô trống hay `None` nào (`has_missing = False`). | **ĐẠT** |
| **C4** | Kiểm tra `NaN` / `Inf` | Kiểm tra toàn bộ `36 × 6 = 216` giá trị số thực trong mỗi tệp (tổng 864 giá trị trên 4 tệp): `has_nan_inf = False`, mọi giá trị đều nằm trong đoạn hợp lệ $[0.0, 1.0]$. | **ĐẠT** |
| **C5** | Tính lại Mean và Sample SD (`ddof=1`) theo từng metric | Tính lại độc lập toàn bộ `Mean` và `Sample SD` ($N=3, \text{ddof}=1$) cho cả 6 chỉ số (`Recall@10`, `NDCG@10`, `Recall@20`, `NDCG@20`, `Precision@10`, `Precision@20`) trên cả 4 tệp: khớp 100% tới chữ số thập phân thứ 6 với Bảng 4 và Bảng 5 của `K01_FINAL_COMPARISON_TABLES.md` (`max_abs_diff = 0.0`). | **ĐẠT** |
| **C6** | Tính lại phần trăm thay đổi giữa các phương pháp | Tính lại $\Delta_{\%}(A \text{ vs } B) = \frac{\bar{x}_A - \bar{x}_B}{\bar{x}_B} \times 100\%$ từ Mean chưa làm tròn: khớp 100% với toàn bộ các giá trị phần trăm trong Bảng 6 của `K01_FINAL_COMPARISON_TABLES.md` và nội dung `K01_FINAL_EXPERIMENT_SUMMARY.md`. | **ĐẠT** |
| **C7** | Kiểm tra các tuyên bố về số seed thắng / hòa / thua | Đã lập bảng kiểm tra từng seed (Win/Tie/Loss) cho từng metric tại **Mục 4.2** dưới đây. Phát hiện 1 điểm cần làm rõ về nhãn cột trong Bảng 6 khi gộp 4 metric vào chung 1 cột `Số Seed A > B`. | **ĐẠT (Xem Mục 3 & 4.2)** |

---

### 2D. Kiểm tra Checkpoint và Sự phân tách Dataset (Checkpoint & Isolation Audit)

| Mã | Nội dung cần xác minh | Kết quả kiểm chứng | Kết luận |
| :---: | :--- | :--- | :---: |
| **D1** | Xác minh checkpoint theo seed | - **ML-100K:** `seed42` (best epoch 40, SHA-256 `22275292...`), `seed0` (best epoch 110, SHA-256 `2d31392f...`), `seed1` (best epoch 60, SHA-256 `e7feb444...`).<br>- **ML-1M:** `seed42` (best epoch 40, SHA-256 `105b6d59...`), `seed0` (best epoch 50, SHA-256 `4087a42e...`), `seed1` (best epoch 60, SHA-256 `82f9ed34...`). | **ĐẠT** |
| **D2** | Xác minh đường dẫn cột `checkpoint` trong CSV | - Trong `results/K01_validation.csv` và `results/K01_test.csv`, cột `checkpoint` của mỗi dòng ghi đúng `...\log\BPRMF\ml-100k\base\seed<k>`.<br>- Trong `results/ml-1m/K01_validation.csv` và `results/ml-1m/K01_test.csv`, cột `checkpoint` của mỗi dòng ghi đúng `...\log\BPRMF\ml-1m\base\seed<k>`. | **ĐẠT** |
| **D3** | Kiểm tra sự phân tách ML-100K và ML-1M | Dữ liệu split (`dataset_verify/`), giao thức nhóm (`preprocessed/evaluation_protocol/`), metadata (`metadata/`), checkpoint (`log/BPRMF/`) và kết quả (`results/` vs `results/ml-1m/`) tách rời 100%, không có sự chồng lấn. | **ĐẠT** |
| **D4** | Không huấn luyện lại và không ghi đè checkpoint | Mã băm SHA-256 của toàn bộ 6 checkpoint và các tệp CSV kết quả khớp 100% với các manifest kiểm toán đã lưu. | **ĐẠT** |

---

## 3. Danh sách Lỗi / Điểm Cần Lưu ý và Mức độ Nghiêm trọng

Phân loại rạch ròi theo 4 nhóm: **Lỗi Code**, **Lỗi Dữ liệu**, **Lỗi / Lưu ý Biên tập Báo cáo**, và **Giả thuyết Chưa Kiểm chứng**:

| Mã | Phân loại | Mức độ nghiêm trọng | Vị trí / Tài liệu liên quan | Mô tả chi tiết vấn đề phát hiện | Hướng xử lý khi viết Báo cáo Tổng kết |
| :---: | :---: | :---: | :--- | :--- | :--- |
| **F1** | **Lỗi Code** | **Không có (`0` lỗi)** | `models/K01_two_level.py`, `run_K01.py`, `prototype.py` | Không phát hiện bất kỳ lỗi logic, lỗi kiểu dữ liệu hay sai lệch công thức nào trong mã nguồn. Toàn bộ 43/43 bài kiểm thử tự động đều ĐẠT. | Giữ nguyên mã nguồn 100%. |
| **F2** | **Lỗi Dữ liệu CSV & Checkpoint** | **Không có (`0` lỗi)** | `results/K01_*.csv`, `results/ml-1m/K01_*.csv` | Không có bất kỳ sai lệch số học, dòng lỗi hay rò rỉ dữ liệu nào trong toàn bộ các tệp CSV và checkpoint. | Giữ nguyên dữ liệu 100%. |
| **F3** | **Lưu ý Biên tập Báo cáo (Nhỏ)** | **Thấp (Low / Editorial)** | `report/K01_FINAL_COMPARISON_TABLES.md` (Bảng 6, cột cuối `"Số Seed A > B"`) | Trong Bảng 6, mỗi dòng trình bày 4 chỉ số (`Recall@10`, `NDCG@10`, `Recall@20`, `NDCG@20`) nhưng chỉ có 1 cột tổng hợp `"Số Seed A > B (trên 3 seeds)"` (vốn đang ghi theo `Recall@10`). Trên `overall` và `warm_gt10`, số seed thắng/thua của 4 chỉ số là giống hệt nhau (`3/3` hoặc `0/3`). Tuy nhiên, trên nhóm `long_tail_1_10`, tỷ số thắng/hòa/thua giữa các seed thay đổi theo từng chỉ số (ví dụ trên **ML-100K Validation `long_tail_1_10`**: `Mix vs CF` thắng `1/3` seed, hòa `2/3` seed ở `Recall@10`, nhưng thắng cả **`3/3` seeds** ở `Recall@20` và `NDCG@20`; trên **ML-100K Test `long_tail_1_10`**: `Leaf vs CF` thắng `3/3` seeds ở `Recall@10`, `Recall@20`, `NDCG@20` nhưng chỉ thắng `1/3` seed, thua `2/3` seeds ở `NDCG@10`). | Khi đưa Bảng 6 vào Báo cáo Tổng kết, đổi tên cột thành `"Số Seed A > B (Recall@10 / Recall@20)"` hoặc ghi rõ tỷ số `W–T–L` riêng cho `@10` và `@20` ở các dòng `long_tail_1_10` (theo đúng bảng kiểm toán tại Mục 4.2 bên dưới). |
| **F4** | **Lưu ý Biên tập Báo cáo (Nhỏ)** | **Thấp (Low / Editorial)** | `report/K01_FINAL_EXPERIMENT_SUMMARY.md` (Mục 3 – Câu hỏi 1 & 5 khi nói về `long_tail_1_10`) | Trên **Test ML-1M `long_tail_1_10`**, cả `leaf` và `mix` đều vượt `CF` trên **cả 4 chỉ số** (`Recall@10`, `NDCG@10`, `Recall@20`, `NDCG@20`) ở **3/3 seeds**. Tuy nhiên, trên **ML-100K `long_tail_1_10`** (cả Validation và Test), `leaf` và `mix` vượt `CF` trên **3 chỉ số** (`Recall@10`, `Recall@20`, `NDCG@20`), còn riêng chỉ số **`NDCG@10`** có trung bình thấp hơn nhẹ so với `CF` (trên Test ML-100K: `CF = 0.001450`, `leaf = 0.001409` `[-2.87%]`, `mix = 0.001251` `[-13.73%]`). Các bảng số liệu trong báo cáo đều đã ghi đúng con số này, nhưng trong phần lời văn tóm tắt cần luôn nêu rõ điểm khác biệt của `NDCG@10` trên `long_tail_1_10` của ML-100K. | Trong lời văn Báo cáo Tổng kết, luôn viết chính xác: *"Trên ML-100K `long_tail_1_10`, `leaf` và `mix` cải thiện rõ rệt `Recall@10`, `Recall@20` và `NDCG@20` (dù `NDCG@10` thấp hơn nhẹ so với `CF`), còn trên ML-1M `long_tail_1_10`, cả hai phương pháp vượt `CF` trên toàn bộ 4 chỉ số ở cả 3/3 seeds."* |
| **F5** | **Lưu ý Nhất quán Tài liệu Cũ (Tuần 7)** | **Thấp (Low / Historical Doc)** | Văn bản cũ Tuần 7 (`report/K01_CONFIG_LOCK.md` & `report/BAO_CAO_TUAN_7.md`, Mục 3) | Hai văn bản lập ở Tuần 7 từng ghi tên hàm mô tả khái niệm (`build_node_prototypes`, `blend_vectors`), tên 5 nhóm cha nháp (`action_speculative`, `light_family`, ...) và diễn đạt chuẩn hóa L2 từng node trước khi gộp. Trong khi đó, mã nguồn thực tế (`prototype.py`, `K01_two_level.py`) và **hai báo cáo tổng hợp cuối kỳ (`K01_FINAL_EXPERIMENT_SUMMARY.md` & `K01_FINAL_COMPARISON_TABLES.md`)** đã dùng đúng 100% tên hàm (`label_prototypes`, `uniform_label_weights`, `pool_items`, `scale_like_items`, `mix`), đúng 5 mã cha (`action_adventure`, `comedy_family`, `drama_romance`, `mystery_fantasy`, `music_documentary`) và đúng thứ tự toán học G2 (chỉ gọi `scale_like_items` 1 lần sau khi gộp). | Khi biên soạn Báo cáo Tổng kết cuối kỳ (10–12 trang), chỉ sử dụng phần mô tả toán học và bảng tên node từ `BAO_CAO_TUAN_4_5.md`, `K01_FINAL_EXPERIMENT_SUMMARY.md` và `K01_FINAL_COMPARISON_TABLES.md`. |
| **F6** | **Giả thuyết Giải thích (Cần giữ đúng ranh giới)** | **Lưu ý Học thuật (Methodological Boundary)** | `report/K01_FINAL_EXPERIMENT_SUMMARY.md` (Mục 2.4, 2.5, 4) | Ba cơ chế giải thích trong báo cáo: (1) *Over-smoothing trên `warm_gt10` do $g=0.5$ cố định*, (2) *Sample Size Effect khi kích thước mẫu lá tăng từ ML-100K sang ML-1M*, và (3) *Giảm phương sai mẫu khi kết hợp thêm tâm cấp cha trong `mix`* là các **giả thuyết giải thích hợp lý có cơ sở từ thống kê độ phủ cây**, nhưng chưa có thí nghiệm can thiệp cô lập từng biến (như quét $g$ hay sub-sampling kích thước lá). Báo cáo `K01_FINAL_EXPERIMENT_SUMMARY.md` (Mục 4) đã phân định đúng các giả thuyết này. | Tiếp tục giữ nguyên Bảng phân định Ranh giới Thực nghiệm – Giả thuyết (Mục 4 của `K01_FINAL_EXPERIMENT_SUMMARY.md`) trong Báo cáo Tổng kết cuối kỳ. |

---

## 4. Bảng Đối chiếu Dữ liệu CSV Gốc với Hai Báo cáo Cuối kỳ

### 4.1. Đối chiếu Số liệu Trung bình (`Mean`), Độ lệch chuẩn (`Sample SD, ddof=1`) và Tỷ lệ Phần trăm (`%`)

Toàn bộ các con số trong [`report/K01_FINAL_COMPARISON_TABLES.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/K01_FINAL_COMPARISON_TABLES.md) và [`report/K01_FINAL_EXPERIMENT_SUMMARY.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/K01_FINAL_EXPERIMENT_SUMMARY.md) đã được kiểm tra đối chiếu tự động với 4 tệp CSV gốc:

| Tập dữ liệu & Nhóm | Chỉ số kiểm tra | Giá trị tính trực tiếp từ CSV gốc | Giá trị trong `K01_FINAL_COMPARISON_TABLES.md` | Giá trị trong `K01_FINAL_EXPERIMENT_SUMMARY.md` | Sai lệch |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **ML-100K Val `overall`** | `Recall@10` (`CF` / `leaf` / `mix`) | `0.190398±0.001747` / `0.157992±0.003703` / `0.175765±0.003168` | `0.190398±0.001747` / `0.157992±0.003703` / `0.175765±0.003168` | `0.1904` / `0.1580` / `0.1758` (`+11.25%` Mix vs Leaf) | **`0.0` (Khớp 100%)** |
| **ML-100K Val `overall`** | `NDCG@10` (`CF` / `leaf` / `mix`) | `0.155478±0.000553` / `0.122732±0.003539` / `0.135309±0.003787` | `0.155478±0.000553` / `0.122732±0.003539` / `0.135309±0.003787` | `0.1555` / `0.1227` / `0.1353` (`+10.25%` Mix vs Leaf) | **`0.0` (Khớp 100%)** |
| **ML-100K Test `overall`** | `Recall@10` (`CF` / `leaf` / `mix`) | `0.222433±0.008536` / `0.163923±0.003897` / `0.184958±0.003071` | `0.222433±0.008536` / `0.163923±0.003897` / `0.184958±0.003071` | `0.222433±0.008536` / `0.163923±0.003897` / `0.184958±0.003071` (`+12.83%`) | **`0.0` (Khớp 100%)** |
| **ML-100K Test `overall`** | `NDCG@10` (`CF` / `leaf` / `mix`) | `0.266627±0.009751` / `0.201958±0.003491` / `0.224954±0.007126` | `0.266627±0.009751` / `0.201958±0.003491` / `0.224954±0.007126` | `0.266627±0.009751` / `0.201958±0.003491` / `0.224954±0.007126` (`+11.39%`) | **`0.0` (Khớp 100%)** |
| **ML-100K Test `very_few_1_5`** | `Recall@10` & `Recall@20` | R@10: `0.0` / `0.003108` / `0.003108`<br>R@20: `0.0` / `0.008936` / `0.004274` | R@10: `0.0` / `0.003108` / `0.003108`<br>R@20: `0.0` / `0.008936` / `0.004274` | R@10: `0.0` / `0.003108` / `0.003108`<br>R@20: `0.0` / `0.008936` / `0.004274` | **`0.0` (Khớp 100%)** |
| **ML-100K Test `long_tail_1_10`** | `Recall@10` & `Recall@20` | R@10: `0.002473` / `0.003636` (`+47.05%`) / `0.003087` (`+24.83%`)<br>R@20: `0.003956` / `0.010022` (`+153.29%`) / `0.009362` (`+136.63%`) | R@10: `0.002473` / `0.003636` (`+47.05%`) / `0.003087` (`+24.83%`)<br>R@20: `0.003956` / `0.010022` (`+153.29%`) / `0.009362` (`+136.63%`) | R@10: `0.002473` / `0.003636` (`+47.05%`) / `0.003087` (`+24.83%`)<br>R@20: `0.003956` / `0.010022` (`+153.29%`) / `0.009362` (`+136.63%`) | **`0.0` (Khớp 100%)** |
| **ML-1M Val `overall`** | `Recall@10` & `NDCG@10` | R@10: `0.143397` / `0.101860` / `0.104545` (`+2.64%`)<br>N@10: `0.145105` / `0.104707` / `0.107791` (`+2.95%`) | R@10: `0.143397` / `0.101860` / `0.104545` (`+2.64%`)<br>N@10: `0.145105` / `0.104707` / `0.107791` (`+2.95%`) | `+2.64% R@10`, `+2.95% N@10` (Mix vs Leaf) | **`0.0` (Khớp 100%)** |
| **ML-1M Test `overall`** | `Recall@10` & `NDCG@10` | R@10: `0.151459` / `0.107561` / `0.111252` (`+3.43%`)<br>N@10: `0.264689` / `0.191285` / `0.197635` (`+3.32%`) | R@10: `0.151459` / `0.107561` / `0.111252` (`+3.43%`)<br>N@10: `0.264689` / `0.191285` / `0.197635` (`+3.32%`) | R@10: `0.151459` / `0.107561` / `0.111252` (`+3.43%`)<br>N@10: `0.264689` / `0.191285` / `0.197635` (`+3.32%`) | **`0.0` (Khớp 100%)** |
| **ML-1M Test `long_tail_1_10`** | `Recall@10`, `NDCG@10`, `Recall@20`, `NDCG@20` | R@10: `0.001029` / `0.002587` (`+151.43%`) / `0.001852` (`+80.00%`)<br>N@10: `0.000616` / `0.001277` (`+107.31%`) / `0.001041` (`+68.96%`)<br>R@20: `0.001734` / `0.004720` (`+172.15%`) / `0.003233` (`+86.44%`)<br>N@20: `0.000835` / `0.001888` (`+126.04%`) / `0.001442` (`+72.60%`) | Khớp 100% cả 4 chỉ số và 4 tỷ lệ % | Khớp 100% cả 4 chỉ số và 4 tỷ lệ % | **`0.0` (Khớp 100%)** |

### 4.2. Bảng Kiểm toán Chi tiết Tỷ số Thắng – Hòa – Thua (`W–T–L`) qua 3 Seeds (`42, 0, 1`) cho Từng Metric

Bảng dưới đây ghi lại chính xác tuyệt đối tỷ số `Thắng–Hòa–Thua (W–T–L)` của từng cặp phương pháp trên từng chỉ số đơn lẻ (dùng để làm rõ cột cuối của Bảng 6 trong `K01_FINAL_COMPARISON_TABLES.md`):

| Tập dữ liệu | Nhóm (`group`) | Phép so sánh (`A vs B`) | `Recall@10` (`W–T–L`) | `NDCG@10` (`W–T–L`) | `Recall@20` (`W–T–L`) | `NDCG@20` (`W–T–L`) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **ML-100K Validation** | `overall` & `warm_gt10` | `Leaf vs CF`<br>`Mix vs CF`<br>**`Mix vs Leaf`** | `0–0–3`<br>`0–0–3`<br>**`3–0–0`** | `0–0–3`<br>`0–0–3`<br>**`3–0–0`** | `0–0–3`<br>`0–0–3`<br>**`3–0–0`** | `0–0–3`<br>`0–0–3`<br>**`3–0–0`** |
| **ML-100K Validation** | `very_few_1_5` | `Leaf vs CF`<br>`Mix vs CF`<br>`Mix vs Leaf` | `0–3–0`<br>`0–3–0`<br>`0–3–0` | `0–3–0`<br>`0–3–0`<br>`0–3–0` | `0–2–1`<br>`0–2–1`<br>`0–3–0` | `0–2–1`<br>`0–2–1`<br>`0–3–0` |
| **ML-100K Validation** | `long_tail_1_10` | `Leaf vs CF`<br>`Mix vs CF`<br>`Mix vs Leaf` | `2–1–0`<br>`1–2–0`<br>`1–1–1` | `1–0–2`<br>`1–0–2`<br>`2–0–1` | `2–0–1`<br>**`3–0–0`**<br>`1–0–2` | `2–0–1`<br>**`3–0–0`**<br>`1–0–2` |
| **ML-100K Test** | `overall` & `warm_gt10` | `Leaf vs CF`<br>`Mix vs CF`<br>**`Mix vs Leaf`** | `0–0–3`<br>`0–0–3`<br>**`3–0–0`** | `0–0–3`<br>`0–0–3`<br>**`3–0–0`** | `0–0–3`<br>`0–0–3`<br>**`3–0–0`** | `0–0–3`<br>`0–0–3`<br>**`3–0–0`** |
| **ML-100K Test** | `very_few_1_5` | `Leaf vs CF`<br>`Mix vs CF`<br>`Mix vs Leaf` | `1–2–0`<br>`1–2–0`<br>`0–3–0` | `1–2–0`<br>`1–2–0`<br>`0–3–0` | `2–1–0`<br>`1–2–0`<br>`0–1–2` | `2–1–0`<br>`1–2–0`<br>`0–1–2` |
| **ML-100K Test** | `long_tail_1_10` | `Leaf vs CF`<br>`Mix vs CF`<br>`Mix vs Leaf` | **`3–0–0`**<br>`2–0–1`<br>`1–1–1` | `1–0–2`<br>`1–0–2`<br>`1–0–2` | **`3–0–0`**<br>**`3–0–0`**<br>`0–1–2` | **`3–0–0`**<br>**`3–0–0`**<br>`0–0–3` |
| **ML-1M Validation** | `overall` & `warm_gt10` | `Leaf vs CF`<br>`Mix vs CF`<br>**`Mix vs Leaf`** | `0–0–3`<br>`0–0–3`<br>**`3–0–0`** | `0–0–3`<br>`0–0–3`<br>**`3–0–0`** | `0–0–3`<br>`0–0–3`<br>**`3–0–0`** | `0–0–3`<br>`0–0–3`<br>**`3–0–0`** |
| **ML-1M Validation** | `very_few_1_5` | `Leaf vs CF`<br>`Mix vs CF`<br>`Mix vs Leaf` | `0–3–0`<br>`0–3–0`<br>`0–3–0` | `0–3–0`<br>`0–3–0`<br>`0–3–0` | `0–3–0`<br>`0–3–0`<br>`0–3–0` | `0–3–0`<br>`0–3–0`<br>`0–3–0` |
| **ML-1M Validation** | `long_tail_1_10` | `Leaf vs CF`<br>`Mix vs CF`<br>`Mix vs Leaf` | `2–1–0`<br>`2–1–0`<br>`0–3–0` | `2–1–0`<br>`2–1–0`<br>`0–2–1` | `2–1–0`<br>`2–1–0`<br>`1–1–1` | `2–1–0`<br>`2–1–0`<br>`1–1–1` |
| **ML-1M Test** | `overall` & `warm_gt10` | `Leaf vs CF`<br>`Mix vs CF`<br>**`Mix vs Leaf`** | `0–0–3`<br>`0–0–3`<br>**`3–0–0`** | `0–0–3`<br>`0–0–3`<br>**`3–0–0`** | `0–0–3`<br>`0–0–3`<br>**`3–0–0`** | `0–0–3`<br>`0–0–3`<br>**`3–0–0`** |
| **ML-1M Test** | `very_few_1_5` | `Leaf vs CF`<br>`Mix vs CF`<br>`Mix vs Leaf` | `0–3–0`<br>`0–3–0`<br>`0–3–0` | `0–3–0`<br>`0–3–0`<br>`0–3–0` | `0–3–0`<br>`0–3–0`<br>`0–3–0` | `0–3–0`<br>`0–3–0`<br>`0–3–0` |
| **ML-1M Test** | `long_tail_1_10` | `Leaf vs CF`<br>`Mix vs CF`<br>`Mix vs Leaf` | **`3–0–0`**<br>**`3–0–0`**<br>`0–1–2` | **`3–0–0`**<br>**`3–0–0`**<br>`0–0–3` | **`3–0–0`**<br>**`3–0–0`**<br>`0–0–3` | **`3–0–0`**<br>**`3–0–0`**<br>`0–0–3` |

---

## 5. Những Kết luận Có thể Giữ nguyên (100% Có Bằng chứng Thực nghiệm Vững chắc)

Các kết luận sau đây trong `K01_FINAL_EXPERIMENT_SUMMARY.md` và `K01_FINAL_COMPARISON_TABLES.md` được chứng minh tuyệt đối bởi dữ liệu CSV gốc và có thể đưa nguyên văn vào Báo cáo Tổng kết & Slide Bảo vệ:

1. **Tính đúng đắn toán học của bộ tạo Prototype hai cấp:** Hàm `parent_membership()` và `two_level_vectors()` tuân thủ 100% giao thức G2: khử trùng lặp 318 phim (trên ML-100K) và 771 phim (trên ML-1M) có $\ge 2$ nhãn lá cùng thuộc một nhóm cha; tính tâm cha trực tiếp từ tập phim con phân biệt; và tổ hợp $0.5 \cdot \mathbf{v}_{\text{leaf}}^{\text{pooled}} + 0.5 \cdot \mathbf{v}_{\text{parent}}^{\text{pooled}}$ trước khi cân thang trung vị chuẩn tập Train đúng 1 lần.
2. **Sự vượt trội tuyệt đối và nhất quán của `Mix` so với `Leaf` trên `overall` và `warm_gt10`:** Trong toàn bộ **12/12 lần chạy độc lập** (`2 datasets × 2 splits × 3 seeds`) và trên **cả 4 chỉ số** (`Recall@10`, `NDCG@10`, `Recall@20`, `NDCG@20`), phương pháp kết hợp hai cấp `mix` đều đạt kết quả cao hơn chỉ dùng cấp lá `leaf` (`W–T–L = 3–0–0` ở mọi phép so sánh): tăng **+12.83% `Recall@10`** và **+11.39% `NDCG@10`** trên Test ML-100K; tăng **+3.43% `Recall@10`** và **+3.32% `NDCG@10`** trên Test ML-1M.
3. **Sự cải thiện mạnh mẽ của cả `Leaf` và `Mix` so với `CF` trên nhóm phim ít tương tác (`long_tail_1_10`):**
   - Trên **Test ML-100K `long_tail_1_10`**: Cả `leaf` và `mix` đều vượt `CF` trên `Recall@10` (+47.05% và +24.83%), `Recall@20` (+153.29% và +136.63%, thắng `3–0–0` qua 3 seeds) và `NDCG@20` (+78.88% và +66.69%, thắng `3–0–0` qua 3 seeds).
   - Trên **Test ML-1M `long_tail_1_10`**: Cả `leaf` và `mix` đều vượt `CF` trên **cả 4 chỉ số (`Recall@10`, `NDCG@10`, `Recall@20`, `NDCG@20`) ở cả 3/3 seeds (`3–0–0`)**, với mức tăng từ **+68.96% đến +172.15%**.
4. **Khả năng gợi ý trúng phim cực hiếm (`very_few_1_5`) trên Test ML-100K:** Trên tập Test ML-100K (205 đích), trong khi `CF` hoàn toàn bằng `0.0000` ở mọi chỉ số trên cả 3 seeds, cả `leaf` và `mix` đều đạt kết quả dương ở cả `@10` (`Recall@10 = 0.003108`) và `@20` (`Recall@20 = 0.008936` với `leaf`, `0.004274` với `mix`).
5. **Sự tồn tại của đánh đổi giữa hiệu quả toàn cục (`overall` / `warm_gt10`) và hiệu quả trên nhóm thưa (`long_tail_1_10`) dưới hệ số trộn cố định $g = 0.5$:** Do nhóm `warm_gt10` chiếm `94.24%` đích Test trên ML-100K và `98.96%` đích Test trên ML-1M, việc trộn đồng loạt mọi bộ phim với $g = 0.5$ làm giảm chỉ số trên `warm_gt10` và kéo theo giảm `overall` so với `CF` ($g = 1.0$). Trong sự đánh đổi này, `mix` luôn giảm nhẹ đáng kể mức suy giảm toàn cục so với `leaf`.

---

## 6. Những Kết luận Cần Tinh chỉnh Cách Diễn đạt Khi Viết Báo cáo Tổng kết

Để báo cáo tổng kết cuối kỳ đạt độ chuẩn xác khoa học cao nhất, cần lưu ý 3 điểm diễn đạt sau:

1. **Khi trình bày về `NDCG@10` trên nhóm `long_tail_1_10` của ML-100K:**
   - *Không viết gộp:* "Trên ML-100K, `leaf` và `mix` vượt `CF` trên mọi chỉ số của nhóm `long_tail_1_10`."
   - *Cách diễn đạt chuẩn xác:* "Trên ML-100K `long_tail_1_10`, `leaf` và `mix` cải thiện mạnh `Recall@10` (+47.05% / +24.83% trên Test), `Recall@20` (+153.29% / +136.63%) và `NDCG@20` (+78.88% / +66.69%), trong khi riêng `NDCG@10` thấp hơn nhẹ so với `CF` (-2.87% / -13.73% trên Test). Khi mở rộng sang tập Test ML-1M với quy mô mẫu đích lớn hơn (`1,190` đích), cả `leaf` và `mix` đều vượt `CF` trên toàn bộ cả 4 chỉ số (`Recall@10`, `NDCG@10`, `Recall@20`, `NDCG@20`) ở cả 3/3 seeds."
2. **Khi trình bày tỷ số thắng/hòa/thua theo seed (`W–T–L`) trên nhóm `long_tail_1_10`:**
   - Sử dụng bảng phân tách theo từng chỉ số tại **Mục 4.2** của báo cáo kiểm toán này thay vì chỉ dùng 1 cột gộp cho cả 4 chỉ số.
3. **Khi trình bày nguyên nhân thu hẹp khoảng cách `Mix - Leaf` từ ML-100K (+12.83%) sang ML-1M (+3.43%) và cơ chế Over-smoothing:**
   - Giữ đúng thuật ngữ **"Giả thuyết giải thích có cơ sở từ thống kê độ phủ cây"** (như đã trình bày tại Mục 4 của `K01_FINAL_EXPERIMENT_SUMMARY.md`), không dùng từ mang tính khẳng định nhân quả tuyệt đối nếu chưa có thí nghiệm cô lập biến.

---

## 7. Những Vấn đề Cần Thí nghiệm Bổ sung (Đề xuất cho Hướng Phát triển / Future Work)

Các nội dung dưới đây nằm ngoài phạm vi cấu hình đã khóa của đề tài 1 sinh viên (Phương án A), nên không chạy thêm trong phạm vi nộp bài hiện tại nhưng cần được nêu rõ tại mục **Hướng phát triển (Future Work)** của báo cáo:

1. **Đánh giá độc lập nhánh `parent` (`level = "parent"`):** Chạy bổ sung cấu hình 4 phương pháp `["CF", "leaf", "parent", "mix"]` (phạm vi mở rộng 2 sinh viên) để định lượng trực tiếp vị trí của riêng prototype cấp cha so với cấp lá và hỗn hợp hai cấp.
2. **Khảo sát độ nhạy theo hệ số trộn $g$ và thiết kế cổng phụ thuộc tần suất $g(c_i)$:** Thực nghiệm quét $g \in \{0.1, 0.2, \dots, 0.9\}$ hoặc thiết kế hàm cổng thích nghi $g(c_i) = \frac{c_i}{c_i + \tau}$ để kiểm chứng trực tiếp giả thuyết: giữ $g(c_i) \approx 1.0$ cho phim `warm_gt10` sẽ loại bỏ hiện tượng over-smoothing trong khi vẫn giữ được mức tăng thu hồi trên `long_tail_1_10` và `very_few_1_5`.
3. **Thí nghiệm cô lập hiệu ứng kích thước mẫu lá (Controlled Sub-sampling):** Trên cùng tập dữ liệu ML-1M, lấy mẫu con ngẫu nhiên số lượng phim tham gia tính tâm lá xuống mức 15–20 phim/lá để kiểm chứng trực tiếp mối quan hệ nhân quả giữa kích thước mẫu hỗ trợ lá và biên độ cải thiện của `mix` so với `leaf`.

---

## 8. Kết luận Cuối cùng về Mức độ Sẵn sàng của Đề tài K01

- **Độ chính xác và tính toàn vẹn của Mã nguồn – Cấu hình – Checkpoint – Dữ liệu CSV:** **ĐẠT 100% (`0` lỗi kỹ thuật, `0` lỗi dữ liệu, `43/43` bài kiểm thử tự động ĐẠT)**.
- **Độ khớp số liệu giữa hai báo cáo tổng hợp (`K01_FINAL_EXPERIMENT_SUMMARY.md`, `K01_FINAL_COMPARISON_TABLES.md`) và CSV gốc:** **ĐẠT 100% (`max_abs_diff = 0.0`)**.
- **Kết luận nghiệm thu:** Đề tài K01 đã **HOÀN TOÀN SẴN SÀNG** để chuyển sang bước soạn thảo văn bản **Báo cáo Tổng kết cuối kỳ (10–12 trang)** và **Bộ Slide Bảo vệ (10–12 slide)**.
