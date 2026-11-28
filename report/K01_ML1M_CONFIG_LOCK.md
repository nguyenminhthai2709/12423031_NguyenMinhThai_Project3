# BIÊN BẢN KHÓA CẤU HÌNH THỰC NGHIỆM MỞ RỘNG K01 TRÊN MOVIELENS 1M (`ml-1m`)

- **Đề tài:** K01 – So sánh prototype ở cấp phân loại rộng và hẹp
- **Sinh viên thực hiện:** Nguyễn Minh Thái (MSSV: 12423031 – Phương án 1 sinh viên)
- **Hạng mục:** Khóa cấu hình thực nghiệm mở rộng trên bộ dữ liệu MovieLens 1M (`ml-1m`)
- **Căn cứ kiểm toán:** [`report/K01_ML1M_VALIDATION_AUDIT.md`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/report/K01_ML1M_VALIDATION_AUDIT.md)
- **Trạng thái cấu hình:** **ĐÃ KHÓA CHÍNH THỨC (LOCKED) – DÙNG CỐ ĐỊNH CHO LẦN ĐÁNH GIÁ TEST ML-1M**
- **Ngày khóa cấu hình:** 28/11/2026
- **Trạng thái tập Test `ml-1m`:** **CHƯA MỞ** (`results/ml-1m/K01_test.csv` chưa tồn tại)

---

## 1. Mục tiêu và Phạm vi Thí nghiệm

1. **Mục tiêu:** Mở rộng thực nghiệm đề tài K01 từ bộ dữ liệu chuẩn MovieLens 100K (`ml-100k`) sang bộ dữ liệu quy mô lớn gấp 10 lần là **MovieLens 1M (`ml-1m`)** nhằm kiểm chứng tính tổng quát của phương pháp xây dựng prototype hai cấp (cấp lá `leaf` và hỗn hợp hai cấp `mix`) trên nền mô hình lọc cộng tác `BPRMF` đóng băng.
2. **Phạm vi thực nghiệm:**
   - Giữ nguyên tuyệt đối cấu hình Phương án A của đề tài 1 sinh viên (`methods = ["CF", "leaf", "mix"]`) trong [`configure/K01.txt`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/configure/K01.txt) (SHA-256: `8fffc157419de52d444ed271e06f8085a0cd759d9ae4bbf9a39c790673792bcb`).
   - Kích hoạt bộ dữ liệu `ml-1m` thông qua biến môi trường chuẩn của Project 3 (`$env:P3_DATASET = "ml-1m"`), hoàn toàn không sửa đổi `configure/K01.txt`, không sửa mã nguồn lõi và không làm ảnh hưởng tới bất kỳ kết quả nào của `ml-100k`.

---

## 2. Bảng Tổng hợp Cấu hình Thực nghiệm Cố định trên MovieLens 1M (LOCKED)

Đây là **cấu hình cố định duy nhất** sẽ được sử dụng cho lần đánh giá chính thức trên tập Test của MovieLens 1M:

| STT | Thành phần cấu hình | Giá trị khóa chính thức | Nguồn quy định / Đường dẫn |
| :---: | :--- | :--- | :--- |
| **1** | **Dataset** | **MovieLens 1M (`ml-1m`)** – Giao thức G1 (Giao thức B TaxPro-CL: `rating >= 4`, lọc 5-core lặp, chia 70/10/20 theo user với `seed = 42`):<br>- Users: `6,034`<br>- Catalog Items: `3,124`<br>- Tương tác Train / Validation / Test: `401,932` / `57,459` / `114,980` | `dataset_verify/ml-1m/` (`split_manifest.json`)<br>- SHA-256 `train.txt`: `aa5aeefbfdd8e538381070b72a2897088b263049c6aa155e05013091b249ec63`<br>- SHA-256 `validation.txt`: `3070cc67422048a5bc8d1cd8a69ace6387758291f0d4ae2adbca23d8ceb9111f`<br>- SHA-256 `test.txt`: `4ab5090654f431f73dfa7787ad7a5a29da4b420e41c3b95bbc1c2319bc77c5b4` |
| **2** | **Base Model** | **`BPRMF`** (`base_tag = base`, `embedding_size = 32`, `learn_rate = 0.001`, `reg_lambda = 0.0001`, `batch_size = 1024`, tổng số tham số `293,056`, kích thước ma trận đóng băng `U: 6034×32`, `V: 3124×32` kiểu `float64`) | [`configure/BPRMF.txt`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/configure/BPRMF.txt) (SHA-256: `ae7250e02f33b88bd5ac13c17973c647d0b138f712ea136efabe33388ac75167`) |
| **3** | **Seeds** | **`[42, 0, 1]`** (3 seed thực nghiệm độc lập; kèm `tiebreak_seed = 12345` cố định thứ tự phá hòa) | [`configure/K01.txt`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/configure/K01.txt#L8) |
| **4** | **Methods** | **`["CF", "leaf", "mix"]`** (Phương án A: mô hình nền `CF`, prototype cấp lá `leaf`, prototype kết hợp hai cấp `mix`) | [`configure/K01.txt`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/configure/K01.txt#L14) |
| **5** | **Hệ số trộn (`mix_g`)** | **`0.5`** cố định (`CF` có hệ số hiệu dụng $g = 1.0$; `leaf` và `mix` trộn với $g = 0.5$) | [`configure/K01.txt`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/configure/K01.txt#L12) |
| **6** | **Top-K & Metrics** | **`top_K = [10, 20]`** – Đánh giá `Recall@10`, `NDCG@10`, `Recall@20`, `NDCG@20` (kèm `Precision@10/20`) trên 4 nhóm hỗ trợ phim: `overall`, `very_few_1_5`, `long_tail_1_10`, `warm_gt10` | [`configure/K01.txt`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/configure/K01.txt#L3), `preprocessed/evaluation_protocol/ml-1m/` |
| **7** | **Taxonomy (Cây phân loại)** | **18 nhãn lá (`leaf_nodes = 18`) $\to$ 5 node cha (`parent_nodes = 5`)** theo [`metadata/convention_tree.json`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/metadata/convention_tree.json) (SHA-256: `14aff615a6406f25cc97edac35816023c3a06143f747a59fd825498679257d48`).<br>- Không dùng gốc duy nhất (`root_used = 0`).<br>- Số phim mất nhãn lá trên ML-1M: `items_without_leaf = 0` (`3,124 / 3,124` phim đều có nhãn hợp lệ).<br>- Số phim đa nhóm cha: `items_multi_parent = 1,242`.<br>- Số phim có $\ge 2$ lá cùng thuộc 1 cha được khử trùng lặp: `items_two_leaves_same_parent = 771`. | [`metadata/convention_tree.json`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/metadata/convention_tree.json), `metadata/ml-1m/`, [`models/K01_two_level.py`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/models/K01_two_level.py) |

---

## 3. Danh sách Checkpoint BPR-MF Cố định của MovieLens 1M (`log/BPRMF/ml-1m/base/`)

Toàn bộ 3 phương pháp `CF`, `leaf`, `mix` trên `ml-1m` sử dụng chung các checkpoint tốt nhất trên Validation đã được huấn luyện và kiểm toán:

| Seed | Đường dẫn Checkpoint cố định | Tổng Epoch | Best Val Epoch | Val Recall@10 (`overall`) | Val NDCG@10 (`overall`) | Mã băm SHA-256 của Checkpoint |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **42** | `log/BPRMF/ml-1m/base/seed42/best_validation_model.pt` | 140 | **40** | 0.140847 | 0.144183 | `105b6d59711299fd2b11ddf926eac5a6c2b2b586d46d6f3de701c8a1e3988603` |
| **0** | `log/BPRMF/ml-1m/base/seed0/best_validation_model.pt` | 150 | **50** | 0.144813 | 0.144756 | `4087a42ed8904de349733625f4876679e2f388a343a413a7251d80df9de64517` |
| **1** | `log/BPRMF/ml-1m/base/seed1/best_validation_model.pt` | 160 | **60** | 0.144532 | 0.146375 | `82f9ed3428832ba4ea0f646bbf2a82160fcc4760df7605f389aaee2fee09f1ec` |

---

## 4. Đường dẫn Kết quả Validation trên MovieLens 1M và Mã băm SHA-256

Các tệp kết quả Validation và thống kê cây phân loại của `ml-1m` đã được lưu tách biệt tại thư mục `results/ml-1m/`:

| Tệp kết quả | Đường dẫn | Số dòng dữ liệu | Mã băm SHA-256 |
| :--- | :--- | :---: | :--- |
| **Kết quả Validation** | [`results/ml-1m/K01_validation.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/ml-1m/K01_validation.csv) | 36 dòng (+1 header) | `0431c9608a3497e55257af268ec8add3d8bbabad5b5aa5e0ae92b02992719103` |
| **Độ phủ cây phân loại** | [`results/ml-1m/K01_tree_coverage.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/ml-1m/K01_tree_coverage.csv) | 1 dòng (+1 header) | `42e481554dc9474c23e13303d712ab2be04775f78483947a27bf186026a92014` |
| **Kích thước hỗ trợ Node** | [`results/ml-1m/K01_node_support.csv`](file:///c:/Project3/K01_NguyenMinhThai-20261023T230635Z-1-001/K01_NguyenMinhThai/results/ml-1m/K01_node_support.csv) | 23 dòng (+1 header) | `5f1164a32bc47131919c8e2ab2c7ab3965f8245ce8f9a1b651f33146c31c491b` |

### Bảng tóm tắt chỉ số Validation làm căn cứ khóa cấu hình (Mean ± SD qua 3 seeds `42, 0, 1`):

| Nhóm hỗ trợ (`group`) | Phương pháp | Recall@10 (Mean ± SD) | NDCG@10 (Mean ± SD) | Recall@20 (Mean ± SD) | NDCG@20 (Mean ± SD) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`overall`**<br>*(6,027 users, 57,459 targets)* | **CF**<br>**leaf**<br>**mix** | **0.143397 ± 0.002213**<br>0.101860 ± 0.001197<br>0.104545 ± 0.001457 | **0.145105 ± 0.001137**<br>0.104707 ± 0.001246<br>0.107791 ± 0.001928 | **0.225952 ± 0.004103**<br>0.164994 ± 0.004611<br>0.167616 ± 0.002902 | **0.169549 ± 0.001784**<br>0.123136 ± 0.002781<br>0.126151 ± 0.002587 |
| **`very_few_1_5`**<br>*(169 users, 195 targets)* | **CF**<br>**leaf**<br>**mix** | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 | 0.000000 ± 0.000000<br>0.000000 ± 0.000000<br>0.000000 ± 0.000000 |
| **`long_tail_1_10`**<br>*(457 users, 610 targets)* | **CF**<br>**leaf**<br>**mix** | 0.000000 ± 0.000000<br>**0.000796 ± 0.001210**<br>**0.000796 ± 0.001210** | 0.000000 ± 0.000000<br>**0.000277 ± 0.000365**<br>0.000257 ± 0.000332 | 0.000729 ± 0.001263<br>**0.002254 ± 0.002191**<br>0.001768 ± 0.002892 | 0.000166 ± 0.000288<br>**0.000621 ± 0.000613**<br>0.000529 ± 0.000806 |
| **`warm_gt10`**<br>*(6,022 users, 56,849 targets)* | **CF**<br>**leaf**<br>**mix** | **0.144382 ± 0.002168**<br>0.102689 ± 0.001176<br>0.105345 ± 0.001507 | **0.145537 ± 0.001114**<br>0.105067 ± 0.001286<br>0.108146 ± 0.001961 | **0.227443 ± 0.004025**<br>0.166192 ± 0.004740<br>0.168824 ± 0.002987 | **0.170226 ± 0.001742**<br>0.123691 ± 0.002831<br>0.126704 ± 0.002634 |

---

## 5. Kết luận Kiểm toán Validation và Cam kết Trạng thái Khóa Tập Test

1. **Kết luận kiểm toán Validation (`report/K01_ML1M_VALIDATION_AUDIT.md`):**
   - Toàn bộ 7/7 hạng mục kiểm toán trên MovieLens 1M đều **ĐẠT 100%** (`0` lỗi, `0` giá trị thiếu/`NaN`/`Inf`, `max_cf_val_diff = 0.0` so với log huấn luyện BPR-MF).
   - Quy luật thực nghiệm trên Validation của ML-1M hoàn toàn nhất quán với ML-100K: trên `overall` và `warm_gt10`, `mix` vượt `leaf` ổn định qua cả 3 seed (+2.64% `Recall@10`, +2.95% `NDCG@10`); trên `long_tail_1_10`, cả `leaf` và `mix` đều vượt mức `0.0` của `CF` ở `@10` và tăng gấp **2.42–3.09 lần `Recall@20`**.
2. **Xác nhận trạng thái tập Test `ml-1m` và bảo toàn dữ liệu `ml-100k`:**
   - Tệp `results/ml-1m/K01_test.csv` **CHƯA TỒN TẠI** (`False`) – tập Test của MovieLens 1M hoàn toàn chưa được mở cho thí nghiệm K01.
   - Toàn bộ tệp cấu hình, checkpoint và kết quả chính thức của MovieLens 100K (`results/K01_*.csv`) được giữ nguyên vẹn 100%.
   - Cấu hình trong biên bản này đã được **KHÓA CỐ ĐỊNH (LOCKED)** để sử dụng cho lần đánh giá duy nhất trên tập Test của MovieLens 1M; tuyệt đối không thay đổi tham số sau khi mở Test.
