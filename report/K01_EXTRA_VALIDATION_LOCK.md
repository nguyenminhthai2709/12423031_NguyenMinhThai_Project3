# BIÊN BẢN KHÓA CẤU HÌNH THỰC NGHIỆM BỔ SUNG K01 TRÊN TẬP VALIDATION (ML-100K & ML-1M)

- **Mã đề tài:** K01 — So sánh prototype ở cấp phân loại rộng và hẹp (*Two-Level Prototype Post-hoc Scoring*)
- **Sinh viên thực hiện:** Nguyễn Minh Thái (MSSV: 12423031 — SV1)
- **Tài liệu khóa cấu hình bổ sung:** `report/K01_EXTRA_VALIDATION_LOCK.md`
- **Tài liệu cấu hình gốc tham chiếu:** `configure/K01.txt`, `report/K01_CONFIG_LOCK.md`, `report/K01_ML1M_CONFIG_LOCK.md`, `metadata/convention_tree.json`
- **Mã nguồn thực nghiệm bổ sung:** `tools/experiments/extra_common.py`, `tools/experiments/extra_K01.py`
- **Trạng thái kiểm toán Validation bổ sung:** **ĐẠT (PASSED — 16/16 file kết quả bổ sung & 3/3 file cấu hình tham chiếu hợp lệ 100%)**
- **Trạng thái tập Test bổ sung (`K01_extra_test.csv`):** **CHƯA MỞ (UNOPENED — `results/K01_extra_test.csv` và `results/ml-1m/K01_extra_test.csv` chưa tồn tại)**

---

## 1. MỤC TIÊU VÀ KIỂM TRA TOÀN VẸN DỮ LIỆU ĐẦU VÀO

Tài liệu này chính thức **khóa toàn bộ cấu hình và các hệ số trộn tối ưu $g^*$ được chọn trên tập Validation** của bộ thí nghiệm bổ sung K01 trên cả hai tập dữ liệu **MovieLens 100K (`ml-100k`)** và **MovieLens 1M (`ml-1m`)** trước khi thực hiện đánh giá một lần duy nhất trên tập Test (`--split test`).

Quá trình kiểm toán đã kiểm tra trực tiếp **16 file kết quả thực nghiệm bổ sung trên Validation** (8 file tại `results/` cho `ml-100k` và 8 file tại `results/ml-1m/` cho `ml-1m`) cùng **3 file cấu hình/tham chiếu gốc** (`configure/K01.txt`, `report/K01_CONFIG_LOCK.md`, `metadata/convention_tree.json`):

1. **Tính đầy đủ cấu trúc dòng và cột:**
   - `K01_extra_validation.csv` (cả 2 dataset): Đúng **126 dòng dữ liệu** (`3 seeds × 7 phương pháp [CF, leaf_g0.5, parent_g0.5, mix_g0.5, leaf_best_g, parent_best_g, mix_best_g] × 6 nhóm [overall, warm_gt10, long_tail_1_10, very_few_1_5, rare_leaf, popular_leaf]`).
   - `K01_extra_validation_summary.csv` (cả 2 dataset): Đúng **42 dòng tổng hợp** (`7 phương pháp × 6 nhóm`) kèm `Mean ± Sample SD (ddof=1)` qua 3 seeds.
   - `K01_extra_g_sweep.csv` (cả 2 dataset): Đúng **270 dòng dữ liệu** (`3 seeds × 3 phương pháp [leaf, parent, mix] × 5 mức g [0.25, 0.5, 0.75, 0.9, 0.95] × 6 nhóm`).
   - `K01_extra_g_sweep_summary.csv` (cả 2 dataset): Đúng **90 dòng tổng hợp** (`3 phương pháp × 5 mức g × 6 nhóm`).
   - `K01_extra_random_trees.csv` (cả 2 dataset): Đúng **180 dòng dữ liệu** (`3 seeds × 10 cây ngẫu nhiên [tree_0..tree_9] × 6 nhóm`).
   - `K01_extra_random_trees_summary.csv` (cả 2 dataset): Đúng **6 dòng tổng hợp** (`6 nhóm`, tổng hợp trên 30 lần chạy cây ngẫu nhiên).
   - `K01_extra_paired.csv` (cả 2 dataset): Đúng **720 dòng kiểm định ghép cặp** (`4 phạm vi seed [42, 0, 1, all_seeds_mean] × 5 cặp đối chiếu × 6 nhóm × 6 thước đo [Recall@10, Recall@20, Recall@100, NDCG@10, NDCG@20, NDCG@100]`).
   - `K01_extra_metadata.json` (cả 2 dataset): Ghi nhận đầy đủ cấu hình, ngưỡng phân nhóm `rare_leaf`/`popular_leaf`, cấu trúc 10 cây ngẫu nhiên mỗi seed và toàn bộ bảng `best_g_by_seed`.
2. **Kiểm tra giá trị bất thường:** **0** giá trị `NaN`, **0** giá trị `Inf`, **0** ô trống và **0** dòng trùng lặp trên toàn bộ 16 file kết quả.
3. **Tính nhất quán với kết quả chính thức K01:** Tại $g = 1.0$ (`CF`) và $g = 0.5$ (`leaf_g0.5`, `mix_g0.5`), các giá trị `Recall@10`, `NDCG@10`, `Recall@20`, `NDCG@20` trên 4 nhóm chuẩn (`overall`, `warm_gt10`, `long_tail_1_10`, `very_few_1_5`) trùng khớp tuyệt đối 100% với `results/K01_validation.csv` và `results/ml-1m/K01_validation.csv`.

---

## 2. CẤU HÌNH THỰC NGHIỆM BỔ SUNG ĐÃ KHÓA

Toàn bộ các tham số dưới đây được khóa cố định cho lần đánh giá Test bổ sung:

| Hạng mục cấu hình | Giá trị khóa cố định | Nguồn xác thực / Quy tắc |
| :--- | :--- | :--- |
| **Datasets** | `ml-100k`, `ml-1m` | Chia tập dữ liệu 80% Train / 10% Validation / 10% Test cố định |
| **Base Model** | `BPRMF` (Frozen Backbone) | Checkpoint tại `log/BPRMF/ml-100k/base/` và `log/BPRMF/ml-1m/base/` |
| **Embedding Size ($d$)** | `32` | Không gian ẩn $\mathbb{R}^{32}$ đóng băng, không huấn luyện lại |
| **Seeds** | `[42, 0, 1]` | 3 hạt giống ngẫu nhiên độc lập (`n = 3`) |
| **Methods** | `CF`, `Leaf`, `Parent`, `Mix` | `CF` ($g=1.0$), `Leaf` ($p_i^{\text{leaf}}$), `Parent` ($p_i^{\text{parent}}$), `Mix` ($p_i^{\text{mix}} = \frac{1}{2}(p_i^{\text{leaf}} + p_i^{\text{parent}})$) |
| **Công thức pha trộn hậu xử lý** | $s_{\text{final}}(u, i) = g \cdot s_{\text{CF}}(u, i) + (1 - g) \cdot \langle e_u, p_i^{(m)} \rangle$ | Không nhân hệ số độ phủ $\alpha_i$; chuẩn hóa $L_2$ từng prototype trước khi lấy trung bình |
| **Hệ số trộn cố định ($g_{\text{fixed}}$)** | `0.5` | Khớp cấu hình gốc `mix_g = 0.5` trong `configure/K01.txt` |
| **Lưới quét $g$ ($G_{\text{grid}}$)** | `[0.25, 0.5, 0.75, 0.9, 0.95]` | Quét trên tập Validation; tiêu chí chọn $g^*$: cực đại hóa `overall` `NDCG@10` |
| **Cây phân loại chuẩn** | `metadata/convention_tree.json` | 18 nhãn lá (`genres`), 5 node cha (`action_adventure`: 4 lá, `comedy_family`: 3 lá, `drama_romance`: 2 lá, `mystery_fantasy`: 7 lá, `music_documentary`: 2 lá) |
| **Cây phân loại ngẫu nhiên** | `10` cây / seed (`30` cây tổng cộng) | Mỗi seed khởi tạo một RNG riêng `rng = np.random.default_rng(seed + 400)`, sau đó gọi `rng.permutation(base_assignments)` tuần tự cho `tree_id = 0..9`, giữ nguyên phân bố kích thước 5 nhóm cha `[4, 3, 2, 7, 2]` |
| **Quy tắc định nghĩa `rare_leaf`** | `rare = (labels & (support < median(support[support > 0]))[None, :]).any(axis=1)` | Sử dụng `support` của các nhãn lá có `train_counts > 0`; `rare` là các nhãn lá có `support < median_leaf_support` |
| **Quy tắc định nghĩa `popular_leaf`** | Phần bù của `rare_leaf` trên tập `all_items` (`~rare_leaf`) | Phim không thuộc nhóm `rare_leaf` trên tập `all_items` |
| **Thống kê `rare_leaf` / `popular_leaf` trên `ml-100k`** | `median_leaf_support = 65.0` (trên 18 lá dương) | **9 nhãn lá hiếm** (`Animation: 36`, `Documentary: 17`, `Fantasy: 13`, `Film-Noir: 19`, `Horror: 55`, `Musical: 51`, `Mystery: 50`, `War: 58`, `Western: 19`); **`rare_items_count = 287` phim** (`672` validation users), **`popular_items_count = 721` phim** (`857` validation users) |
| **Thống kê `rare_leaf` / `popular_leaf` trên `ml-1m`** | `median_leaf_support = 206.0` (trên 18 lá dương) | **9 nhãn lá hiếm** (`Animation: 102`, `Crime: 178`, `Documentary: 76`, `Fantasy: 65`, `Film-Noir: 39`, `Musical: 106`, `Mystery: 96`, `War: 135`, `Western: 60`); **`rare_items_count = 776` phim** (`4,877` validation users), **`popular_items_count = 2,348` phim** (`5,688` validation users) |
| **Thước đo đánh giá (Metrics)** | `Recall@{10, 20, 100}`, `NDCG@{10, 20, 100}`, `Precision@{10, 20, 100}` | Đánh giá đồng thời trên 6 nhóm mục: `overall`, `warm_gt10`, `long_tail_1_10`, `very_few_1_5`, `rare_leaf`, `popular_leaf` |

---

## 3. KHÓA HỆ SỐ TRỘN $g^*$ TỪ TẬP VALIDATION

Hệ số trộn tối ưu $g^*$ được chọn độc lập cho **từng dataset (`ml-100k`, `ml-1m`)**, **từng seed (`42, 0, 1`)** và **từng phương pháp (`leaf`, `parent`, `mix`)** dựa trên điểm **`NDCG@10` của nhóm `overall` trên tập Validation** qua lưới $G_{\text{grid}} = [0.25, 0.5, 0.75, 0.9, 0.95]$. Tổng cộng có **9 giá trị $g^*$ được khóa cho mỗi dataset** (18 giá trị $g^*$ trên cả hai dataset).

> [!IMPORTANT]
> **Lưu ý phương pháp luận về điểm số Validation tại $g^*$:**
> Các kết quả `leaf_best_g`, `parent_best_g` và `mix_best_g` báo cáo trong bảng dưới đây là **kết quả tại điểm chọn tham số trên chính tập Validation (in-sample parameter selection score)**, tuyệt đối **không phải** kết quả đánh giá độc lập. Giá trị kiểm định độc lập duy nhất của $g^*$ sẽ được xác lập khi áp dụng các giá trị $g^*$ đã khóa này sang tập Test một lần duy nhất.

### 3.1. Bảng khóa 9 giá trị $g^*$ trên MovieLens 100K (`ml-100k`)

| Seed | Phương pháp | $g^*$ đã khóa | Val `NDCG@10` tại $g^*$ | Val `Recall@10` tại $g^*$ | Val `NDCG@10` tại $g=0.5$ | Val `Recall@10` tại $g=0.5$ | Đối chiếu `CF` ($g=1.0$): `NDCG@10` / `Recall@10` |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **42** | `leaf` | **`0.95`** | `0.155829` | `0.189528` | `0.124611` | `0.162218` | `0.154861` / `0.189648` |
| **42** | `parent` | **`0.95`** | `0.156789` | `0.191547` | `0.136510` | `0.178086` | `0.154861` / `0.189648` |
| **42** | `mix` | **`0.95`** | `0.156009` | `0.188613` | `0.138652` | `0.179106` | `0.154861` / `0.189648` |
| **0** | `leaf` | **`0.95`** | `0.157370` | `0.198212` | `0.118650` | `0.155318` | `0.155929` / `0.192395` |
| **0** | `parent` | **`0.95`** | `0.156357` | `0.195902` | `0.132608` | `0.172127` | `0.155929` / `0.192395` |
| **0** | `mix` | **`0.95`** | `0.156372` | `0.196252` | `0.131197` | `0.172806` | `0.155929` / `0.192395` |
| **1** | `leaf` | **`0.90`** | `0.158056` | `0.191091` | `0.124935` | `0.156439` | `0.155645` / `0.189152` |
| **1** | `parent` | **`0.90`** | `0.158287` | `0.192722` | `0.132655` | `0.173478` | `0.155645` / `0.189152` |
| **1** | `mix` | **`0.95`** | `0.157569` | `0.192361` | `0.136078` | `0.175381` | `0.155645` / `0.189152` |
| **Mean ± SD** | `leaf` | `7/9 @ 0.95, 2/9 @ 0.90` | `0.157085 ± 0.001141` | `0.192944 ± 0.004629` | `0.122732 ± 0.003539` | `0.157991 ± 0.003702` | `0.155478 ± 0.000553` / `0.190398 ± 0.001747` |
| **Mean ± SD** | `parent` | `2/3 @ 0.95, 1/3 @ 0.90` | `0.157144 ± 0.001013` | `0.193390 ± 0.002253` | `0.133924 ± 0.002239` | `0.174564 ± 0.003125` | `0.155478 ± 0.000553` / `0.190398 ± 0.001747` |
| **Mean ± SD** | `mix` | `3/3 @ 0.95` | `0.156650 ± 0.000816` | `0.192409 ± 0.003819` | `0.135309 ± 0.003786` | `0.175765 ± 0.003167` | `0.155478 ± 0.000553` / `0.190398 ± 0.001747` |

### 3.2. Bảng khóa 9 giá trị $g^*$ trên MovieLens 1M (`ml-1m`)

| Seed | Phương pháp | $g^*$ đã khóa | Val `NDCG@10` tại $g^*$ | Val `Recall@10` tại $g^*$ | Val `NDCG@10` tại $g=0.5$ | Val `Recall@10` tại $g=0.5$ | Đối chiếu `CF` ($g=1.0$): `NDCG@10` / `Recall@10` |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **42** | `leaf` | **`0.95`** | `0.143915` | `0.140650` | `0.105162` | `0.100815` | `0.144183` / `0.140847` |
| **42** | `parent` | **`0.95`** | `0.143608` | `0.140336` | `0.109009` | `0.104245` | `0.144183` / `0.140847` |
| **42** | `mix` | **`0.95`** | `0.143555` | `0.140357` | `0.108842` | `0.103775` | `0.144183` / `0.140847` |
| **0** | `leaf` | **`0.95`** | `0.144366` | `0.145704` | `0.105662` | `0.103165` | `0.144756` / `0.144813` |
| **0** | `parent` | **`0.95`** | `0.144670` | `0.145680` | `0.107495` | `0.105596` | `0.144756` / `0.144813` |
| **0** | `mix` | **`0.95`** | `0.144462` | `0.145793` | `0.108966` | `0.106225` | `0.144756` / `0.144813` |
| **1** | `leaf` | **`0.95`** | `0.145071` | `0.144386` | `0.103297` | `0.101600` | `0.146375` / `0.144532` |
| **1** | `parent` | **`0.95`** | `0.144690` | `0.143487` | `0.105403` | `0.103735` | `0.146375` / `0.144532` |
| **1** | `mix` | **`0.95`** | `0.144969` | `0.144097` | `0.105566` | `0.103634` | `0.146375` / `0.144532` |
| **Mean ± SD** | `leaf` | `3/3 @ 0.95` | `0.144451 ± 0.000582` | `0.143580 ± 0.002622` | `0.104707 ± 0.001246` | `0.101860 ± 0.001196` | `0.145105 ± 0.001137` / `0.143397 ± 0.002213` |
| **Mean ± SD** | `parent` | `3/3 @ 0.95` | `0.144322 ± 0.000619` | `0.143167 ± 0.002686` | `0.107302 ± 0.001811` | `0.104525 ± 0.000962` | `0.145105 ± 0.001137` / `0.143397 ± 0.002213` |
| **Mean ± SD** | `mix` | `3/3 @ 0.95` | `0.144329 ± 0.000716` | `0.143416 ± 0.002782` | `0.107791 ± 0.001928` | `0.104545 ± 0.001457` | `0.145105 ± 0.001137` / `0.143397 ± 0.002213` |

---

## 4. TÓM TẮT CÁC PHÁT HIỆN THỰC NGHIỆM BỔ SUNG TRÊN TẬP VALIDATION

### 4.1. So sánh trực tiếp `CF`, `Leaf`, `Parent` và `Mix` (ở $g=0.5$ và $g^*$)

#### A. Bảng tổng hợp `overall` (Mean ± Sample SD qua 3 seeds)

| Dataset | Phương pháp | `Recall@10` | `NDCG@10` | `Recall@20` | `NDCG@20` | `Recall@100` | `NDCG@100` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`ml-100k`** | `CF` ($g=1.0$) | `0.190398 ± 0.001747` | `0.155478 ± 0.000553` | `0.299809 ± 0.000974` | `0.188628 ± 0.001053` | `0.659472 ± 0.000698` | `0.289660 ± 0.000797` |
| **`ml-100k`** | `leaf_g0.5` | `0.157991 ± 0.003702` | `0.122732 ± 0.003539` | `0.264748 ± 0.005689` | `0.154463 ± 0.003382` | `0.625836 ± 0.002558` | `0.254791 ± 0.002496` |
| **`ml-100k`** | `parent_g0.5` | `0.174564 ± 0.003125` | `0.133924 ± 0.002239` | `0.288202 ± 0.004622` | `0.169588 ± 0.001701` | `0.650995 ± 0.007290` | `0.270758 ± 0.002585` |
| **`ml-100k`** | `mix_g0.5` | `0.175765 ± 0.003167` | `0.135309 ± 0.003786` | `0.285296 ± 0.005344` | `0.169440 ± 0.004195` | `0.645575 ± 0.003150` | `0.270299 ± 0.003759` |
| **`ml-100k`** | `leaf_best_g` | `0.192944 ± 0.004629` | `0.157085 ± 0.001141` | `0.302951 ± 0.003425` | `0.191292 ± 0.000501` | `0.658486 ± 0.001815` | `0.291378 ± 0.000604` |
| **`ml-100k`** | `parent_best_g` | `0.193390 ± 0.002253` | `0.157144 ± 0.001013` | `0.302034 ± 0.004224` | `0.190441 ± 0.001190` | `0.660662 ± 0.002497` | `0.291408 ± 0.000379` |
| **`ml-100k`** | `mix_best_g` | `0.192409 ± 0.003819` | `0.156650 ± 0.000816` | `0.303630 ± 0.001500` | `0.190913 ± 0.000637` | `0.660755 ± 0.001427` | `0.291450 ± 0.000496` |
| **`ml-1m`** | `CF` ($g=1.0$) | `0.143397 ± 0.002213` | `0.145105 ± 0.001137` | `0.229004 ± 0.001083` | `0.168386 ± 0.001112` | `0.530443 ± 0.001614` | `0.252857 ± 0.000900` |
| **`ml-1m`** | `leaf_g0.5` | `0.101860 ± 0.001196` | `0.104707 ± 0.001246` | `0.168989 ± 0.002109` | `0.123584 ± 0.001307` | `0.440893 ± 0.001925` | `0.200770 ± 0.001025` |
| **`ml-1m`** | `parent_g0.5` | `0.104525 ± 0.000962` | `0.107302 ± 0.001811` | `0.169581 ± 0.001592` | `0.125735 ± 0.001811` | `0.435668 ± 0.002011` | `0.201655 ± 0.001334` |
| **`ml-1m`** | `mix_g0.5` | `0.104545 ± 0.001457` | `0.107791 ± 0.001928` | `0.174578 ± 0.002400` | `0.128103 ± 0.001980` | `0.445845 ± 0.002531` | `0.204963 ± 0.001432` |
| **`ml-1m`** | `leaf_best_g` | `0.143580 ± 0.002622` | `0.144451 ± 0.000582` | `0.230039 ± 0.002006` | `0.168265 ± 0.000370` | `0.529705 ± 0.001307` | `0.252431 ± 0.000249` |
| **`ml-1m`** | `parent_best_g` | `0.143167 ± 0.002686` | `0.144322 ± 0.000619` | `0.229237 ± 0.001781` | `0.168077 ± 0.000376` | `0.530137 ± 0.000516` | `0.252512 ± 0.000179` |
| **`ml-1m`** | `mix_best_g` | `0.143416 ± 0.002782` | `0.144329 ± 0.000716` | `0.230294 ± 0.001869` | `0.168344 ± 0.000328` | `0.530771 ± 0.000909` | `0.252699 ± 0.000180` |

#### B. Nhận xét chuyên môn từ phép đối chiếu 4 phương pháp
- **Tại mức trộn mạnh ($g = 0.5$):**
  - Cả hai thành phần `Parent` và `Mix` đều vượt rõ rệt so với `Leaf` trên `overall` ở cả hai dataset.
  - Việc tách riêng `Parent` cho thấy **phần lớn mức cải thiện tổng thể (`overall`) của `Mix` so với `Leaf` ở Top-10 đến từ độ ổn định phương sai thấp của prototype cấp cha (`Parent`)**: tại `@10`, `Mix (g=0.5)` chỉ nhỉnh nhẹ hơn `Parent (g=0.5)` (`NDCG@10`: `0.135309` so với `0.133924` trên `ml-100k`; `0.107791` so với `0.107302` trên `ml-1m`).
  - Tuy nhiên, khi mở rộng danh sách gợi ý lên `@20` và `@100` trên tập dữ liệu lớn `ml-1m`, **`Parent (g=0.5)` bị suy giảm khả năng thu hồi do làm phẳng đặc trưng quá mức** (`Recall@100 = 0.435668`, thấp hơn cả `Leaf = 0.440893`), trong khi **`Mix (g=0.5)` kết hợp cả hai cấp đạt `Recall@100 = 0.445845`** — vượt cả `Leaf` (`+0.004952`, $p = 3.97 \times 10^{-5}$) lẫn `Parent` (`+0.010177`, $p = 9.84 \times 10^{-14}$).
- **Khi quét hệ số trộn $g \in [0.25, 0.5, 0.75, 0.9, 0.95]$:**
  - Hiệu năng `overall` tăng đơn điệu khi $g$ tiến về $0.90 - 0.95$, khẳng định điểm cộng tác cá nhân hóa $s_{\text{CF}}(u, i)$ của BPR-MF đóng vai trò tín hiệu chính, còn điểm prototype phân cấp đóng vai trò **hiệu chỉnh nhẹ (light post-hoc regularization)** với trọng số $1 - g \in [0.05, 0.10]$.
  - Tại $g^*$ (chọn in-sample trên Validation): trên `ml-100k`, `mix_best_g` ($g^*=0.95$) đạt `NDCG@10 = 0.156650` (cao hơn nhẹ so với `CF = 0.155478`, $+0.75\%$, nhưng chưa đạt ý nghĩa thống kê trên `overall`, $p = 0.1059$); trên `ml-1m`, `CF` ($g=1.0$) vẫn giữ `NDCG@10` cao nhất (`0.145105` so với `0.144329` của `mix_best_g`, $p = 0.0133$), trong khi `mix_best_g` nhỉnh nhẹ ở `Recall@20` (`0.230294` so với `0.229004`) và `Recall@100` (`0.530771` so với `0.530443`).

---

### 4.2. So sánh 30 Cây Ngẫu Nhiên (`Random Tree Mix`) với Cây Phân Loại Chuẩn (`Convention Tree Mix`) tại $g = 0.5$

| Dataset | Nhóm mục | `Convention Mix (g=0.5)` `NDCG@10` | `Random Tree Mix (30 runs)` `NDCG@10` | Chênh lệch (`Conv - Rand`) | Kiểm định ghép cặp (`all_seeds_mean`: $t$, $p$) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **`ml-100k`** | `overall` | `0.135309 ± 0.003786` | `0.132711 ± 0.004055` | **`+0.002598`** (`+1.96%`) | $t = +1.9025,\ p = 0.0574$ (`Recall@10`: $+0.004533,\ p = 0.0119$) |
| **`ml-100k`** | `rare_leaf` | `0.075776 ± 0.004628` | `0.087523 ± 0.005471` | **`-0.011748`** (`-13.42%`) | $t = -5.6134,\ p = 2.91 \times 10^{-8}$ |
| **`ml-100k`** | `popular_leaf` | `0.133845 ± 0.002749` | `0.124750 ± 0.003538` | **`+0.009095`** (`+7.29%`) | $t = +6.9921,\ p = 5.45 \times 10^{-12}$ |
| **`ml-1m`** | `overall` | `0.107791 ± 0.001928` | `0.106307 ± 0.002153` | **`+0.001484`** (`+1.40%`) | $t = +2.8020,\ p = 0.00509$ (`Recall@10`: $+0.000472,\ p = 0.4850$) |
| **`ml-1m`** | `rare_leaf` | `0.057196 ± 0.002835` | `0.062255 ± 0.003681` | **`-0.005059`** (`-8.13%`) | $t = -6.6868,\ p = 2.54 \times 10^{-11}$ |
| **`ml-1m`** | `popular_leaf` | `0.103000 ± 0.000907` | `0.097732 ± 0.001598` | **`+0.005268`** (`+5.39%`) | $t = +10.7265,\ p = 1.37 \times 10^{-26}$ |

- **Phát hiện cốt lõi:**
  1. Trên `overall`, cây ngữ nghĩa `convention_tree.json` cao hơn trung bình 10 cây ngẫu nhiên có cùng phân bố kích thước `[4, 3, 2, 7, 2]`, đạt ý nghĩa thống kê ở `Recall@10` trên `ml-100k` ($p = 0.0119$) và ở `NDCG@10` trên `ml-1m` ($p = 0.00509$).
  2. Tuy nhiên, **khoảng cách giữa cây chuẩn và cây ngẫu nhiên khá nhỏ** (`+1.40%` đến `+1.96%` trên `NDCG@10`), nhỏ hơn nhiều so với khoảng cách giữa `Mix (g=0.5)` và `Leaf (g=0.5)` (`+10.25%` trên `ml-100k`, `+2.95%` trên `ml-1m`). Điều này chứng minh một phần đáng kể lợi ích của `Mix` đến từ **hiệu ứng giảm phương sai nhờ gộp nhóm trung bình (variance-reduction / shrinkage effect)** chứ không hoàn toàn nhờ ngữ nghĩa phân loại.
  3. Đặc biệt, sự phân tách theo `popular_leaf` và `rare_leaf` giải thích rõ cơ chế của cây chuẩn: cây chuẩn vượt rất xa cây ngẫu nhiên trên **`popular_leaf`** ($p \le 5.45 \times 10^{-12}$) nhờ gom đúng các thể loại phổ biến có tương quan cao (`Drama` + `Romance`; `Comedy` + `Musical`), nhưng lại **kém hơn cây ngẫu nhiên trên `rare_leaf`** ($p \le 2.91 \times 10^{-8}$) vì cây chuẩn gom tới 7 nhãn lá (bao gồm nhiều nhãn hiếm như `Film-Noir`, `Mystery`, `Fantasy`) vào chung một cụm khổng lồ `mystery_fantasy` bị chi phối bởi `Thriller` và `Sci-Fi`.

---

### 4.3. Phân tích sự đối lập cấu trúc giữa `rare_leaf` và `popular_leaf`

| Dataset | Nhóm mục | `CF` ($g=1.0$) `NDCG@10` | `Leaf (g=0.5)` `NDCG@10` | `Parent (g=0.5)` `NDCG@10` | `Mix (g=0.5)` `NDCG@10` | `Leaf (best g)` `NDCG@10` | `Mix (best g)` `NDCG@10` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`ml-100k`** | `rare_leaf` ($287$ phim) | `0.132196` | **`0.104210`** | `0.045036` | `0.075776` | **`0.137645`** | `0.134395` |
| **`ml-100k`** | `popular_leaf` ($721$ phim) | `0.123523` | `0.103488` | **`0.148507`** | `0.133845` | `0.123217` | **`0.124372`** |
| **`ml-1m`** | `rare_leaf` ($776$ phim) | `0.111270` | **`0.074980`** | `0.039890` | `0.057196` | **`0.111285`** | `0.110367` |
| **`ml-1m`** | `popular_leaf` ($2348$ phim) | `0.117309` | `0.087216` | **`0.115433`** | `0.103000` | `0.116535` | **`0.116634`** |

- **Quy luật đối lập nhất quán 100% trên cả hai dataset ($p < 10^{-11}$):**
  - Trên **`rare_leaf`** (các phim mang nhãn lá hiếm có support dưới trung vị): **`Leaf > Mix > Parent`** tại $g=0.5$. Prototype cấp cha (`Parent`) gộp nhãn lá hiếm vào các nhãn anh em có tần suất lớn gấp nhiều lần làm **pha loãng đặc trưng riêng của thể loại hiếm (parent dilution)**, khiến `Parent (g=0.5)` tụt xuống `0.045036` trên `ml-100k` và `0.039890` trên `ml-1m` (so với `Leaf (g=0.5)` đạt `0.104210` và `0.074980`). Ngay cả tại $g^*$ trên `ml-100k`, `mix_best_g` và `leaf_best_g` cũng cải thiện có ý nghĩa thống kê so với `CF` trên `rare_leaf` (`mix_best_g vs CF`: $+0.002200$, $p = 0.0162$).
  - Trên **`popular_leaf`** (các phim chỉ mang nhãn lá phổ biến): **`Parent > Mix > Leaf`** tại $g=0.5$. Các thể loại phổ biến đồng xuất hiện dày đặc hưởng lợi mạnh từ vector trung tâm cấp cha có phương sai cực thấp (`Parent (g=0.5)` đạt `0.148507` trên `ml-100k`, vượt cả `CF = 0.123523`).
  - **`Mix` đóng vai trò điểm cân bằng (trade-off):** Tại $g=0.5$, `Mix` phục hồi hơn một nửa mức suy giảm của `Parent` trên `rare_leaf` (`+68.3%` so với `Parent` trên `ml-100k`, `+43.4%` trên `ml-1m`) đồng thời giữ được phần lớn lợi thế của `Parent` so với `Leaf` trên `popular_leaf` (`+29.3%` so với `Leaf` trên `ml-100k`, `+18.1%` trên `ml-1m`).

---

### 4.4. Phân tích `Recall@100` và `Tail Recall@100` (`long_tail_1_10` và `very_few_1_5`)

| Dataset | Phương pháp | `overall` `Recall@100` | `warm_gt10` `Recall@100` | `long_tail_1_10` `Recall@100` | `very_few_1_5` `Recall@100` |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **`ml-100k`** | `CF` ($g=1.0$) | `0.659472 ± 0.000698` | `0.692976 ± 0.000605` | `0.070695 ± 0.018508` | `0.004425 ± 0.007664` |
| **`ml-100k`** | `leaf_g0.5` | `0.625836 ± 0.002558` | `0.652427 ± 0.003382` | `0.151084 ± 0.008074` | `0.056600 ± 0.011466` |
| **`ml-100k`** | `parent_g0.5` | `0.650995 ± 0.007290` | `0.678916 ± 0.008257` | `0.151653 ± 0.008657` | `0.044801 ± 0.011066` |
| **`ml-100k`** | `mix_g0.5` | `0.645575 ± 0.003150` | `0.672580 ± 0.003351` | **`0.158504 ± 0.011022`** | **`0.064712 ± 0.006753`** |
| **`ml-100k`** | `leaf_best_g` | `0.658486 ± 0.001815` | `0.691568 ± 0.001483` | `0.080879 ± 0.023879` | `0.004425 ± 0.007664` |
| **`ml-100k`** | `parent_best_g` | `0.660662 ± 0.002497` | `0.693748 ± 0.002267` | `0.081167 ± 0.024950` | `0.008112 ± 0.007094` |
| **`ml-100k`** | `mix_best_g` | **`0.660755 ± 0.001427`** | **`0.693954 ± 0.001122`** | `0.079741 ± 0.022607` | `0.004425 ± 0.007664` |
| **`ml-1m`** | `CF` ($g=1.0$) | `0.530443 ± 0.001614` | `0.539660 ± 0.001615` | `0.013147 ± 0.003995` | `0.001560 ± 0.002702` |
| **`ml-1m`** | `leaf_g0.5` | `0.440893 ± 0.001925` | `0.448001 ± 0.001936` | **`0.043934 ± 0.004884`** | **`0.013895 ± 0.006127`** |
| **`ml-1m`** | `parent_g0.5` | `0.435668 ± 0.002011` | `0.442921 ± 0.002041` | `0.030972 ± 0.005232` | `0.005460 ± 0.002702` |
| **`ml-1m`** | `mix_g0.5` | `0.445845 ± 0.002531` | `0.453139 ± 0.002534` | `0.038922 ± 0.003152` | `0.007975 ± 0.003179` |
| **`ml-1m`** | `leaf_best_g` | `0.529705 ± 0.001307` | `0.538873 ± 0.001279` | **`0.015919 ± 0.004309`** | `0.001560 ± 0.002702` |
| **`ml-1m`** | `parent_best_g` | `0.530137 ± 0.000516` | `0.539310 ± 0.000487` | `0.015590 ± 0.004056` | `0.001560 ± 0.002702` |
| **`ml-1m`** | `mix_best_g` | **`0.530771 ± 0.000909`** | **`0.539954 ± 0.000881`** | `0.015700 ± 0.004008` | `0.001560 ± 0.002702` |

- **Vì sao bổ sung `Recall@100` làm sáng tỏ bức tranh thực nghiệm:**
  - Ở ngưỡng hẹp `@10` và `@20`, các mục đuôi dài (`long_tail_1_10` và `very_few_1_5`) trên `ml-1m` bị hiện tượng sàn (`floor effect = 0.000000`) do thiên lệch độ phổ biến của BPR-MF đẩy toàn bộ phim ít tương tác xuống ngoài Top-20.
  - Khi mở rộng cửa sổ thu hồi lên **`Recall@100`**, tín hiệu đuôi dài xuất hiện rõ nét trên cả hai dataset:
    - Tại $g = 0.5$: điểm prototype nâng `long_tail_1_10 Recall@100` từ `0.070695` (`CF`) lên **`0.158504`** (`mix_g0.5`, gấp **2.24 lần**) trên `ml-100k`, và từ `0.013147` (`CF`) lên **`0.043934`** (`leaf_g0.5`, gấp **3.34 lần**) và **`0.038922`** (`mix_g0.5`, gấp **2.96 lần**) trên `ml-1m`. Tương tự, trên nhóm cực thưa `very_few_1_5`, `Recall@100` tăng từ `0.004425` (`CF`) lên **`0.064712`** (`mix_g0.5`, gấp **14.6 lần**) trên `ml-100k`, và từ `0.001560` (`CF`) lên **`0.013895`** (`leaf_g0.5`, gấp **8.9 lần**) trên `ml-1m`.
    - Tại $g^*$ ($0.90 - 0.95$): ngay cả khi giữ 95% trọng số `CF` để không làm mất hiệu năng `overall` (`mix_best_g` đạt `overall Recall@100 = 0.660755` trên `ml-100k` và `0.530771` trên `ml-1m`, đều cao hơn nhẹ so với `CF`), `mix_best_g` vẫn nâng `long_tail_1_10 Recall@100` từ `0.070695` lên **`0.079741`** (`+12.80%`, $t = +2.5449, p = 0.0116$, `8` user cải thiện / `0` user giảm) trên `ml-100k`, và từ `0.013147` lên **`0.015700`** (`+19.42%`, $t = +1.9474, p = 0.0521$, `4` user cải thiện / `0` user giảm) trên `ml-1m`.

---

### 4.5. Kết quả kiểm định ghép cặp trên từng User (`K01_extra_paired.csv`)

Kiểm định $t$ ghép cặp hai phía (`scipy.stats.ttest_rel`) được thực hiện nghiêm ngặt với **user là đơn vị quan sát độc lập** ($n = 934$ users trên `ml-100k`, $n = 6,027$ users trên `ml-1m` cho nhóm `overall`). Đối với dòng tổng hợp `all_seeds_mean`, điểm của mỗi user được lấy trung bình qua 3 seeds trước khi chạy kiểm định ghép cặp (tuyệt đối không gộp 3 seeds thành $3N$ quan sát giả tạo). Đối với cây ngẫu nhiên, điểm của mỗi `(seed, user)` được lấy trung bình qua 10 cây ngẫu nhiên trước khi đối chiếu với cây chuẩn.

| Cặp so sánh (`A vs B`) | Dataset | Nhóm mục ($n$ users) | Thước đo | `Mean A` | `Mean B` | `Mean Diff` | $t$-stat | $p$-value | `Improved / Worsened / Tied` |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Mix (g=0.5) vs Leaf (g=0.5)`** | `ml-100k` | `overall` ($934$) | `NDCG@10` | `0.135309` | `0.122732` | **`+0.012577`** | `+4.8896` | **`1.19e-06`** | `371 / 244 / 319` |
| **`Mix (g=0.5) vs Leaf (g=0.5)`** | `ml-100k` | `overall` ($934$) | `Recall@10` | `0.175765` | `0.157991` | **`+0.017773`** | `+5.3501` | **`1.11e-07`** | `262 / 136 / 536` |
| **`Mix (g=0.5) vs Leaf (g=0.5)`** | `ml-100k` | `overall` ($934$) | `Recall@100` | `0.645575` | `0.625836` | **`+0.019739`** | `+6.3101` | **`4.30e-10`** | `286 / 126 / 522` |
| **`Mix (g=0.5) vs Leaf (g=0.5)`** | `ml-100k` | `rare_leaf` ($672$) | `NDCG@10` | `0.075776` | `0.104210` | **`-0.028435`** | `-7.2396` | **`1.24e-12`** | `94 / 206 / 372` |
| **`Mix (g=0.5) vs Leaf (g=0.5)`** | `ml-100k` | `popular_leaf` ($857$) | `NDCG@10` | `0.133845` | `0.103488` | **`+0.030358`** | `+12.9273` | **`4.76e-35`** | `384 / 126 / 347` |
| **`Mix (g=0.5) vs Parent (g=0.5)`** | `ml-100k` | `overall` ($934$) | `NDCG@10` | `0.135309` | `0.133924` | `+0.001385` | `+0.5248` | `0.5998` | `322 / 294 / 318` |
| **`Mix (g=0.5) vs Parent (g=0.5)`** | `ml-100k` | `rare_leaf` ($672$) | `NDCG@10` | `0.075776` | `0.045036` | **`+0.030739`** | `+6.8559` | **`1.61e-11`** | `204 / 64 / 404` |
| **`Mix (g=0.5) vs Parent (g=0.5)`** | `ml-100k` | `popular_leaf` ($857$) | `NDCG@10` | `0.133845` | `0.148507` | **`-0.014662`** | `-7.1393` | **`2.00e-12`** | `172 / 338 / 347` |
| **`Parent (g=0.5) vs Leaf (g=0.5)`** | `ml-100k` | `overall` ($934$) | `NDCG@10` | `0.133924` | `0.122732` | **`+0.011192`** | `+2.5885` | **`0.00979`** | `358 / 302 / 274` |
| **`Mix (g=0.5) vs RandTree Mix`** | `ml-100k` | `overall` ($934$) | `NDCG@10` | `0.135309` | `0.132711` | `+0.002598` | `+1.9025` | `0.0574` | `400 / 352 / 182` |
| **`Mix (g=0.5) vs RandTree Mix`** | `ml-100k` | `overall` ($934$) | `Recall@10` | `0.175765` | `0.171232` | **`+0.004533`** | `+2.5188` | **`0.0119`** | `383 / 349 / 202` |
| **`Mix (best g) vs CF (g=1.0)`** | `ml-100k` | `overall` ($934$) | `NDCG@10` | `0.156650` | `0.155478` | `+0.001172` | `+1.6184` | `0.1059` | `266 / 214 / 454` |
| **`Mix (best g) vs CF (g=1.0)`** | `ml-100k` | `long_tail_1_10` ($211$) | `Recall@100` | `0.079741` | `0.070695` | **`+0.009046`** | `+2.5449` | **`0.0116`** | `8 / 0 / 203` |
| **`Mix (best g) vs CF (g=1.0)`** | `ml-100k` | `rare_leaf` ($672$) | `NDCG@10` | `0.134395` | `0.132196` | **`+0.002200`** | `+2.4103` | **`0.0162`** | `134 / 93 / 445` |
| **`Mix (g=0.5) vs Leaf (g=0.5)`** | `ml-1m` | `overall` ($6027$) | `NDCG@10` | `0.107791` | `0.104707` | **`+0.003084`** | `+4.1097` | **`4.01e-05`** | `1985 / 1663 / 2379` |
| **`Mix (g=0.5) vs Leaf (g=0.5)`** | `ml-1m` | `overall` ($6027$) | `Recall@10` | `0.104545` | `0.101860` | **`+0.002685`** | `+2.7818` | **`0.00542`** | `1234 / 1052 / 3741` |
| **`Mix (g=0.5) vs Leaf (g=0.5)`** | `ml-1m` | `overall` ($6027$) | `Recall@100` | `0.445845` | `0.440893` | **`+0.004952`** | `+4.1122` | **`3.97e-05`** | `1750 / 1466 / 2811` |
| **`Mix (g=0.5) vs Leaf (g=0.5)`** | `ml-1m` | `rare_leaf` ($4877$) | `NDCG@10` | `0.057196` | `0.074980` | **`-0.017784`** | `-16.4292` | **`4.46e-59`** | `660 / 1609 / 2608` |
| **`Mix (g=0.5) vs Leaf (g=0.5)`** | `ml-1m` | `popular_leaf` ($5688$) | `NDCG@10` | `0.103000` | `0.087216` | **`+0.015784`** | `+22.8065` | **`3.06e-110`** | `2220 / 1000 / 2468` |
| **`Mix (g=0.5) vs Parent (g=0.5)`** | `ml-1m` | `overall` ($6027$) | `NDCG@10` | `0.107791` | `0.107302` | `+0.000489` | `+0.5577` | `0.5771` | `1887 / 1833 / 2307` |
| **`Mix (g=0.5) vs Parent (g=0.5)`** | `ml-1m` | `overall` ($6027$) | `Recall@20` | `0.174578` | `0.169581` | **`+0.004998`** | `+4.2081` | **`2.61e-05`** | `1499 / 1295 / 3233` |
| **`Mix (g=0.5) vs Parent (g=0.5)`** | `ml-1m` | `overall` ($6027$) | `Recall@100` | `0.445845` | `0.435668` | **`+0.010177`** | `+7.4605` | **`9.84e-14`** | `1893 / 1502 / 2632` |
| **`Parent (g=0.5) vs Leaf (g=0.5)`** | `ml-1m` | `overall` ($6027$) | `NDCG@10` | `0.107302` | `0.104707` | **`+0.002595`** | `+1.9771` | **`0.0481`** | `2113 / 1923 / 1991` |
| **`Parent (g=0.5) vs Leaf (g=0.5)`** | `ml-1m` | `overall` ($6027$) | `Recall@100` | `0.435668` | `0.440893` | **`-0.005225`** | `-2.5941` | **`0.00951`** | `1828 / 2065 / 2134` |
| **`Mix (g=0.5) vs RandTree Mix`** | `ml-1m` | `overall` ($6027$) | `NDCG@10` | `0.107791` | `0.106307` | **`+0.001484`** | `+2.8020` | **`0.00509`** | `2789 / 2450 / 788` |
| **`Mix (best g) vs CF (g=1.0)`** | `ml-1m` | `overall` ($6027$) | `NDCG@10` | `0.144329` | `0.145105` | **`-0.000776`** | `-2.4750` | **`0.0133`** | `1674 / 1770 / 2583` |
| **`Mix (best g) vs CF (g=1.0)`** | `ml-1m` | `long_tail_1_10` ($457$) | `Recall@100` | `0.015700` | `0.013147` | `+0.002553` | `+1.9474` | `0.0521` | `4 / 0 / 453` |

---

### 4.6. Ghi nhận trung thực các hạn chế phương pháp luận

1. **Giới hạn độ sâu và độ chi tiết của cây phân loại (`18` lá → `5` node cha):** Cây quy ước trên MovieLens chỉ có 18 thể loại rộng, trong đó một số node cha gom rất nhiều thể loại không đồng nhất (như `mystery_fantasy` gom 7 lá từ `Sci-Fi`, `Thriller` đến `Film-Noir`, `Fantasy`). Sự mất cân bằng kích thước node cha làm tăng hiện tượng pha loãng (`parent dilution`) đối với các nhãn lá hiếm.
2. **Trọng số pha trộn cố định giữa hai cấp ($0.5\text{ Leaf} + 0.5\text{ Parent}$) và hệ số $g$ đồng nhất toàn cục:** Phương pháp `Mix` hiện tại gán trọng số bằng nhau ($0.5 / 0.5$) cho mọi phim và dùng chung một hệ số $g$ cho mọi mục, thay vì điều chỉnh thích nghi theo tần suất xuất hiện của nhãn lá (`leaf support`) hoặc độ thưa của mục (`item degree`).
3. **Bản chất hậu xử lý tuyến tính trên embedding đóng băng (Post-hoc Linear Scoring):** Các vector prototype được tính trực tiếp từ trung bình chuẩn hóa $L_2$ của các vector phim BPR-MF đóng băng. Do chính các vector phim của BPR-MF ở nhóm `very_few_1_5` chịu thiên lệch độ phổ biến từ quá trình huấn luyện cặp BPR, pha trộn tuyến tính hậu xử lý chỉ có thể dịch chuyển thứ hạng ở vùng `Top-100` (`Recall@100`) mà khó đưa các mục cực thưa vào `Top-10` nếu không sử dụng trọng số $1 - g$ lớn (như $g = 0.5$), vốn sẽ đánh đổi điểm `overall`.
4. **Quy mô hạt giống ngẫu nhiên ($n = 3$ seeds) và chọn tham số $g^*$ trên lưới rời rạc 5 điểm:** Lưới $G_{\text{grid}} = [0.25, 0.5, 0.75, 0.9, 0.95]$ cho thấy cực đại nằm sát biên $0.90 - 0.95$, và điểm số tại $g^*$ trên Validation chứa thiên lệch chọn mẫu in-sample nên bắt buộc phải được kiểm chứng độc lập trên tập Test.

---

## 5. BẢNG MÃ BĂM SHA-256 ĐẦY ĐỦ CỦA CÁC TỆP ĐÃ KHÓA

Toàn bộ **16 tệp kết quả thực nghiệm bổ sung trên Validation** (8 tệp tại `results/` và 8 tệp tại `results/ml-1m/`) cùng **3 tệp cấu hình/tham chiếu gốc** đã được băm kiểm chứng SHA-256 (đầy đủ 64 ký tự hex):

### 5.1. Tệp kết quả bổ sung trên Validation — MovieLens 100K (`results/`, 8 tệp)

| STT | Đường dẫn tệp | Số dòng dữ liệu / Kích thước | Mã băm SHA-256 (64 ký tự hex) |
| :-: | :--- | :---: | :--- |
| 1 | `results/K01_extra_validation.csv` | 126 dòng (`19,532` bytes) | `e131d6cf9767acbd83bc9263d3e77f892011c466175c55011db82c5300fe12b9` |
| 2 | `results/K01_extra_validation_summary.csv` | 42 dòng (`11,015` bytes) | `f624299839f54f8857cf85298d4614f08fb8d8aa0f58182a50c5b2b07d56a6a9` |
| 3 | `results/K01_extra_g_sweep.csv` | 270 dòng (`40,425` bytes) | `ac833eda760d2ef61ea047ec922ac49ad805f316d6a7cb0042f578984b4d42d8` |
| 4 | `results/K01_extra_g_sweep_summary.csv` | 90 dòng (`23,233` bytes) | `4f39a2d3e6626016d68d950f07e209ab2039f955a3dff82a4198718eb4bff995` |
| 5 | `results/K01_extra_random_trees.csv` | 180 dòng (`27,480` bytes) | `26a2a0838320edf124b0c8e78e8743180090101dbcf12960263cab744e6579a2` |
| 6 | `results/K01_extra_random_trees_summary.csv` | 6 dòng (`1,695` bytes) | `e432c21615e6ea3f6688e378aaf233f43f677059fff3cd36f7bff287b38b2809` |
| 7 | `results/K01_extra_paired.csv` | 720 dòng (`84,210` bytes) | `bf9e93361bfb2fcdfb0c1e5d42d6b81fb539ef3801d3104ed3ee29458353f7fe` |
| 8 | `results/K01_extra_metadata.json` | JSON (`4,619` bytes) | `0304662c7208299a4fb522ef1faf3ae2fb116fa48459324b7f09fd43e8d29ab1` |

### 5.2. Tệp kết quả bổ sung trên Validation — MovieLens 1M (`results/ml-1m/`, 8 tệp)

| STT | Đường dẫn tệp | Số dòng dữ liệu / Kích thước | Mã băm SHA-256 (64 ký tự hex) |
| :-: | :--- | :---: | :--- |
| 9 | `results/ml-1m/K01_extra_validation.csv` | 126 dòng (`19,538` bytes) | `115637b94cd0b60f48c84bbad5c1f9b90b95b33fe629a9c0ea9dca9125496723` |
| 10 | `results/ml-1m/K01_extra_validation_summary.csv` | 42 dòng (`11,015` bytes) | `1089fb65172384c3f19226ef6c156d68d7f069d845217e84b21f8c9d74235d33` |
| 11 | `results/ml-1m/K01_extra_g_sweep.csv` | 270 dòng (`40,425` bytes) | `8eeefbcc3e38db2e86f390ea3327e7fda1c5104d5490c458c9012aa3d737b293` |
| 12 | `results/ml-1m/K01_extra_g_sweep_summary.csv` | 90 dòng (`23,233` bytes) | `dd2011ffc33590d0ea9b05f71a4a8ae8a6ee88bc0c8161519c01065c63325fbc` |
| 13 | `results/ml-1m/K01_extra_random_trees.csv` | 180 dòng (`27,480` bytes) | `da310a8698a31e4d3625430da62562f5145f03a077be8aae14779f579a7ace7d` |
| 14 | `results/ml-1m/K01_extra_random_trees_summary.csv` | 6 dòng (`1,695` bytes) | `77d9e1d70a910eb17e10a821dd645c09246ebd8941eb4b2461e3b42bbb9e7b8d` |
| 15 | `results/ml-1m/K01_extra_paired.csv` | 720 dòng (`86,515` bytes) | `40835cec1d8773a97340e4b95e1ff472218802bbf9a8615223a23595be7c1813` |
| 16 | `results/ml-1m/K01_extra_metadata.json` | JSON (`4,622` bytes) | `b0d6a0175f1e91e41d529139b32b79318a71ba0fd849c61c985f67825b1133a8` |

### 5.3. Tệp cấu hình và tài liệu tham chiếu gốc (3 tệp)

| STT | Đường dẫn tệp | Kích thước | Mã băm SHA-256 (64 ký tự hex) |
| :-: | :--- | :---: | :--- |
| 17 | `configure/K01.txt` | `568` bytes | `8fffc157419de52d444ed271e06f8085a0cd759d9ae4bbf9a39c790673792bcb` |
| 18 | `report/K01_CONFIG_LOCK.md` | `8,503` bytes | `41245fc85e127305e6b1c7ef93a5ca00bcbf112168520891c9fa04af68c33fc1` |
| 19 | `metadata/convention_tree.json` | `1,494` bytes | `14aff615a6406f25cc97edac35816023c3a06143f747a59fd825498679257d48` |

---

## 6. CAM KẾT KHÓA CẤU HÌNH VÀ TRẠNG THÁI MỞ TẬP TEST BỔ SUNG

1. **Khóa toàn bộ tham số trước khi chạy Test:** Toàn bộ 9 giá trị $g^*$ trên `ml-100k` (Mục 3.1), 9 giá trị $g^*$ trên `ml-1m` (Mục 3.2), mốc cố định $g = 0.5$, 10 cây ngẫu nhiên cho mỗi seed và quy tắc phân nhóm `rare_leaf` / `popular_leaf` đã được khóa cố định trong `K01_extra_metadata.json` và văn bản này.
2. **Không tinh chỉnh hậu nghiệm trên Test:** Khi chạy `extra_K01.py --split test`, chương trình chỉ đọc đúng các giá trị $g^*$ đã lưu từ `K01_extra_metadata.json` (tuyệt đối không quét lại lưới $g$ trên tập Test).
3. **Trạng thái hiện tại:** Tập Test bổ sung (`results/K01_extra_test.csv` và `results/ml-1m/K01_extra_test.csv`) **chưa được mở** và sẵn sàng 100% để thực thi khi có lệnh tiếp theo.
