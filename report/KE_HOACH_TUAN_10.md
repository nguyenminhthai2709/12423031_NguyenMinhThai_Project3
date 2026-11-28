# KẾ HOẠCH TUẦN 10 (GIAI ĐOẠN 1): KIỂM TRA TÀI LIỆU VÀ ĐỀ CƯƠNG BÁO CÁO TỔNG KẾT & SLIDE BẢO VỆ K01

- **Đề tài:** K01 – So sánh prototype ở cấp phân loại rộng và hẹp
- **Sinh viên thực hiện:** Nguyễn Minh Thái (MSSV: 12423031 – Phương án 1 sinh viên)
- **Giai đoạn:** Tuần 10 (Giai đoạn 1) – Kiểm tra tài liệu, đối soát dữ liệu và lập kế hoạch chi tiết trước khi viết Báo cáo tổng kết (10–12 trang) và Slide bảo vệ (10–12 slide)
- **Ngày thực hiện:** 21/11/2026
- **Trạng thái cấu hình & kết quả:** **ĐÃ KHÓA CHÍNH THỨC (LOCKED – Phương án A: `methods = ["CF", "leaf", "mix"]`)**; giữ nguyên tuyệt đối toàn bộ tệp kết quả chính thức.

---

## 1. Kiểm tra sự tồn tại, khả năng đọc và tính toàn vẹn của hệ thống tài liệu

Toàn bộ 13 tệp trọng tâm theo yêu cầu (cùng các báo cáo tuần trước và tệp biểu đồ) đã được đọc và kiểm tra trực tiếp:

### 1.1. Nhóm tài liệu báo cáo và biên bản (`report/`)

| STT | Đường dẫn tệp | Trạng thái | Dung lượng / Cấu trúc | Nội dung chính đã xác nhận |
| :---: | :--- | :---: | :--- | :--- |
| 1 | [`report/BAO_CAO_TUAN_7.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/BAO_CAO_TUAN_7.md) | **Tồn tại & Đọc tốt** | 7 mục đầy đủ | Phân tích Validation `CF`, `leaf`, `mix` trên 3 seed; đối chiếu Phương án A vs B; chốt Phương án A. |
| 2 | [`report/BAO_CAO_TUAN_8.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/BAO_CAO_TUAN_8.md) | **Tồn tại & Đọc tốt** | 5 mục đầy đủ | Kiểm tra trước Test, chạy Test 1 lần, nghiệm thu `TC3`, phân tích Test theo nhóm hỗ trợ & kích thước node, đối chiếu Val vs Test. |
| 3 | [`report/BAO_CAO_TUAN_9.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/BAO_CAO_TUAN_9.md) | **Tồn tại & Đọc tốt** | 8 mục đầy đủ | Kiểm toán SHA-256, đối chiếu `CF` với log BPR-MF (`max_diff = 0.0`), kiểm tra công thức Mean/SD/%, kiểm chứng tái lập bit-exact. |
| 4 | [`report/K01_CONFIG_LOCK.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/K01_CONFIG_LOCK.md) | **Tồn tại & Đọc tốt** | 5 mục đầy đủ | Biên bản khóa chính thức Phương án A (`methods = ["CF", "leaf", "mix"]`, `g = 0.5`, `seeds = [42, 0, 1]`, `tiebreak_seed = 12345`). |
| 5 | [`report/NHAT_KY.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/NHAT_KY.md) | **Tồn tại & Đọc tốt** | Tuần 1 $\to$ Tuần 9 | Ghi chép đầy đủ tiến độ, lệnh chạy, quyết định cấu hình từ Tuần 1 đến Tuần 9. |
| 6 | Các báo cáo giai đoạn trước (`BAO_CAO_TUAN_1.md`, `BAO_CAO_TUAN_3.md`, `BAO_CAO_TUAN_4_5.md`, `BAO_CAO_TUAN_6.md`) | **Tồn tại & Đọc tốt** | 4 tệp Markdown | Nguồn tư liệu chi tiết về giao thức G1, quá trình huấn luyện BPR-MF, công thức toán học và ví dụ tính tay G2. |

### 1.2. Nhóm tệp kết quả thực nghiệm và kiểm toán (`results/`)

| STT | Đường dẫn tệp | Trạng thái | Số dòng / Định dạng | Mã băm SHA-256 / Nội dung xác nhận |
| :---: | :--- | :---: | :--- | :--- |
| 7 | [`results/K01_validation.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01_validation.csv) | **Tồn tại & Đọc tốt** | 36 dòng dữ liệu (+1 header) | SHA-256: `0fe85220...` (3 seeds × 3 methods × 4 groups trên Validation). |
| 8 | [`results/K01_test.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01_test.csv) | **Tồn tại & Đọc tốt** | 36 dòng dữ liệu (+1 header) | SHA-256: `b3689b95...` (3 seeds × 3 methods × 4 groups trên Test, mở đúng 1 lần). |
| 9 | [`results/K01/week9_audit_summary.json`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/week9_audit_summary.json) | **Tồn tại & Đọc tốt** | JSON (386 dòng) | `discrepancies: []` (0 sai lệch), lưu toàn bộ kiểm chứng SHA-256, Mean/SD, % cải thiện và bit-exact reproducibility. |
| 10 | [`results/K01/test_run_manifest.json`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/test_run_manifest.json) | **Tồn tại & Đọc tốt** | JSON (55 dòng) | Lưu vết lần chạy Test duy nhất (`single_test_run_completed: true`), SHA-256 của 3 checkpoint và 4 tệp CSV. |
| 11 | [`results/K01/node_support_analysis.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/node_support_analysis.csv) | **Tồn tại & Đọc tốt** | 18 dòng dữ liệu (+1 header) | Phân tầng 18 nhãn lá (4 lá nhỏ `<30`, 8 lá trung bình `30–100`, 6 lá lớn `>100`) và tỷ lệ mở rộng hỗ trợ lên 5 node cha (`1.16×` đến `26.31×`). |
| 12 | Các tệp CSV phụ trợ (`K01_tree_coverage.csv`, `K01_node_support.csv`, `validation_summary.csv`, `test_summary.csv`, `val_vs_test_summary.csv`, `leakage_audit.md`) | **Tồn tại & Đọc tốt** | CSV & Markdown | Đầy đủ số liệu tổng hợp phục vụ lập bảng trong báo cáo tổng kết. |

### 1.3. Nhóm mã nguồn và dữ liệu cây phân loại

| STT | Đường dẫn tệp | Trạng thái | Nội dung xác nhận |
| :---: | :--- | :---: | :--- |
| 13 | [`models/K01_two_level.py`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/models/K01_two_level.py) | **Tồn tại & Đọc tốt** | 68 dòng; cài đặt `load_tree`, `parent_membership`, `_pooled_level`, `two_level_vectors` (hỗ trợ `"leaf"`, `"parent"`, `"mix"`). |
| 14 | [`tools/experiments/run_K01.py`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/tools/experiments/run_K01.py) | **Tồn tại & Đọc tốt** | 78 dòng; điều phối nạp checkpoint BPR-MF, tính prototype, trộn $g=0.5$, gọi `common.evaluate` và xuất 4 tệp CSV. |
| 15 | [`metadata/convention_tree.json`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/metadata/convention_tree.json) | **Tồn tại & Đọc tốt** | SHA-256: `14aff615...`; định nghĩa 5 nhóm cha (`action_adventure`, `comedy_family`, `drama_romance`, `mystery_fantasy`, `music_documentary`) phủ đúng 18 nhãn lá MovieLens (bỏ `unknown`). |

---

## 2. Tổng hợp những nội dung và kết quả cốt lõi từ Tuần 1 đến Tuần 9

1. **Tuần 1–2 (Giao thức dữ liệu G1 & Cây phân loại hai cấp):**
   - Bộ dữ liệu MovieLens 100K được tiền xử lý theo Giao thức B (G1): lọc tương tác dương `rating >= 4`, khử trùng cặp `(user, item)` giữ bản ghi muộn nhất, lọc 5-core lặp, chia theo tỷ lệ 70% Train (`38,067` tương tác) / 10% Validation (`5,448` tương tác trên `934` users) / 20% Test (`10,898` tương tác trên `938` users) với `seed = 42`. Danh mục gồm `938` users và `1,008` items.
   - Các nhóm đánh giá theo tần suất xuất hiện trong Train ($c_i$): `overall` (1,008 phim), `very_few_1_5` ($1 \le c_i \le 5$: 131 phim, 13.0%), `long_tail_1_10` ($1 \le c_i \le 10$: 321 phim, 31.8%), `warm_gt10` ($c_i > 10$: 687 phim, 68.2%).
   - Khóa cây phân loại quy ước `metadata/convention_tree.json` (18 nhãn lá $\to$ 5 node cha, `root_used = 0`). Triển khai `parent_membership()` đảm bảo mỗi phim chỉ đóng góp tối đa 1 lần vào mỗi node cha (khử trùng lặp cho **318 phim** có $\ge 2$ nhãn lá cùng thuộc một nhóm cha). Đạt `TC1`, `TC2`.
2. **Tuần 3 – Mốc 1 (Huấn luyện mô hình nền BPR-MF trên 3 seed `42, 0, 1`):**
   - Huấn luyện BPR-MF (`embedding_size = 32`, `lr = 0.001`, `reg_lambda = 0.0001`, `batch_size = 1024`, chọn checkpoint theo `NDCG@10` Validation `overall` với dừng sớm `patience = 10` lần kiểm tra / 100 epochs):
     - **Seed 42:** Best epoch = 40, Val `NDCG@10 = 0.154861`, Val `Recall@10 = 0.189648`, `median_train_norm = 1.6055`.
     - **Seed 0:** Best epoch = 110, Val `NDCG@10 = 0.155929`, Val `Recall@10 = 0.192395`, `median_train_norm = 2.4380`.
     - **Seed 1:** Best epoch = 60, Val `NDCG@10 = 0.155645`, Val `Recall@10 = 0.189152`, `median_train_norm = 1.8889`.
   - Phát hiện động cơ thực nghiệm rõ rệt: `CF` hoạt động tốt trên `warm_gt10` nhưng gần như bằng `0` trên `very_few_1_5` (`0.0000`) và rất thấp trên `long_tail_1_10` (`Recall@10 = 0.006319`).
3. **Tuần 4–5 (Xây dựng Prototype hai cấp theo Giao thức G2):**
   - Triển khai `_pooled_level()` và `two_level_vectors()` trong `models/K01_two_level.py`:
     - Cấp lá (`leaf`): tâm 18 lá tính từ các phim có `train_counts > 0`, gộp đều các lá hợp lệ của phim, cân thang G2 (`scale_like_items`).
     - Cấp cha (`parent`): tâm 5 cha tính **trực tiếp từ tập phim con phân biệt** của mỗi cha (không trung bình đều các tâm lá), gộp đều các cha phân biệt của phim, cân thang G2.
     - Hỗn hợp hai cấp (`mix`): lấy $0.5 \cdot \mathbf{v}_{\text{leaf}}^{\text{pooled}} + 0.5 \cdot \mathbf{v}_{\text{parent}}^{\text{pooled}}$ rồi mới cân thang G2 đúng 1 lần.
     - Trộn hậu nghiệm với vector CF (`P.mix` với $g = 0.5$ cố định); phim mất nhãn (`item_id = 875`, `"unknown"`) có `valid = False` và quay về vector CF gốc.
   - Vượt qua 10/10 unit tests (`tests/test_K01_two_level.py`) và đạt `TC2b`.
4. **Tuần 6–7 – Mốc 2 (Đánh giá Validation, Kiểm toán chống rò rỉ & Khóa cấu hình Phương án A):**
   - Đánh giá trên tập Validation (không mở Test):
     - Trên `overall`: `CF` (`R@10 = 0.1904 ± 0.0017`, `N@10 = 0.1555 ± 0.0006`) > `mix` (`R@10 = 0.1758 ± 0.0032`, `N@10 = 0.1353 ± 0.0038`) > `leaf` (`R@10 = 0.1580 ± 0.0037`, `N@10 = 0.1227 ± 0.0035`). **`mix` vượt `leaf` +11.25% `Recall@10` và +10.25% `NDCG@10`**.
     - Trên `long_tail_1_10`: `mix` đạt `Recall@10 = 0.007899` (**+25.00% so với `CF`**), và cả `leaf` lẫn `mix` đều tăng gần gấp đôi `Recall@20` (**+95.67% và +91.67% so với `CF`**).
   - Khóa cấu hình chính thức theo **Phương án A (`methods = ["CF", "leaf", "mix"]`)** tại `report/K01_CONFIG_LOCK.md`.
5. **Tuần 8–9 – Mốc 3 (Mở tập Test một lần duy nhất, Nghiệm thu `TC3` & Kiểm toán tái lập):**
   - Mở tập Test đúng 1 lần duy nhất, đạt 4/4 bài test hợp đồng (`TC1`, `TC2`, `TC2b`, `TC3`) và 39/39 bài test lõi (`43 passed`).
   - Kết quả trên tập Test (`overall`, 938 users, 10,898 targets):
     - `CF`: `Recall@10 = 0.222433 ± 0.008536`, `NDCG@10 = 0.266627 ± 0.009751`, `Recall@20 = 0.334377 ± 0.005103`, `NDCG@20 = 0.288119 ± 0.007842`.
     - `leaf`: `Recall@10 = 0.163923 ± 0.003897`, `NDCG@10 = 0.201958 ± 0.003491`, `Recall@20 = 0.251421 ± 0.005043`, `NDCG@20 = 0.218999 ± 0.003227`.
     - `mix`: `Recall@10 = 0.184958 ± 0.003071`, `NDCG@10 = 0.224954 ± 0.007126`, `Recall@20 = 0.279472 ± 0.002355`, `NDCG@20 = 0.243038 ± 0.005787`.
     - **`mix` vượt `leaf` +12.83% `Recall@10`, +11.39% `NDCG@10`, +11.16% `Recall@20`, +10.98% `NDCG@20`**.
   - Trên nhóm phim thưa của tập Test:
     - `very_few_1_5` (205 targets): `CF` bằng `0.0000` ở mọi chỉ số; `leaf` và `mix` phá vỡ điểm 0 (`Recall@10 = 0.003108`, `Recall@20 = 0.008936` với `leaf` và `0.004274` với `mix`).
     - `long_tail_1_10` (628 targets): `leaf` tăng **+47.05% `Recall@10`** và **+153.29% `Recall@20`** so với `CF`; `mix` tăng **+24.83% `Recall@10`** và **+136.63% `Recall@20`** so với `CF`.
   - Kiểm toán tái lập Tuần 9 xác nhận `0` sai lệch (`max_abs_diff = 0.0`, `bit_exact_vectors = True`).

---

## 3. Danh mục Bảng số liệu và Biểu đồ cần đưa vào Báo cáo Tổng kết

### 3.1. Danh sách 9 Bảng số liệu chính thức
1. **Bảng 1 (Thống kê dữ liệu G1 & Phân nhóm hỗ trợ phim):** Số lượng user (938), item (1,008), tương tác Train/Val/Test (38,067 / 5,448 / 10,898) và phân bố 4 nhóm `overall`, `very_few_1_5`, `long_tail_1_10`, `warm_gt10` (nguồn: `dataset_verify/ml-100k/stats.json` & `HUONG_DAN_CHUNG.md`).
2. **Bảng 2 (Ánh xạ Cây quy ước 2 cấp & Kích thước hỗ trợ Train):** 5 node cha, 18 nhãn lá, số phim hỗ trợ ở từng lá, tổng thô các lá, số phim con phân biệt ở từng cha, số lượt trùng lặp được khử và tỷ lệ mở rộng hỗ trợ $\text{Cha}/\text{Lá}$ từ `1.16×` đến `26.31×` (nguồn: `results/K01_node_support.csv`, `results/K01/node_support_analysis.csv`).
3. **Bảng 3 (Thống kê độ phủ cây phân loại – Nghiệm thu `TC3`):** `items = 1008`, `leaf_nodes = 18`, `parent_nodes = 5`, `root_used = 0`, `items_without_leaf = 1`, `items_multi_parent = 469`, `items_two_leaves_same_parent = 318` (nguồn: `results/K01_tree_coverage.csv`).
4. **Bảng 4 (Ví dụ tính tay từng bước Prototype Lá, Cha và Hỗn hợp trên 4 phim mẫu):** Minh họa trực quan cách khử trùng phim có 2 lá cùng cha và cân thang G2 (nguồn: `report/BAO_CAO_TUAN_4_5.md` & `tests/test_K01_two_level.py`).
5. **Bảng 5 (Cấu hình huấn luyện và Kết quả mô hình nền BPR-MF qua 3 seed `42, 0, 1`):** Epoch dừng sớm, `best_validation_epoch` (40, 110, 60), thời gian chạy, `median_train_norm` (1.6055, 2.4380, 1.8889) và `Val NDCG@10` (nguồn: `report/BAO_CAO_TUAN_3.md`, `report/K01_CONFIG_LOCK.md`).
6. **Bảng 6 (Kết quả thực nghiệm trên tập Validation theo từng Seed và Mean ± SD):** So sánh `CF`, `leaf`, `mix` trên 4 nhóm hỗ trợ ở `@10` và `@20` (nguồn: `results/K01/validation_results.csv`, `results/K01/validation_summary.csv`).
7. **Bảng 7 (Kết quả thực nghiệm trên tập Test theo từng Seed và Mean ± SD):** Bảng kết quả chính thức từ lần mở Test duy nhất trên 4 nhóm hỗ trợ ở `@10` và `@20` (nguồn: `results/K01_test.csv`, `results/K01/test_results.csv`, `results/K01/test_summary.csv`).
8. **Bảng 8 (Đối chiếu tổng hợp Validation vs Test và Tỷ lệ % thay đổi tương đối):** So sánh song song Mean ± SD giữa Validation và Test kèm `% vs CF` và `% Mix vs Leaf` (nguồn: `results/K01/val_vs_test_summary.csv`, `results/K01/week9_audit_summary.json`).
9. **Bảng 9 (Tổng hợp Kiểm thử Hợp đồng `TC1`–`TC3`, Kiểm toán Chống rò rỉ & Mã băm SHA-256 Tái lập):** Chứng nhận 43/43 bài kiểm thử tự động ĐẠT và bảng SHA-256 của 10 tệp trọng yếu (nguồn: `results/K01/week9_audit_summary.json`, `results/K01/leakage_audit.md`).

### 3.2. Danh sách 4 Biểu đồ trực quan (đã có sẵn tại `report/figures/`)
1. **Hình 1 (`report/figures/week8_node_support.png`):** Biểu đồ thanh ngang so sánh kích thước hỗ trợ của 18 nhãn lá (Level 1: từ 13 đến 421 phim) và 5 nhóm cha (Level 2: từ 68 đến 519 phim phân biệt).
2. **Hình 2 (`report/figures/week6_validation_comparison.png`):** Biểu đồ cột có thanh sai số ($\pm 1\text{ SD}$) so sánh `CF`, `Leaf`, `Mix` trên tập Validation (`overall` và `long_tail_1_10`).
3. **Hình 3 (`report/figures/week8_test_comparison.png`):** Biểu đồ cột có thanh sai số ($\pm 1\text{ SD}$) so sánh `CF`, `Leaf`, `Mix` trên tập Test (`overall` `Recall@10` & `NDCG@10`, và nhóm phim thưa `very_few_1_5` & `long_tail_1_10` `Recall@20`).
4. **Hình 4 (`report/figures/week8_val_vs_test.png`):** Biểu đồ đối chiếu tính nhất quán giữa Validation và Test trên `Recall@10` và `NDCG@10` (`overall`).

---

## 4. Đề xuất Cấu trúc Báo cáo Tổng kết Cuối kỳ (10–12 trang, không tính Phụ lục)

Báo cáo sẽ được soạn thảo tại `report/BAO_CAO_TONG_KET_K01.md` với dung lượng tương đương **10–12 trang A4 chuẩn học thuật**, chia thành **7 Chương chính + Tài liệu tham khảo + Phụ lục**:

### Trang bìa & Tóm tắt (Abstract) (~0.5 trang)
- Thông tin đề tài K01, sinh viên thực hiện (Nguyễn Minh Thái – MSSV 12423031), giảng viên hướng dẫn.
- Tóm tắt ngắn gọn (200–250 từ): Bối cảnh bài toán gợi ý phim với thông tin phân cấp hai mức trên MovieLens 100K, phương pháp xây dựng prototype cấp lá và kết hợp hai cấp (lá + cha) trên nền BPR-MF đóng băng với hệ số trộn cố định $g=0.5$, và hai phát hiện thực nghiệm chính trên 3 seed (`42, 0, 1`).

### Chương 1: Giới thiệu và Đặt vấn đề (~1.5 trang)
- **1.1. Bối cảnh và Động cơ nghiên cứu:** Hạn chế của Collaborative Filtering thuần túy (BPR-MF) đối với các mục ít tương tác (long-tail / near-cold) và sự đánh đổi bản chất giữa phân loại cấp hẹp (chi tiết nhưng mẫu hỗ trợ nhỏ, phương sai cao) với phân loại cấp rộng (kích thước hỗ trợ lớn, ổn định nhưng độ phân giải ngữ nghĩa thô).
- **1.2. Câu hỏi nghiên cứu và Phạm vi thực nghiệm (Phương án 1 sinh viên):** Làm rõ câu hỏi nghiên cứu của K01 và phạm vi thực nghiệm chính thức đã khóa theo Phương án A (`methods = ["CF", "leaf", "mix"]` trên cây quy ước MovieLens 100K, 3 seed `42, 0, 1`, $g = 0.5$). Nêu rõ giới hạn phạm vi kết luận (không đánh giá `parent` đứng độc lập trong bảng thực nghiệm chính).
- **1.3. Đóng góp chính của báo cáo:** (i) Triển khai và kiểm chứng toán học bộ tạo vector prototype hai cấp tuân thủ nghiêm ngặt giao thức G2 (khử trùng phim đa lá cùng cha, tính tâm cha trực tiếp từ phim con phân biệt); (ii) Đánh giá thực nghiệm có kiểm soát chống rò rỉ dữ liệu qua 3 seed; (iii) Phân tích sâu sự đánh đổi giữa nhóm phim thưa (`very_few_1_5`, `long_tail_1_10`) và nhóm phim phổ biến (`warm_gt10`) dưới hệ số trộn tĩnh $g=0.5$.

### Chương 2: Cơ sở lý thuyết và Công trình liên quan (~1.5 trang)
- **2.1. Lọc cộng tác phân rã ma trận với hàm mất mát xếp hạng BPR-MF [BB01]:** Công thức chấm điểm tích vô hướng $\hat{y}_{ui} = \langle \mathbf{e}_u, \mathbf{e}_i \rangle$, hàm mục tiêu BPR-Opt với phạt $L_2$, cơ chế lấy mẫu âm trên danh mục train và lý do các phim ít tương tác có chuẩn vector $\|\mathbf{e}_i\|_2$ nhỏ.
- **2.2. Khai thác cây phân loại (Taxonomy) trong Hệ gợi ý [BB18, BB19, BB20]:** Liên hệ với phương pháp lan truyền sở thích theo cây của Ziegler et al. (2004), phân cấp mục của Koenigstein et al. (2011) và làm trơn phân cấp cho mục thưa của Menon et al. (2011).
- **2.3. Giao thức đánh giá xếp hạng toàn danh mục và chia dữ liệu [BB04, BB05, BB07]:** Lý do xếp hạng toàn bộ danh mục thay vì lấy mẫu âm khi đánh giá (Krichene & Rendle, 2020) và định nghĩa chính xác của `Recall@K`, `NDCG@K` (Järvelin & Kekäläinen, 2002).

### Chương 3: Phương pháp Xây dựng Prototype Hai cấp trên Cây Quy ước (~2.5 trang)
- **3.1. Cấu trúc Cây phân loại quy ước MovieLens 100K (`convention_tree.json`):** Trình bày **Bảng 2**, **Bảng 3** và **Hình 1**; phân tích 18 nhãn lá, 5 nhóm cha, `root_used = 0`, 1 phim mất nhãn (`item_id = 875`) và 318 phim có $\ge 2$ nhãn lá cùng thuộc một nhóm cha.
- **3.2. Ma trận thuộc nhóm cha và Quy tắc khử trùng lặp (`parent_membership`):** Định nghĩa toán học $Y_{i,p}^{(P)} = \bigvee_{l \in \text{leaves}(p)} Y_{i,l}^{(L)} \in \{0, 1\}$ và chứng minh vì sao tính tâm cha trực tiếp từ các phim con phân biệt tránh được sai lệch trọng số so với việc lấy trung bình đều các tâm lá (điều kiện hợp đồng `TC2`).
- **3.3. Công thức toán học của Prototype Cấp lá (`leaf`), Cấp cha (`parent`) và Hỗn hợp (`mix`):** Trình bày trọn vẹn hệ thống công thức 5 bước của Giao thức G2 (`label_prototypes` $\to$ `uniform_label_weights` $\to$ `pool_items` $\to$ tổ hợp $0.5\text{ lá} + 0.5\text{ cha}$ $\to$ `scale_like_items` với trung vị chuẩn $m$ $\to$ `P.mix` với $g=0.5$). Giải thích rõ quy ước "tự đóng góp" (self-contribution) hợp lệ trên tập Train.
- **3.4. Ví dụ tính tay kiểm chứng từng bước:** Trình bày **Bảng 4** (ví dụ 4 phim, 3 lá, 2 cha trong không gian 2 chiều) đối chiếu khớp tuyệt đối với kết quả chạy mã nguồn.

### Chương 4: Thiết lập Thực nghiệm và Quy trình Khóa Cấu hình (~1.5 trang)
- **4.1. Giao thức chia dữ liệu G1 và Phân nhóm hỗ trợ phim:** Trình bày **Bảng 1** và lý do sử dụng ngưỡng `very_few_1_5` (1–5 tương tác, Lõi 1.2) để đảm bảo đủ kích thước mẫu đánh giá (`exploratory = 0`).
- **4.2. Huấn luyện mô hình nền BPR-MF và Trích xuất Vector đóng băng:** Trình bày **Bảng 5** (kết quả huấn luyện 3 seed `42, 0, 1`, epoch dừng sớm và thống kê chuẩn L2 của `U`, `V`).
- **4.3. Quy trình khóa cấu hình (Tuần 7) và Kiểm soát chống rò rỉ dữ liệu:** Tóm tắt biên bản `K01_CONFIG_LOCK.md`, quy tắc phá hòa tất định (`tiebreak_seed = 12345`), quy tắc loại trừ mục dương khi đánh giá Validation/Test và 6 tiêu chí chống rò rỉ dữ liệu.

### Chương 5: Kết quả Thực nghiệm và Phân tích Chuyên sâu (~2.5 trang)
- **5.1. Kết quả trên tập Validation và Căn cứ khóa cấu hình:** Trình bày **Bảng 6** và **Hình 2**; phân tích sự nhất quán qua 3 seed trên tập Validation.
- **5.2. Kết quả chính thức trên tập Test (`overall`):** Trình bày **Bảng 7**, **Bảng 8** và **Hình 3 (Panel A)**, **Hình 4**; phân tích mức cải thiện **+12.83% `Recall@10`** và **+11.39% `NDCG@10`** của `mix` so với `leaf` trên toàn tập Test.
- **5.3. Phân tích theo nhóm hỗ trợ phim (`very_few_1_5`, `long_tail_1_10`, `warm_gt10`):** Trình bày **Hình 3 (Panel B)**; làm rõ hiệu quả vượt trội của `leaf` và `mix` so với `CF` trên các phim ít tương tác (`very_few_1_5` vượt ngưỡng 0 của `CF`; `long_tail_1_10` tăng **+136.63% đến +153.29% `Recall@20`**) và hiện tượng làm trơn quá mức (over-smoothing) trên nhóm `warm_gt10` (chiếm 94.24% đích Test) do hệ số trộn cố định $g=0.5$.
- **5.4. Phân tích theo kích thước hỗ trợ của cây phân cấp:** Liên hệ tỷ lệ mở rộng mẫu từ lá lên cha (`4.00×`–`26.31×` ở nhóm 4 lá nhỏ `< 30` phim) với sự suy giảm phương sai của vector prototype trong phương pháp `mix`.
- **5.5. Phân tách rõ Kết quả thực nghiệm và Giả thuyết giải thích:** Lập bảng phân định rạch ròi những gì dữ liệu CSV trực tiếp chứng minh và những cơ chế hình học dùng để lý giải kết quả.

### Chương 6: Kiểm toán Tính Tái lập, Hạn chế và Hướng phát triển (~1.0 trang)
- **6.1. Kiểm toán tính tái lập và Nghiệm thu hợp đồng (`TC1`–`TC3`):** Trình bày **Bảng 9** (kết quả kiểm toán SHA-256, đối chiếu `CF` với log BPR-MF `max_diff = 0.0`, kiểm chứng `bit_exact_vectors = True` và `43/43` bài test `pytest` ĐẠT).
- **6.2. Các hạn chế của nghiên cứu (Limitations):**
  1. Hệ số trộn tĩnh toàn cục $g = 0.5$ áp dụng đồng đều cho cả phim `warm_gt10` lẫn phim `very_few_1_5`.
  2. Cây phân loại `convention_tree.json` là cây quy ước mô phỏng 2 cấp trên MovieLens 100K (không phải cây phân loại tự nhiên nhiều tầng của chuyên gia).
  3. Phạm vi 1 sinh viên (Phương án A) tập trung vào `CF`, `leaf`, `mix`, chưa tách riêng cột thực nghiệm độc lập cho `parent` trên bảng chính thức.
  4. Quy ước gộp đều (`uniform_label_weights`) chưa phân biệt trọng số mức độ đặc trưng của từng thể loại đối với từng bộ phim.
- **6.3. Hướng phát triển (Future Work):** Thiết kế cổng trộn phụ thuộc tần suất $g(c_i)$ (chỉ làm trơn mạnh khi $c_i$ nhỏ và tiến dần về $g \to 1$ khi $c_i$ lớn), mở rộng đánh giá độc lập nhánh `parent` và thử nghiệm trên MovieLens 1M / gói A-Small.

### Chương 7: Kết luận (~0.5 trang)
- Trả lời ngắn gọn, súc tích câu hỏi nghiên cứu của đề tài K01 bằng các con số định lượng đã kiểm chứng trên cả Validation và Test.

### Tài liệu tham khảo & Phụ lục (Ngoài phạm vi 10–12 trang chính)
- Danh mục tài liệu tham khảo chuẩn IEEE/ACM (`[BB01]`, `[BB04]`, `[BB05]`, `[BB07]`, `[BB18]`, `[BB19]`, `[BB20]`, `[DL01]`, `[DL02]`, `[CC01]`, `[CC11]`, `[CC12]`, `[CC13]`, `[CC14]`).
- Phụ lục lệnh tái lập nhanh từ đầu đến cuối và trích đoạn mã nguồn `models/K01_two_level.py`.

---

## 5. Đề xuất Cấu trúc Slide Bảo vệ Cuối kỳ (12 Slide)

Bộ slide thuyết trình sẽ được thiết kế tại `report/SLIDE_BAO_VE_K01.md` gồm **12 slide** mạch lạc, trực quan, bám sát thời lượng báo cáo 10–12 phút:

1. **Slide 1 – Trang tiêu đề:** Tên đề tài K01 (*"So sánh prototype ở cấp phân loại rộng và hẹp"*), thông tin sinh viên Nguyễn Minh Thái (12423031), mô hình nền BPR-MF, bộ dữ liệu MovieLens 100K.
2. **Slide 2 – Động cơ & Câu hỏi nghiên cứu:** Vấn đề độ thưa ở nhóm phim ít tương tác trong BPR-MF (`very_few_1_5`, `long_tail_1_10`); sự đánh đổi giữa phân loại cấp hẹp (Lá) và cấp rộng (Cha); câu hỏi nghiên cứu và phạm vi Phương án A (`CF`, `leaf`, `mix`).
3. **Slide 3 – Cây phân loại quy ước 2 cấp & Thống kê độ phủ (`TC1`, `TC3`):** Sơ đồ ánh xạ 18 nhãn lá $\to$ 5 node cha (`convention_tree.json`), bảng độ phủ (1,008 phim, `root_used = 0`, 1 phim mất nhãn, 469 phim đa cha, **318 phim có $\ge 2$ lá cùng cha**) kèm **Hình 1 (`week8_node_support.png`)**.
4. **Slide 4 – Phương pháp xây dựng Prototype hai cấp (Giao thức G2, `TC2`, `TC2b`):** Công thức toán học của `leaf`, `parent` (tính trực tiếp từ phim con phân biệt, khử trùng lặp) và `mix` ($0.5\text{ lá} + 0.5\text{ cha}$, cân thang trung vị $m$, trộn hậu nghiệm $g = 0.5$).
5. **Slide 5 – Ví dụ tính tay minh họa & Kiểm thử đơn vị:** Bảng ví dụ tính tay trên 4 phim mẫu chứng minh không đếm lặp phim có 2 lá cùng cha và kết quả vượt qua 10/10 unit tests (`tests/test_K01_two_level.py`).
6. **Slide 6 – Thiết lập thực nghiệm & Huấn luyện BPR-MF nền (Mốc 1):** Giao thức chia dữ liệu G1 (938 users, 1,008 items, 38,067 / 5,448 / 10,898), kết quả huấn luyện BPR-MF trên 3 seed (`42, 0, 1`) và quy trình khóa cấu hình trước khi mở Test.
7. **Slide 7 – Kết quả trên tập Validation & Quyết định khóa cấu hình (Mốc 2):** Bảng tổng hợp Validation (Mean ± SD) và **Hình 2 (`week6_validation_comparison.png`)** (`mix` vượt `leaf` +11.25% `Recall@10` trên `overall` và vượt `CF` +25.00% `Recall@10` trên `long_tail_1_10`).
8. **Slide 8 – Kết quả chính thức trên tập Test (`overall` & `warm_gt10`):** Bảng kết quả Test (Mean ± SD qua 3 seed) và **Hình 3 Panel A (`week8_test_comparison.png`)** (`mix` đạt `Recall@10 = 0.1850`, `NDCG@10 = 0.2250`, vượt `leaf` **+12.83% `Recall@10`** và **+11.39% `NDCG@10`**).
9. **Slide 9 – Hiệu quả trên nhóm phim thưa (`very_few_1_5` & `long_tail_1_10`) và Phân tích kích thước Node:** **Hình 3 Panel B**; trên Test `very_few_1_5`, `leaf` và `mix` phá vỡ mức `0.0` của `CF`; trên `long_tail_1_10`, `Recall@20` tăng gấp **2.37–2.53 lần** (+136.6% đến +153.3% so với `CF`); giải thích bằng hệ số mở rộng mẫu từ lá nhỏ lên cha (`4.0×`–`26.31×`).
10. **Slide 10 – Đối chiếu Validation vs Test & Phân tích sự đánh đổi của $g = 0.5$:** **Hình 4 (`week8_val_vs_test.png`)**; tính nhất quán tuyệt đối giữa Validation và Test; thảo luận hiện tượng over-smoothing trên nhóm `warm_gt10` (chiếm 94.24% đích Test) khi dùng hệ số trộn cố định $g = 0.5$.
11. **Slide 11 – Kiểm toán Tính tái lập, Chống rò rỉ & Nghiệm thu Hợp đồng:** Bảng tổng hợp `43/43` bài test `pytest` ĐẠT (`39 test lõi + 4 test hợp đồng TC1, TC2, TC2b, TC3`), kiểm chứng SHA-256 và `max_abs_diff = 0.0`.
12. **Slide 12 – Kết luận, Hạn chế & Hướng phát triển:** Tóm tắt 3 kết luận chính trả lời câu hỏi nghiên cứu, 3 hạn chế thực tế và đề xuất cơ chế cổng trộn thích nghi theo tần suất $g(c_i)$.

---

## 6. Rà soát các nội dung còn thiếu hoặc chưa đủ bằng chứng & Nguyên tắc phân định

### 6.1. Các nội dung KHÔNG đưa vào kết luận (do ngoài phạm vi hoặc chưa có bằng chứng thực nghiệm trực tiếp)
1. **Không kết luận `parent` độc lập tốt hơn hay kém hơn `leaf`:**
   - Dù hàm `two_level_vectors(..., level="parent")` đã được cài đặt và vượt qua unit test (`TC2`), cấu hình thực nghiệm chính thức đã khóa theo Phương án A chỉ chạy 3 phương pháp `["CF", "leaf", "mix"]`. Do đó, báo cáo và slide tuyệt đối không suy diễn điểm `Recall@10` hay `NDCG@10` của riêng `parent` độc lập.
2. **Không khẳng định hiệu quả khi thay đổi $g \neq 0.5$ hoặc dùng cổng học được $g(c_i)$:**
   - Theo quy định của đề tài K01, hệ số trộn được cố định tại $g = 0.5$ (`mix_g = 0.5`, không tinh chỉnh $g$). Việc hệ số $g(c_i)$ phụ thuộc tần suất có thể khắc phục over-smoothing trên `warm_gt10` phải được trình bày rõ là **đề xuất hướng phát triển (Future Work)** dựa trên quan sát thực nghiệm, không phải kết quả đã chạy trong K01.
3. **Không khái quát hóa cây quy ước thành tri thức phân loại tự nhiên:**
   - Theo đúng lưu ý tại `metadata/convention_tree.json` và `docs/PHIEU_K01.md` (Mục 9), cây 18 lá $\to$ 5 cha là cây quy ước phục vụ thí nghiệm mô phỏng hai cấp trên MovieLens 100K; kết luận chỉ áp dụng cho cấp độ gộp dưới ánh xạ đã công bố.

### 6.2. Bảng phân biệt rõ Kết quả thực nghiệm (Facts) và Giả thuyết giải thích (Explanatory Hypotheses)

| Hiện tượng quan sát | Kết quả thực nghiệm đã chứng minh (từ CSV chính thức) | Giả thuyết / Cơ chế giải thích trong Báo cáo |
| :--- | :--- | :--- |
| **1. `Mix` so với `Leaf` trên toàn tập (`overall`) và `warm_gt10`** | `Mix` vượt `Leaf` trên cả 3 seed ở cả Validation (+11.25% `R@10`, +10.25% `N@10`) và Test (**+12.83% `R@10`**, **+11.39% `N@10`**). | Việc kết hợp thêm tâm cấp cha (có kích thước hỗ trợ lớn từ 68–519 phim phân biệt, mở rộng gấp `4.0×`–`26.31×` so với 4 lá nhỏ) giúp giảm phương sai mẫu của tâm cấp lá và tạo ra hướng làm trơn ổn định hơn cho các phim đa nhãn. |
| **2. `Leaf` và `Mix` so với `CF` trên nhóm phim thưa (`long_tail_1_10` & `very_few_1_5`)** | Trên `long_tail_1_10` (Test), `Leaf` và `Mix` tăng `Recall@10` thêm **+47.05% / +24.83%** và tăng `Recall@20` thêm **+153.29% / +136.63%** so với `CF`. Trên `very_few_1_5` (Test), `CF = 0.0` còn `Leaf` và `Mix` đều đạt `Recall@10 = 0.003108`. | Các phim có ít tương tác ($1 \le c_i \le 10$) có quá ít cặp huấn luyện dương trong BPR-MF nên vector nhúng cá thể bị nhiễu và có độ dài nhỏ; việc cộng thêm $0.5 \cdot \hat{\mathbf{v}}_i^{\text{tax}}$ (đã được cân thang về trung vị chuẩn $m$) giúp bù đắp tín hiệu ngữ nghĩa theo thể loại. |
| **3. `CF` so với `Leaf` và `Mix` trên nhóm `warm_gt10` và `overall`** | `CF` đạt `Recall@10` cao nhất trên `warm_gt10` (Test: `0.2333` so với `0.1947` của `Mix` và `0.1725` của `Leaf`). Vì `warm_gt10` chiếm **94.24%** tổng số tương tác đích (`10,270 / 10,898`), kết quả `overall` bị chi phối bởi `warm_gt10`. | Đối với phim đã có $>10$ tương tác train, vector $\mathbf{e}_i^{\text{CF}}$ đã học được đặc trưng cá nhân hóa tinh vi. Việc áp cứng $g = 0.5$ cho mọi phim làm thay thế 50% vector cá thể bằng tâm thể loại chung, gây ra hiện tượng làm trơn quá mức (over-smoothing) giữa các phim phổ biến cùng thể loại. |

### 6.3. Các tài liệu cần soạn thảo mới trong Giai đoạn 2 của Tuần 10
Hiện tại toàn bộ dữ liệu CSV, bảng kiểm toán JSON, mã nguồn, unit test và 4 biểu đồ PNG đã đầy đủ 100%. Chỉ còn **2 tài liệu văn bản cuối kỳ** cần được viết trong bước tiếp theo (sau khi bạn duyệt kế hoạch này):
1. **Báo cáo tổng kết 10–12 trang:** `report/BAO_CAO_TONG_KET_K01.md`
2. **Slide thuyết trình bảo vệ 12 slide:** `report/SLIDE_BAO_VE_K01.md`
3. Cập nhật dòng Tuần 10 vào `report/NHAT_KY.md`.

---

## 7. Kiểm tra tính nhất quán giữa Báo cáo Tuần 8, Tuần 9 và Dữ liệu CSV chính thức

Qua đối soát chéo từng con số giữa [`report/BAO_CAO_TUAN_8.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/BAO_CAO_TUAN_8.md), [`report/BAO_CAO_TUAN_9.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/BAO_CAO_TUAN_9.md) và các tệp CSV chính thức ([`results/K01_validation.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01_validation.csv), [`results/K01_test.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01_test.csv), [`results/K01_tree_coverage.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01_tree_coverage.csv), [`results/K01_node_support.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01_node_support.csv)):

| Hạng mục đối soát | Báo cáo Tuần 8 | Báo cáo Tuần 9 & `week9_audit_summary.json` | Dữ liệu CSV gốc (`results/K01_*.csv`) | Kết luận |
| :--- | :---: | :---: | :---: | :---: |
| **Validation `overall` Recall@10 (CF / Leaf / Mix)** | `0.1904` / `0.1580` / `0.1758` | `0.190398` / `0.157992` / `0.175765` | `0.190398` / `0.157992` / `0.175765` | **Nhất quán 100%** |
| **Validation `overall` NDCG@10 (CF / Leaf / Mix)** | `0.1555` / `0.1227` / `0.1353` | `0.155478` / `0.122732` / `0.135309` | `0.155478` / `0.122732` / `0.135309` | **Nhất quán 100%** |
| **Test `overall` Recall@10 (CF / Leaf / Mix)** | `0.222433` / `0.163923` / `0.184958` | `0.222433` / `0.163923` / `0.184958` | `0.222433` / `0.163923` / `0.184958` | **Nhất quán 100%** |
| **Test `overall` NDCG@10 (CF / Leaf / Mix)** | `0.266627` / `0.201958` / `0.224954` | `0.266627` / `0.201958` / `0.224954` | `0.266627` / `0.201958` / `0.224954` | **Nhất quán 100%** |
| **Test `very_few_1_5` Recall@10 & Recall@20 (CF / Leaf / Mix)** | R@10: `0.0` / `0.003108` / `0.003108`<br>R@20: `0.0` / `0.008936` / `0.004274` | R@10: `0.0` / `0.003108` / `0.003108`<br>R@20: `0.0` / `0.008936` / `0.004274` | R@10: `0.0` / `0.003108` / `0.003108`<br>R@20: `0.0` / `0.008936` / `0.004274` | **Nhất quán 100%** |
| **Test `long_tail_1_10` Recall@10 & Recall@20 (CF / Leaf / Mix)** | R@10: `0.002473` / `0.003636` / `0.003087`<br>R@20: `0.003956` / `0.010022` / `0.009362` | R@10: `0.002473` / `0.003636` / `0.003087`<br>R@20: `0.003956` / `0.010022` / `0.009362` | R@10: `0.002473` / `0.003636` / `0.003087`<br>R@20: `0.003956` / `0.010022` / `0.009362` | **Nhất quán 100%** |
| **Test `warm_gt10` Recall@10 & NDCG@10 (CF / Leaf / Mix)** | R@10: `0.233312` / `0.172495` / `0.194664`<br>N@10: `0.270867` / `0.205345` / `0.228707` | R@10: `0.233312` / `0.172495` / `0.194664`<br>N@10: `0.270867` / `0.205345` / `0.228707` | R@10: `0.233312` / `0.172495` / `0.194664`<br>N@10: `0.270867` / `0.205345` / `0.228707` | **Nhất quán 100%** |
| **Thống kê độ phủ cây (`K01_tree_coverage.csv`)** | `1008, 18, 5, 0, 1, 469, 318` | `1008, 18, 5, 0, 1, 469, 318` | `1008, 18, 5, 0, 1, 469, 318` | **Nhất quán 100%** |
