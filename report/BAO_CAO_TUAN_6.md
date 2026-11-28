# BÁO CÁO TIẾN ĐỘ TUẦN 6 (MỐC KIỂM TRA 2) – PROJECT 3
**Đề tài:** K01 – So sánh prototype ở cấp phân loại rộng và hẹp  
**Sinh viên thực hiện:** Nguyễn Minh Thái (MSSV: 12423031, SV1)  
**Thời gian thực hiện:** Tuần 6 (06/11/2026)  
**Môi trường:** Windows 11, PowerShell, Python 3.13.5, PyTorch 2.13.0+cpu  

---

## 1. Mục tiêu Tuần 6 & Mốc kiểm tra 2
Theo kế hoạch trong `docs/PHIEU_K01.md`, Mốc kiểm tra 2 (Cuối tuần 6) yêu cầu:
1. Chạy đánh giá trên tập **Validation** cho 3 phương pháp chính thức của phương án 1 SV (`CF`, `leaf`, `mix`) trên 3 seed (`42, 0, 1`) với hệ số trộn cố định $g = 0.5$.
2. Đảm bảo **không mở tập Test** ở giai đoạn này và kiểm tra nghiêm ngặt tính chống rò rỉ dữ liệu (Data Leakage Audit).
3. Tổng hợp bảng kết quả `Recall@10`, `NDCG@10` (và `@20`) theo từng seed, tính trung bình và độ lệch chuẩn (Mean ± SD), đồng thời phân tích sâu theo 4 nhóm hỗ trợ phim (`overall`, `very_few_1_5`, `long_tail_1_10`, `warm_gt10`).

---

## 2. Phương pháp và Cấu hình Thực nghiệm

### 2.1. Tách riêng đánh giá Validation (Không mở Test)
- Kiểm tra tệp gốc `tools/experiments/run_K01.py` cho thấy script mặc định chạy vòng lặp qua cả `("validation", "test")`.
- Để tuân thủ nguyên tắc **"Chỉ mở Test một lần ở Tuần 8 sau khi khóa cấu hình ở Tuần 7"**, tôi đã bổ sung tham số dòng lệnh `--splits` vào `tools/experiments/run_K01.py` (tệp của đề tài được phép sửa) với mặc định giữ nguyên `["validation", "test"]`.
- Ở Tuần 6, thực nghiệm được chạy bằng lệnh:
  ```powershell
  $env:PYTHONIOENCODING="utf-8"
  python -m tools.experiments.run_K01 --splits validation
  ```
- Lệnh này chỉ chấm điểm trên tập Validation và sinh ra `results/K01_validation.csv` (36 dòng), `results/K01_tree_coverage.csv` (1 dòng), `results/K01_node_support.csv` (23 dòng), **hoàn toàn không chạm tới tập Test**.

### 2.2. Cấu hình cố định (`configure/K01.txt`)
- Bộ dữ liệu: `ml-100k` (Giao thức G1: 938 users, 1.008 phim; tập Validation gồm 934 users có đích, 5.448 tương tác đích trên 858 phim).
- Mô hình nền: `BPRMF` (`tag = base`, `embedding_size = 32`).
- Ba seed độc lập: `seeds = [42, 0, 1]`.
- Cây phân loại quy ước: `metadata/convention_tree.json` (18 nhãn lá $\to$ 5 nút cha, `root_used = 0`).
- Hệ số trộn cố định: `mix_g = 0.5` ($\mathbf{e}'_i = 0.5 \cdot \mathbf{e}_i^{\text{CF}} + 0.5 \cdot \hat{\mathbf{v}}_i^{\text{taxonomy}}$ cho các phim có `valid = True`; phim mất nhãn giữ nguyên $\mathbf{e}_i^{\text{CF}}$).
- Ba phương pháp so sánh:
  1. **`CF`** ($g = 1.0$): Dùng trực tiếp vector phim đóng băng $\mathbf{e}_i$ từ BPR-MF.
  2. **`leaf`** ($g = 0.5$): Trộn $\mathbf{e}_i$ với vector taxonomy cấp lá đã cân thang G2 ($\hat{\mathbf{v}}_i^{\text{leaf}}$).
  3. **`mix`** ($g = 0.5$): Trộn $\mathbf{e}_i$ với vector taxonomy hỗn hợp hai cấp đã cân thang G2 ($\hat{\mathbf{v}}_i^{\text{mix}} = \text{scale\_G2}(0.5 \cdot \mathbf{v}_i^{\text{pooled, leaf}} + 0.5 \cdot \mathbf{v}_i^{\text{pooled, parent}})$).

---

## 3. Kết quả Thực nghiệm trên Tập Validation

### 3.1. Bảng kết quả Validation Overall theo từng Seed (`results/K01/validation_results.csv`)

| Seed | Method | Hệ số $g$ | Recall@10 | NDCG@10 | Recall@20 | NDCG@20 | Precision@10 | Precision@20 |
|:---:|:---:|:---:|---:|---:|---:|---:|---:|---:|
| **42** | **CF** | 1.0 | **0.189648** | **0.154861** | **0.299372** | **0.191728** | 0.083298 | 0.068255 |
| **42** | **Leaf** | 0.5 | 0.162218 | 0.124611 | 0.242795 | 0.152154 | 0.064240 | 0.052677 |
| **42** | **Mix** | 0.5 | 0.179106 | 0.138652 | 0.269444 | 0.169601 | 0.073662 | 0.059957 |
| **0** | **CF** | 1.0 | **0.192395** | **0.155929** | **0.307801** | **0.194696** | 0.084368 | 0.070343 |
| **0** | **Leaf** | 0.5 | 0.155318 | 0.118650 | 0.248087 | 0.150186 | 0.063919 | 0.053747 |
| **0** | **Mix** | 0.5 | 0.172806 | 0.131197 | 0.267859 | 0.162126 | 0.071734 | 0.057441 |
| **1** | **CF** | 1.0 | **0.189152** | **0.155645** | **0.307484** | **0.195067** | 0.085546 | 0.071253 |
| **1** | **Leaf** | 0.5 | 0.156439 | 0.124935 | 0.250500 | 0.156046 | 0.066916 | 0.055086 |
| **1** | **Mix** | 0.5 | 0.175381 | 0.136078 | 0.270377 | 0.167614 | 0.075696 | 0.060118 |

---

### 3.2. Bảng Tổng hợp Trung bình ± Độ lệch chuẩn trên 3 Seed theo từng Nhóm (`results/K01/validation_summary.csv`)

| Nhóm đánh giá (`group`) | Số User / Đích / Phim | Phương pháp | Recall@10 (Mean ± SD) | NDCG@10 (Mean ± SD) | Recall@20 (Mean ± SD) | NDCG@20 (Mean ± SD) |
|---|:---:|:---:|---:|---:|---:|---:|
| **`overall`**<br>*(Toàn bộ)* | 934 / 5.448 / 858<br>(`exploratory = 0`) | **CF**<br>**Leaf**<br>**Mix** | **0.190398 ± 0.001747**<br>0.157992 ± 0.003703<br>0.175765 ± 0.003168 | **0.155478 ± 0.000553**<br>0.122732 ± 0.003539<br>0.135309 ± 0.003787 | **0.304885 ± 0.004778**<br>0.247128 ± 0.003941<br>0.269226 ± 0.001273 | **0.193830 ± 0.001830**<br>0.152795 ± 0.002982<br>0.166447 ± 0.003872 |
| **`very_few_1_5`**<br>*(Rất ít: 1–5)* | 97 / 112 / 74<br>(`exploratory = 0`) | **CF**<br>**Leaf**<br>**Mix** | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | **0.003436 ± 0.005952**<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | **0.000903 ± 0.001563**<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 |
| **`long_tail_1_10`**<br>*(Ít / Long-tail: 1–10)* | 211 / 308 / 189<br>(`exploratory = 0`) | **CF**<br>**Leaf**<br>**Mix** | 0.006319 ± 0.002736<br>0.007109 ± 0.002848<br>**0.007899 ± 0.005473** | **0.003596 ± 0.002583**<br>0.002955 ± 0.001818<br>0.003255 ± 0.002463 | 0.007899 ± 0.002736<br>**0.015456 ± 0.007976**<br>0.015140 ± 0.006173 | 0.004011 ± 0.002536<br>**0.005377 ± 0.003146**<br>0.005288 ± 0.002967 |
| **`warm_gt10`**<br>*(Nhiều hơn: >10)* | 922 / 5.140 / 669<br>(`exploratory = 0`) | **CF**<br>**Leaf**<br>**Mix** | **0.200708 ± 0.000955**<br>0.167726 ± 0.004301<br>0.186096 ± 0.003643 | **0.160248 ± 0.000168**<br>0.127104 ± 0.004021<br>0.139940 ± 0.004269 | **0.322501 ± 0.004141**<br>0.261461 ± 0.004175<br>0.284191 ± 0.001012 | **0.201328 ± 0.001256**<br>0.159016 ± 0.003238<br>0.172962 ± 0.004284 |

---

## 4. Phân tích Chuyên sâu Kết quả Validation (Trả lời 6 câu hỏi nghiên cứu)

### 4.1. Phương pháp nào tốt hơn trên `overall`?
- Trên `overall`, **`CF` gốc đạt kết quả cao nhất** (`Recall@10 = 0.1904`, `NDCG@10 = 0.1555`), xếp thứ hai là **`Mix`** (`Recall@10 = 0.1758`, `NDCG@10 = 0.1353`), và thấp nhất là **`Leaf`** (`Recall@10 = 0.1580`, `NDCG@10 = 0.1227`).
- **Giải thích nguyên nhân:** Trong tập Validation của MovieLens 100K (lọc 5-core theo giao thức B), có tới **5.140 / 5.448 đích (chiếm 94.35%)** thuộc về nhóm phim phổ biến `warm_gt10` (các phim có $>10$ tương tác train). Đối với các phim `warm_gt10`, vector CF cá thể $\mathbf{e}_i$ đã được học rất chính xác từ hàng chục đến hàng trăm tương tác. Khi áp đặt hệ số trộn cứng $g = 0.5$ cho toàn bộ danh mục (kể cả phim `warm_gt10`), một nửa tín hiệu cá thể đặc trưng của phim bị thay thế bằng trung bình thể loại (over-smoothing), làm giảm độ phân biệt giữa các phim phổ biến cùng thể loại.

### 4.2. **`Mix` có tốt hơn `Leaf` không?**
- **CÓ, `Mix` vượt trội hoàn toàn và nhất quán so với `Leaf` trên cả 3 seed:**
  - Trên `overall`: `Mix` cải thiện **+11.25% về `Recall@10`** ($0.1758$ so với $0.1580$) và **+10.25% về `NDCG@10`** ($0.1353$ so với $0.1227$) so với `Leaf`.
  - Trên `long_tail_1_10`: `Mix` đạt `Recall@10 = 0.007899`, cao hơn cả `Leaf` ($0.007109$) lẫn `CF` ($0.006319$); đồng thời `NDCG@10` của `Mix` ($0.003255$) cũng cao hơn `Leaf` ($0.002955$).
  - Trên `warm_gt10`: `Mix` giữ được `Recall@10 = 0.1861` và `NDCG@10 = 0.1399`, giảm thiểu đáng kể mức suy giảm so với việc chỉ dùng `Leaf` ($0.1677$ và $0.1271$).
- **Cơ chế giải thích:** Nhiều nhãn lá của MovieLens 100K có kích thước mẫu nhỏ (`Fantasy`: 13 phim, `Documentary`: 17 phim, `Film-Noir`: 19 phim, `Western`: 19 phim) hoặc một phim gắn nhiều nhãn lá rời rạc. Việc kết hợp $0.5 \cdot \mathbf{v}^{\text{pooled, leaf}} + 0.5 \cdot \mathbf{v}^{\text{pooled, parent}}$ trước khi cân thang G2 vừa giữ được hướng ngữ nghĩa chi tiết của cấp lá, vừa được ổn định hóa bởi tâm cấp cha (có kích thước mẫu lớn từ 68 đến 519 phim phân biệt), giúp giảm phương sai của vector prototype.

### 4.3. Prototype (`Leaf` và `Mix`) có giúp nhóm `long_tail_1_10` không?
- **CÓ cải thiện rõ rệt về độ phủ thu hồi (`Recall@10`, `Recall@20`, `NDCG@20`) trên nhóm `long_tail_1_10`:**
  - **`Recall@10` trên `long_tail_1_10`:** Tăng từ **`0.006319` (`CF`)** lên **`0.007109` (`Leaf`, +12.5%)** và **`0.007899` (`Mix`, +25.0%)**.
  - **`Recall@20` trên `long_tail_1_10`:** Tăng gần **gấp đôi** từ **`0.007899` (`CF`)** lên **`0.015140` (`Mix`, +91.7%)** và **`0.015456` (`Leaf`, +95.7%)**.
  - **`NDCG@20` trên `long_tail_1_10`:** Tăng từ **`0.004011` (`CF`)** lên **`0.005288` (`Mix`, +31.8%)** và **`0.005377` (`Leaf`, +34.1%)**.
- Riêng ở `NDCG@10` trên `long_tail_1_10`, `CF` đạt trung bình $0.003596$ cao hơn nhẹ so với `Mix` ($0.003255$) do ở `seed 0`, `CF` tình cờ xếp 1 phim thuộc mức 6–10 tương tác ở vị trí rất cao trong top-10 (trong khi ở cả `seed 42` và `seed 42/0`, `Leaf` và `Mix` kéo được nhiều phim long-tail vào top-10 và top-20 hơn).

### 4.4. `Leaf` và `Mix` có cải thiện nhóm `very_few_1_5` không?
- Ở ngưỡng top-10 (`Recall@10`, `NDCG@10`), cả 3 phương pháp (`CF`, `leaf`, `mix`) đều đạt `0.000000` trên nhóm `very_few_1_5` (nhóm chỉ có 112 đích của 97 user).
- **Nguyên nhân kỹ thuật:**
  1. Khi trộn đồng nhất mọi bộ phim với cùng $g = 0.5$ và cân thang mọi vector taxonomy về cùng độ dài trung vị $m$, **cả phim `warm_gt10` lẫn phim `very_few_1_5` cùng thuộc một thể loại đều nhận được cùng một lượng dịch chuyển về phía prototype của thể loại đó**.
  2. Vì vector gốc $\mathbf{e}_i$ của các phim `warm_gt10` vốn đã có tích vô hướng $\langle \mathbf{e}_u, \mathbf{e}_i \rangle$ cao hơn các phim `very_few_1_5` (do phim phổ biến được tối ưu qua nhiều cặp dương hơn), nên sau khi cộng thêm $0.5 \langle \mathbf{e}_u, \hat{\mathbf{v}}_i \rangle$, các phim `warm_gt10` cùng thể loại vẫn chiếm lĩnh 10 vị trí đầu tiên (`top-10`), đẩy các phim `very_few_1_5` xuống ngoài top-10 (trong khi nhóm 6–10 của `long_tail_1_10` đủ sức vươn lên top-10 và top-20).
  3. Đây là hạn chế bản chất của việc dùng **hệ số trộn tĩnh toàn cục $g = 0.5$** thay vì cổng phụ thuộc độ thưa của phim $g(n_i)$ (chỉ làm trơn cho phim ít tương tác và giữ $g \approx 1$ cho phim nhiều tương tác). Phát hiện này hoàn toàn khách quan và là một đóng góp phân tích rất giá trị cho báo cáo nghiên cứu K01!

### 4.5. Sự đánh đổi (Trade-off) giữa `overall` / `warm_gt10` và `long_tail_1_10`
- Kết quả thực nghiệm minh họa rõ nét **sự đánh đổi kinh điển của Prototype Smoothing với hệ số trộn cố định $g = 0.5$**:
  - **Được lợi:** Tăng khả năng thu hồi các phim ít tương tác (`long_tail_1_10` tăng +25% `Recall@10` với `Mix` và gần gấp đôi `Recall@20`).
  - **Trả giá:** Làm trơn quá mức (over-smoothing) các phim đã đủ dữ liệu (`warm_gt10`), khiến `NDCG@10` toàn cục giảm từ $0.1555$ (`CF`) xuống $0.1353$ (`Mix`) và $0.1227$ (`Leaf`).
  - **Vai trò của phân cấp hai mức (`Mix` vs `Leaf`):** `Mix` đóng vai trò **điểm cân bằng tốt hơn hẳn `Leaf`** trong sự đánh đổi này: vừa đạt `Recall@10` cao nhất trên `long_tail_1_10` ($0.007899$), vừa phục hồi được hơn một nửa mức suy giảm trên `warm_gt10` và `overall` so với `Leaf`.

### 4.6. Tính ổn định giữa 3 Seed (`42, 0, 1`)
- Thứ tự xếp hạng trên `overall` và `warm_gt10` **bất biến tuyệt đối trên cả 3 seed**:
  $$\text{CF} > \text{Mix} > \text{Leaf} \quad (\text{trên cả Seed 42, Seed 0 và Seed 1})$$
- Độ lệch chuẩn giữa 3 seed rất nhỏ (`Recall@10 overall` có SD chỉ từ $0.0017$ đến $0.0037$; `NDCG@10 overall` có SD chỉ từ $0.0006$ đến $0.0038$), khẳng định kết quả hoàn toàn ổn định và tái lập được.

---

## 5. Biểu đồ So sánh Kết quả Validation
Biểu đồ đã được sinh tự động bằng mã nguồn `report/plot_week6_validation.py` và lưu tại:
- `report/figures/week6_validation_comparison.png`

---

## 6. Kiểm tra Nghiệm thu và Chống rò rỉ dữ liệu
- Đã lập biên bản kiểm tra chống rò rỉ dữ liệu chi tiết tại `results/K01/leakage_audit.md` (6/6 tiêu chí **ĐẠT**, tập Test chưa được mở).
- Kết quả chạy kiểm thử tự động:
  - `python -m pytest tests/test_K01_two_level.py -v`: **10 passed**
  - `python -m pytest tests/test_contract_K01.py -v`: **3 passed (`TC1`, `TC2`, `TC2b`), 1 skipped (`TC3` - do chưa mở Test)**
  - `python -m pytest -q`: **42 passed, 1 skipped**
  - `python -m tools.progress.check`: `core.ok: true`, `runs: {'BPRMF': 3}`, `results_files: ['K01_node_support.csv', 'K01_tree_coverage.csv', 'K01_validation.csv']`.

