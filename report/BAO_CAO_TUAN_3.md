# BÁO CÁO TIẾN ĐỘ TUẦN 3 (MỐC 1) – PROJECT 3
**Đề tài:** K01 – So sánh prototype ở cấp phân loại rộng và hẹp  
**Sinh viên thực hiện:** Nguyễn Minh Thái (MSSV: 12423031, SV1)  
**Thời gian thực hiện:** Tuần 3 (06/11/2026)  
**Môi trường:** Windows 11, PowerShell, Python 3.13.5, PyTorch 2.13.0+cpu  

---

## 1. Mục tiêu Tuần 3 & Mốc kiểm tra 1
Theo kế hoạch trong `docs/PHIEU_K01.md`, Mốc 1 (Cuối tuần 3) yêu cầu hoàn thành và trình bày:
1. Split G1 đã kiểm chứng trên MovieLens 100K.
2. Bảng ánh xạ cây quy ước (18 nhãn lá $\to$ 5 nút cha) đã khóa và kiểm thử (`TC1`, `TC2`).
3. Thống kê độ phủ cây và kích thước hỗ trợ (support) của từng node lá và node cha trên tập train.
4. Huấn luyện mô hình nền BPR-MF đủ 3 seed (`42, 0, 1`) theo đúng cấu hình chuẩn G1, kiểm tra checkpoint và trích xuất vector đóng băng (`frozen_embeddings`).

---

## 2. Cấu hình huấn luyện BPR-MF (`configure/BPRMF.txt`)

| Tham số | Giá trị | Ý nghĩa trong giao thức G1 |
|---|---|---|
| `dataset` | `ml-100k` | Bộ dữ liệu MovieLens 100K (938 users, 1.008 catalog items) |
| `embedding_size` | `32` | Số chiều vector biểu diễn người dùng và phim ($d = 32$) |
| `learn_rate` | `0.001` | Tốc độ học của thuật toán tối ưu Adam |
| `reg_lambda` | `0.0001` | Hệ số phạt chuẩn hóa $L_2$ trên mini-batch |
| `batch_size` | `1024` | Kích thước lô huấn luyện (số bộ ba $(u, i, j)$ mỗi bước cập nhật) |
| `training_epochs` | `1000` | Số epoch huấn luyện tối đa (trần) |
| `interval` | `10` | Chu kỳ đánh giá trên tập Validation (mỗi 10 epoch) |
| `early_stopping` | `10` | Dừng sớm sau 10 lần kiểm tra liên tiếp không cải thiện (tương đương 100 epoch) |
| `selection_metric` | `ndcg` (`@10`, `overall`) | Tiêu chí chọn checkpoint tốt nhất (`best_validation_model.pt`) |
| `negative_catalog` | `train` | Lấy mẫu âm đều trên danh mục phim có tương tác train |
| `tiebreak_seed` | `12345` | Seed hoán vị phá hòa cố định khi xếp hạng |
| `num_worker` | `4` | Số luồng lấy mẫu âm song song |

Tổng số tham số học được của mô hình BPR-MF:
$$\text{Parameters} = (|\mathcal{U}| + |\mathcal{I}|) \times d = (938 + 1008) \times 32 = 62,272$$

---

## 3. Kết quả huấn luyện BPR-MF trên 3 Seed (`42, 0, 1`)

Lệnh thực thi:
```powershell
$env:PYTHONIOENCODING="utf-8"
python main.py --model BPRMF --seeds 42 0 1 --tag base
```

### 3.1. Tổng hợp quá trình huấn luyện và chọn checkpoint trên Validation

| Seed | Trạng thái | Tổng số Epoch chạy | Epoch tốt nhất (`best_validation_epoch`) | Thời gian chạy (giây) | Thời gian / Epoch (giây) | Val Recall@10 (`overall`) | Val NDCG@10 (`overall`) |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **42** | `completed` | 140 | **40** | 29.31s | 0.1629s | 0.189648 | **0.154861** |
| **0** | `completed` | 210 | **110** | 44.92s | 0.1854s | 0.192395 | **0.155929** |
| **1** | `completed` | 160 | **60** | 32.35s | 0.1752s | 0.189152 | **0.155645** |
| **Trung bình ± Độ lệch chuẩn** | **3/3 hoàn tất** | **170.0 ± 36.1** | **70.0 ± 36.1** | **35.53s** | **0.1745s** | **0.190398 ± 0.001747** | **0.155478 ± 0.000553** |

### 3.2. Kết quả Validation tại Best Epoch theo từng nhóm hỗ trợ phim

| Seed | Nhóm `overall` (922 users, 5.448 đích) | Nhóm `very_few_1_5` (97 users, 112 đích) | Nhóm `long_tail_1_10` (211 users, 308 đích) | Nhóm `warm_gt10` (922 users, 5.140 đích) |
|:---:|---|---|---|---|
| **42** (Epoch 40) | R@10: 0.189648<br>N@10: 0.154861 | R@10: 0.000000<br>N@10: 0.000000 | R@10: 0.004739<br>N@10: 0.001370 | R@10: 0.199891<br>N@10: 0.160091 |
| **0** (Epoch 110) | R@10: 0.192395<br>N@10: 0.155929 | R@10: 0.000000<br>N@10: 0.000000 | R@10: 0.009479<br>N@10: 0.006428 | R@10: 0.201758<br>N@10: 0.160225 |
| **1** (Epoch 60) | R@10: 0.189152<br>N@10: 0.155645 | R@10: 0.000000<br>N@10: 0.000000 | R@10: 0.004739<br>N@10: 0.002990 | R@10: 0.200474<br>N@10: 0.160426 |

> **Nhận xét quan trọng (Động cơ nghiên cứu của K01):** Mô hình nền BPR-MF thuần túy (`CF`) đạt kết quả tốt và rất ổn định trên nhóm phim phổ biến `warm_gt10` (`NDCG@10` $\approx 0.1602$ trên Validation), nhưng **gần như bằng 0 trên nhóm phim ít tương tác** (`very_few_1_5` có `Recall@10 = 0.0000`, `long_tail_1_10` chỉ đạt `NDCG@10` từ $0.0014$ đến $0.0064$). Nguyên nhân là các phim ít tương tác có quá ít cặp dương trong quá trình huấn luyện BPR nên vector biểu diễn của chúng có độ lớn nhỏ và hướng chưa hội tụ tốt. Đây chính là lý do cần bổ sung thông tin prototype phân cấp ở Giai đoạn 2.

---

## 4. Kiểm tra trích xuất Vector đóng băng (`frozen_embeddings`)

Đã kiểm tra nạp checkpoint tốt nhất bằng `common.load_base("BPRMF", seed, tag="base")` và trích xuất bằng `posthoc.frozen_embeddings(bundle)`:

| Seed | Kích thước $U$ | Kích thước $V$ | Kiểu dữ liệu | Hợp lệ (Không NaN/Inf) | Chuẩn $\|u\|_2$ (Mean ± Std) | Chuẩn $\|v\|_2$ (Mean ± Std) | Trung vị chuẩn phim train (`median_train_norm`) |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **42** | `(938, 32)` | `(1008, 32)` | `float64` | `True` | $1.7721 \pm 0.2537$ | $1.6358 \pm 0.3573$ | **1.6055** |
| **0** | `(938, 32)` | `(1008, 32)` | `float64` | `True` | $2.6760 \pm 0.3364$ | $2.4858 \pm 0.3959$ | **2.4380** |
| **1** | `(938, 32)` | `(1008, 32)` | `float64` | `True` | $2.0979 \pm 0.2731$ | $1.9362 \pm 0.3775$ | **1.8889** |

---

## 5. Thống kê Cây phân loại quy ước trên tập MovieLens 100K (Mốc 1)

### 5.1. Độ phủ tổng thể của cây (`K01_tree_coverage`)
- Tổng số phim trong danh mục G1 (`items`): **1.008 phim**
- Số node cấp lá (`leaf_nodes`): **18 thể loại** (đã loại bỏ nhãn `unknown`)
- Số node cấp cha (`parent_nodes`): **5 nút cha quy ước**
- Sử dụng gốc duy nhất (`root_used`): **0** (Không dùng gốc duy nhất làm tín hiệu phân cấp)
- Số phim mất nhãn lá (`items_without_leaf`): **1 phim** (quay về vector CF gốc khi trộn)
- Số phim có nhiều nhãn lá (`items_multi_leaf`): **616 phim** (61.1%)
- Số phim thuộc nhiều nút cha (`items_multi_parent`): **469 phim** (46.5%)
- Số phim có $\ge 2$ nhãn lá cùng thuộc 1 nút cha (`items_two_leaves_same_parent`): **318 phim** (31.5%)

### 5.2. Kích thước hỗ trợ (Support) của 5 nút cha và 18 nút lá trên tập Train

| Mã nút cha (`parent_id`) | Tên nút cha | Các nhãn lá con (`train_items`) | Tổng cộng thô các lá | Số phim con phân biệt của cha (`parent_support`) | Số lượt trùng lặp được khử |
|---|---|---|:---:|:---:|:---:|
| `action_adventure` | Hành động và phiêu lưu | `Action` (175), `Adventure` (108), `War` (58), `Western` (19) | 360 | **261** | 99 |
| `comedy_family` | Hài và gia đình | `Animation` (36), `Children's` (76), `Comedy` (310) | 422 | **361** | 61 |
| `drama_romance` | Tâm lý và tình cảm | `Drama` (421), `Romance` (176) | 597 | **519** | 78 |
| `mystery_fantasy` | Bí ẩn và giả tưởng | `Crime` (72), `Fantasy` (13), `Film-Noir` (19), `Horror` (55), `Mystery` (50), `Sci-Fi` (84), `Thriller` (184) | 477 | **342** | 135 |
| `music_documentary` | Âm nhạc và tư liệu | `Documentary` (17), `Musical` (51) | 68 | **68** | 0 |

---

## 6. Trạng thái kiểm thử tự động cuối Tuần 3

Chạy lệnh `python -m tools.progress.check`:
- `Dữ liệu ml-100k đã chuẩn bị`: **có**
- `Lõi chung nguyên vẹn`: **có** (`core.ok: true`)
- `Run hoàn tất`: **`{'BPRMF': 3}`** (`base/seed42`, `base/seed0`, `base/seed1`)
- `Tổng hợp test`: `{'hợp đồng CHƯA LÀM': 2, 'hợp đồng ĐẠT': 2, 'lõi ĐẠT': 29}`
