# BÁO CÁO TUẦN 9: KIỂM TRA TÍNH TÁI LẬP VÀ ĐỐI SOÁT KẾT QUẢ CUỐI KỲ (REPRODUCIBILITY & FINAL AUDIT)

- **Đề tài:** K01 – So sánh prototype ở cấp phân loại rộng và hẹp
- **Sinh viên thực hiện:** Nguyễn Minh Thái (MSSV: 12423031 – Phương án 1 sinh viên)
- **Giai đoạn:** Tuần 9 – Kiểm tra tính tái lập, đối soát toàn diện số liệu và xác nhận tính toàn vẹn cuối kỳ
- **Ngày thực hiện:** 15/11/2026
- **Căn cứ kiểm toán:**
  - Biên bản khóa cấu hình: [`report/K01_CONFIG_LOCK.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/K01_CONFIG_LOCK.md)
  - Báo cáo thực nghiệm Test Tuần 8: [`report/BAO_CAO_TUAN_8.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/BAO_CAO_TUAN_8.md)
  - Tệp kết quả Test chính thức: [`results/K01_test.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01_test.csv)
  - Log và Manifest lưu vết: [`results/K01/test_run.log`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/test_run.log), [`results/K01/test_run_manifest.json`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/test_run_manifest.json)
  - Script kiểm toán tự động (Read-only): [`report/verify_week9_reproducibility.py`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/verify_week9_reproducibility.py) $\to$ xuất [`results/K01/week9_audit_summary.json`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/week9_audit_summary.json)

---

## 1. Kiểm tra mã băm SHA-256 của Cấu hình, Checkpoint và Tệp kết quả

Script kiểm toán [`report/verify_week9_reproducibility.py`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/verify_week9_reproducibility.py) đã tính toán lại mã băm SHA-256 trực tiếp trên đĩa và đối chiếu với [`results/K01/test_run_manifest.json`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/test_run_manifest.json) cũng như [`core_manifest.json`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/core_manifest.json):

| Phân loại | Đường dẫn tệp | Số dòng / Quy mô | Mã băm SHA-256 thực tế | Đối chiếu Manifest | Trạng thái |
| :--- | :--- | :---: | :--- | :---: | :---: |
| **Config đề tài** | [`configure/K01.txt`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/configure/K01.txt) | 14 dòng | `8fffc157419de52d444ed271e06f8085a0cd759d9ae4bbf9a39c790673792bcb` | Khớp `core_manifest` & `test_run_manifest` | **ĐẠT** |
| **Config nền** | [`configure/BPRMF.txt`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/configure/BPRMF.txt) | 27 dòng | `ae7250e02f33b88bd5ac13c17973c647d0b138f712ea136efabe33388ac75167` | Khớp `core_manifest` | **ĐẠT** |
| **Cây phân loại** | [`metadata/convention_tree.json`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/metadata/convention_tree.json) | 18 lá $\to$ 5 cha | `14aff615a6406f25cc97edac35816023c3a06143f747a59fd825498679257d48` | Khớp `core_manifest` & `test_run_manifest` | **ĐẠT** |
| **Checkpoint 42** | `log/BPRMF/ml-100k/base/seed42/best_validation_model.pt` | Epoch 40 | `22275292faf98bac474d19153af0101fc282a2b088ac9b171b08f18badd27c6a` | Khớp `test_run_manifest` | **ĐẠT** |
| **Checkpoint 0** | `log/BPRMF/ml-100k/base/seed0/best_validation_model.pt` | Epoch 110 | `2d31392f27637871dc954f7a65bfd105b8d063c7d65b4852e5a014ffa9a7a364` | Khớp `test_run_manifest` | **ĐẠT** |
| **Checkpoint 1** | `log/BPRMF/ml-100k/base/seed1/best_validation_model.pt` | Epoch 60 | `e7feb4447787d00af1cad22101f22d3bbcfab45d4c6e2bc24c3f59e12753beb4` | Khớp `test_run_manifest` | **ĐẠT** |
| **Kết quả Test** | [`results/K01_test.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01_test.csv) | 36 dòng dữ liệu | `b3689b95cc7d2a244813250387cfce6ce37f9d848913ddb8e91c12228426e5e1` | Khớp `test_run_manifest` | **ĐẠT** |
| **Kết quả Val** | [`results/K01_validation.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01_validation.csv) | 36 dòng dữ liệu | `0fe85220c37a7a59fc78706ffb96c88959dc08acce7d8338dcaf3dd21c9c3948` | Khớp `test_run_manifest` | **ĐẠT** |
| **Độ phủ cây** | [`results/K01_tree_coverage.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01_tree_coverage.csv) | 1 dòng dữ liệu | `247d2db2e0898f342341bbc2f8bf920f928dcf945e449ad74f42ae20029a1b30` | Khớp `test_run_manifest` | **ĐẠT** |
| **Hỗ trợ node** | [`results/K01_node_support.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01_node_support.csv) | 23 dòng dữ liệu | `5015d46e3dade0556a096fb554edb13474af2451bafaec32e4e008ac557640e1` | Khớp `test_run_manifest` | **ĐẠT** |

---

## 2. Đối chiếu kết quả Test trong CSV với Log, Manifest và Baseline BPR-MF

1. **Đối chiếu với `results/K01/test_run.log` và `results/K01/test_run_manifest.json`:**
   - Số dòng ghi nhận trong [`test_run.log`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/test_run.log) (`36 dòng` cho `K01_validation.csv`, `36 dòng` cho `K01_test.csv`, `1 dòng` cho `K01_tree_coverage.csv`, `23 dòng` cho `K01_node_support.csv`) khớp chính xác 100% với thực tế các tệp trong `results/`.
2. **Đối chiếu chéo các dòng `CF` trong `results/K01_test.csv` và `results/K01_validation.csv` với log gốc của BPR-MF (Tuần 3):**
   - Khi $g = 1.0$, kết quả của phương pháp `CF` trong `run_K01.py` bắt buộc phải trùng khớp tuyệt đối với kết quả đánh giá lưu trong `log/BPRMF/ml-100k/base/seed{42,0,1}/final_test_metrics.json` và `validation_metrics.json` (tại `best_validation_epoch`).
   - Kết quả kiểm tra tự động trên cả **3 seed × 4 nhóm × 6 chỉ số = 72 giá trị Test và 72 giá trị Validation**:
     - Sai số tuyệt đối lớn nhất trên Test (`max_cf_test_diff`): **`0.0`** (khớp tới từng chữ số thập phân `float64`).
     - Sai số tuyệt đối lớn nhất trên Validation (`max_cf_val_diff`): **`0.0`**.

---

## 3. Đối chiếu bất biến Validation (Tuần 6 vs Tuần 8) và So sánh Validation – Test

1. **Tính bất biến của kết quả Validation giữa Tuần 6 và Tuần 8:**
   - So sánh từng ô trong 36 dòng × 6 chỉ số (216 giá trị số thực) giữa [`results/K01_validation.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01_validation.csv) và [`results/K01/validation_by_group.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/validation_by_group.csv) (Tuần 6) cho sai số lớn nhất `max_abs_diff = 0.0`.
2. **Đối chiếu xu hướng giữa Validation và Test theo từng seed, phương pháp và nhóm:**
   - **Trên `overall` và `warm_gt10`:** Cả 3 seed (`42, 0, 1`) trên cả Validation và Test đều tuân theo đúng một trật tự nghiêm ngặt:
     $$\text{CF} > \text{Mix} > \text{Leaf}$$
   - **Tỷ lệ cải thiện của `Mix` so với `Leaf`:**
     - Trên Validation `overall`: `+11.25% Recall@10`, `+10.25% NDCG@10`, `+8.94% Recall@20`, `+8.93% NDCG@20`.
     - Trên Test `overall`: **`+12.83% Recall@10`**, **`+11.39% NDCG@10`**, **`+11.16% Recall@20`**, **`+10.98% NDCG@20`**.
   - **Trên nhóm phim ít tương tác (`long_tail_1_10` và `very_few_1_5`):**
     - Trên cả Validation và Test, hai phương pháp prototype (`leaf` và `mix`) đều vượt qua `CF` về khả năng thu hồi (`Recall@10` và `Recall@20`). Đặc biệt ở `Recall@20` trên `long_tail_1_10`, `leaf` và `mix` tăng từ `+91.7%`–`+95.7%` (Validation) lên tới **`+136.6%`–`+153.3%` (Test)** so với `CF`.
     - Trên nhóm `very_few_1_5` của tập Test (205 targets), `CF` hoàn toàn bằng `0.0` ở mọi chỉ số, trong khi `leaf` và `mix` đều đạt điểm dương (`Recall@10 = 0.003108`, `Recall@20 = 0.008936` với `leaf` và `0.004274` với `mix`).

---

## 4. Kiểm tra lại công thức tính Mean, SD và Tỷ lệ cải thiện phần trăm

1. **Công thức Trung bình (Mean) và Độ lệch chuẩn mẫu (Sample Standard Deviation, $N = 3$, `ddof = 1`):**
   $$\bar{x} = \frac{1}{3} \sum_{s \in \{42, 0, 1\}} x_s, \qquad \text{SD} = \sqrt{\frac{1}{3 - 1} \sum_{s \in \{42, 0, 1\}} (x_s - \bar{x})^2}$$
   - Kiểm tra đối chiếu lại toàn bộ 144 giá trị `mean` và `std` trong [`results/K01/validation_summary.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/validation_summary.csv) và [`results/K01/test_summary.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/K01/test_summary.csv): **`max_abs_diff = 0.0`**.
2. **Công thức Tỷ lệ thay đổi tương đối (%):**
   $$\Delta_{\%}(A \text{ vs } B) = \frac{\bar{x}_A - \bar{x}_B}{\bar{x}_B} \times 100\%$$
   - Bảng kiểm chứng độc lập các tỷ lệ phần trăm chính đã trích dẫn trong Báo cáo Tuần 8:

| Tập dữ liệu | Nhóm (`group`) | Chỉ số | $\bar{x}_{\text{CF}}$ | $\bar{x}_{\text{leaf}}$ | $\bar{x}_{\text{mix}}$ | `leaf` vs `CF` (%) | `mix` vs `CF` (%) | `mix` vs `leaf` (%) | Khớp Báo cáo Tuần 8 |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Validation** | `overall` | `Recall@10` | 0.190398 | 0.157992 | 0.175765 | -17.02% | -7.69% | **+11.25%** | **Khớp 100%** |
| **Validation** | `overall` | `NDCG@10` | 0.155478 | 0.122732 | 0.135309 | -21.06% | -12.97% | **+10.25%** | **Khớp 100%** |
| **Validation** | `long_tail_1_10` | `Recall@10` | 0.006319 | 0.007109 | 0.007899 | +12.50% | **+25.00%** | +11.11% | **Khớp 100%** |
| **Validation** | `long_tail_1_10` | `Recall@20` | 0.007899 | 0.015456 | 0.015140 | **+95.67%** | **+91.67%** | -2.04% | **Khớp 100%** |
| **Test** | `overall` | `Recall@10` | 0.222433 | 0.163923 | 0.184958 | -26.30% | -16.85% | **+12.83%** | **Khớp 100%** |
| **Test** | `overall` | `NDCG@10` | 0.266627 | 0.201958 | 0.224954 | -24.25% | -15.63% | **+11.39%** | **Khớp 100%** |
| **Test** | `overall` | `Recall@20` | 0.334377 | 0.251421 | 0.279472 | -24.81% | -16.42% | **+11.16%** | **Khớp 100%** |
| **Test** | `overall` | `NDCG@20` | 0.288119 | 0.218999 | 0.243038 | -23.99% | -15.65% | **+10.98%** | **Khớp 100%** |
| **Test** | `long_tail_1_10` | `Recall@10` | 0.002473 | 0.003636 | 0.003087 | **+47.05%** | **+24.83%** | -15.11% | **Khớp 100%** |
| **Test** | `long_tail_1_10` | `Recall@20` | 0.003956 | 0.010022 | 0.009362 | **+153.29%** | **+136.63%** | -6.58% | **Khớp 100%** |
| **Test** | `warm_gt10` | `Recall@10` | 0.233312 | 0.172495 | 0.194664 | -26.07% | -16.57% | **+12.85%** | **Khớp 100%** |

---

## 5. Kiểm tra tính nhất quán giữa CSV, Biểu đồ và Báo cáo Tuần 8

Đã kiểm tra chéo toàn bộ các tệp CSV trong `results/` và `results/K01/`, 4 tệp biểu đồ PNG trong `report/figures/` (`week6_validation_comparison.png`, `week8_test_comparison.png`, `week8_val_vs_test.png`, `week8_node_support.png`) và nội dung [`report/BAO_CAO_TUAN_8.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/BAO_CAO_TUAN_8.md):
- Toàn bộ nhãn trục, chú thích số trên đỉnh cột (bar annotations), thanh sai số (error bars = $\pm 1 \text{ SD}$) trên biểu đồ được vẽ trực tiếp từ `validation_summary.csv`, `test_summary.csv` và `node_support_analysis.csv`, khớp 100% với các bảng trong Báo cáo Tuần 6, 7, 8.
- Phạm vi nhận xét trong báo cáo tuân thủ đúng Phương án A: chỉ kết luận trên 3 phương pháp chính thức (`CF`, `leaf`, `mix`), không suy diễn kết quả độc lập của `parent`.

---

## 6. Kiểm tra chống rò rỉ dữ liệu & Trạng thái nghiệm thu `TC1`, `TC2`, `TC2b`, `TC3`

1. **Chống rò rỉ dữ liệu:**
   - Vector nhúng $(U, V)$ đóng băng chỉ học từ `train.txt` (`38,067` tương tác).
   - `train_counts` chỉ đếm từ `train.txt`; `label_prototypes` chỉ trung bình trên các phim có `train_counts > 0` (quy ước tự đóng góp hợp lệ của G2).
   - Tập Test chỉ được chạy đúng 1 lần duy nhất ở Tuần 8 sau khi khóa cấu hình ở Tuần 7; trong Tuần 9 hoàn toàn không chạy lại đánh giá Test (`test_set_untouched_in_week9 = true`).
2. **Trạng thái 4 bài kiểm thử hợp đồng (`tests/test_contract_K01.py`) và 39 bài kiểm thử lõi:**
   - `TC1` (`test_tc1_tree_matches_appendix`): **ĐẠT**
   - `TC2` (`test_tc2_parent_prototype_is_direct_mean_of_children`): **ĐẠT**
   - `TC2b` (`test_tc2b_two_level_vectors`): **ĐẠT**
   - `TC3` (`test_tc3_coverage_and_no_single_root`): **ĐẠT**
   - Tổng kết `pytest -q`: **`43 passed`** (`lõi ĐẠT: 39`, `hợp đồng ĐẠT: 4`, `CHƯA LÀM: 0`).

---

## 7. Kiểm tra khả năng tái lập tất định từ Checkpoint hiện có (Không chạy lại Test)

Trong [`report/verify_week9_reproducibility.py`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/verify_week9_reproducibility.py), quy trình tái tạo đã được kiểm chứng thực nghiệm:
1. Nạp lại từng checkpoint `seed 42, 0, 1` bằng `common.load_base("BPRMF", seed, tag="base")`.
2. Trích xuất `posthoc.frozen_embeddings(bundle)` và gọi `K.two_level_vectors(...)` + `P.mix(...)` hai lần độc lập cho mỗi phương pháp `CF`, `leaf`, `mix`. Kết quả kiểm tra `np.array_equal`: **`bit_exact_vectors = True`** (khớp tuyệt đối từng bit trên bộ nhớ).
3. Chạy kiểm tra xếp hạng trên tập Validation (`split="validation"`, không chạm vào tập Test) và so sánh với `results/K01_validation.csv`: **`max_repro_validation_diff = 0.0`**.

---

## 8. Danh sách vấn đề / sai lệch phát hiện

- **Số lượng sai lệch phát hiện (`discrepancies`):** **`0`** (Không có bất kỳ sai lệch nào về mã băm, số liệu CSV, công thức tính toán hay biểu đồ).
- Toàn bộ các tệp kết quả chính thức (`results/K01_test.csv`, `results/K01_validation.csv`, `results/K01_tree_coverage.csv`, `results/K01_node_support.csv`) và cấu hình đã khóa (`configure/K01.txt`, `report/K01_CONFIG_LOCK.md`) được giữ nguyên vẹn 100%.

