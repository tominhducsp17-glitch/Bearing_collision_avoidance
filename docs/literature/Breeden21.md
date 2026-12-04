# Breeden21: CBF trong hệ lấy mẫu dữ liệu

J. Breeden, K. Garg, D. Panagou, "Control Barrier Functions in Sampled-Data Systems", arXiv:2103.03677v2 [math.OC], 16/6/2021.
File: `papers/2_lien_quan/2103.03677v2.pdf`. Trang đầu không ghi nơi đăng và không có DOI.
[không chắc] Đường dẫn code ở chú thích 2 có thư mục ".../2021/L-CSS", gợi ý IEEE Control Systems Letters. Đây không phải thông tin xuất bản.

## (1) Bài toán
Bảo đảm bất biến tiến của tập an toàn khi bộ điều khiển là ZOH (hằng từng đoạn, bước T cố định). Thỏa điều kiện CBF liên tục chỉ tại các thời điểm lấy mẫu là không đủ (mục I, sau (4)).

## (2) Mô hình ở từng tầng
- Hệ affine ẋ = f(x) + g(x)u (1), với U compact. Không nhiễu.
- Tập an toàn S = {h(x) ≤ 0} (2). Lưu ý dấu ngược với quy ước h ≥ 0.

## (3) Kiến trúc
Một tầng: QP u = argmin ‖u − u_nom‖ với u thuộc K_zoh, tập thỏa (5) (20).

## (4) Công cụ an toàn
CBF có thêm margin rời rạc hóa, ràng buộc cứng.
- **Dạng chung (5), (7):** L_f h(x_k) + L_g h(x_k)u_k ≤ φ(T, x_k), với φ = α(−h) − ν(T, x).
- **Bốn dạng margin:**
  - ν0 (theo [5], Bổ đề 2): l1 Δ/l2 (e^{l2 T} − 1);
  - ν1 = l1 T Δ (Định lý 1, Hệ quả 1). Dựa trên Bổ đề 3, ‖x(kT + τ) − x_k‖ ≤ τΔ;
  - ν2 = sup υ(x, z, u) (Định lý 2);
  - ν3 = (T/2)η, với η là chặn của ḧ (Định lý 3, từ CBF rời rạc tuyến tính hóa, α(λ) = (γ/T)λ).
- **Hai thước đo mức bảo thủ:** controller margin ν (Định nghĩa 1) và physical margin δ(T) (Định nghĩa 2), tức độ co thực tế của tập an toàn.

## (5) Bất định đối với an toàn
- Chính là đối tượng của bài: sai số do lấy mẫu và ZOH.
- Không xét nhiễu và sai số mô hình. Bài chỉ nhắc rằng [9], [10] có xét bất định.

## (6) Khả thi khi có giới hạn đầu vào
- U compact được dùng để chặn Δ và u_max.
- Bài nêu rằng margin lớn có thể đòi đầu vào ngoài U, làm CBF không dùng được (sau Định nghĩa 1). Không có định lý khả thi.
- Mô phỏng: φ0, φ1 làm unicycle quay khỏi đích; φ0, φ1, φ2 (toàn cục) làm QP của tàu vũ trụ không thỏa được (5) (mục IV).

## (7) Deadlock
Không bàn.

## (8) Co giãn/biến dạng đội hình
Không áp dụng.

## (9) Các định lý/bổ đề
- **Bổ đề 2 (theo [5]):** φ0 giải Bài toán 1. Cần S compact, α Lipschitz, và các hằng số Lipschitz của L_f h, L_g h, α.
- **Định lý 1 và Hệ quả 1:** φ1 (cục bộ và toàn cục) giải Bài toán 1; ν1 ≤ ν1g < ν0g.
- **Định lý 2 và Hệ quả 2:** φ2; ν2 ≤ ν1 (Nhận xét 2).
- **Định lý 3 và Hệ quả 3:** φ3, với γ ∈ (0, 1].
- **Định lý 4:** ν3 ≤ ½ν1. Margin vật lý δ3 tỉ lệ T², còn δ0, δ1 tỉ lệ T.

## (10) Mô phỏng
- **Unicycle tránh vật cản:** ρ = 10, σ = 1, u1 ∈ [0, 5], u2 ∈ [−0.25, 0.25].
- **Tàu vũ trụ hướng trỏ:** θ = π/5, µ = 100, ‖u‖∞ ≤ 0.01, ‖ω‖∞ ≤ 0.2.
- **Thiết lập:** T = 0.1; α(λ) = λ, γ = 1; giải bằng OSQP.
- **Bảng I (margin điều khiển toàn cục tại T = 0.1):** unicycle ν0 ≈ 1.3e50, ν1 570, ν2 0.69, ν3 0.13. Tàu vũ trụ: 14.2 / 2.95 / 0.88 / 0.12.
- **Bảng II:** margin vật lý theo T ∈ {0.1, 0.01, 0.001}.
- **Hành lang hẹp 0.3 đơn vị (Hình 7):** chỉ φ3 đi qua được.
- **Chỉ số:** quỹ đạo, ν(t), h(t), và thời gian tối ưu hóa trực tuyến (0.018–0.071 s).
- **Baseline:** φ0 của [5].

## (11) Những gì bài không nói rõ
- Cách dùng cho HOCBF (bậc tương đối 2). Các điều kiện được viết cho h có bậc tương đối 1 theo u.
- Hằng số Lipschitz cho hệ nhiều tác tử.

## (12) Liên hệ với dự án [suy luận]
- [suy luận] Ta giải QP mỗi bước dt rồi giữ Π hằng trong bước (ZOH). Nếu muốn phát biểu an toàn "cho mọi t" thì phải thêm margin dạng ν (bài này), hoặc dựa vào thực tế là dt = 1e−3 nhỏ.
  - Với tàu ảo tích phân kép và h = ‖Δp‖² − D², ḧ bị chặn nhờ chặn gia tốc a_max và chặn vận tốc. Vì vậy ν3 = (T/2)η tính được dạng đóng.
  - Bài cảnh báo rằng các dạng margin toàn cục có thể lớn tới mức vô dụng (ν0 ≈ 1e50).
- [suy luận] Định nghĩa "physical margin" δ(T) giúp định lượng mức co của tập an toàn. Margin ε (sai số bám) của ta có cùng vai trò, nhưng cho nguồn bất định khác. Có thể gộp cả hai vào D_ij.
