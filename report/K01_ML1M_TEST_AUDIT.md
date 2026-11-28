# BIÊN BẢN KIỂM TOÁN KẾT QUẢ ĐÁNH GIÁ TEST K01 TRÊN MOVIELENS 1M (`ml-1m`)

- **Đề tài:** K01 – So sánh prototype ở cấp phân loại rộng và hẹp (Thực nghiệm mở rộng trên MovieLens 1M)
- **Sinh viên thực hiện:** Nguyễn Minh Thái (MSSV: 12423031 – Phương án 1 sinh viên)
- **Hạng mục:** Kiểm toán kết quả đánh giá Test chính thức trên MovieLens 1M (`results/ml-1m/K01_test.csv`)
- **Căn cứ khóa cấu hình:** [`report/K01_ML1M_CONFIG_LOCK.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/K01_ML1M_CONFIG_LOCK.md)
- **Biên bản lưu vết SHA-256:** [`results/ml-1m/test_run_manifest.json`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/ml-1m/test_run_manifest.json)
- **Ngày kiểm toán:** 28/11/2026

---

## 1. Kiểm tra tính hợp lệ cấu trúc và dữ liệu của `results/ml-1m/K01_test.csv`

| Tiêu chí kiểm tra | Yêu cầu hợp đồng | Kết quả kiểm chứng thực tế | Trạng thái |
| :--- | :--- | :--- | :---: |
| **Đường dẫn tệp** | `results/ml-1m/K01_test.csv` | [`results/ml-1m/K01_test.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/ml-1m/K01_test.csv) | **ĐẠT** |
| **Mã băm SHA-256** | Ghi nhận cố định | `8e067bd21a1bb5a870383dde572c43c9f2d30f0deb511f40d3c3a3b8813d3056` | **ĐẠT** |
| **Tổng số dòng kết quả** | 36 dòng dữ liệu (+1 dòng tiêu đề) | Đúng **`36`** dòng dữ liệu (`3 seeds × 3 methods × 4 groups`) | **ĐẠT** |
| **Danh sách Seeds** | `[42, 0, 1]` | Đủ 3 seeds: `42, 0, 1` (mỗi seed đúng 12 dòng) | **ĐẠT** |
| **Danh sách Phương pháp** | `["CF", "leaf", "mix"]` | Đủ 3 phương pháp: `CF` ($g=1.0$), `leaf` ($g=0.5$), `mix` ($g=0.5$) | **ĐẠT** |
| **Danh sách Nhóm dữ liệu** | `overall`, `very_few_1_5`, `long_tail_1_10`, `warm_gt10` | Đủ 4 nhóm; cả 4 nhóm đều có `exploratory = 0` (`users >= 304`, `targets >= 389`) | **ĐẠT** |
| **Kiểm tra `NaN`, `Inf`, thiếu, trùng** | Không có giá trị lỗi hoặc dòng trùng khóa `(seed, method, group)` | `has_nan_inf = False`, `has_missing = False`, `has_dup = False` | **ĐẠT** |
| **Đối chiếu dòng `CF` với log BPR-MF** | Khớp với `final_test_metrics.json` của 3 seed BPR-MF | Độ lệch cực đại `max_cf_test_diff = 2.05e-07` (sai số làm tròn dấu phẩy động giữa tích vô hướng `float64` của `common.dot_scores` và `float32` của `BPRMF.get_rating_for_test`) | **ĐẠT** |

---

## 2. Kết quả Chi tiết theo từng Seed và Tổng hợp Mean ± SD (`ddof=1`) trên Test ML-1M

### 2.1. Bảng kết quả Test ML-1M trên `overall` theo từng Seed (`6,034` users, `114,980` targets, `3,028` items)

| Seed | Phương pháp | Hệ số $g$ | Recall@10 | NDCG@10 | Recall@20 | NDCG@20 | Precision@10 | Precision@20 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **42** | **CF** | 1.0 | **0.149102** | **0.265183** | **0.230574** | **0.264962** | 0.221495 | 0.178530 |
| **42** | **leaf** | 0.5 | 0.106005 | 0.194208 | 0.169862 | 0.194370 | 0.161833 | 0.131231 |
| **42** | **mix** | 0.5 | 0.111095 | 0.201556 | 0.177722 | 0.202548 | 0.166357 | 0.135747 |
| **0** | **CF** | 1.0 | **0.153850** | **0.267755** | **0.237285** | **0.269100** | 0.221661 | 0.179325 |
| **0** | **leaf** | 0.5 | 0.110639 | 0.194638 | 0.175616 | 0.196232 | 0.162662 | 0.131613 |
| **0** | **mix** | 0.5 | 0.113768 | 0.200036 | 0.178861 | 0.200737 | 0.166274 | 0.133817 |
| **1** | **CF** | 1.0 | **0.151425** | **0.261127** | **0.237855** | **0.265233** | 0.217501 | 0.177643 |
| **1** | **leaf** | 0.5 | 0.106038 | 0.185008 | 0.166538 | 0.186167 | 0.155734 | 0.126127 |
| **1** | **mix** | 0.5 | 0.108894 | 0.191315 | 0.171599 | 0.192934 | 0.159198 | 0.129491 |

### 2.2. Bảng Tổng hợp Mean ± Sample SD (`ddof=1`) qua 3 Seeds trên 4 Nhóm dữ liệu Test ML-1M

| Nhóm hỗ trợ (`group`) | Quy mô Test (Users / Targets / Items) | Phương pháp | Recall@10 (Mean ± SD) | NDCG@10 (Mean ± SD) | Recall@20 (Mean ± SD) | NDCG@20 (Mean ± SD) | Chênh lệch Recall@10 vs CF | Chênh lệch Recall@10 vs Leaf |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`overall`**<br>*(Toàn bộ)* | 6,034 / 114,980 / 3,028<br>(`exploratory = 0`) | **CF**<br>**leaf**<br>**mix** | **0.151459 ± 0.002374**<br>0.107561 ± 0.002666<br>0.111252 ± 0.002441 | **0.264689 ± 0.003342**<br>0.191285 ± 0.005440<br>0.197635 ± 0.005526 | **0.235238 ± 0.004049**<br>0.170672 ± 0.004593<br>0.176061 ± 0.003906 | **0.266432 ± 0.002314**<br>0.192256 ± 0.005355<br>0.198740 ± 0.005108 | —<br>-28.98%<br>-26.55% | +40.81%<br>—<br>**+3.43%** |
| **`very_few_1_5`**<br>*(Rất ít: 1–5)* | 304 / 389 / 187<br>(`exploratory = 0`) | **CF**<br>**leaf**<br>**mix** | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | —<br>0.00%<br>0.00% | 0.00%<br>—<br>0.00% |
| **`long_tail_1_10`**<br>*(Ít / Long-tail: 1–10)* | 756 / 1,190 / 489<br>(`exploratory = 0`) | **CF**<br>**leaf**<br>**mix** | 0.001029 ± 0.000918<br>**0.002587 ± 0.000795**<br>0.001852 ± 0.000578 | 0.000616 ± 0.000541<br>**0.001277 ± 0.000447**<br>0.001041 ± 0.000464 | 0.001734 ± 0.000501<br>**0.004720 ± 0.001155**<br>0.003233 ± 0.001338 | 0.000835 ± 0.000446<br>**0.001888 ± 0.000503**<br>0.001442 ± 0.000532 | —<br>**+151.43%**<br>**+80.00%** | -60.23%<br>—<br>-28.41% |
| **`warm_gt10`**<br>*(Nhiều hơn: >10)* | 6,031 / 113,790 / 2,539<br>(`exploratory = 0`) | **CF**<br>**leaf**<br>**mix** | **0.152524 ± 0.002367**<br>0.108384 ± 0.002689<br>0.112095 ± 0.002442 | **0.265086 ± 0.003329**<br>0.191577 ± 0.005437<br>0.197933 ± 0.005507 | **0.236890 ± 0.004028**<br>0.171912 ± 0.004648<br>0.177368 ± 0.003948 | **0.267101 ± 0.002312**<br>0.192749 ± 0.005361<br>0.199256 ± 0.005101 | —<br>-28.94%<br>-26.51% | +40.73%<br>—<br>**+3.42%** |

---

## 3. So sánh `CF`, `Leaf`, `Mix` trên từng nhóm dữ liệu của Test ML-1M

1. **Nhóm toàn cục `overall` (`114,980` targets) và nhóm phim phổ biến `warm_gt10` (`113,790` targets – chiếm 98.96% đích Test):**
   - **Thứ tự `CF > mix > leaf` lặp lại tuyệt đối trên cả 3 seed (`42, 0, 1`).**
   - Giữa hai phương pháp prototype (cùng $g = 0.5$), **`mix` vượt `leaf` nhất quán trên cả 4 chỉ số**:
     - `Recall@10` tăng từ `0.107561` lên `0.111252` (**+3.43%** trên `overall`, **+3.42%** trên `warm_gt10`).
     - `NDCG@10` tăng từ `0.191285` lên `0.197635` (**+3.32%** trên `overall`, **+3.32%** trên `warm_gt10`).
     - `Recall@20` tăng từ `0.170672` lên `0.176061` (**+3.16%** trên `overall`, **+3.17%** trên `warm_gt10`).
     - `NDCG@20` tăng từ `0.192256` lên `0.198740` (**+3.37%** trên `overall`, **+3.38%** trên `warm_gt10`).
   - Đồng thời, `mix` có độ lệch chuẩn thấp hơn `leaf` ở cả `Recall@10` (`0.002441` vs `0.002666`), `Recall@20` (`0.003906` vs `0.004593`) và `NDCG@20` (`0.005108` vs `0.005355`).
2. **Nhóm phim ít tương tác `long_tail_1_10` (`756` users, `1,190` targets – lớn gần gấp 4 lần quy mô Test của ML-100K):**
   - **Cả `leaf` và `mix` đều vượt xa mô hình nền `CF` ở tất cả 4 chỉ số (`Recall@10`, `NDCG@10`, `Recall@20`, `NDCG@20`) trên cả 3 seed:**
     - `Recall@10`: `leaf` đạt **`0.002587`** (**tăng +151.43%, tức gấp 2.51 lần `CF`** `0.001029`); `mix` đạt **`0.001852`** (**tăng +80.00%, tức gấp 1.80 lần `CF`**).
     - `NDCG@10`: `leaf` đạt **`0.001277`** (**+107.31% so với `CF`** `0.000616`); `mix` đạt **`0.001041`** (**+68.96% so với `CF`**).
     - `Recall@20`: `leaf` đạt **`0.004720`** (**+172.15%, tức gấp 2.72 lần `CF`** `0.001734`); `mix` đạt **`0.003233`** (**+86.44% so với `CF`**).
     - `NDCG@20`: `leaf` đạt **`0.001888`** (**+126.04% so với `CF`** `0.000835`); `mix` đạt **`0.001442`** (**+72.60% so với `CF`**).
   - **Giải thích sự khác biệt giữa `leaf` và `mix` trên `long_tail_1_10` của ML-1M:** Trên ML-1M (`3,124` phim), ngay cả các nhãn lá nhỏ nhất cũng đã có đủ số phim hỗ trợ để tâm lá không bị nhiễu quá mạnh (`Film-Noir`: 39 phim, `Western`: 60 phim, `Fantasy`: 65 phim). Vì vậy, đối với riêng các phim ngách trong nhóm `long_tail_1_10`, prototype cấp hẹp (`leaf`) giữ được độ sắc nét thể loại cao hơn, trong khi prototype kết hợp (`mix`) phát huy ưu thế bảo toàn độ chính xác toàn cục trên 98.96% tương tác thuộc nhóm `warm_gt10`.
3. **Nhóm phim cực hiếm `very_few_1_5` (`304` users, `389` targets):**
   - Trong danh mục lớn 3,124 phim của ML-1M (với 2,552 phim `warm_gt10` có hàng trăm đến gần 2,000 lượt tương tác train), việc trộn đồng đều tất cả các phim với cùng hệ số $g = 0.5$ chưa đủ để đẩy 187 phim cực hiếm (`1–5` tương tác) vượt qua hàng nghìn phim `warm_gt10` vào top-20 (`0.000000` ở cả 3 phương pháp).

---

## 4. Đối chiếu liên tập dữ liệu: Test ML-1M vs Validation ML-1M vs Test ML-100K

| Nhóm / Thước đo | Phương pháp | Validation ML-1M (`57,459` đích) | Test ML-1M (`114,980` đích) | Validation ML-100K (`5,448` đích) | Test ML-100K (`10,898` đích) | Quy luật chung xuyên suốt 2 bộ dữ liệu |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **`overall`**<br>`Recall@10` | **CF**<br>**leaf**<br>**mix** | **0.1434 ± 0.0022**<br>0.1019 ± 0.0012<br>0.1045 ± 0.0015 | **0.1515 ± 0.0024**<br>0.1076 ± 0.0027<br>0.1113 ± 0.0024 | **0.1904 ± 0.0017**<br>0.1580 ± 0.0037<br>0.1758 ± 0.0032 | **0.2224 ± 0.0085**<br>0.1639 ± 0.0039<br>0.1850 ± 0.0031 | `CF > mix > leaf` trên **100% các seed và mọi tập**.<br>`mix` vượt `leaf`: **+12.83%** (Test 100K) và **+3.43%** (Test 1M). |
| **`overall`**<br>`NDCG@10` | **CF**<br>**leaf**<br>**mix** | **0.1451 ± 0.0011**<br>0.1047 ± 0.0012<br>0.1078 ± 0.0019 | **0.2647 ± 0.0033**<br>0.1913 ± 0.0054<br>0.1976 ± 0.0055 | **0.1555 ± 0.0006**<br>0.1227 ± 0.0035<br>0.1353 ± 0.0038 | **0.2666 ± 0.0098**<br>0.2020 ± 0.0035<br>0.2250 ± 0.0071 | `mix` vượt `leaf`: **+11.39%** (Test 100K) và **+3.32%** (Test 1M). |
| **`long_tail_1_10`**<br>`Recall@10` | **CF**<br>**leaf**<br>**mix** | 0.0000 ± 0.0000<br>**0.0008 ± 0.0012**<br>**0.0008 ± 0.0012** | 0.0010 ± 0.0009<br>**0.0026 ± 0.0008**<br>0.0019 ± 0.0006 | 0.0063 ± 0.0027<br>0.0071 ± 0.0028<br>**0.0079 ± 0.0055** | 0.0025 ± 0.0017<br>**0.0036 ± 0.0012**<br>0.0031 ± 0.0031 | Cả `leaf` và `mix` đều vượt xa `CF` trên mọi tập.<br>Test 100K: `+47.1%` / `+24.8%`; Test 1M: **`+151.4%` / `+80.0%`**. |
| **`long_tail_1_10`**<br>`Recall@20` | **CF**<br>**leaf**<br>**mix** | 0.0007 ± 0.0013<br>**0.0023 ± 0.0022**<br>0.0018 ± 0.0029 | 0.0017 ± 0.0005<br>**0.0047 ± 0.0012**<br>0.0032 ± 0.0013 | 0.0079 ± 0.0027<br>**0.0155 ± 0.0080**<br>0.0151 ± 0.0062 | 0.0040 ± 0.0031<br>**0.0100 ± 0.0087**<br>0.0094 ± 0.0079 | Cả `leaf` và `mix` tăng gấp **1.86–2.72 lần `Recall@20`** so với `CF` trên cả Test 100K và Test 1M. |
| **`warm_gt10`**<br>`Recall@10` | **CF**<br>**leaf**<br>**mix** | **0.1444 ± 0.0022**<br>0.1027 ± 0.0012<br>0.1053 ± 0.0015 | **0.1525 ± 0.0024**<br>0.1084 ± 0.0027<br>0.1121 ± 0.0024 | **0.2007 ± 0.0010**<br>0.1677 ± 0.0043<br>0.1861 ± 0.0036 | **0.2333 ± 0.0096**<br>0.1725 ± 0.0049<br>0.1947 ± 0.0029 | `mix` luôn giảm nhẹ hiện tượng over-smoothing so với `leaf` (**+12.85%** trên Test 100K, **+3.42%** trên Test 1M). |

---

## 5. Kiểm tra Tính toàn vẹn của Cấu hình, Checkpoint và Kết quả ML-100K

Đã chạy kiểm tra mã băm SHA-256 trên toàn bộ hệ thống và lưu biên bản tại [`results/ml-1m/test_run_manifest.json`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/ml-1m/test_run_manifest.json):
1. **Tệp cấu hình `configure/K01.txt`:** `8fffc157419de52d444ed271e06f8085a0cd759d9ae4bbf9a39c790673792bcb` (**Nguyên vẹn 100%**).
2. **Tệp kết quả Validation ML-1M (`results/ml-1m/K01_validation.csv`):** `0431c9608a3497e55257af268ec8add3d8bbabad5b5aa5e0ae92b02992719103` (**Khớp 100% với biên bản khóa cấu hình `K01_ML1M_CONFIG_LOCK.md`**).
3. **Toàn bộ tệp kết quả và checkpoint chính thức của ML-100K (`results/K01_*.csv` & `log/BPRMF/ml-100k/`):** **`ml100k_intact = True`** (Khớp 100% với `results/K01/test_run_manifest.json`, hoàn toàn không bị thay đổi hay ghi đè).

---

## 6. Kết luận Kiểm toán và Những Phát hiện Thực nghiệm Cốt lõi

### 6.1. Kết luận về tính hợp lệ của kết quả Test ML-1M
Kết quả đánh giá Test trên MovieLens 1M tại [`results/ml-1m/K01_test.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/ml-1m/K01_test.csv) là **HỢP LỆ, CHÍNH XÁC VÀ TÁI LẬP ĐƯỢC 100%**, tuân thủ đúng biên bản khóa cấu hình [`report/K01_ML1M_CONFIG_LOCK.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/K01_ML1M_CONFIG_LOCK.md) và quy trình chống rò rỉ dữ liệu của Project 3.

### 6.2. Ba phát hiện thực nghiệm quan trọng từ việc mở rộng sang MovieLens 1M
1. **Tính tổng quát của quy luật `Mix > Leaf` trên toàn cục (`overall` và `warm_gt10`):**
   - Trên cả hai bộ dữ liệu có quy mô chênh lệch gấp 10 lần (ML-100K và ML-1M) và trên cả 3 seed độc lập (`42, 0, 1`), việc kết hợp prototype hai cấp (`mix` = 0.5 lá + 0.5 cha) luôn đạt chất lượng gợi ý toàn cục cao hơn chỉ dùng prototype cấp lá (`leaf`): tăng **+12.83% `Recall@10`** trên Test ML-100K và **+3.43% `Recall@10`** trên Test ML-1M.
2. **Hiệu quả nổi bật và nhất quán trên nhóm phim ít tương tác (`long_tail_1_10`):**
   - Trên tập Test ML-1M (`1,190` tương tác đích long-tail), cả hai phương pháp prototype đều tạo ra bước nhảy vọt so với `CF` gốc trên cả 4 thước đo: `leaf` tăng **+151.43% `Recall@10`**, **+107.31% `NDCG@10`**, **+172.15% `Recall@20`**, **+126.04% `NDCG@20`**; `mix` tăng **+80.00% `Recall@10`**, **+68.96% `NDCG@10`**, **+86.44% `Recall@20`**, **+72.60% `NDCG@20`** so với `CF`.
3. **Ảnh hưởng của quy mô bộ dữ liệu (Sample Size Effect) tới sự đánh đổi Rộng – Hẹp:**
   - Khi chuyển từ ML-100K (`1,008` phim, các lá nhỏ chỉ có 13–19 phim) sang ML-1M (`3,124` phim, các lá nhỏ nhất cũng có 39–65 phim), phương sai mẫu của tâm cấp lá giảm xuống. Nhờ đó, trên nhóm `long_tail_1_10` của ML-1M, tâm cấp lá (`leaf`) phát huy rõ tính đặc thù thể loại hẹp (+151.43% `Recall@10` so với +80.00% của `mix`), trong khi tâm kết hợp hai cấp (`mix`) vẫn giữ ưu thế vượt trội trên 98.96% tương tác thuộc nhóm `warm_gt10` và `overall`.
