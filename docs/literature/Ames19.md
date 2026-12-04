# Ames19: CBF, lý thuyết và ứng dụng (bài tổng quan)

A. D. Ames, S. Coogan, M. Egerstedt, G. Notomista, K. Sreenath, P. Tabuada, "Control Barrier Functions: Theory and Applications", arXiv:1903.11199v1 [cs.SY], 27/3/2019.
File: `papers/2_lien_quan/1903.11199v1.pdf`. Trang đầu không ghi nơi đăng và không có DOI.

## (1) Bài toán
Tổng quan về CBF: lịch sử, nền tảng (CBF, điều kiện cần và đủ, CBF-QP, CLF-CBF-QP), CBF khi có ràng buộc chấp hành (mục III), CBF mũ cho bậc tương đối cao (mục IV), và các ứng dụng (mục V).

## (2) Mô hình ở từng tầng
Hệ affine ẋ = f(x) + g(x)u (1), với u ∈ U. Phần ứng dụng: robot đi bộ trên đá, ACC và giữ làn, Segway, đội robot tự hành dài hạn (mục V-A đến V-D).

## (3) Kiến trúc
CBF-QP một tầng, bộ lọc tối thiểu quanh k(x) (mục II-C). CLF-CBF-QP có slack δ trên CLF để bảo đảm QP khả thi.

## (4) Công cụ an toàn
- **CBF (Định nghĩa 2):** sup_u [L_f h + L_g h u] ≥ −α(h), với α thuộc lớp K∞ mở rộng (7).
- **Barrier nghịch đảo (Nhận xét 3):** B → ∞ ở biên.
- **CBF-QP:** min ‖u − k(x)‖² với ràng buộc (7). Không có chặn đầu vào thì có lời giải dạng đóng (min-norm).
- **CBF có ràng buộc chấp hành (mục III):** h(x) = inf_τ ρ(φ_β(τ, x)) dọc quỹ đạo của một "thao tác né danh định" β (12) (Định lý 4). Có biến thể tìm h bằng SOS (Mệnh đề 5).
- **CBF mũ (mục IV):** η_b = [h, ḣ, …, h^{(r−1)}], ràng buộc µ ≥ −K_α η_b (17)–(18).
- **Đội robot (mục V-D):** h_s = ‖p_i − p_j‖² − Δ² (25), gộp bằng min với ràng buộc năng lượng (22). QP có slack trên ràng buộc nhiệm vụ (26).

## (5) Bất định đối với an toàn
Nhận xét 6: Định lý 2 cho C ổn định tiệm cận, nên nhiễu hay sai mô hình đẩy ra ngoài thì trạng thái được kéo về. Bài trích [22] (tính bền của CBF), không phân tích thêm. Không xét lấy mẫu.

## (6) Khả thi khi có giới hạn đầu vào
- Mục III: khi tập cho phép A không làm bất biến được vì U bị chặn, thì dựng h từ quỹ đạo của một thao tác né β luôn nằm trong U.
- Định lý 4: h là CBF, C ⊆ A, và β ∈ K_cbf. Đây là một lời giải cho câu hỏi khả thi: β luôn là nghiệm. Giả thiết: tồn tại x* duy nhất đạt infimum, và f + gβ khả vi liên tục.
- Bài lưu ý tính h và gradient của nó tốn kém khi số chiều lớn.

## (7) Deadlock
Không bàn.

## (8) Co giãn/biến dạng đội hình
Không áp dụng.

## (9) Các định lý/bổ đề
- **Định lý 1:** CLF cho ổn định tiệm cận.
- **Định lý 2:** h là CBF và ∂h/∂x ≠ 0 trên ∂C thì u Lipschitz thuộc K_cbf làm C an toàn và ổn định tiệm cận. Nhận xét 5: cần 0 là giá trị chính quy.
- **Định lý 3:** điều kiện cần. C compact, an toàn được, thì h là CBF.
- **Định lý 4:** CBF dựng từ thao tác né β.
- **Mệnh đề 5:** SOS.
- **Mục IV:** điều kiện chọn K_α cho CBF mũ, theo nội dung có trong bài.

## (10) Mô phỏng
Không có một mô phỏng thống nhất; mỗi ứng dụng tóm tắt từ bài gốc. Ví dụ: Segway bị đá vẫn giữ an toàn (mục V-C); đội robot giám sát môi trường kèm ràng buộc năng lượng (mục V-D).

## (11) Những gì bài không nói rõ
Đây là bài tổng quan, không có phần chứng minh mới. Không nói về sai số bám giữa tầng lập kế hoạch và tầng thực thi, cũng không nói về lấy mẫu rời rạc.

## (12) Liên hệ với dự án [suy luận]
- [suy luận] Định nghĩa h_s = ‖Δp‖² − Δ² cho cặp robot (25) và CBF-QP tập trung là nền mà ta dùng. Không có gì mới ở mức này.
- [suy luận] Mục III (CBF dựng từ thao tác né β, Định lý 4) là một đường để có khả thi chặt khi có chặn gia tốc. Với tàu ảo tích phân kép, β = phanh tối đa cho h dạng đóng; đây là ý của Wang17 (h dạng phanh). Đây là ứng viên lý thuyết cho mục "khả thi" của ta.
- [suy luận] CBF mũ ở mục IV tương đương HOCBF tuyến tính (xem Xiao19, Nhận xét 4), đã có trong code.
