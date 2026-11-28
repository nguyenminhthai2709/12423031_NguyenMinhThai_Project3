# BÁO CÁO TIẾN ĐỘ TUẦN 4 & TUẦN 5 – PROJECT 3
**Đề tài:** K01 – So sánh prototype ở cấp phân loại rộng và hẹp  
**Sinh viên thực hiện:** Nguyễn Minh Thái (MSSV: 12423031, SV1)  
**Thời gian thực hiện:** Tuần 4–5 (06/11/2026)  
**Môi trường:** Windows 11, PowerShell, Python 3.13.5, PyTorch 2.13.0+cpu  

---

## 1. Công việc đã thực hiện

1. **Đọc hiểu và đối chiếu giao thức G2:**
   - Kiểm tra chi tiết các hàm lõi trong `utility/utility_function/prototype.py` (`label_prototypes`, `uniform_label_weights`, `pool_items`, `scale_like_items`, `mix`) và các điều kiện trong `tests/test_contract_K01.py`.
2. **Triển khai hoàn chỉnh `models/K01_two_level.py`:**
   - Cài đặt hàm phụ trợ `_pooled_level(item_vectors, binary_labels, train_counts)` và hàm chính `two_level_vectors(item_vectors, item_labels, membership, train_counts, level)` hỗ trợ đầy đủ 3 mức phân cấp:
     - `level = "leaf"`: Prototype cấp lá (18 thể loại MovieLens).
     - `level = "parent"`: Prototype cấp cha (5 nút cha quy ước, tính trực tiếp từ tập phim con phân biệt).
     - `level = "mix"`: Kết hợp hai cấp theo công thức $0.5 \cdot \mathbf{v}_{\text{leaf}}^{\text{pooled}} + 0.5 \cdot \mathbf{v}_{\text{parent}}^{\text{pooled}}$ trước khi cân thang G2 đúng 1 lần bằng `scale_like_items`.
3. **Xây dựng bộ kiểm thử đơn vị `tests/test_K01_two_level.py`:**
   - Viết 10 bài unit test kiểm tra toàn diện các yêu cầu toán học, tính tay, biên dữ liệu (`support = 0`, thiếu metadata, triệt tiêu vector) và kiểm thử thực tế trên vector đóng băng của cả 3 seed BPR-MF (`42, 0, 1`).
4. **Chạy kiểm thử nghiệm thu (`pytest` & `tools.progress.check`):**
   - Toàn bộ 10/10 bài test trong `tests/test_K01_two_level.py` **ĐẠT**.
   - Bài kiểm thử hợp đồng `test_tc2b_two_level_vectors` chuyển từ `CHƯA LÀM` sang **ĐẠT** (3/4 test hợp đồng ĐẠT, chỉ còn `TC3` chờ chạy xuất CSV ở Tuần 6–8).
   - Toàn bộ 47 tệp lõi trong `core_manifest.json` giữ nguyên 100% (`core.ok: true`).

---

## 2. Danh sách File đã sửa và File đã tạo

| File | Thao tác | Mô tả chi tiết |
|---|---|---|
| `models/K01_two_level.py` | **Sửa đổi** | Triển khai `_pooled_level()` và `two_level_vectors()` hỗ trợ `"leaf"`, `"parent"`, `"mix"`. |
| `tests/test_K01_two_level.py` | **Tạo mới** | 10 unit test kiểm tra tính tay và các bất biến của prototype 2 cấp. |
| `report/NHAT_KY.md` | **Cập nhật** | Ghi nhật ký thực hiện Tuần 4–5. |
| `report/BAO_CAO_TUAN_4_5.md` | **Tạo mới** | Báo cáo kỹ thuật và kết quả kiểm thử Tuần 4–5. |

---

## 3. Công thức toán học của Prototype hai cấp (Giao thức G2)

Gọi:
- $\mathbf{E} \in \mathbb{R}^{I \times d}$ là ma trận vector biểu diễn phim đóng băng từ BPR-MF ($\mathbf{e}_i \in \mathbb{R}^d$).
- $n_i \in \mathbb{N}$ là số tương tác dương trong tập train của phim $i$ (`train_counts`), tập phim có tương tác train là $\mathcal{I}_{\text{train}} = \{i \mid n_i > 0\}$.
- $\mathbf{Y}^{(L)} \in \{0, 1\}^{I \times 18}$ là ma trận nhãn lá (`item_labels`).
- $\mathbf{Y}^{(P)} \in \{0, 1\}^{I \times 5}$ là ma trận thuộc nút cha (`membership`), trong đó:
  $$Y_{i, p}^{(P)} = \bigvee_{c \in \text{leaves}(p)} Y_{i, c}^{(L)}$$

### 3.1. Tính Prototype cho mỗi node ở cấp $K \in \{L, P\}$ (`label_prototypes`)
Với mỗi node $k$ ở cấp $K$, tập phim train thuộc node $k$ là $\mathcal{S}_k^{(K)} = \{i \in \mathcal{I}_{\text{train}} \mid Y_{i, k}^{(K)} = 1\}$ với kích thước hỗ trợ $\text{support}_k^{(K)} = |\mathcal{S}_k^{(K)}|$.
$$\mathbf{p}_k^{(K)} = \begin{cases} \dfrac{1}{|\mathcal{S}_k^{(K)}|} \sum_{i \in \mathcal{S}_k^{(K)}} \mathbf{e}_i & \text{nếu } |\mathcal{S}_k^{(K)}| > 0 \\ \mathbf{0} & \text{nếu } |\mathcal{S}_k^{(K)}| = 0 \end{cases}$$

### 3.2. Gộp đều các Prototype hợp lệ của từng phim (`uniform_label_weights` & `pool_items`)
Với mỗi phim $i$, tập các node hợp lệ mà phim $i$ thuộc về ở cấp $K$ là $\mathcal{C}_i^{(K)} = \{k \mid Y_{i, k}^{(K)} = 1 \text{ và } |\mathcal{S}_k^{(K)}| > 0\}$. Vector taxonomy chưa cân thang (`pooled`) của phim $i$ ở cấp $K$:
$$\mathbf{v}_i^{\text{pooled},(K)} = \begin{cases} \dfrac{1}{|\mathcal{C}_i^{(K)}|} \sum_{k \in \mathcal{C}_i^{(K)}} \mathbf{p}_k^{(K)} & \text{nếu } |\mathcal{C}_i^{(K)}| > 0 \\ \mathbf{0} & \text{nếu } |\mathcal{C}_i^{(K)}| = 0 \end{cases}$$

### 3.3. Kết hợp hai cấp ở chế độ `"mix"`
Vector gộp hỗn hợp chưa cân thang là trung bình cộng 0.5–0.5 của vector gộp cấp lá và vector gộp cấp cha:
$$\mathbf{v}_i^{\text{pooled, mix}} = 0.5 \cdot \mathbf{v}_i^{\text{pooled},(L)} + 0.5 \cdot \mathbf{v}_i^{\text{pooled},(P)}$$

### 3.4. Cân thang theo chuẩn trung vị phim train (`scale_like_items`)
Gọi $m = \text{median}(\{\|\mathbf{e}_j\|_2 \mid j \in \mathcal{I}_{\text{train}}\})$ và $\varepsilon = 10^{-8}$. Với vector gộp $\mathbf{v}_i^{\text{pooled}}$ (thuộc `"leaf"`, `"parent"`, hoặc `"mix"`):
- Cờ hợp lệ: $\text{valid}_i = (\|\mathbf{v}_i^{\text{pooled}}\|_2 > \varepsilon)$.
- Vector taxonomy đã cân thang:
  $$\hat{\mathbf{v}}_i = \begin{cases} m \cdot \dfrac{\mathbf{v}_i^{\text{pooled}}}{\|\mathbf{v}_i^{\text{pooled}}\|_2 + \varepsilon} & \text{nếu } \text{valid}_i = \text{True} \\ \mathbf{0} & \text{nếu } \text{valid}_i = \text{False} \end{cases}$$

### 3.5. Bộ trộn cuối cùng với Vector CF gốc (`P.mix` với $g = 0.5$)
$$\mathbf{e}'_i = \begin{cases} g \cdot \mathbf{e}_i + (1 - g) \cdot \hat{\mathbf{v}}_i & \text{nếu } \text{valid}_i = \text{True} \\ \mathbf{e}_i & \text{nếu } \text{valid}_i = \text{False} \end{cases}$$

---

## 4. Ví dụ tính toán bằng tay cụ thể

Xét 4 phim trong không gian $d = 2$ (cùng bộ dữ liệu trong `tests/test_K01_two_level.py`), tất cả đều có $n_i > 0$, với 3 nhãn lá `A`, `B`, `C` ánh xạ vào 2 nút cha `p = {A, B}` và `q = {C}`:
- **Phim 0:** $\mathbf{e}_0 = [3.0, 0.0]$, nhãn lá $\{A, B\} \Rightarrow$ thuộc cha $\{p\}$. (Chuẩn $\|\mathbf{e}_0\|_2 = 3.0$)
- **Phim 1:** $\mathbf{e}_1 = [0.0, 3.0]$, nhãn lá $\{A\} \Rightarrow$ thuộc cha $\{p\}$. (Chuẩn $\|\mathbf{e}_1\|_2 = 3.0$)
- **Phim 2:** $\mathbf{e}_2 = [3.0, 3.0]$, nhãn lá $\{B, C\} \Rightarrow$ thuộc cha $\{p, q\}$. (Chuẩn $\|\mathbf{e}_2\|_2 = \sqrt{18} \approx 4.2426$)
- **Phim 3:** $\mathbf{e}_3 = [1.0, 1.0]$, nhãn lá $\emptyset \Rightarrow$ thuộc cha $\emptyset$ (thiếu metadata). (Chuẩn $\|\mathbf{e}_3\|_2 = \sqrt{2} \approx 1.4142$)

Trung vị độ lớn vector phim train:
$$m = \text{median}(\{1.4142, 3.0, 3.0, 4.2426\}) = 3.0$$

1. **Bước 1 – Tính Prototype Lá và Cha:**
   - $\mathbf{p}_A^{(L)} = \frac{\mathbf{e}_0 + \mathbf{e}_1}{2} = \frac{[3, 0] + [0, 3]}{2} = [1.5, 1.5]$ (`support = 2`)
   - $\mathbf{p}_B^{(L)} = \frac{\mathbf{e}_0 + \mathbf{e}_2}{2} = \frac{[3, 0] + [3, 3]}{2} = [3.0, 1.5]$ (`support = 2`)
   - $\mathbf{p}_C^{(L)} = \mathbf{e}_2 = [3.0, 3.0]$ (`support = 1`)
   - $\mathbf{p}_p^{(P)} = \frac{\mathbf{e}_0 + \mathbf{e}_1 + \mathbf{e}_2}{3} = \frac{[3, 0] + [0, 3] + [3, 3]}{3} = [2.0, 2.0]$ (`support = 3`, Phim 0 dù có cả `A` và `B` nhưng chỉ đóng góp đúng 1 lần vào cha `p`).
   - $\mathbf{p}_q^{(P)} = \mathbf{e}_2 = [3.0, 3.0]$ (`support = 1`)

2. **Bước 2 – Gộp đều theo từng phim (`pooled_leaf`, `pooled_parent`, `pooled_mix`):**
   - **Phim 0** (Lá `{A, B}`, Cha `{p}`):
     - $\mathbf{v}_0^{\text{pooled},(L)} = 0.5 \cdot [1.5, 1.5] + 0.5 \cdot [3.0, 1.5] = [2.25, 1.5]$
     - $\mathbf{v}_0^{\text{pooled},(P)} = \mathbf{p}_p^{(P)} = [2.0, 2.0]$
     - $\mathbf{v}_0^{\text{pooled, mix}} = 0.5 \cdot [2.25, 1.5] + 0.5 \cdot [2.0, 2.0] = [2.125, 1.75]$
   - **Phim 1** (Lá `{A}`, Cha `{p}`):
     - $\mathbf{v}_1^{\text{pooled},(L)} = [1.5, 1.5]$, $\mathbf{v}_1^{\text{pooled},(P)} = [2.0, 2.0]$, $\mathbf{v}_1^{\text{pooled, mix}} = [1.75, 1.75]$
   - **Phim 2** (Lá `{B, C}`, Cha `{p, q}`):
     - $\mathbf{v}_2^{\text{pooled},(L)} = 0.5 \cdot [3.0, 1.5] + 0.5 \cdot [3.0, 3.0] = [3.0, 2.25]$
     - $\mathbf{v}_2^{\text{pooled},(P)} = 0.5 \cdot [2.0, 2.0] + 0.5 \cdot [3.0, 3.0] = [2.5, 2.5]$
     - $\mathbf{v}_2^{\text{pooled, mix}} = 0.5 \cdot [3.0, 2.25] + 0.5 \cdot [2.5, 2.5] = [2.75, 2.375]$
   - **Phim 3** (Không nhãn):
     - $\mathbf{v}_3^{\text{pooled},(L)} = \mathbf{v}_3^{\text{pooled},(P)} = \mathbf{v}_3^{\text{pooled, mix}} = [0.0, 0.0]$, $\text{valid}_3 = \text{False}$.

3. **Bước 3 – Cân thang G2 (`scale_like_items` với $m = 3.0$):**
   - Với Phim 0 ở chế độ `"mix"`: $\|\mathbf{v}_0^{\text{pooled, mix}}\|_2 = \sqrt{2.125^2 + 1.75^2} = \sqrt{7.578125} \approx 2.752839$.
   - Vector sau cân thang: $\hat{\mathbf{v}}_0^{\text{mix}} = 3.0 \times \frac{[2.125, 1.75]}{2.752839} \approx [2.315791, 1.907122]$.

---

## 5. Kết quả Kiểm thử Đơn vị và Kiểm thử Hợp đồng

- **`python -m pytest tests/test_K01_two_level.py -v`**: **10 passed** (10/10 ĐẠT)
- **`python -m pytest tests/test_contract_K01.py -v`**:
  - `test_tc1_tree_matches_appendix`: **PASSED (ĐẠT)**
  - `test_tc2_parent_prototype_is_direct_mean_of_children`: **PASSED (ĐẠT)**
  - `test_tc2b_two_level_vectors`: **PASSED (ĐẠT)**
  - `test_tc3_coverage_and_no_single_root`: **SKIPPED (CHƯA LÀM - chờ chạy thực nghiệm xuất CSV)**
- **`python -m tools.progress.check`**:
  - `Lõi chung nguyên vẹn: có`
  - `Run hoàn tất: {'BPRMF': 3}`
  - `Tổng hợp: {'hợp đồng CHƯA LÀM': 1, 'hợp đồng ĐẠT': 3, 'lõi ĐẠT': 39}`

