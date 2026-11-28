# BIÊN BẢN KIỂM TRA VÀ KIỂM TOÁN KẾT QUẢ VALIDATION K01 TRÊN MOVIELENS 1M (`ml-1m`)

- **Đề tài:** K01 – So sánh prototype ở cấp phân loại rộng và hẹp (Thực nghiệm mở rộng trên MovieLens 1M)
- **Sinh viên thực hiện:** Nguyễn Minh Thái (MSSV: 12423031)
- **Mục tiêu:** Kiểm toán toàn diện kết quả Validation trên `ml-1m` trước khi khóa cấu hình mở rộng và chạy tập Test của `ml-1m`.
- **Ngày kiểm toán:** 28/11/2026
- **Trạng thái tập Test `ml-1m`:** **CHƯA MỞ** (`results/ml-1m/K01_test.csv` chưa tồn tại)
- **Trạng thái dữ liệu & kết quả `ml-100k`:** **NGUYÊN VẸN 100%** (Khớp tuyệt đối mã băm SHA-256 trong `results/K01/test_run_manifest.json`)

---

## 1. Bảng tóm tắt trạng thái kiểm tra 7 hạng mục

| STT | Hạng mục kiểm toán | Tiêu chí yêu cầu | Kết quả kiểm chứng thực tế | Trạng thái |
| :---: | :--- | :--- | :--- | :---: |
| **1** | **Kiểm tra tệp [`results/ml-1m/K01_validation.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/ml-1m/K01_validation.csv)** | Đủ 36 dòng dữ liệu, 3 seeds (`42, 0, 1`), 3 phương pháp (`CF`, `leaf`, `mix`), 4 nhóm (`overall`, `very_few_1_5`, `long_tail_1_10`, `warm_gt10`), không có giá trị thiếu / `NaN` / `Inf` / trùng lặp | - Số dòng dữ liệu: **`36`** (+1 dòng tiêu đề).<br>- Mã băm SHA-256: `0431c9608a3497e55257af268ec8add3d8bbabad5b5aa5e0ae92b02992719103`.<br>- Seeds: `[42, 0, 1]` (mỗi seed đúng 12 dòng).<br>- Methods: `["CF", "leaf", "mix"]` (mỗi phương pháp đúng 12 dòng).<br>- Kiểm tra `has_missing = False`, `has_nan_inf = False`, `has_dup = False`. | **ĐẠT (100%)** |
| **2** | **Kiểm tra cấu hình [`configure/K01.txt`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/configure/K01.txt)** | `seeds = [42, 0, 1]`, `methods = ["CF", "leaf", "mix"]`, `mix_g = 0.5`, `top_K = [10, 20]`, `base_tag = base`, `tiebreak_seed = 12345`, `tree_file = metadata/convention_tree.json` | Khớp 100% từng tham số; mã băm SHA-256 của `configure/K01.txt` giữ nguyên bản (`8fffc157419de52d444ed271e06f8085a0cd759d9ae4bbf9a39c790673792bcb`). | **ĐẠT (100%)** |
| **3** | **Kiểm tra 3 Checkpoint BPR-MF trong `log/BPRMF/ml-1m/base/`** | Đủ 3 seed (`42, 0, 1`), trạng thái `completed`, nạp đúng `best_validation_model.pt`, kết quả `CF` khớp tuyệt đối với `validation_metrics.json` tại `best_validation_epoch` | - **Seed 42:** `completed` (140 epochs, best epoch = 40), `max_cf_val_diff = 0.0`.<br>- **Seed 0:** `completed` (150 epochs, best epoch = 50), `max_cf_val_diff = 0.0`.<br>- **Seed 1:** `completed` (160 epochs, best epoch = 60), `max_cf_val_diff = 0.0`. | **ĐẠT (100%)** |
| **4** | **Tính lại Mean & Sample SD (`ddof=1`)** | Tính độc lập Mean và SD cho `Recall@10`, `NDCG@10`, `Recall@20`, `NDCG@20` trên cả 3 phương pháp và 4 nhóm | Đã tính toán và kiểm chứng chính xác trên 3 seed `42, 0, 1` (chi tiết tại Mục 3). | **ĐẠT (100%)** |
| **5** | **So sánh `CF`, `Leaf`, `Mix` trên `overall`, `long_tail_1_10`, `warm_gt10` (và `very_few_1_5`)** | Phân tích định lượng xu hướng, tỷ lệ cải thiện % và độ ổn định qua 3 seed | Đã phân tích đầy đủ và đối chiếu với quy luật trên ML-100K (chi tiết tại Mục 4). | **ĐẠT (100%)** |
| **6** | **Kiểm tra tính toàn vẹn của kết quả ML-100K** | Không có bất kỳ tệp nào của ML-100K trong `results/`, `log/BPRMF/ml-100k/`, `dataset_verify/ml-100k/` bị ghi đè hoặc thay đổi | Đối chiếu SHA-256 toàn bộ tệp của ML-100K với [`results/K01/test_run_manifest.json`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/test_run_manifest.json): **`ml100k_ok = True`** (khớp 100% từng bit). | **ĐẠT (100%)** |
| **7** | **Kiểm tra trạng thái bảo vệ tập Test của ML-1M** | `results/ml-1m/K01_test.csv` chưa tồn tại; không chạm vào tập Test của `ml-1m` | `Test-Path results\ml-1m\K01_test.csv` = **`False`**. Chỉ có 3 tệp trong `results/ml-1m/`: `K01_validation.csv`, `K01_tree_coverage.csv`, `K01_node_support.csv`. | **ĐẠT (100%)** |

---

## 2. Chi tiết kiểm toán 3 Checkpoint BPR-MF trên MovieLens 1M (`log/BPRMF/ml-1m/base/`)

Мо hình nền `BPRMF` trên `ml-1m` (`6,034` users, `3,124` catalog items, `embedding_size = 32`, tổng số tham số `293,056`) đã hoàn tất huấn luyện cho cả 3 seed:

| Seed | Đường dẫn Checkpoint (`best_validation_model.pt`) | Tổng Epoch | Best Val Epoch | Thời gian chạy | Val Recall@10 (`overall`) | Val NDCG@10 (`overall`) | Mã băm SHA-256 của Checkpoint | Sai số so với dòng `CF` trong `K01_validation.csv` |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- | :---: |
| **42** | `log/BPRMF/ml-1m/base/seed42/best_validation_model.pt` | 140 | **40** | 231.08s | 0.140847 | **0.144183** | `105b6d59711299fd2b11ddf926eac5a6c2b2b586d46d6f3de701c8a1e3988603` | `0.0` |
| **0** | `log/BPRMF/ml-1m/base/seed0/best_validation_model.pt` | 150 | **50** | 294.10s | 0.144813 | **0.144756** | `4087a42ed8904de349733625f4876679e2f388a343a413a7251d80df9de64517` | `0.0` |
| **1** | `log/BPRMF/ml-1m/base/seed1/best_validation_model.pt` | 160 | **60** | 503.27s | 0.144532 | **0.146375** | `82f9ed3428832ba4ea0f646bbf2a82160fcc4760df7605f389aaee2fee09f1ec` | `0.0` |

---

## 3. Bảng kết quả Validation trên MovieLens 1M (Theo từng Seed và Mean ± SD)

### 3.1. Bảng kết quả chi tiết trên `overall` theo từng Seed (`6,027` users, `57,459` targets, `2,834` items)

| Seed | Phương pháp | Hệ số $g$ | Recall@10 | NDCG@10 | Recall@20 | NDCG@20 | Precision@10 | Precision@20 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **42** | **CF** | 1.0 | **0.140847** | **0.144183** | **0.221227** | **0.167613** | 0.098922 | 0.081450 |
| **42** | **leaf** | 0.5 | 0.100815 | 0.105162 | 0.164712 | 0.123752 | 0.073469 | 0.061656 |
| **42** | **mix** | 0.5 | 0.103775 | 0.108842 | 0.167735 | 0.127322 | 0.074830 | 0.062444 |
| **0** | **CF** | 1.0 | **0.144813** | **0.144756** | **0.228021** | **0.169908** | 0.098888 | 0.082081 |
| **0** | **leaf** | 0.5 | 0.103165 | 0.105662 | 0.169740 | 0.125557 | 0.072706 | 0.061307 |
| **0** | **mix** | 0.5 | 0.106225 | 0.108966 | 0.170457 | 0.127945 | 0.074166 | 0.061938 |
| **1** | **CF** | 1.0 | **0.144532** | **0.146375** | **0.228609** | **0.171126** | 0.099237 | 0.081541 |
| **1** | **leaf** | 0.5 | 0.101600 | 0.103297 | 0.160530 | 0.120099 | 0.070964 | 0.058263 |
| **1** | **mix** | 0.5 | 0.103634 | 0.105566 | 0.164656 | 0.123185 | 0.072457 | 0.059905 |

### 3.2. Bảng tổng hợp Mean ± SD (`ddof=1`) qua 3 Seeds trên toàn bộ 4 nhóm hỗ trợ phim

| Nhóm hỗ trợ (`group`) | Quy mô Validation (Users / Targets / Items) | Phương pháp | Recall@10 (Mean ± SD) | NDCG@10 (Mean ± SD) | Recall@20 (Mean ± SD) | NDCG@20 (Mean ± SD) | Chênh lệch Recall@10 vs CF | Chênh lệch Recall@10 vs Leaf |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`overall`**<br>*(Toàn bộ)* | 6,027 / 57,459 / 2,834<br>(`exploratory = 0`) | **CF**<br>**leaf**<br>**mix** | **0.143397 ± 0.002213**<br>0.101860 ± 0.001197<br>0.104545 ± 0.001457 | **0.145105 ± 0.001137**<br>0.104707 ± 0.001246<br>0.107791 ± 0.001928 | **0.225952 ± 0.004103**<br>0.164994 ± 0.004611<br>0.167616 ± 0.002902 | **0.169549 ± 0.001784**<br>0.123136 ± 0.002781<br>0.126151 ± 0.002587 | —<br>-28.97%<br>-27.09% | +40.78%<br>—<br>**+2.64%** |
| **`very_few_1_5`**<br>*(Rất ít: 1–5)* | 169 / 195 / 130<br>(`exploratory = 0`) | **CF**<br>**leaf**<br>**mix** | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | —<br>0.00%<br>0.00% | 0.00%<br>—<br>0.00% |
| **`long_tail_1_10`**<br>*(Ít / Long-tail: 1–10)* | 457 / 610 / 354<br>(`exploratory = 0`) | **CF**<br>**leaf**<br>**mix** | 0.000000 ± 0.000000<br>**0.000796 ± 0.001210**<br>**0.000796 ± 0.001210** | 0.000000 ± 0.000000<br>**0.000277 ± 0.000365**<br>0.000257 ± 0.000332 | 0.000729 ± 0.001263<br>**0.002254 ± 0.002191**<br>0.001768 ± 0.002892 | 0.000166 ± 0.000288<br>**0.000621 ± 0.000613**<br>0.000529 ± 0.000806 | —<br>**Vượt CF (`CF=0`)**<br>**Vượt CF (`CF=0`)** | -100.0%<br>—<br>**0.00% (@10)** |
| **`warm_gt10`**<br>*(Nhiều hơn: >10)* | 6,022 / 56,849 / 2,480<br>(`exploratory = 0`) | **CF**<br>**leaf**<br>**mix** | **0.144382 ± 0.002168**<br>0.102689 ± 0.001176<br>0.105345 ± 0.001507 | **0.145537 ± 0.001114**<br>0.105067 ± 0.001286<br>0.108146 ± 0.001961 | **0.227443 ± 0.004025**<br>0.166192 ± 0.004740<br>0.168824 ± 0.002987 | **0.170226 ± 0.001742**<br>0.123691 ± 0.002831<br>0.126704 ± 0.002634 | —<br>-28.88%<br>-27.04% | +40.60%<br>—<br>**+2.59%** |

---

## 4. Phân tích và Nhận xét Kết quả So sánh `CF`, `Leaf` và `Mix` trên ML-1M

### 4.1. So sánh trên `overall` và `warm_gt10`
1. **Thứ tự xếp hạng bất biến qua cả 3 seed (`42, 0, 1`):**
   - Trên cả `overall` và `warm_gt10`, thứ tự `CF > mix > leaf` lặp lại chính xác 100% trên cả 3 seed độc lập, với độ lệch chuẩn rất nhỏ (`SD` của `Recall@10` chỉ từ `0.0012` đến `0.0022`).
2. **`Mix` tiếp tục vượt `Leaf` nhất quán trên mọi thước đo:**
   - Trên `overall`: `mix` cải thiện **+2.64% `Recall@10`** (`0.104545` so với `0.101860`), **+2.95% `NDCG@10`** (`0.107791` so với `0.104707`), **+1.59% `Recall@20`** (`0.167616` so với `0.164994`) và **+2.45% `NDCG@20`** (`0.126151` so với `0.123136`) so với `leaf`.
   - Trên `warm_gt10`: `mix` cải thiện **+2.59% `Recall@10`** và **+2.93% `NDCG@10`** so với `leaf`.
   - Lý do mức chênh lệch tương đối giữa `mix` và `leaf` trên ML-1M (+2.64% `Recall@10`) nhỏ hơn trên ML-100K (+11.25% `Recall@10`): Trên ML-1M (`3,124` phim), kích thước mẫu của các nhãn lá đã lớn hơn đáng kể (nhỏ nhất là `Film-Noir` có `39` phim, `Western` có `60` phim, `Fantasy` có `65` phim — gấp 3–5 lần so với 13–19 phim trên ML-100K), nên tâm cấp lá trên ML-1M ít bị nhiễu mẫu nhỏ hơn trên ML-100K. Dù vậy, việc kết hợp thêm cấp cha (`mix`) vẫn mang lại sự cải thiện dương nhất quán trên cả 3 seed!
3. **Hiện tượng Over-smoothing trên nhóm `warm_gt10` dưới $g = 0.5$ cố định:**
   - Trên ML-1M, tỷ trọng tương tác thuộc nhóm `warm_gt10` chiếm tới **98.94%** tổng số đích Validation (`56,849 / 57,459` targets, cao hơn cả mức 94.35% trên ML-100K), và trung bình một bộ phim `warm` trong ML-1M có tới hơn 150 lượt tương tác train. Do đó, vector cá thể $\mathbf{e}_i^{\text{CF}}$ trên ML-1M đã rất chính xác; việc áp cứng $g = 0.5$ trên toàn danh mục làm giảm điểm `warm_gt10` nhiều hơn.

### 4.2. So sánh trên nhóm phim ít tương tác `long_tail_1_10` (457 users, 610 targets)
- Tại top-10 (`Recall@10` và `NDCG@10`), mô hình nền **`CF` hoàn toàn bằng `0.000000` trên cả 3 seed** vì các phim có 1–10 tương tác bị lấn át hoàn toàn bởi 2,552 phim `warm_gt10` trong danh mục 3,124 phim.
- Ngược lại, **cả `leaf` và `mix` đều phá vỡ mức 0 của `CF` ở top-10**: cùng đạt `Recall@10 = 0.000796 ± 0.001210` (`NDCG@10 = 0.000277` ở `leaf` và `0.000257` ở `mix`, bắt trúng đích long-tail ở cả `seed 42` và `seed 1`).
- Tại top-20 (`Recall@20` và `NDCG@20`), lợi thế của prototype càng rõ nét:
  - `Recall@20`: `leaf` đạt **`0.002254`** (**+209.0% / gấp 3.09 lần so với `CF`** `0.000729`), `mix` đạt **`0.001768`** (**+142.4% / gấp 2.42 lần so với `CF`**).
  - `NDCG@20`: `leaf` đạt **`0.000621`** (**+274.1% / gấp 3.74 lần so với `CF`** `0.000166`), `mix` đạt **`0.000529`** (**+218.7% / gấp 3.19 lần so với `CF`**).

---

## 5. Các vấn đề phát hiện được

- **Số lượng lỗi hoặc bất thường dữ liệu:** **`0` (Không có bất kỳ vấn đề nào)**.
- Toàn bộ 36 dòng dữ liệu trong `results/ml-1m/K01_validation.csv` hợp lệ, khớp 100% với log huấn luyện của 3 checkpoint BPR-MF trong `log/BPRMF/ml-1m/base/seed{42,0,1}/`, không có bất kỳ sự rò rỉ dữ liệu hay ghi đè nào lên kết quả ML-100K.

---

## 6. Kết luận: Đủ điều kiện Khóa cấu hình và Chạy Test trên MovieLens 1M

Dựa trên kết quả kiểm toán tại Mục 1–5, thực nghiệm mở rộng K01 trên bộ dữ liệu **MovieLens 1M (`ml-1m`)** đã **ĐẠT ĐẦY ĐỦ 100% ĐIỀU KIỆN** để khóa cấu hình (`methods = ["CF", "leaf", "mix"]`, `seeds = [42, 0, 1]`, `mix_g = 0.5`, `tiebreak_seed = 12345`) và sẵn sàng mở tập Test của `ml-1m` một lần duy nhất khi có lệnh tiếp theo.
