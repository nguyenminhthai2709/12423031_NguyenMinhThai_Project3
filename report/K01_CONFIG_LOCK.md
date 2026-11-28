# BIÊN BẢN KHÓA CẤU HÌNH THỰC NGHIỆM K01 (CONFIGURATION LOCK)

- **Đề tài:** K01 – So sánh prototype ở cấp phân loại rộng và hẹp
- **Sinh viên thực hiện:** Nguyễn Minh Thái (MSSV: 12423031 – Phương án 1 sinh viên)
- **Mốc kiểm tra:** Tuần 7 – Khóa cấu hình thực nghiệm trước khi đánh giá trên tập Test
- **Trạng thái cấu hình:** **ĐÃ KHÓA CHÍNH THỨC (LOCKED) – PHƯƠNG ÁN A (`methods = ["CF", "leaf", "mix"]`)**
- **Ngày khóa cấu hình:** 15/11/2026
- **Trạng thái tập Test:** **CHƯA MỞ** (`results/K01_test.csv` chưa tồn tại)

---

## 1. Bảng tổng hợp cấu hình thực nghiệm cuối cùng (ĐÃ KHÓA)

| Thành phần | Giá trị khóa chính thức | Tệp cấu hình / Nguồn quy định |
| :--- | :--- | :--- |
| **Dataset** | MovieLens 100K (`dataset = ml-100k`, giao thức G1) | `configure/K01.txt`, `configure/BPRMF.txt` |
| **Baseline** | `BPRMF` (`base_tag = base`) | `configure/BPRMF.txt`, `configure/K01.txt` |
| **Embedding dimension ($d$)** | `32` (`U: 938×32`, `V: 1008×32`, `float64`) | `configure/BPRMF.txt` |
| **Seeds thực nghiệm** | `[42, 0, 1]` (3 seed độc lập) | `configure/K01.txt` |
| **Tiebreak seed** | `12345` (phá hòa tất định khi đồng điểm) | `configure/K01.txt`, `configure/BPRMF.txt` |
| **Hệ số trộn ($g$)** | `mix_g = 0.5` cố định (`CF` có $g = 1.0$; `leaf` và `mix` có $g = 0.5$) | `configure/K01.txt` |
| **Methods (Phương án A)** | `["CF", "leaf", "mix"]` | `configure/K01.txt` (SHA-256 nguyên bản) |
| **Tree taxonomy** | `metadata/convention_tree.json` (18 nhãn lá $\to$ 5 node cha, `root_used = 0`) | `configure/K01.txt` |
| **Prototype source** | Chỉ sử dụng tập **Train** (`train_counts > 0`) và `metadata/convention_tree.json` | `models/K01_two_level.py`, `utility/utility_function/prototype.py` |
| **Candidate policy** | `all` (toàn bộ 1,008 phim trong danh mục; loại bỏ các phim dương trong Train của từng user) | `configure/BPRMF.txt`, `tools/experiments/common.py` |
| **Metrics đánh giá** | Chỉ số chính: `Recall@10`, `NDCG@10`; chỉ số mở rộng: `Recall@20`, `NDCG@20` (kèm `Precision@10/20`) | `configure/K01.txt`, `tools/experiments/common.py` |
| **Nhóm hỗ trợ phim** | `overall`, `very_few_1_5` ($1 \le c_i \le 5$), `long_tail_1_10` ($1 \le c_i \le 10$), `warm_gt10` ($c_i > 10$) | `preprocessed/evaluation_protocol/ml-100k/item_groups.json` |
| **Evaluation** | Đánh giá tập Test thực hiện **một lần duy nhất** ở Tuần 8 sau khi khóa cấu hình này | Quy chế học phần & `docs/PHIEU_K01.md` |

---

## 2. Danh sách Checkpoint BPR-MF cố định sử dụng cho mọi phương pháp

Cả 3 phương pháp `CF`, `leaf`, `mix` trong mỗi seed đều trích xuất chung một cặp ma trận đóng băng $(U, V)$ từ `best_validation_model.pt` của mô hình nền `BPRMF`:

| Seed | Đường dẫn Checkpoint cố định | Best Val Epoch | Val Recall@10 | Val NDCG@10 | Median Train Norm ($s$) |
| :---: | :--- | :---: | :---: | :---: | :---: |
| **42** | `log/BPRMF/ml-100k/base/seed42/best_validation_model.pt` | 40 | 0.189648 | 0.154861 | 1.6055 |
| **0** | `log/BPRMF/ml-100k/base/seed0/best_validation_model.pt` | 110 | 0.192395 | 0.155929 | 2.4380 |
| **1** | `log/BPRMF/ml-100k/base/seed1/best_validation_model.pt` | 60 | 0.189152 | 0.155645 | 1.8889 |

---

## 3. Quy tắc xây dựng Prototype và Trộn vector đã khóa

1. **Prototype cấp lá (`level = "leaf"`):**
   - Với mỗi nhãn lá $l \in \{1, \dots, 18\}$, tâm $\mathbf{p}_l$ là trung bình không trọng số các vector phim có `train_counts > 0` mang nhãn $l$, chuẩn hóa L2 về độ dài `median_train_norm` ($s$).
   - Với mỗi phim $i$, gộp đều các nhãn lá hợp lệ của phim đó rồi chuẩn hóa lại theo thang đo item bằng `P.scale_like_items()`.
2. **Prototype cấp cha (`level = "parent"` – phục vụ tính `mix`):**
   - Ma trận nhị phân `membership` `(1008, 5)` được dựng bởi `parent_membership()`, khử trùng lặp 318 phim có $\ge 2$ nhãn lá cùng thuộc 1 cha để mỗi phim đóng góp đúng 1 lần vào mỗi node cha.
   - Tâm của 5 node cha được tính trực tiếp từ tập phim con phân biệt có `train_counts > 0` (không lấy trung bình đều các tâm lá).
3. **Prototype hỗn hợp hai cấp (`level = "mix"`):**
   - Tổ hợp tuyến tính 0.5–0.5 giữa vector gộp cấp lá (`pooled_leaf`) và vector gộp cấp cha (`pooled_parent`), sau đó gọi `P.scale_like_items()` đúng một lần để đưa về chuẩn G2.
4. **Trộn với vector CF (`P.mix`):**
   - Với $g = 0.5$: $\mathbf{v}_i^{\text{final}} = 0.5 \cdot \mathbf{e}_i^{\text{CF}} + 0.5 \cdot \hat{\mathbf{v}}_i^{\text{tax}}$ cho 1,007 phim có nhãn hợp lệ (`valid = True`), và giữ nguyên $\mathbf{e}_i^{\text{CF}}$ cho 1 phim không nhãn (`item_id = 875`, `"unknown"`, `valid = False`).

---

## 4. Căn cứ kết quả Validation dùng để khóa cấu hình

Bảng kết quả Validation (Mean ± SD qua 3 seed `42, 0, 1` từ `results/K01/validation_summary.csv`) làm căn cứ khoa học để khóa cấu hình:

| Nhóm hỗ trợ (`group`) | Phương pháp | Recall@10 (Mean ± SD) | NDCG@10 (Mean ± SD) | Recall@20 (Mean ± SD) | NDCG@20 (Mean ± SD) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`overall`**<br>*(934 users, 5,448 targets)* | **CF**<br>**leaf**<br>**mix** | **0.190398 ± 0.001747**<br>0.157992 ± 0.003703<br>0.175765 ± 0.003168 | **0.155478 ± 0.000553**<br>0.122732 ± 0.003539<br>0.135309 ± 0.003787 | **0.304885 ± 0.004778**<br>0.247128 ± 0.003941<br>0.269226 ± 0.001273 | **0.193830 ± 0.001830**<br>0.152795 ± 0.002982<br>0.166447 ± 0.003872 |
| **`very_few_1_5`**<br>*(97 users, 112 targets)* | **CF**<br>**leaf**<br>**mix** | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | **0.003436 ± 0.005952**<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | **0.000903 ± 0.001563**<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 |
| **`long_tail_1_10`**<br>*(211 users, 308 targets)* | **CF**<br>**leaf**<br>**mix** | 0.006319 ± 0.002736<br>0.007109 ± 0.002848<br>**0.007899 ± 0.005473** | **0.003596 ± 0.002583**<br>0.002955 ± 0.001818<br>0.003255 ± 0.002463 | 0.007899 ± 0.002736<br>**0.015456 ± 0.007976**<br>0.015140 ± 0.006173 | 0.004011 ± 0.002536<br>**0.005377 ± 0.003146**<br>0.005288 ± 0.002967 |
| **`warm_gt10`**<br>*(922 users, 5,140 targets)* | **CF**<br>**leaf**<br>**mix** | **0.200708 ± 0.000955**<br>0.167726 ± 0.004301<br>0.186096 ± 0.003643 | **0.160248 ± 0.000168**<br>0.127104 ± 0.004021<br>0.139940 ± 0.004269 | **0.322501 ± 0.004141**<br>0.261461 ± 0.004175<br>0.284191 ± 0.001012 | **0.201328 ± 0.001256**<br>0.159016 ± 0.003238<br>0.172962 ± 0.004284 |

---

## 5. Lý do lựa chọn Phương án A và khóa cấu hình

1. **Phù hợp chuẩn quy định 1 sinh viên:** Tuân thủ đúng thiết kế trong `docs/PHIEU_K01.md` và giữ nguyên vẹn tuyệt đối tệp `configure/K01.txt` (`methods = ["CF", "leaf", "mix"]`, không phát sinh thay đổi trong `topic_config_changed`).
2. **Bảo toàn giao thức và kết quả đã kiểm chứng:** Giữ nguyên toàn bộ kết quả Validation trên 3 seed (`42, 0, 1`) đã được kiểm toán chống rò rỉ dữ liệu ở Tuần 6.
3. **Đủ cơ sở khoa học để kết luận trong phạm vi đề tài:** Kết quả Validation cho thấy rõ hai hiện tượng cốt lõi:
   - `mix` (kết hợp cấp lá + cấp cha) vượt trội hoàn toàn và nhất quán so với chỉ dùng `leaf` (cấp hẹp) trên cả 3 seed (+11.25% `Recall@10` và +10.25% `NDCG@10` trên `overall`).
   - Trên nhóm phim ít tương tác (`long_tail_1_10`), cả `leaf` và `mix` đều cải thiện rõ rệt khả năng thu hồi so với `CF` (`mix` tăng +25.0% `Recall@10` và +91.7% `Recall@20`), trong khi việc áp cứng $g = 0.5$ gây hiện tượng làm trơn quá mức trên nhóm `warm_gt10`.
4. **Cam kết bất biến sau khi khóa:** Toàn bộ các tham số, phương pháp, checkpoint và quy tắc trong biên bản này đã được khóa cố định. Tuyệt đối không điều chỉnh lại cấu hình dựa trên kết quả Test ở Tuần 8.
