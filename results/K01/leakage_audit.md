# BIÊN BẢN KIỂM TRA CHỐNG RÒ RỈ DỮ LIỆU (DATA LEAKAGE AUDIT) – TUẦN 6 (MỐC 2)
**Đề tài:** K01 – So sánh prototype ở cấp phân loại rộng và hẹp  
**Sinh viên thực hiện:** Nguyễn Minh Thái (MSSV: 12423031, SV1)  
**Ngày kiểm tra:** 06/11/2026  

---

## 1. Bảng kiểm tra 6 tiêu chí chống rò rỉ dữ liệu

| STT | Hạng mục kiểm tra | Cơ chế bảo vệ trong mã nguồn | Kết quả kiểm chứng thực tế | Trạng thái |
|:---:|---|---|---|:---:|
| **1** | **Prototype chỉ sử dụng train embeddings và metadata được phép** | - Vector phim `items` được trích xuất đóng băng từ `best_validation_model.pt` (`posthoc.frozen_embeddings`), vốn chỉ được huấn luyện trên các cặp dương của `dataset_verify/ml-100k/train.txt`.<br>- Metadata chỉ dùng `metadata/ml-100k/item_genres.csv` (18 thể loại gốc từ `u.item`, bỏ `unknown`) và `metadata/convention_tree.json` (cây quy ước đã khóa trước khi chạy). | Không có bất kỳ tương tác nào của `validation.txt` hay `test.txt` tham gia vào việc học vector `U`, `V` hoặc tính tâm `label_prototypes`. | **ĐẠT** |
| **2** | **Train counts chỉ được tính từ tập Train** | - Hàm `dataset.item_train_counts()` trong `utility/utility_data/data_loader.py` tính `self.user_item_net.sum(axis=0)`, trong đó `self.user_item_net` chỉ được dựng từ `self.train_user` và `self.train_item` (`train.txt`).<br>- Trong `P.label_prototypes(item_vectors, item_labels, train_counts)`, mặt nạ lọc phim là `(np.asarray(train_counts) > 0)[:, None]`. | Tổng `counts.sum() = 38,067` khớp tuyệt đối với số tương tác dương của `train.txt`. Mọi phim trong danh mục G1 đều có `train_counts >= 1`. | **ĐẠT** |
| **3** | **Validation không tham gia tính Prototype** | - Tập `validation.txt` (5.448 tương tác) chỉ được nạp vào `dataset.validation_dict` để làm tập đích đánh giá (`targets`) trong `batch_test.compute_rankings(..., split="validation")` và để chọn epoch dừng sớm cho BPR-MF nền.<br>- Không có bất kỳ hàm nào trong `models/K01_two_level.py` hay `utility/utility_function/prototype.py` truy cập `validation_dict` hoặc `validation_user`/`validation_item`. | Kiểm tra mã nguồn `K01_two_level.py` và `prototype.py`: hoàn toàn độc lập với tập Validation. | **ĐẠT** |
| **4** | **Test không được mở ở Tuần 6** | - Tệp `tools/experiments/run_K01.py` đã được bổ sung tham số dòng lệnh `--splits` và được gọi với `--splits validation`.<br>- Khi chạy với `--splits validation`, vòng lặp chỉ đi qua `split = "validation"`, không gọi `common.evaluate(..., "test")` và không sinh tệp `results/K01_test.csv`. | Kiểm tra thư mục `results/`: chỉ có `K01_validation.csv`, `K01_tree_coverage.csv`, `K01_node_support.csv`; hoàn toàn **chưa có `K01_test.csv`**. Bài test `TC3` vẫn ở trạng thái `SKIPPED (CHƯA CÓ KẾT QUẢ: results/K01_test.csv)`. | **ĐẠT** |
| **5** | **Không sử dụng Test để lựa chọn phương pháp hoặc cấu hình** | - Hệ số trộn $g = 0.5$ (`mix_g = 0.5`), danh sách phương pháp `methods = ["CF", "leaf", "mix"]` và cây `convention_tree.json` đã được cố định từ trước theo quy định của phiếu đề tài K01.<br>- Mọi phân tích và quyết định khóa cấu hình cho Tuần 7 đều dựa 100% trên `results/K01_validation.csv`. | Không có bất kỳ phép tinh chỉnh siêu tham số (hyperparameter tuning) hay thay đổi nhánh cây nào dựa trên tập Test. | **ĐẠT** |
| **6** | **Cùng Checkpoint, cùng Ứng viên, cùng Mặt nạ và cùng Phá hòa giữa các phương pháp trong mỗi Seed** | - Trong `run_K01.py`, với mỗi `seed` $\in \{42, 0, 1\}$, `bundle = common.load_base("BPRMF", seed, tag="base")` và `users, items = posthoc.frozen_embeddings(bundle)` được nạp **một lần duy nhất** ở vòng lặp ngoài, sau đó dùng chung cho cả 3 phương pháp `CF`, `leaf`, `mix`.<br>- Cả 3 phương pháp đều đi qua `common.evaluate(...)` với cùng `candidate_policy = "all"`, cùng mặt nạ loại trừ dương train (`get_user_pos_items_for_evaluation(..., "validation")`), và cùng hoán vị phá hòa `tiebreak_seed = 12345`. | Kiểm tra cột `checkpoint`, `users`, `targets`, `items` trong `results/K01_validation.csv`: khớp nhau tuyệt đối giữa `CF`, `leaf`, `mix` trên từng seed (`overall`: 934 users, 5.448 targets, 858 items). | **ĐẠT** |

---

## 2. Ghi chú học thuật về quy ước "Tự đóng góp" (Self-contribution) trong Giao thức G2
Theo tài liệu lõi `utility/utility_function/prototype.py` (dòng 4–5):
> *"Prototype của thể loại $c$ = trung bình vector các phim có số đếm train > 0 thuộc $c$; mỗi phim góp đúng một lần. Một phim đa nhãn góp vào nhiều thể loại. (Prototype chứa vector của chính phim train: đây là quy ước tự đóng góp, không phải rò rỉ test, nhưng phải ghi rõ trong báo cáo.)"*

- **Giải thích:** Khi tính tâm $\mathbf{p}_c$ của thể loại $c$, vector $\mathbf{e}_i$ của chính phim $i \in \mathcal{S}_c$ cũng nằm trong tổng trung bình $\frac{1}{|\mathcal{S}_c|} \sum_{j \in \mathcal{S}_c} \mathbf{e}_j$. Vì $\mathbf{e}_i$ chỉ được học từ tập Train và nhãn thể loại là thuộc tính tĩnh của phim (không phụ thuộc vào tương tác Validation/Test của người dùng), nên đây là **quy ước tự đóng góp hợp lệ của giao thức G2**, hoàn toàn không gây rò rỉ nhãn đích Validation hay Test.

