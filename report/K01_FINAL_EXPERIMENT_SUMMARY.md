# BÁO CÁO TỔNG HỢP KẾT QUẢ THỰC NGHIỆM CUỐI KỲ – ĐỀ TÀI K01 (MOVIELENS 100K & MOVIELENS 1M)

- **Đề tài:** K01 – So sánh prototype ở cấp phân loại rộng và hẹp
- **Sinh viên thực hiện:** Nguyễn Minh Thái (MSSV: 12423031 – Phương án 1 sinh viên)
- **Tài liệu bảng số liệu đi kèm:** [`report/K01_FINAL_COMPARISON_TABLES.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/K01_FINAL_COMPARISON_TABLES.md)
- **Ngày tổng hợp:** 28/11/2026

---

## 1. Tổng quan Thiết lập Thực nghiệm và Nguồn Dữ liệu Truy xuất

Toàn bộ thực nghiệm của đề tài K01 được thực hiện dưới một giao thức thống nhất trên hai bộ dữ liệu có quy mô chênh lệch gấp 10 lần (**MovieLens 100K** – bộ dữ liệu chính thức bắt buộc, và **MovieLens 1M** – bộ dữ liệu mở rộng kiểm chứng tính tổng quát):

1. **Giao thức dữ liệu G1 (Giao thức B TaxPro-CL):**
   - Lọc tương tác dương `rating >= 4`, khử trùng cặp `(user, item)` giữ bản ghi muộn nhất, lọc 5-core lặp, chia theo tỷ lệ 70% Train / 10% Validation / 20% Test theo từng user với `seed = 42`.
   - **MovieLens 100K (`ml-100k`):** `938` users, `1,008` catalog items; `38,067` Train / `5,448` Validation / `10,898` Test.
   - **MovieLens 1M (`ml-1m`):** `6,034` users, `3,124` catalog items; `401,932` Train / `57,459` Validation / `114,980` Test.
2. **Mô hình nền và Vector đóng băng:**
   - Mô hình nền `BPRMF` (`embedding_size = 32`, `learn_rate = 0.001`, `reg_lambda = 0.0001`, `batch_size = 1024`, chọn checkpoint tốt nhất theo `NDCG@10` trên Validation `overall` với dừng sớm sau 10 lần kiểm tra / 100 epochs không cải thiện).
   - Ba seed thực nghiệm độc lập: `seeds = [42, 0, 1]`; hoán vị phá hòa cố định: `tiebreak_seed = 12345`.
3. **Cây phân loại hai cấp và Ba phương pháp so sánh (Phương án A):**
   - Cây quy ước [`metadata/convention_tree.json`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/metadata/convention_tree.json): ánh xạ 18 nhãn thể loại lá (`leaf_nodes = 18`) lên 5 nhóm thể loại cha (`parent_nodes = 5`), không dùng gốc duy nhất (`root_used = 0`).
   - Ma trận `parent_membership()` khử trùng lặp cho các phim có $\ge 2$ nhãn lá cùng thuộc một nhóm cha (**318 phim** trên ML-100K và **771 phim** trên ML-1M) để mỗi phim đóng góp tối đa 1 lần vào mỗi node cha.
   - Ba phương pháp trong cấu hình đã khóa (`methods = ["CF", "leaf", "mix"]`, `mix_g = 0.5`):
     - **`CF` ($g = 1.0$):** Sử dụng trực tiếp vector nhúng đóng băng $\mathbf{e}_i^{\text{CF}}$ từ BPR-MF.
     - **`leaf` ($g = 0.5$):** Trộn $0.5 \cdot \mathbf{e}_i^{\text{CF}} + 0.5 \cdot \hat{\mathbf{v}}_i^{\text{leaf}}$, với $\hat{\mathbf{v}}_i^{\text{leaf}}$ là vector gộp đều các prototype cấp lá hợp lệ của phim $i$ đã cân thang về trung vị chuẩn tập Train (`scale_like_items`).
     - **`mix` ($g = 0.5$):** Trộn $0.5 \cdot \mathbf{e}_i^{\text{CF}} + 0.5 \cdot \hat{\mathbf{v}}_i^{\text{mix}}$, với $\hat{\mathbf{v}}_i^{\text{mix}}$ là vector cân thang G2 của tổ hợp $0.5 \cdot \mathbf{v}_i^{\text{pooled, leaf}} + 0.5 \cdot \mathbf{v}_i^{\text{pooled, parent}}$ (trong đó tâm cấp cha được tính trực tiếp từ tập phim con phân biệt của cha).

---

## 2. Phân tích Chuyên sâu Kết quả Thực nghiệm theo 9 Khía cạnh

### 2.1. Tổng hợp Mean ± Sample SD (`ddof=1`) và So sánh 4 Thước đo (`Recall@10`, `NDCG@10`, `Recall@20`, `NDCG@20`)

Bảng tóm tắt kết quả trên tập **Test** chính thức của hai bộ dữ liệu (chi tiết đầy đủ cả Validation và Test xem tại **Bảng 4 & Bảng 5** trong [`report/K01_FINAL_COMPARISON_TABLES.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/K01_FINAL_COMPARISON_TABLES.md)):

| Bộ dữ liệu (Tập Test) | Nhóm (`group`) | Phương pháp | Recall@10 (Mean ± SD) | NDCG@10 (Mean ± SD) | Recall@20 (Mean ± SD) | NDCG@20 (Mean ± SD) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **MovieLens 100K**<br>*(938 users, 10,898 đích)* | **`overall`** | **CF**<br>**leaf**<br>**mix** | **0.222433 ± 0.008536**<br>0.163923 ± 0.003897<br>0.184958 ± 0.003071 | **0.266627 ± 0.009751**<br>0.201958 ± 0.003491<br>0.224954 ± 0.007126 | **0.334377 ± 0.005103**<br>0.251421 ± 0.005043<br>0.279472 ± 0.002355 | **0.288119 ± 0.007842**<br>0.218999 ± 0.003227<br>0.243038 ± 0.005787 |
| **MovieLens 100K**<br>*(143 users, 205 đích)* | **`very_few_1_5`** | **CF**<br>**leaf**<br>**mix** | 0.000000 ± 0.000000<br>**0.003108 ± 0.005383**<br>**0.003108 ± 0.005383** | 0.000000 ± 0.000000<br>**0.001160 ± 0.002009**<br>**0.001160 ± 0.002009** | 0.000000 ± 0.000000<br>**0.008936 ± 0.010049**<br>0.004274 ± 0.007402 | 0.000000 ± 0.000000<br>**0.002605 ± 0.003233**<br>0.001546 ± 0.002677 |
| **MovieLens 100K**<br>*(337 users, 628 đích)* | **`long_tail_1_10`** | **CF**<br>**leaf**<br>**mix** | 0.002473 ± 0.001713<br>**0.003636 ± 0.001158**<br>0.003087 ± 0.003148 | **0.001450 ± 0.001107**<br>0.001409 ± 0.000887<br>0.001251 ± 0.001487 | 0.003956 ± 0.003089<br>**0.010022 ± 0.008701**<br>0.009362 ± 0.007948 | 0.001821 ± 0.001428<br>**0.003257 ± 0.003051**<br>0.003035 ± 0.002886 |
| **MovieLens 100K**<br>*(936 users, 10,270 đích)* | **`warm_gt10`** | **CF**<br>**leaf**<br>**mix** | **0.233312 ± 0.009582**<br>0.172495 ± 0.004856<br>0.194664 ± 0.002936 | **0.270867 ± 0.009984**<br>0.205345 ± 0.003695<br>0.228707 ± 0.007273 | **0.351566 ± 0.005245**<br>0.264772 ± 0.005269<br>0.294716 ± 0.002584 | **0.295014 ± 0.008003**<br>0.224396 ± 0.003290<br>0.249062 ± 0.005968 |
| **MovieLens 1M**<br>*(6,034 users, 114,980 đích)* | **`overall`** | **CF**<br>**leaf**<br>**mix** | **0.151459 ± 0.002374**<br>0.107561 ± 0.002666<br>0.111252 ± 0.002441 | **0.264689 ± 0.003342**<br>0.191285 ± 0.005440<br>0.197635 ± 0.005526 | **0.235238 ± 0.004049**<br>0.170672 ± 0.004593<br>0.176061 ± 0.003906 | **0.266432 ± 0.002314**<br>0.192256 ± 0.005355<br>0.198740 ± 0.005108 |
| **MovieLens 1M**<br>*(304 users, 389 đích)* | **`very_few_1_5`** | **CF**<br>**leaf**<br>**mix** | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 |
| **MovieLens 1M**<br>*(756 users, 1,190 đích)* | **`long_tail_1_10`** | **CF**<br>**leaf**<br>**mix** | 0.001029 ± 0.000918<br>**0.002587 ± 0.000795**<br>0.001852 ± 0.000578 | 0.000616 ± 0.000541<br>**0.001277 ± 0.000447**<br>0.001041 ± 0.000464 | 0.001734 ± 0.000501<br>**0.004720 ± 0.001155**<br>0.003233 ± 0.001338 | 0.000835 ± 0.000446<br>**0.001888 ± 0.000503**<br>0.001442 ± 0.000532 |
| **MovieLens 1M**<br>*(6,031 users, 113,790 đích)* | **`warm_gt10`** | **CF**<br>**leaf**<br>**mix** | **0.152524 ± 0.002367**<br>0.108384 ± 0.002689<br>0.112095 ± 0.002442 | **0.265086 ± 0.003329**<br>0.191577 ± 0.005437<br>0.197933 ± 0.005507 | **0.236890 ± 0.004028**<br>0.171912 ± 0.004648<br>0.177368 ± 0.003948 | **0.267101 ± 0.002312**<br>0.192749 ± 0.005361<br>0.199256 ± 0.005101 |

- **Sự đồng thuận giữa `@10` và `@20`:** Trên `overall` và `warm_gt10` của cả hai dataset, mọi quy luật thứ hạng ở `@10` (`Recall@10`, `NDCG@10`) đều giữ nguyên ở `@20` (`Recall@20`, `NDCG@20`). Trên nhóm `long_tail_1_10`, việc mở rộng danh sách gợi ý từ top-10 sang top-20 giúp làm rõ hơn ưu thế của hai phương pháp prototype (`leaf` và `mix`) so với `CF` trên cả `Recall@20` lẫn `NDCG@20`.

### 2.2. So sánh giữa Validation và Test trên cả hai Dataset
1. **Tính nhất quán tuyệt đối giữa Validation và Test:**
   - Trên cả ML-100K và ML-1M, các quy luật quan sát được trên tập Validation đều được bảo toàn khi mở tập Test:
     - Trên `overall` và `warm_gt10`: Thứ tự `CF > mix > leaf` giữ nguyên 100% từ Validation sang Test.
     - Trên `long_tail_1_10`: Cả `leaf` và `mix` đều vượt `CF` về `Recall@10`, `Recall@20` và `NDCG@20` trên cả Validation và Test của hai bộ dữ liệu.
2. **Giải thích sự chênh lệch trị số tuyệt đối giữa Validation và Test:**
   - Trên cả ML-100K và ML-1M, trị số tuyệt đối của `NDCG@10` và `Recall@10` (`overall`) trên tập Test cao hơn tập Validation (ví dụ `NDCG@10` của `CF` trên ML-100K tăng từ `0.1555` ở Validation lên `0.2666` ở Test; trên ML-1M tăng từ `0.1451` ở Validation lên `0.2647` ở Test).
   - Đây là hệ quả trực tiếp của giao thức chia dữ liệu 70/10/20 (số lượng phim đích của mỗi user trong tập Test lớn gấp đôi tập Validation) và quy tắc đánh giá G1 (khi xếp hạng Test, cả tương tác dương của Train và Validation đều được loại khỏi tập ứng viên).

### 2.3. Phân tích riêng theo 4 Nhóm hỗ trợ (`Overall`, `Warm`, `Long-tail`, `Very-few`)
1. **Nhóm `warm_gt10` ($c_i > 10$) và `overall`:**
   - Trên ML-100K, `warm_gt10` chiếm **68.15%** số phim danh mục nhưng chiếm tới **94.35%** tương tác đích Validation và **94.24%** tương tác đích Test.
   - Trên ML-1M, sự tập trung vào nhóm phổ biến còn mạnh hơn: `warm_gt10` chiếm **81.69%** số phim danh mục và chiếm tới **98.94%** tương tác đích Validation, **98.96%** tương tác đích Test.
   - Vì `warm_gt10` chiếm từ 94.2% đến 99.0% tổng số tương tác đích, chỉ số `overall` gần như phản ánh trực tiếp kết quả trên nhóm `warm_gt10`. Trên nhóm này, `CF` đạt điểm cao nhất vì các phim đã có hơn 10 lượt tương tác train (thậm chí hàng trăm lượt trên ML-1M) nên vector cá thể $\mathbf{e}_i^{\text{CF}}$ đã được ước lượng tốt.
2. **Nhóm `long_tail_1_10` ($1 \le c_i \le 10$):**
   - Đây là nhóm mục tiêu chính của việc bổ sung thông tin phân cấp thể loại. Trên cả 4 tập đánh giá (Val 100K, Test 100K, Val 1M, Test 1M), `CF` đạt kết quả rất thấp (hoặc bằng `0.0000` ở `@10` trên Val 1M).
   - Cả `leaf` và `mix` đều cải thiện mạnh khả năng thu hồi các phim `long_tail_1_10` so với `CF`:
     - Trên **Test ML-100K** (`628` đích): `Recall@10` tăng **+47.05%** (`leaf`) và **+24.83%** (`mix`); `Recall@20` tăng **+153.29%** (`leaf`) và **+136.63%** (`mix`); `NDCG@20` tăng **+78.88%** (`leaf`) và **+66.69%** (`mix`).
     - Trên **Test ML-1M** (`1,190` đích): `Recall@10` tăng **+151.43%** (`leaf`) và **+80.00%** (`mix`); `NDCG@10` tăng **+107.31%** (`leaf`) và **+68.96%** (`mix`); `Recall@20` tăng **+172.15%** (`leaf`) và **+86.44%** (`mix`); `NDCG@20` tăng **+126.04%** (`leaf`) và **+72.60%** (`mix`).
3. **Nhóm `very_few_1_5` ($1 \le c_i \le 5$):**
   - Trên **Test ML-100K** (`205` đích): `CF` hoàn toàn bằng `0.0000` ở mọi chỉ số, trong khi cả `leaf` và `mix` đều đạt điểm dương (`Recall@10 = 0.003108`, `NDCG@10 = 0.001160`; ở `@20`, `leaf` đạt `Recall@20 = 0.008936` và `mix` đạt `0.004274`).
   - Trên **Validation ML-100K** (`112` đích) và **Validation / Test ML-1M** (`195` / `389` đích): ở `@10`, cả 3 phương pháp đều đạt `0.0000`. Khi số lượng phim `warm_gt10` trong danh mục quá lớn (2,552 phim trên ML-1M), việc cộng cùng một tỷ lệ $1 - g = 0.5$ cho cả phim phổ biến lẫn phim cực hiếm chưa đủ để 187 phim `very_few_1_5` vượt qua hàng nghìn phim phổ biến để lọt vào top-20.

### 2.4. So sánh trực tiếp `Mix` với `Leaf`
1. **Trên `overall` và `warm_gt10` (Ưu thế tuyệt đối và nhất quán của `Mix` so với `Leaf`):**
   - Xét trên toàn bộ **12 lần chạy độc lập** (`2 datasets × 2 splits [Val, Test] × 3 seeds [42, 0, 1]`), **`mix` vượt `leaf` trong cả 12/12 lần chạy** ở tất cả 4 thước đo `Recall@10`, `NDCG@10`, `Recall@20`, `NDCG@20`:
     - **ML-100K Validation (`overall`):** `Mix` vượt `Leaf` **+11.25% `Recall@10`**, **+10.25% `NDCG@10`**, **+8.94% `Recall@20`**, **+8.93% `NDCG@20`**.
     - **ML-100K Test (`overall`):** `Mix` vượt `Leaf` **+12.83% `Recall@10`**, **+11.39% `NDCG@10`**, **+11.16% `Recall@20`**, **+10.98% `NDCG@20`**.
     - **ML-1M Validation (`overall`):** `Mix` vượt `Leaf` **+2.64% `Recall@10`**, **+2.95% `NDCG@10`**, **+1.59% `Recall@20`**, **+2.45% `NDCG@20`**.
     - **ML-1M Test (`overall`):** `Mix` vượt `Leaf` **+3.43% `Recall@10`**, **+3.32% `NDCG@10`**, **+3.16% `Recall@20`**, **+3.37% `NDCG@20`**.
2. **Trên nhóm `long_tail_1_10`:**
   - Trên **Validation ML-100K**, `mix` nhỉnh hơn `leaf` ở `@10` (+11.11% `Recall@10`, +10.18% `NDCG@10`) và xấp xỉ `leaf` ở `@20` (-2.04% `Recall@20`).
   - Trên **Test ML-100K** và đặc biệt trên **Test ML-1M**, `leaf` đạt điểm trung bình cao hơn `mix` trên riêng nhóm `long_tail_1_10` (trên Test ML-100K: `Recall@10` của `leaf` là `0.003636` so với `0.003087` của `mix`; trên Test ML-1M: `Recall@10` của `leaf` là `0.002587` so với `0.001852` của `mix`), dù cả hai đều cao hơn hẳn `CF`.

### 2.5. Phân tích sự đánh đổi (Trade-off) giữa Hiệu quả Toàn cục và Hiệu quả Long-tail
Thực nghiệm trên cả hai bộ dữ liệu bộc lộ rõ **hai tầng đánh đổi (two-level trade-off)** khi sử dụng hệ số trộn tĩnh toàn cục $g = 0.5$:
1. **Đánh đổi giữa `CF` ($g=1.0$) và các phương pháp Prototype ($g=0.5$):**
   - Trộn cứng $g = 0.5$ giúp cải thiện mạnh nhóm phim ít tương tác (`long_tail_1_10` tăng từ +24.8% đến +172.2% về Recall trên Test), nhưng gây suy giảm trên nhóm phim phổ biến `warm_gt10` (giảm từ -16.6% đến -28.9% `Recall@10` trên Test) do hiện tượng làm trơn quá mức (over-smoothing) vector cá thể của các phim đã đủ dữ liệu.
2. **Đánh đổi giữa cấp độ Hẹp (`Leaf`) và Kết hợp hai cấp (`Mix`):**
   - Prototype cấp hẹp (`leaf`) giữ đặc trưng thể loại cụ thể hơn nên có lợi thế nhẹ khi kéo các phim ngách (`long_tail_1_10`) vào danh sách gợi ý (đặc biệt trên ML-1M), nhưng lại gây suy giảm toàn cục nặng nhất trên `warm_gt10` và `overall`.
   - Prototype kết hợp hai cấp (`mix`) đóng vai trò **điểm cân bằng tốt hơn trên toàn hệ thống**: vừa duy trì mức cải thiện lớn trên `long_tail_1_10` so với `CF` (+24.8% đến +136.6% trên Test ML-100K; +69.0% đến +86.4% trên Test ML-1M), vừa giảm thiểu đáng kể mức hao hụt trên `warm_gt10` và `overall` so với `leaf` (+12.83% `Recall@10` trên Test ML-100K và +3.43% `Recall@10` trên Test ML-1M).

### 2.6. Đánh giá tính ổn định qua ba Seeds (`42, 0, 1`)
- Trên `overall` và `warm_gt10`, độ lệch chuẩn mẫu (`ddof=1`) qua 3 seed rất nhỏ so với giá trị trung bình (hệ số biến thiên $\text{CV} = \text{SD}/\text{Mean}$ chỉ từ `0.3%` đến `3.8%`), và thứ tự xếp hạng `CF > Mix > Leaf` **bất biến trên cả 3/3 seeds ở mọi tập dữ liệu** (xem **Bảng 7** trong `report/K01_FINAL_COMPARISON_TABLES.md`).
- Trên nhóm `long_tail_1_10` và `very_few_1_5`, do số lượng tương tác đích nhỏ hơn và giá trị chỉ số tuyệt đối thấp ($10^{-3}$ đến $10^{-2}$), độ lệch chuẩn tương đối giữa các seed cao hơn. Tuy nhiên, trên tập Test của cả ML-100K và ML-1M, `leaf` vượt `CF` ở `Recall@10` và `Recall@20` trên cả **3/3 seeds**, và `mix` vượt `CF` trên **2/3 đến 3/3 seeds**.
- *(Lưu ý phương pháp luận: Với quy mô mẫu $N = 3$ seeds theo chuẩn giao thức lõi 1.4 của Project 3, báo cáo đánh giá độ ổn định thông qua Mean ± Sample SD và sự đồng thuận chiều hướng 3/3 seeds, không sử dụng các kiểm định giả thuyết thống kê tham số đòi hỏi cỡ mẫu lớn).*

---

## 3. Trả lời Trực tiếp 6 Câu hỏi Nghiên cứu

1. **Câu hỏi 1: Prototype cấp lá (`leaf`) có cải thiện kết quả so với `CF` không?**
   - **Trả lời:** Phụ thuộc rõ rệt vào nhóm tần suất tương tác của phim:
     - **Trên nhóm phim ít tương tác (`long_tail_1_10` và `very_few_1_5`):** **CÓ.** `leaf` cải thiện mạnh so với `CF` (trên Test ML-100K: tăng **+47.05% `Recall@10`** và **+153.29% `Recall@20`** ở `long_tail_1_10`, đồng thời vượt mức `0.0` của `CF` ở `very_few_1_5`; trên Test ML-1M: tăng **+151.43% `Recall@10`**, **+107.31% `NDCG@10`**, **+172.15% `Recall@20`**, **+126.04% `NDCG@20`** ở `long_tail_1_10`).
     - **Trên nhóm phim phổ biến (`warm_gt10`) và toàn tập (`overall`):** **KHÔNG** (khi dùng hệ số trộn cố định $g = 0.5$ cho mọi phim). Do `warm_gt10` chiếm 94.24%–98.96% tương tác đích, việc trộn cứng 50% với tâm thể loại làm giảm `Recall@10` toàn cục của `leaf` xuống `-26.30%` (Test ML-100K) và `-28.98%` (Test ML-1M) so với `CF`.

2. **Câu hỏi 2: Prototype kết hợp hai cấp (`mix`) có tốt hơn prototype cấp lá (`leaf`) không?**
   - **Trả lời:** **CÓ trên quy mô toàn cục (`overall`) và trên nhóm phim phổ biến (`warm_gt10`) một cách nhất quán tuyệt đối (12/12 lần chạy trên cả Validation và Test của cả hai bộ dữ liệu).** Cụ thể trên tập Test, `mix` vượt `leaf` ở cả 4 chỉ số: trên ML-100K tăng **+12.83% `Recall@10`** và **+11.39% `NDCG@10`**; trên ML-1M tăng **+3.43% `Recall@10`** và **+3.32% `NDCG@10`**. Riêng trên nhóm phim thưa (`long_tail_1_10`), cả hai đều vượt xa `CF`, trong đó `mix` dẫn đầu `Recall@10` trên Validation ML-100K (+11.11% so với `leaf`), còn `leaf` nhỉnh hơn `mix` trên Test ML-100K và Test ML-1M.

3. **Câu hỏi 3: Hiệu quả của hai phương pháp có thay đổi giữa ML-100K và ML-1M không?**
   - **Trả lời:**
     - **Điểm bất biến (không thay đổi):** Quy luật thứ hạng toàn cục `CF > Mix > Leaf` trên `overall` và `warm_gt10`, cũng như quy luật cả `Leaf` và `Mix` đều vượt xa `CF` trên nhóm `long_tail_1_10`, được giữ nguyên hoàn toàn trên cả ML-100K và ML-1M.
     - **Điểm thay đổi về biên độ:** Biên độ cải thiện của `Mix` so với `Leaf` trên `overall` thu hẹp từ **+12.83% `Recall@10`** (Test ML-100K) xuống **+3.43% `Recall@10`** (Test ML-1M); đồng thời trên nhóm `long_tail_1_10` của Test ML-1M, mức tăng của `Leaf` so với `CF` (+151.43% `Recall@10`) lớn hơn mức tăng của `Mix` so với `CF` (+80.00% `Recall@10`).

4. **Câu hỏi 4: Phương pháp nào phù hợp hơn với phim phổ biến (`warm_gt10`)?**
   - **Trả lời:** Mô hình lọc cộng tác gốc **`CF` ($g = 1.0$)** phù hợp nhất với các phim phổ biến (`warm_gt10`) vì các phim này đã có đủ dữ liệu tương tác để học vector cá nhân hóa chính xác. Trong trường hợp bắt buộc sử dụng biểu diễn có trộn prototype ($g = 0.5$), **`mix` phù hợp hơn hẳn `leaf`** vì giảm thiểu được hiện tượng làm trơn quá mức.

5. **Câu hỏi 5: Phương pháp nào phù hợp hơn với phim ít tương tác (`long_tail_1_10` và `very_few_1_5`)?**
   - **Trả lời:** Hai phương pháp có sử dụng prototype thể loại (**`leaf` và `mix`**) phù hợp hơn vượt trội so với `CF`. Cụ thể, khi danh mục nhỏ và nhiều nhãn lá thưa như ML-100K (4 lá có `< 20` phim), `mix` và `leaf` cho hiệu quả tương đương trên nhóm thưa (Validation `mix` dẫn đầu `Recall@10`, Test `leaf` nhỉnh nhẹ). Khi danh mục lớn và các nhãn lá đã có đủ số lượng phim hỗ trợ như ML-1M ($\ge 39$ phim/lá), **`leaf`** cho mức tăng thu hồi cao nhất trên riêng nhóm `long_tail_1_10`.

6. **Câu hỏi 6: Có tồn tại sự đánh đổi giữa hiệu quả toàn cục và Long-tail không?**
   - **Trả lời:** **CÓ, tồn tại rất rõ ràng dưới cơ chế trộn tĩnh toàn cục $g = 0.5$.** Bổ sung 50% vector prototype giúp kéo các phim `long_tail_1_10` vào danh sách gợi ý top-10 và top-20, nhưng làm suy giảm độ phân biệt giữa các phim phổ biến `warm_gt10` (vốn chiếm 94.24%–98.96% tương tác đích), từ đó làm giảm chỉ số `overall`. Trong sự đánh đổi này, **`mix` đạt trạng thái cân bằng toàn cục tốt hơn `leaf`**.

---

## 4. Phân định rõ Kết quả Thực nghiệm, Giả thuyết Giải thích và Hạn chế Nghiên cứu

Để đảm bảo tính chuẩn mực khoa học, bảng dưới đây tách biệt rạch ròi giữa các **sự kiện thực nghiệm (Empirical Facts)** được trích xuất trực tiếp từ CSV, các **giả thuyết giải thích (Explanatory Hypotheses)** và các **hạn chế / điều kiện biên (Methodological Limitations)**:

| Chủ đề phân tích | 1. Kết quả Thực nghiệm Đã Chứng minh (Observed Facts) | 2. Giả thuyết Giải thích Cơ chế (Explanatory Hypotheses) | 3. Giới hạn Bằng chứng & Lưu ý Phương pháp luận |
| :--- | :--- | :--- | :--- |
| **Vai trò của kết hợp hai cấp (`Mix` vs `Leaf`)** | Trên cả 12/12 lần chạy (Val & Test của ML-100K và ML-1M, 3 seeds), `Mix` luôn có `Recall@10`, `NDCG@10`, `Recall@20`, `NDCG@20` cao hơn `Leaf` trên `overall` và `warm_gt10` (+12.83% `R@10` trên Test 100K; +3.43% `R@10` trên Test 1M). | Tâm cấp cha có kích thước mẫu hỗ trợ lớn hơn cấp lá từ `1.16×` đến `26.31×` (Bảng 3) và đã khử trùng lặp các phim đa lá cùng cha (`318` phim ở 100K, `771` phim ở 1M). Khi lấy trung bình `0.5 * leaf + 0.5 * parent`, vector taxonomy giảm bớt phương sai cục bộ của các lá nhỏ và ổn định hơn cho các phim đa thể loại. | Cấu hình chính thức (Phương án A: 1 sinh viên) không chạy nhánh `parent` độc lập trên bảng kết quả. Do đó, **chỉ kết luận `Mix > Leaf`**, không kết luận `Parent` đứng độc lập tốt hơn hay kém hơn `Leaf`. |
| **Hiệu quả trên nhóm phim thưa (`Long-tail` & `Very-few`)** | Trên `long_tail_1_10`, cả `Leaf` và `Mix` đều vượt `CF` về `Recall@10`, `Recall@20`, `NDCG@20` ở cả hai bộ dữ liệu (trên Test 100K tăng +136.6% đến +153.3% `R@20`; trên Test 1M tăng +80.0% đến +151.4% `R@10` và +86.4% đến +172.2% `R@20`). | Phim có $1 \le c_i \le 10$ xuất hiện trong quá ít cặp huấn luyện BPR nên vector $\mathbf{e}_i^{\text{CF}}$ có chuẩn nhỏ và hướng nhiều nhiễu. Việc cộng thêm $0.5 \cdot \hat{\mathbf{v}}_i^{\text{tax}}$ (được cân thang bằng trung vị chuẩn phim train $m$) giúp bù đắp tín hiệu sở thích theo thể loại. | Ở nhóm cực hiếm `very_few_1_5` trên ML-1M (`389` đích), cả 3 phương pháp đều đạt `0.0000` ở top-20, cho thấy mức trộn đồng đều $g=0.5$ chưa đủ để phim 1–5 tương tác vượt qua 2,552 phim `warm_gt10`. |
| **Sự thu hẹp khoảng cách `Mix - Leaf` từ ML-100K sang ML-1M** | Khoảng cách cải thiện `Recall@10` (`overall`) của `Mix` so với `Leaf` là +12.83% trên Test ML-100K và +3.43% trên Test ML-1M; trên `long_tail_1_10` của Test ML-1M, `Leaf` (+151.43%) tăng mạnh hơn `Mix` (+80.00%). | **Giả thuyết về kích thước mẫu hỗ trợ lá:** Trên ML-100K có 4 nhãn lá rất nhỏ (`13–19` phim), trong khi trên ML-1M mọi nhãn lá đều có từ `39` đến `1,237` phim (tăng gấp `1.92×`–`5.00×`, Bảng 3). Khi các nhãn lá đã đủ mẫu để ước lượng tâm ổn định, nhu cầu làm trơn thêm bởi cấp cha giảm xuống, và tính đặc thù của tâm lá phát huy rõ hơn trên phim long-tail. | **Không khẳng định quan hệ nhân quả đơn lẻ:** ML-100K và ML-1M khác nhau đồng thời về số lượng user (`938` vs `6,034`), số phim (`1,008` vs `3,124`), tỷ trọng `warm_gt10` (`94.24%` vs `98.96%`) và phân bố tương tác, nên chưa có thí nghiệm cô lập riêng yếu tố kích thước mẫu lá (ví dụ sub-sampling có kiểm soát trên cùng một tập đích). |
| **Sự suy giảm trên `warm_gt10` và `overall` so với `CF`** | Trên cả hai bộ dữ liệu, `CF` ($g=1.0$) luôn đạt điểm cao hơn `Mix` và `Leaf` ($g=0.5$) trên `warm_gt10` và `overall`. | **Giả thuyết Over-smoothing do $g = 0.5$ cố định:** Các phim `warm_gt10` đã có biểu diễn cá thể chính xác. Việc áp cùng trọng số $g = 0.5$ cho cả phim phổ biến làm kéo các phim cùng thể loại lại gần nhau, làm mờ sự khác biệt cá thể giữa các phim ăn khách. | Hệ số $g = 0.5$ được giữ cố định theo quy약 giao thức G2 của đề tài K01 (không tinh chỉnh $g$). Việc dùng cổng phụ thuộc tần suất $g(c_i)$ là hướng phát triển tiếp theo, chưa phải thực nghiệm đã chạy trong K01. |

---

## 5. Tổng hợp các Hạn chế của Nghiên cứu và Kết luận Cuối cùng

### 5.1. Các hạn chế của nghiên cứu (Limitations)
1. **Hạn chế của hệ số trộn tĩnh toàn cục ($g = 0.5$):** Áp dụng cùng một mức trộn 50%–50% cho mọi bộ phim bất kể số lượt tương tác train ($c_i$) dẫn đến sự đánh đổi gay gắt: giúp ích cho `long_tail_1_10` nhưng gây làm trơn quá mức (over-smoothing) cho `warm_gt10` (nhóm chiếm 94.2%–99.0% tổng số tương tác đích).
2. **Hạn chế về phạm vi phương pháp của Phương án 1 sinh viên:** Thực nghiệm chính thức khóa ở 3 phương pháp `["CF", "leaf", "mix"]`, chưa tách riêng cột đánh giá thực nghiệm độc lập cho biến thể chỉ dùng cấp cha (`"parent"`).
3. **Tính chất quy ước của cây phân loại 2 cấp (`convention_tree.json`):** Cây 18 lá $\to$ 5 cha là cây phân nhóm quy ước phục vụ nghiên cứu mô phỏng hai cấp độ rộng – hẹp trên MovieLens, không phải cây phân loại chuyên sâu nhiều tầng do chuyên gia điện ảnh chuẩn hóa.
4. **Cơ chế gộp đều nhãn (`uniform_label_weights`):** Một bộ phim mang nhiều nhãn lá (hoặc thuộc nhiều nhóm cha) đang được lấy trung bình cộng với trọng số bằng nhau $1/|\mathcal{C}_i|$, chưa phân biệt thể loại chính (primary genre) và thể loại phụ (secondary genre) của bộ phim đó.

### 5.2. Kết luận chung rút ra cho Báo cáo Tổng kết K01
1. **Về hiệu quả của kết hợp phân cấp hai mức (`Mix` vs `Leaf`):** Khi giữ nguyên mô hình nền BPR-MF và hệ số trộn $g = 0.5$, việc kết hợp prototype cấp lá (hẹp, chi tiết) và cấp cha (rộng, tính trực tiếp từ tập phim con phân biệt đã khử trùng lặp) theo tỷ lệ 0.5–0.5 (`mix`) **luôn cải thiện chất lượng gợi ý toàn cục (`overall`) và nhóm phim phổ biến (`warm_gt10`) so với chỉ dùng prototype cấp lá (`leaf`) trên cả 3/3 seeds ở cả hai bộ dữ liệu MovieLens 100K (+12.83% `Recall@10` Test) và MovieLens 1M (+3.43% `Recall@10` Test)**.
2. **Về vai trò đối với các phim ít tương tác (`Long-tail`):** Cả `leaf` và `mix` đều chứng minh khả năng khắc phục điểm yếu dữ liệu thưa của mô hình nền `CF` trên nhóm `long_tail_1_10` ($1 \le c_i \le 10$), nâng `Recall@20` trên tập Test tăng từ **+136.63% đến +153.29%** (trên ML-100K) và nâng `Recall@10` / `Recall@20` tăng từ **+80.00% đến +172.15%** (trên ML-1M) so với `CF`.
3. **Về định hướng thiết kế hệ gợi ý dùng Prototype phân cấp:** Kết quả thực nghiệm trên cả ML-100K và ML-1M chỉ ra rằng biểu diễn prototype hai cấp (`mix` và `leaf`) chỉ nên được kích hoạt mạnh cho nhóm phim thưa ($c_i \le 10$) và cần giảm dần trọng số prototype ($g(c_i) \to 1$) đối với các phim đã có nhiều tương tác ($c_i > 10$) để vừa thu được mức tăng thu hồi trên Long-tail, vừa bảo toàn độ chính xác cá nhân hóa của `CF` trên nhóm phim Warm.
