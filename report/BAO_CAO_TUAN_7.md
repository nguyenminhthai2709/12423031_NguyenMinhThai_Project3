# BÁO CÁO TUẦN 7: KIỂM TRA, LỰA CHỌN VÀ KHÓA CẤU HÌNH THỰC NGHIỆM K01

- **Đề tài:** K01 – So sánh prototype ở cấp phân loại rộng và hẹp
- **Sinh viên thực hiện:** Nguyễn Minh Thái (MSSV: 12423031 – Phương án 1 sinh viên)
- **Giai đoạn:** Tuần 7 – Kiểm tra, lựa chọn và khóa cấu hình thực nghiệm trước khi mở tập Test
- **Ngày hoàn thành:** 15/11/2026
- **Trạng thái cấu hình:** **ĐÃ KHÓA CHÍNH THỨC (Phương án A: `methods = ["CF", "leaf", "mix"]`)**
- **Trạng thái tập Test:** **CHƯA MỞ** (`results/K01_test.csv` chưa tồn tại)

---

## 1. Những công việc đã hoàn thành trong Tuần 7

1. **Rà soát toàn diện cấu hình, mã nguồn và kết quả Tuần 6:**
   - Kiểm tra đối chiếu 10 tệp: [`configure/K01.txt`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/configure/K01.txt), [`configure/BPRMF.txt`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/configure/BPRMF.txt), [`tools/experiments/run_K01.py`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/tools/experiments/run_K01.py), [`models/K01_two_level.py`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/models/K01_two_level.py), [`results/K01/validation_results.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/validation_results.csv), [`results/K01/validation_summary.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/validation_summary.csv), [`results/K01/validation_by_group.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/validation_by_group.csv), [`results/K01/leakage_audit.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/leakage_audit.md), [`report/BAO_CAO_TUAN_6.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/BAO_CAO_TUAN_6.md) và [`report/NHAT_KY.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/NHAT_KY.md).
2. **Phân tích định lượng kết quả Validation trên 3 seed (`42, 0, 1`):**
   - Đối chiếu `CF`, `leaf`, `mix` trên `overall` và 3 nhóm hỗ trợ phim (`very_few_1_5`, `long_tail_1_10`, `warm_gt10`) theo cả 4 chỉ số `Recall@10`, `NDCG@10`, `Recall@20`, `NDCG@20`.
   - Đánh giá tính ổn định qua 3 seed độc lập (Mean ± SD) và phân tích hạn chế của hệ số trộn tĩnh $g = 0.5$.
3. **Đánh giá phạm vi phương pháp thực nghiệm và chốt Phương án A:**
   - So sánh hai phương án liên quan đến `parent` độc lập, trình bày khuyến nghị và nhận xác nhận chọn **Phương án A (`methods = ["CF", "leaf", "mix"]`)**.
4. **Hoàn thiện biên bản khóa cấu hình và kiểm thử nghiệm thu:**
   - Lập biên bản khóa cấu hình chính thức tại [`report/K01_CONFIG_LOCK.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/K01_CONFIG_LOCK.md).
   - Cập nhật nhật ký thực hiện tại [`report/NHAT_KY.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/NHAT_KY.md).
   - Chạy kiểm thử tự động `pytest -q` và `python -m tools.progress.check` xác nhận toàn bộ 47 tệp lõi và cấu hình nguyên vẹn, tập Test chưa được mở.

---

## 2. Kết quả Validation được sử dụng để lựa chọn và khóa cấu hình

### 2.1. Kết quả `overall` theo từng Seed và Trung bình ± Độ lệch chuẩn

| Seed | Phương pháp | Hệ số $g$ | Recall@10 | NDCG@10 | Recall@20 | NDCG@20 | Precision@10 | Precision@20 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **42** | **CF** | 1.0 | **0.189648** | **0.154861** | **0.299372** | **0.191728** | 0.083298 | 0.068255 |
| **42** | **leaf** | 0.5 | 0.162218 | 0.124611 | 0.242795 | 0.152154 | 0.064240 | 0.052677 |
| **42** | **mix** | 0.5 | 0.179106 | 0.138652 | 0.269444 | 0.169601 | 0.073662 | 0.059957 |
| **0** | **CF** | 1.0 | **0.192395** | **0.155929** | **0.307801** | **0.194696** | 0.084368 | 0.070343 |
| **0** | **leaf** | 0.5 | 0.155318 | 0.118650 | 0.248087 | 0.150186 | 0.063919 | 0.053747 |
| **0** | **mix** | 0.5 | 0.172806 | 0.131197 | 0.267859 | 0.162126 | 0.071734 | 0.057441 |
| **1** | **CF** | 1.0 | **0.189152** | **0.155645** | **0.307484** | **0.195067** | 0.085546 | 0.071253 |
| **1** | **leaf** | 0.5 | 0.156439 | 0.124935 | 0.250500 | 0.156046 | 0.066916 | 0.055086 |
| **1** | **mix** | 0.5 | 0.175381 | 0.136078 | 0.270377 | 0.167614 | 0.075696 | 0.060118 |
| **Mean ± SD** | **CF** | 1.0 | **0.190398 ± 0.001747** | **0.155478 ± 0.000553** | **0.304885 ± 0.004778** | **0.193830 ± 0.001830** | **0.084404 ± 0.001125** | **0.069950 ± 0.001537** |
| **Mean ± SD** | **leaf** | 0.5 | 0.157992 ± 0.003703 | 0.122732 ± 0.003539 | 0.247128 ± 0.003941 | 0.152795 ± 0.002982 | 0.065025 ± 0.001646 | 0.053837 ± 0.001207 |
| **Mean ± SD** | **mix** | 0.5 | 0.175765 ± 0.003168 | 0.135309 ± 0.003787 | 0.269226 ± 0.001273 | 0.166447 ± 0.003872 | 0.073697 ± 0.001981 | 0.059172 ± 0.001501 |

### 2.2. Kết quả theo 4 nhóm hỗ trợ phim (`overall`, `very_few_1_5`, `long_tail_1_10`, `warm_gt10`)

| Nhóm hỗ trợ (`group`) | Quy mô (Users / Targets / Items) | Phương pháp | Recall@10 (Mean ± SD) | NDCG@10 (Mean ± SD) | Recall@20 (Mean ± SD) | NDCG@20 (Mean ± SD) | Chênh lệch Recall@10 vs CF | Chênh lệch Recall@10 vs Leaf |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`overall`** | 934 / 5,448 / 858 | **CF**<br>**leaf**<br>**mix** | **0.190398 ± 0.001747**<br>0.157992 ± 0.003703<br>0.175765 ± 0.003168 | **0.155478 ± 0.000553**<br>0.122732 ± 0.003539<br>0.135309 ± 0.003787 | **0.304885 ± 0.004778**<br>0.247128 ± 0.003941<br>0.269226 ± 0.001273 | **0.193830 ± 0.001830**<br>0.152795 ± 0.002982<br>0.166447 ± 0.003872 | —<br>-17.02%<br>-7.69% | +20.51%<br>—<br>**+11.25%** |
| **`very_few_1_5`**<br>*(1–5 tương tác)* | 97 / 112 / 74 | **CF**<br>**leaf**<br>**mix** | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | **0.003436 ± 0.005952**<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | **0.000903 ± 0.001563**<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | —<br>0.00%<br>0.00% | 0.00%<br>—<br>0.00% |
| **`long_tail_1_10`**<br>*(1–10 tương tác)* | 211 / 308 / 189 | **CF**<br>**leaf**<br>**mix** | 0.006319 ± 0.002736<br>0.007109 ± 0.002848<br>**0.007899 ± 0.005473** | **0.003596 ± 0.002583**<br>0.002955 ± 0.001818<br>0.003255 ± 0.002463 | 0.007899 ± 0.002736<br>**0.015456 ± 0.007976**<br>0.015140 ± 0.006173 | 0.004011 ± 0.002536<br>**0.005377 ± 0.003146**<br>0.005288 ± 0.002967 | —<br>+12.50%<br>**+25.00%** | -11.11%<br>—<br>**+11.11%** |
| **`warm_gt10`**<br>*(>10 tương tác)* | 922 / 5,140 / 669 | **CF**<br>**leaf**<br>**mix** | **0.200708 ± 0.000955**<br>0.167726 ± 0.004301<br>0.186096 ± 0.003643 | **0.160248 ± 0.000168**<br>0.127104 ± 0.004021<br>0.139940 ± 0.004269 | **0.322501 ± 0.004141**<br>0.261461 ± 0.004175<br>0.284191 ± 0.001012 | **0.201328 ± 0.001256**<br>0.159016 ± 0.003238<br>0.172962 ± 0.004284 | —<br>-16.43%<br>-7.28% | +19.66%<br>—<br>**+10.95%** |

---

## 3. Phân tích các phương pháp `CF`, `Leaf`, `Parent` và `Mix` theo phạm vi thực nghiệm

1. **Mô hình nền `CF` ($g = 1.0$):**
   - Đạt điểm cao nhất trên `warm_gt10` (`Recall@10 = 0.2007`) và `overall` (`Recall@10 = 0.1904`) vì 94.35% tương tác đích của MovieLens 100K (lọc 5-core) thuộc về các phim phổ biến (`warm_gt10`), nơi vector nhúng cá thể học từ BPR-MF đã có độ tin cậy cao.
   - Tuy nhiên, trên nhóm phim ít tương tác (`long_tail_1_10`), `CF` suy giảm mạnh (`Recall@10 = 0.006319`, `Recall@20 = 0.007899`) do thiếu cặp huấn luyện dương.
2. **Prototype cấp hẹp `Leaf` ($g = 0.5$):**
   - Giúp cải thiện rõ rệt khả năng thu hồi trên nhóm `long_tail_1_10` so với `CF` (`Recall@10` tăng +12.50% lên `0.007109`, `Recall@20` tăng +95.67% lên `0.015456`, `NDCG@20` tăng +34.07% lên `0.005377`).
   - Hạn chế: Nhiều nhãn lá có số phim hỗ trợ nhỏ (`Fantasy`: 13 phim, `Documentary`: 17 phim, `Film-Noir`: 19 phim, `Western`: 19 phim) và một phim có thể mang nhiều nhãn lá rời rạc. Khi trộn cứng với $g = 0.5$, `leaf` làm giảm `Recall@10` trên `overall` tới `-17.02%` so với `CF`.
3. **Prototype cấp rộng `Parent` (trong cấu trúc hai cấp):**
   - Đã được triển khai và kiểm thử hoàn chỉnh trong [`models/K01_two_level.py`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/models/K01_two_level.py) với cơ chế khử trùng 318 phim có $\ge 2$ nhãn lá cùng thuộc 1 cha và tính tâm trực tiếp từ tập phim con phân biệt (quy mô mẫu lớn từ 68 đến 519 phim mỗi nhóm cha).
   - Trong phạm vi thực nghiệm 1 sinh viên, `parent` không chạy thành một dòng phương pháp độc lập trên bảng chính thức mà đóng vai trò thành phần cấp rộng kết hợp trực tiếp với `leaf` để tạo nên `mix`.
4. **Prototype hỗn hợp hai cấp `Mix` ($0.5 \cdot \text{leaf} + 0.5 \cdot \text{parent}$, cân thang G2, $g = 0.5$):**
   - **Vượt trội nhất quán so với `Leaf` trên cả 3 seed** ở mọi chỉ số toàn cục: tăng **+11.25% `Recall@10`** (`0.175765` vs `0.157992`), **+10.25% `NDCG@10`** (`0.135309` vs `0.122732`), **+8.94% `Recall@20`** và **+8.93% `NDCG@20`**.
   - Trên nhóm `long_tail_1_10`, `Mix` đạt **`Recall@10` cao nhất trong cả 3 phương pháp** (`0.007899`, tăng **+25.00% so với `CF`** và **+11.11% so với `Leaf`**), đồng thời giữ mức tăng gần gấp đôi ở `Recall@20` (`0.015140`, **+91.67% so với `CF`**).
   - Như vậy, việc kết hợp cấp cha (rộng, ổn định) với cấp lá (hẹp, đặc thù) trong `Mix` giúp giảm phương sai của tâm các nhãn lá nhỏ và thu hẹp hơn một nửa mức suy giảm do làm trơn cứng $g = 0.5$ trên nhóm `warm_gt10`.

---

## 4. Phương án được đề xuất và xác nhận

Sau khi phân tích đối chiếu giữa **Phương án A** (giữ nguyên 3 phương pháp `["CF", "leaf", "mix"]`) và **Phương án B** (bổ sung `"parent"` độc lập), sinh viên đã xác nhận lựa chọn **Phương án A** với các lý do:
- Phù hợp đúng phạm vi thực nghiệm quy định cho **một sinh viên** trong [`docs/PHIEU_K01.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/docs/PHIEU_K01.md) và [`configure/K01.txt`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/configure/K01.txt).
- Bảo toàn 100% mã băm SHA-256 của `configure/K01.txt` theo `core_manifest.json` (`topic_config_changed = []`).
- Đã có đầy đủ kết quả Validation ổn định trên 3 seed (`42, 0, 1`) và đủ cơ sở trả lời câu hỏi nghiên cứu trong phạm vi so sánh `CF`, prototype cấp lá (`leaf`) và prototype kết hợp hai cấp (`mix`).

---

## 5. Cấu hình cuối cùng sau khi được xác nhận (ĐÃ KHÓA)

Toàn bộ cấu hình thực nghiệm đã được khóa chính thức trong biên bản [`report/K01_CONFIG_LOCK.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/K01_CONFIG_LOCK.md):

| Thành phần | Giá trị khóa chính thức |
| :--- | :--- |
| **Dataset** | MovieLens 100K (`ml-100k`, giao thức G1) |
| **Baseline** | `BPRMF` (`tag = base`) |
| **Embedding dimension** | `32` |
| **Seeds** | `42, 0, 1` |
| **Tiebreak seed** | `12345` |
| **Hệ số trộn $g$** | `0.5` (`mix_g = 0.5`) |
| **Methods** | `["CF", "leaf", "mix"]` |
| **Metrics** | `Recall@10`, `NDCG@10`, `Recall@20`, `NDCG@20` |
| **Prototype source** | Chỉ sử dụng dữ liệu **Train** (`train_counts > 0`) và `metadata/convention_tree.json` |
| **Checkpoints** | `log/BPRMF/ml-100k/base/seed{42,0,1}/best_validation_model.pt` |
| **Evaluation** | Mở tập Test **một lần duy nhất** ở Tuần 8 sau khi khóa cấu hình |

---

## 6. Kết quả kiểm thử và nghiệm thu Tuần 7

Đã chạy lại toàn bộ bộ kiểm thử và công cụ kiểm tra tiến độ sau khi khóa cấu hình:
1. **`python -m pytest -q`:**
   - Kết quả: **`42 passed, 1 skipped`**.
   - Toàn bộ 39 bài test lõi (bao gồm 10 unit test trong `tests/test_K01_two_level.py` và 6 unit test trong `tests/test_K01_week2.py`) cùng 3 bài test hợp đồng `TC1`, `TC2`, `TC2b` đều **ĐẠT**.
   - Bài test hợp đồng `TC3` ở trạng thái `SKIPPED (CHƯA CÓ KẾT QUẢ: results/K01_test.csv)`, đúng quy định chưa mở tập Test ở Tuần 7.
2. **`python -m tools.progress.check`:**
   - `Dữ liệu ml-100k đã chuẩn bị: có`
   - `Lõi chung nguyên vẹn: có` (47/47 tệp lõi không thay đổi, `topic_config_changed = []`).
   - `Run hoàn tất: {'BPRMF': 3}` (3 checkpoint của 3 seed `42, 0, 1` nguyên vẹn).
   - `Tệp trong results/: .gitkeep, K01_node_support.csv, K01_tree_coverage.csv, K01_validation.csv` (hoàn toàn chưa có `results/K01_test.csv`).

---

## 7. Những công việc chuẩn bị cho Tuần 8

Khi bước sang **Tuần 8 (Mở tập Test một lần và phân tích theo độ phủ cây)**:
1. Giữ nguyên tuyệt đối cấu hình đã khóa trong `configure/K01.txt` và `report/K01_CONFIG_LOCK.md`.
2. Chạy lệnh đánh giá chính thức một lần duy nhất:
   ```powershell
   $env:PYTHONIOENCODING="utf-8"; python -m tools.experiments.run_K01
   ```
   để xuất `results/K01_test.csv` (cùng `K01_validation.csv`, `K01_tree_coverage.csv`, `K01_node_support.csv`).
3. Chạy `python -m pytest -q` và `python -m tools.progress.check` để nghiệm thu bài test hợp đồng cuối cùng **`TC3` chuyển sang trạng thái ĐẠT** (4/4 test hợp đồng ĐẠT).
4. Tổng hợp bảng kết quả Test (Mean ± SD qua 3 seed `42, 0, 1`) trên `overall`, `very_few_1_5`, `long_tail_1_10`, `warm_gt10`, đối chiếu tính nhất quán giữa Validation và Test, và phân tích sâu mối liên hệ với độ phủ cây (`K01_tree_coverage.csv`) cũng như kích thước hỗ trợ của 18 lá / 5 cha (`K01_node_support.csv`).
