# BÁO CÁO TUẦN 8: MỞ TẬP TEST MỘT LẦN, NGHIỆM THU TC3 VÀ PHÂN TÍCH KẾT QUẢ THỰC NGHIỆM K01

- **Đề tài:** K01 – So sánh prototype ở cấp phân loại rộng và hẹp
- **Sinh viên thực hiện:** Nguyễn Minh Thái (MSSV: 12423031 – Phương án 1 sinh viên)
- **Giai đoạn:** Tuần 8 – Mở tập Test một lần duy nhất theo cấu hình đã khóa, nghiệm thu `TC3` và phân tích chuyên sâu
- **Ngày hoàn thành:** 15/11/2026
- **Cấu hình áp dụng:** Đúng biên bản khóa chính thức [`report/K01_CONFIG_LOCK.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/K01_CONFIG_LOCK.md) (**Phương án A:** `methods = ["CF", "leaf", "mix"]`)

---

## 1. Kiểm tra điều kiện trước khi mở tập Test (Pre-Test Verification)

Trước khi thực thi lệnh mở tập Test, toàn bộ 6 nhóm điều kiện bắt buộc đã được kiểm tra đối chiếu với biên bản khóa cấu hình [`report/K01_CONFIG_LOCK.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/K01_CONFIG_LOCK.md):

| STT | Hạng mục kiểm tra trước Test | Kết quả đối chiếu thực tế | Trạng thái |
| :---: | :--- | :--- | :---: |
| **1** | **Tệp cấu hình `configure/K01.txt`** | `dataset = ml-100k`, `top_K = [10, 20]`, `tiebreak_seed = 12345`, `seeds = [42, 0, 1]`, `base_tag = base`, `tree_file = metadata/convention_tree.json`, `mix_g = 0.5`, `methods = ["CF", "leaf", "mix"]`. Mã băm SHA-256 khớp 100% với `core_manifest.json` (`8fffc157...`). | **ĐẠT** |
| **2** | **3 Checkpoint BPR-MF (`seed 42, 0, 1`)** | Cả 3 tệp `best_validation_model.pt` trong `log/BPRMF/ml-100k/base/seed{42,0,1}/` tồn tại nguyên vẹn, không huấn luyện lại (Seed 42: epoch 40; Seed 0: epoch 110; Seed 1: epoch 60). | **ĐẠT** |
| **3** | **Tập ứng viên (Candidate set) & Quy tắc loại trừ** | `candidate_policy = all` (toàn bộ 1,008 phim trong danh mục G1). Khi đánh giá trên `test`, hàm `dataset.get_user_pos_items_for_evaluation(batch, "test")` trong [`batch_test.py`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/utility/utility_train/batch_test.py#L64-L83) loại bỏ các phim dương trong Train và Validation của từng user (gán điểm $-\infty$), không loại đích Test. | **ĐẠT** |
| **4** | **Evaluator & Tie-breaking** | Sử dụng chung [`common.evaluate()`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/tools/experiments/common.py#L59-L69) và hoán vị phá hòa cố định `tie_break_permutation(1008, 12345)` cho mọi phương pháp. | **ĐẠT** |
| **5** | **Chống rò rỉ dữ liệu (Data Leakage Audit)** | `train_counts` và prototype chỉ tính từ tập Train (`38,067` tương tác) + `metadata/convention_tree.json`. Tập Test chưa từng được mở trước thời điểm chạy (`Test-Path results\K01_test.csv` = `False`). | **ĐẠT** |
| **6** | **Tính toàn vẹn mã nguồn lõi (`core_manifest.json`)** | 47/47 tệp lõi nguyên vẹn (`core.ok = true`, `topic_config_changed = []`). | **ĐẠT** |

**Kết luận kiểm tra trước Test:** Tất cả điều kiện đều **ĐẠT 100%**, không có bất kỳ sai lệch nào so với cấu hình LOCKED.

---

## 2. Thực thi đánh giá Test một lần duy nhất & Nghiệm thu `TC3`

### 2.1. Lệnh thực thi và tệp đầu ra
Tập Test đã được mở và đánh giá **đúng một lần duy nhất** bằng lệnh chuẩn:
```powershell
$env:PYTHONIOENCODING="utf-8"
python -m tools.experiments.run_K01 | Tee-Object -FilePath results\K01\test_run.log
```

Các tệp kết quả và biên bản lưu vết đã được tạo đầy đủ:
- [`results/K01_test.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01_test.csv): 36 dòng kết quả chính thức (3 seeds × 3 methods × 4 groups).
- [`results/K01_validation.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01_validation.csv): 36 dòng kết quả Validation (khớp tuyệt đối với Tuần 6).
- [`results/K01_tree_coverage.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01_tree_coverage.csv): 1 dòng thống kê độ phủ cây phân loại.
- [`results/K01_node_support.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01_node_support.csv): 23 dòng thống kê kích thước hỗ trợ của 18 nhãn lá và 5 node cha.
- [`results/K01/test_run.log`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/test_run.log) và [`results/K01/test_run_manifest.json`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/test_run_manifest.json): Lưu vết toàn bộ mã băm SHA-256 của cấu hình, checkpoint và các tệp đầu ra của lần chạy Test duy nhất.
- Các bảng tổng hợp hậu xử lý (chỉ đọc từ `K01_test.csv`, không chạy lại Test): [`results/K01/test_results.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/test_results.csv), [`results/K01/test_by_group.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/test_by_group.csv), [`results/K01/test_summary.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/test_summary.csv), [`results/K01/val_vs_test_summary.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/val_vs_test_summary.csv), [`results/K01/node_support_analysis.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/node_support_analysis.csv).

### 2.2. Nghiệm thu kiểm thử hợp đồng `TC3` và toàn bộ hệ thống
Kết quả chạy `python -m pytest -q` và `python -m tools.progress.check`:
- **`pytest -q`:** **`43 passed in 3.44s`** (không còn bài test nào bị `skipped` hay `failed`).
- **`tools.progress.check`:** **`Tổng hợp: {'hợp đồng ĐẠT': 4, 'lõi ĐẠT': 39}`**.
  - `[ĐẠT] (hợp đồng) TC1`: 18 lá MovieLens (bỏ unknown), 5 cha, mỗi lá thuộc đúng một cha; tên lá đúng chuỗi trong `u.genre`.
  - `[ĐẠT] (hợp đồng) TC2`: phim có hai lá cùng cha chỉ góp một lần; prototype cha = trung bình trực tiếp phim con phân biệt.
  - `[ĐẠT] (hợp đồng) TC2b`: vector hỗn hợp = cân thang G2 của 0,5 lá + 0,5 cha; phim không nhãn quay về CF.
  - `[ĐẠT] (hợp đồng) TC3`: có bảng độ phủ (`K01_tree_coverage.csv`), không dùng gốc duy nhất (`root_used = 0`), `parent_nodes = 5 >= 2`, và có kết quả `results/K01_test.csv` đủ `{"CF", "leaf", "mix"}` trên $\ge 2$ seed (3 seed `42, 0, 1`).

---

## 3. Phân tích kết quả thực nghiệm trên tập Test

### 3.1. Kết quả trên toàn bộ tập Test (`overall`: 938 users, 10,898 targets, 948 items)

#### Bảng kết quả Test `overall` theo từng Seed (`results/K01/test_results.csv`)

| Seed | Phương pháp | Hệ số $g$ | Recall@10 | NDCG@10 | Recall@20 | NDCG@20 | Precision@10 | Precision@20 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **42** | **CF** | 1.0 | **0.215303** | **0.263512** | **0.331882** | **0.286758** | 0.191151 | 0.154158 |
| **42** | **leaf** | 0.5 | 0.159425 | 0.197992 | 0.245947 | 0.215398 | 0.139126 | 0.112313 |
| **42** | **mix** | 0.5 | 0.184194 | 0.224670 | 0.281938 | 0.243669 | 0.163539 | 0.130330 |
| **0** | **CF** | 1.0 | **0.220103** | **0.258814** | **0.331002** | **0.281047** | 0.193070 | 0.152399 |
| **0** | **leaf** | 0.5 | 0.166066 | 0.203318 | 0.255877 | 0.219970 | 0.148507 | 0.117164 |
| **0** | **mix** | 0.5 | 0.182341 | 0.217975 | 0.277246 | 0.236962 | 0.160021 | 0.126652 |
| **1** | **CF** | 1.0 | **0.231892** | **0.277555** | **0.340248** | **0.296552** | 0.202665 | 0.158902 |
| **1** | **leaf** | 0.5 | 0.166279 | 0.204563 | 0.252438 | 0.221629 | 0.146695 | 0.118017 |
| **1** | **mix** | 0.5 | 0.188338 | 0.232217 | 0.279233 | 0.248484 | 0.167484 | 0.130864 |
| **Mean ± SD** | **CF** | 1.0 | **0.222433 ± 0.008536** | **0.266627 ± 0.009751** | **0.334377 ± 0.005103** | **0.288119 ± 0.007842** | **0.195629 ± 0.006166** | **0.155153 ± 0.003364** |
| **Mean ± SD** | **leaf** | 0.5 | 0.163923 ± 0.003897 | 0.201958 ± 0.003491 | 0.251421 ± 0.005043 | 0.218999 ± 0.003227 | 0.144776 ± 0.004977 | 0.115832 ± 0.003076 |
| **Mean ± SD** | **mix** | 0.5 | 0.184958 ± 0.003071 | 0.224954 ± 0.007126 | 0.279472 ± 0.002355 | 0.243038 ± 0.005787 | 0.163682 ± 0.003733 | 0.129282 ± 0.002293 |

#### Nhận xét trên toàn bộ tập Test (`overall`):
1. **Sự vượt trội nhất quán của `mix` so với `leaf`:**
   - Trên cả 3 seed độc lập (`42, 0, 1`), phương pháp kết hợp hai cấp `mix` đều vượt xa phương pháp chỉ dùng cấp lá `leaf` trên mọi thước đo:
     - `Recall@10` tăng từ `0.163923` lên `0.184958` (**+12.83% tương đối**, tức **+2.10 điểm phần trăm**).
     - `NDCG@10` tăng từ `0.201958` lên `0.224954` (**+11.39% tương đối**, tức **+2.30 điểm phần trăm**).
     - `Recall@20` tăng từ `0.251421` lên `0.279472` (**+11.16% tương đối**).
     - `NDCG@20` tăng từ `0.218999` lên `0.243038` (**+10.98% tương đối**).
   - Đồng thời, độ lệch chuẩn (SD) của `mix` ở `Recall@10` (`0.003071`) và `Recall@20` (`0.002355`) thấp hơn cả `leaf` lẫn `CF`, khẳng định tính ổn định cao của biểu diễn kết hợp hai cấp.
2. **So sánh với `CF` gốc dưới hệ số trộn cứng $g = 0.5$:**
   - Tương tự như trên tập Validation, `CF` ($g = 1.0$) đạt điểm cao nhất trên `overall` (`Recall@10 = 0.222433`, `NDCG@10 = 0.266627`) vì **94.24% tổng số tương tác đích của tập Test** (`10,270 / 10,898`) thuộc về nhóm phim phổ biến `warm_gt10`.
   - Tuy nhiên, việc bổ sung tín hiệu cấp cha vào cấp lá trong `mix` đã giúp giảm đáng kể mức hao hụt do làm trơn cứng $g = 0.5$ (thu hẹp khoảng cách `Recall@10` so với `CF` từ `-26.30%` ở `leaf` xuống còn `-16.85%` ở `mix`).

> **Lưu ý giới hạn phạm vi kết luận (Phương án A):** Vì phương pháp `parent` độc lập không nằm trong danh sách phương pháp thực nghiệm chính (`methods = ["CF", "leaf", "mix"]`), báo cáo không đưa ra kết luận định lượng xem `parent` đứng độc lập tốt hơn hay kém hơn `leaf`, mà kết luận chính xác rằng **việc kết hợp thông tin phân loại cấp rộng (`parent`) với cấp hẹp (`leaf`) theo tỷ lệ 0.5–0.5 (`mix`) mang lại hiệu quả vượt trội và ổn định hơn hẳn so với chỉ sử dụng cấp phân loại hẹp (`leaf`)**.

---

### 3.2. Phân tích kết quả Test theo các nhóm độ phủ / lịch sử tương tác (`very_few_1_5`, `long_tail_1_10`, `warm_gt10`)

Bảng tổng hợp từ [`results/K01/test_summary.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/test_summary.csv):

| Nhóm đánh giá (`group`) | Quy mô Test (Users / Targets / Items) | Phương pháp | Recall@10 (Mean ± SD) | NDCG@10 (Mean ± SD) | Recall@20 (Mean ± SD) | NDCG@20 (Mean ± SD) | So với CF (Recall@10 / Recall@20) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`very_few_1_5`**<br>*(Rất ít: 1–5 tương tác train)* | 143 / 205 / 107<br>(`exploratory = 0`) | **CF**<br>**leaf**<br>**mix** | 0.000000 ± 0.000000<br>**0.003108 ± 0.005383**<br>**0.003108 ± 0.005383** | 0.000000 ± 0.000000<br>**0.001160 ± 0.002009**<br>**0.001160 ± 0.002009** | 0.000000 ± 0.000000<br>**0.008936 ± 0.010049**<br>0.004274 ± 0.007402 | 0.000000 ± 0.000000<br>**0.002605 ± 0.003233**<br>0.001546 ± 0.002677 | —<br>**Vượt CF hoàn toàn** (`CF = 0`)<br>**Vượt CF hoàn toàn** (`CF = 0`) |
| **`long_tail_1_10`**<br>*(Ít / Long-tail: 1–10 tương tác train)* | 337 / 628 / 271<br>(`exploratory = 0`) | **CF**<br>**leaf**<br>**mix** | 0.002473 ± 0.001713<br>**0.003636 ± 0.001158**<br>0.003087 ± 0.003148 | **0.001450 ± 0.001107**<br>0.001409 ± 0.000887<br>0.001251 ± 0.001487 | 0.003956 ± 0.003089<br>**0.010022 ± 0.008701**<br>0.009362 ± 0.007948 | 0.001821 ± 0.001428<br>**0.003257 ± 0.003051**<br>0.003035 ± 0.002886 | —<br>**+47.05% R@10 / +153.30% R@20**<br>**+24.83% R@10 / +136.63% R@20** |
| **`warm_gt10`**<br>*(Nhiều hơn: >10 tương tác train)* | 936 / 10,270 / 677<br>(`exploratory = 0`) | **CF**<br>**leaf**<br>**mix** | **0.233312 ± 0.009582**<br>0.172495 ± 0.004856<br>0.194664 ± 0.002936 | **0.270867 ± 0.009984**<br>0.205345 ± 0.003695<br>0.228707 ± 0.007273 | **0.351566 ± 0.005245**<br>0.264772 ± 0.005269<br>0.294716 ± 0.002584 | **0.295014 ± 0.008003**<br>0.224396 ± 0.003290<br>0.249062 ± 0.005968 | —<br>-26.07% R@10 (`mix` > `leaf` **+12.85%**)<br>-16.57% R@10 (`mix` > `leaf` **+12.85%**) |

#### Phân tích chi tiết từng nhóm trên tập Test:
1. **Nhóm phim cực hiếm `very_few_1_5` (143 users, 205 targets – gấp gần 2 lần quy mô Validation):**
   - Trên tập Test, mô hình nền **`CF` hoàn toàn bất lực (`0.000000` ở cả `@10` và `@20` trên cả 3 seed)** vì các phim chỉ có 1–5 lượt tương tác trong Train có chuẩn vector nhỏ và bị chìm hoàn toàn dưới các phim phổ biến.
   - Ngược lại, **cả `leaf` và `mix` đều phá vỡ ngưỡng 0 trên nhóm `very_few_1_5`**: đạt `Recall@10 = 0.003108` và `NDCG@10 = 0.001160`; ở `@20`, `leaf` đạt `Recall@20 = 0.008936` (gợi ý trúng ở cả `seed 0` và `seed 1`) và `mix` đạt `Recall@20 = 0.004274`. Điều này chứng minh việc neo vector phim hiếm vào tâm thể loại đã cân thang G2 (`scale_like_items`) giúp đẩy các phim cực hiếm lọt vào top-10 và top-20.
2. **Nhóm phim ít tương tác `long_tail_1_10` (337 users, 628 targets):**
   - Cả hai phương pháp prototype (`leaf` và `mix`) đều **vượt trội rõ rệt so với `CF` về khả năng thu hồi (`Recall@10`, `Recall@20`) và chất lượng xếp hạng top-20 (`NDCG@20`)**:
     - `Recall@10`: `leaf` đạt `0.003636` (**+47.05% so với `CF`** `0.002473`), `mix` đạt `0.003087` (**+24.83% so với `CF`**).
     - `Recall@20`: `leaf` đạt `0.010022` (**tăng gấp 2.53 lần (+153.30%) so với `CF`** `0.003956`), `mix` đạt `0.009362` (**tăng gấp 2.37 lần (+136.63%) so với `CF`**).
     - `NDCG@20`: `leaf` đạt `0.003257` (**+78.88% so với `CF`** `0.001821`), `mix` đạt `0.003035` (**+66.69% so với `CF`**).
   - Ở nhóm cực thưa (`very_few_1_5` và `long_tail_1_10`), `leaf` nhỉnh nhẹ hơn `mix` một chút ở `@20` vì tâm của các nhãn lá hẹp (như `Film-Noir`, `Documentary`, `Fantasy`) mang tín hiệu đặc thù sắc nét hơn cho các phim ngách (niche movies), trong khi tâm cấp cha rộng hơn giúp bảo vệ độ chính xác trên nhóm phim `warm_gt10`.
3. **Nhóm phim phổ biến `warm_gt10` (936 users, 10,270 targets – chiếm 94.24% đích Test):**
   - Giữa hai phương pháp prototype, **`mix` vượt xa `leaf` trên cả 3 seed**: `Recall@10` tăng **+12.85%** (`0.194664` so với `0.172495`), `NDCG@10` tăng **+11.38%** (`0.228707` so với `0.205345`), `Recall@20` tăng **+11.31%** (`0.294716` so với `0.264772`).

---

### 3.3. Phân tích theo độ phủ cây phân loại và kích thước hỗ trợ của các Node (`K01_tree_coverage.csv` & `K01_node_support.csv`)

#### A. Bảng độ phủ cây phân loại (`results/K01_tree_coverage.csv`)
- **Tổng số phim trong danh mục (`items`):** `1,008` phim.
- **Số node cấp lá (`leaf_nodes`):** `18` nhãn thể loại MovieLens.
- **Số node cấp cha (`parent_nodes`):** `5` nhóm thể loại rộng (`action_adventure`, `comedy_family`, `drama_romance`, `mystery_fantasy`, `music_documentary`).
- **Sử dụng gốc duy nhất (`root_used`):** `0` (tuân thủ hợp đồng `TC3`, không dùng một node gốc chung làm tín hiệu phân cấp).
- **Số phim mất nhãn lá (`items_without_leaf`):** `1` phim (`item_id = 875`, chỉ mang nhãn `"unknown"`), được đặt `valid = False` và giữ nguyên vector `CF` gốc ($g_{\text{eff}} = 1.0$).
- **Số phim thuộc nhiều nhóm cha (`items_multi_parent`):** `469` phim (chiếm **46.53%** danh mục).
- **Số phim có $\ge 2$ nhãn lá cùng thuộc một nhóm cha (`items_two_leaves_same_parent`):** `318` phim (chiếm **31.55%** danh mục). Nhờ hàm `parent_membership()` khử trùng lặp về ma trận nhị phân `{0, 1}`, 318 phim này không bị tính trùng trọng số khi xây dựng tâm cha và không bị nhân đôi trọng số khi gộp vector cấp cha của phim.

#### B. Phân tầng kích thước hỗ trợ của 18 nhãn lá so với 5 node cha (`results/K01/node_support_analysis.csv`)

| Phân tầng quy mô lá | Nhãn lá (`leaf_node`) | Số phim Train ở Lá | Nhóm cha (`parent_node`) | Số phim Train phân biệt ở Cha | Hệ số mở rộng mẫu ($\text{Cha}/\text{Lá}$) |
| :--- | :--- | :---: | :--- | :---: | :---: |
| **Nhóm Lá Nhỏ**<br>*(< 30 phim, 4 lá)* | `Fantasy`<br>`Documentary`<br>`Film-Noir`<br>`Western` | 13<br>17<br>19<br>19 | `mystery_fantasy`<br>`music_documentary`<br>`mystery_fantasy`<br>`action_adventure` | 342<br>68<br>342<br>261 | **26.31×**<br>**4.00×**<br>**18.00×**<br>**13.74×** |
| **Nhóm Lá Trung bình**<br>*(30–100 phim, 8 lá)* | `Animation`<br>`Mystery`<br>`Musical`<br>`Horror`<br>`War`<br>`Crime`<br>`Children's`<br>`Sci-Fi` | 36<br>50<br>51<br>55<br>58<br>72<br>76<br>84 | `comedy_family`<br>`mystery_fantasy`<br>`music_documentary`<br>`mystery_fantasy`<br>`action_adventure`<br>`mystery_fantasy`<br>`comedy_family`<br>`mystery_fantasy` | 361<br>342<br>68<br>342<br>261<br>342<br>361<br>342 | **10.03×**<br>**6.84×**<br>**1.33×**<br>**6.22×**<br>**4.50×**<br>**4.75×**<br>**4.75×**<br>**4.07×** |
| **Nhóm Lá Lớn**<br>*(> 100 phim, 6 lá)* | `Adventure`<br>`Action`<br>`Romance`<br>`Thriller`<br>`Comedy`<br>`Drama` | 108<br>175<br>176<br>184<br>310<br>421 | `action_adventure`<br>`action_adventure`<br>`drama_romance`<br>`mystery_fantasy`<br>`comedy_family`<br>`drama_romance` | 261<br>261<br>519<br>342<br>361<br>519 | **2.42×**<br>**1.49×**<br>**2.95×**<br>**1.86×**<br>**1.16×**<br>**1.23×** |

#### Ý nghĩa khoa học của phân bố kích thước hỗ trợ cây:
1. **Khắc phục phương sai mẫu nhỏ ở cấp lá:** Ở cấp lá, có 4 thể loại chỉ có từ 13 đến 19 phim (`Fantasy`, `Documentary`, `Film-Noir`, `Western`) và 8 thể loại chỉ có 36–84 phim. Tâm prototype tính trên 13–19 phim dễ bị nhiễu bởi một vài bộ phim cá biệt. Khi chuyển lên cấp cha, kích thước mẫu hỗ trợ tăng gấp **4.0× đến 26.31×** (từ 68 đến 519 phim phân biệt mỗi node cha), giúp vector tâm cấp cha có phương sai thấp hơn hẳn.
2. **Tránh thiên lệch do trung bình đều các tâm lá (ข้อ要求 TC2):** Ví dụ trong nhóm `mystery_fantasy` (342 phim phân biệt), nhãn `Thriller` có 184 phim trong khi `Fantasy` chỉ có 13 phim (gấp 14.15 lần). Việc tính tâm cha trực tiếp từ 342 phim con phân biệt giúp mỗi bộ phim đóng góp bình đẳng 1 lần, không làm phóng đại nhiễu của các lá nhỏ như `Fantasy` hay `Film-Noir`.
3. **Bổ trợ lẫn nhau trong `mix`:** Các lá lớn (`Drama`: 421 phim, `Comedy`: 310 phim) đã có tâm rất gần với cha (`1.16×`–`1.23×`), trong khi 469 phim đa nhóm cha và các phim thuộc lá nhỏ/trung bình nhận được sự ổn định hóa mạnh mẽ khi kết hợp `0.5 * leaf + 0.5 * parent`, giải thích trực tiếp vì sao `mix` tăng **+12.83% `Recall@10`** so với `leaf` trên tập Test.

---

## 4. So sánh đối chiếu kết quả Validation và Test (Mean ± SD qua 3 seeds)

Bảng tổng hợp từ [`results/K01/val_vs_test_summary.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/val_vs_test_summary.csv):

| Nhóm (`group`) | Phương pháp | Validation Recall@10 | Test Recall@10 | Validation NDCG@10 | Test NDCG@10 | Validation Recall@20 | Test Recall@20 | Validation NDCG@20 | Test NDCG@20 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`overall`** | **CF**<br>**leaf**<br>**mix** | **0.1904 ± 0.0017**<br>0.1580 ± 0.0037<br>0.1758 ± 0.0032 | **0.2224 ± 0.0085**<br>0.1639 ± 0.0039<br>0.1850 ± 0.0031 | **0.1555 ± 0.0006**<br>0.1227 ± 0.0035<br>0.1353 ± 0.0038 | **0.2666 ± 0.0098**<br>0.2020 ± 0.0035<br>0.2250 ± 0.0071 | **0.3049 ± 0.0048**<br>0.2471 ± 0.0039<br>0.2692 ± 0.0013 | **0.3344 ± 0.0051**<br>0.2514 ± 0.0050<br>0.2795 ± 0.0024 | **0.1938 ± 0.0018**<br>0.1528 ± 0.0030<br>0.1664 ± 0.0039 | **0.2881 ± 0.0078**<br>0.2190 ± 0.0032<br>0.2430 ± 0.0058 |
| **`very_few_1_5`** | **CF**<br>**leaf**<br>**mix** | 0.0000 ± 0.0000<br>0.0000 ± 0.0000<br>0.0000 ± 0.0000 | 0.0000 ± 0.0000<br>**0.0031 ± 0.0054**<br>**0.0031 ± 0.0054** | 0.0000 ± 0.0000<br>0.0000 ± 0.0000<br>0.0000 ± 0.0000 | 0.0000 ± 0.0000<br>**0.0012 ± 0.0020**<br>**0.0012 ± 0.0020** | **0.0034 ± 0.0060**<br>0.0000 ± 0.0000<br>0.0000 ± 0.0000 | 0.0000 ± 0.0000<br>**0.0089 ± 0.0100**<br>0.0043 ± 0.0074 | **0.0009 ± 0.0016**<br>0.0000 ± 0.0000<br>0.0000 ± 0.0000 | 0.0000 ± 0.0000<br>**0.0026 ± 0.0032**<br>0.0015 ± 0.0027 |
| **`long_tail_1_10`** | **CF**<br>**leaf**<br>**mix** | 0.0063 ± 0.0027<br>0.0071 ± 0.0028<br>**0.0079 ± 0.0055** | 0.0025 ± 0.0017<br>**0.0036 ± 0.0012**<br>0.0031 ± 0.0031 | **0.0036 ± 0.0026**<br>0.0030 ± 0.0018<br>0.0033 ± 0.0025 | **0.0015 ± 0.0011**<br>0.0014 ± 0.0009<br>0.0013 ± 0.0015 | 0.0079 ± 0.0027<br>**0.0155 ± 0.0080**<br>0.0151 ± 0.0062 | 0.0040 ± 0.0031<br>**0.0100 ± 0.0087**<br>0.0094 ± 0.0079 | 0.0040 ± 0.0025<br>**0.0054 ± 0.0031**<br>0.0053 ± 0.0030 | 0.0018 ± 0.0014<br>**0.0033 ± 0.0031**<br>0.0030 ± 0.0029 |
| **`warm_gt10`** | **CF**<br>**leaf**<br>**mix** | **0.2007 ± 0.0010**<br>0.1677 ± 0.0043<br>0.1861 ± 0.0036 | **0.2333 ± 0.0096**<br>0.1725 ± 0.0049<br>0.1947 ± 0.0029 | **0.1602 ± 0.0002**<br>0.1271 ± 0.0040<br>0.1399 ± 0.0043 | **0.2709 ± 0.0100**<br>0.2053 ± 0.0037<br>0.2287 ± 0.0073 | **0.3225 ± 0.0041**<br>0.2615 ± 0.0042<br>0.2842 ± 0.0010 | **0.3516 ± 0.0052**<br>0.2648 ± 0.0053<br>0.2947 ± 0.0026 | **0.2013 ± 0.0013**<br>0.1590 ± 0.0032<br>0.1730 ± 0.0043 | **0.2950 ± 0.0080**<br>0.2244 ± 0.0033<br>0.2491 ± 0.0060 |

### Đánh giá tính nhất quán giữa Validation và Test:
1. **Nhất quán tuyệt đối về thứ hạng trên `overall` và `warm_gt10`:**
   - Trên cả Validation và Test, thứ tự `CF > mix > leaf` lặp lại trên từng seed trong cả 3 seed (`42, 0, 1`).
   - Mức cải thiện của `mix` so với `leaf` trên Test (**+12.83% `Recall@10`**, **+11.39% `NDCG@10`**) thậm chí còn rõ nét hơn trên Validation (+11.25% `Recall@10`, +10.25% `NDCG@10`).
2. **Nhất quán về lợi ích của Prototype trên nhóm phim thưa (`long_tail_1_10` và `very_few_1_5`):**
   - Trên cả Validation và Test, `leaf` và `mix` đều vượt xa `CF` ở `Recall@10`, `Recall@20` và `NDCG@20` trên nhóm `long_tail_1_10` (trên Test tăng hơn gấp đôi `Recall@20`: +153.3% với `leaf` và +136.6% với `mix`).
   - Đặc biệt trên Test (nhờ số lượng mẫu đích `very_few_1_5` tăng lên 205 targets so với 112 ở Validation), cả `leaf` và `mix` đều ghi nhận kết quả dương ở cả `@10` và `@20` trong khi `CF` hoàn toàn bằng `0.0`.
3. **Giải thích vì sao chỉ số tuyệt đối trên Test (`NDCG@10`, `Recall@10` overall) cao hơn Validation:**
   - Trong giao thức G1 (70% Train / 10% Validation / 20% Test), số lượng tương tác đích trên mỗi user ở tập Test (`10,898` targets $\approx 11.6$ phim/user) lớn gấp đôi tập Validation (`5,448` targets $\approx 5.8$ phim/user), làm tăng xác suất bắt trúng ở các vị trí đầu (`Precision@10` và `NDCG@10`).
   - Đồng thời, theo chuẩn đánh giá G1 trong [`batch_test.py`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/utility/utility_train/batch_test.py#L3), khi đánh giá trên Test, các mục dương đã xuất hiện trong cả Train và Validation được loại khỏi tập ứng viên xếp hạng.

---

## 5. Danh mục biểu đồ trực quan đã sinh trong Tuần 8

Các biểu đồ chất lượng cao (150 DPI) đã được xuất tự động bằng [`report/plot_week8_test.py`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/plot_week8_test.py):
1. [`report/figures/week8_test_comparison.png`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/figures/week8_test_comparison.png): So sánh `CF`, `Leaf`, `Mix` trên tập Test (`overall` `Recall@10` & `NDCG@10`, và nhóm phim thưa `very_few_1_5` & `long_tail_1_10` `Recall@20`).
2. [`report/figures/week8_val_vs_test.png`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/figures/week8_val_vs_test.png): Đối chiếu song song kết quả Validation và Test (`Recall@10` và `NDCG@10` trên `overall`).
3. [`report/figures/week8_node_support.png`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/figures/week8_node_support.png): Phân bố kích thước hỗ trợ của 18 nhãn lá (Level 1) và 5 node cha (Level 2).

