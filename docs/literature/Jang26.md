# Jang26: điều hướng an toàn từng tác tử cho tập thể robot điều khiển bằng một trường affine phát chung

S. Jang, S. Ceron, W. Xiao, "Per-Agent-Safe Navigation of Globally Driven Robot Collectives via Affine Field Design", arXiv:2611.17859v1 [cs.RO], 13/11/2026. 9 trang. Tác giả: NTU Singapore (Jang, Xiao) và U. Michigan (Ceron).
**Đã đọc PDF toàn văn** (`papers/2_lien_quan/2611.17859v1.pdf`, 1/12/2026). Ghi chú cũ lấy từ bản HTML; bản này thay thế. Bản v1 trên arXiv, chưa thấy ghi nơi nộp.

## (1) Bài toán
- Tập thể robot kiểu swarmalator, N = 50 robot, trong không gian 2D hoặc 3D.
- Một **tín hiệu phát chung** duy nhất (broadcast) điều khiển cả chuyển động, độ co giãn và an toàn. Robot không nhận được lệnh riêng.
- Mục tiêu (Problem 1): tìm (s0, g) để tập thể đi qua môi trường có vật cản mà không robot nào va tường.

## (2) Mô hình
- Robot là điểm, **động học bậc 1** (1): ẋ_i là tổng các tương tác hút và đẩy với láng giềng, có nhân cắt σ và pha θ_i theo kiểu Kuramoto (2).
- Không có quán tính, không nhiễu. Mục VII ghi: "nếu robot có quán tính thì barrier vị trí có bậc tương đối 2, nên phải đổi công thức [15]".

## (3) Kiến trúc
- Một bộ điều khiển trung tâm quan sát mọi robot, giải **một QP lồi** cho mỗi tập thể (6), với D + 1 biến (s0, g).
- Trường affine (3): J_i = λ(s0 + gᵀ(x_i − µ)). s0 nâng hoặc hạ mọi hệ số ghép, từ đó đặt kích thước. g tạo chênh lệch ghép giữa hai phía của tập thể, và qua tính không thuận nghịch thì đẩy tâm đi.
- Mệnh đề 1: µ̇ = −M g, ρ̇ = Φ + s0 Ψ + gᵀξ với Ψ < 0. Cả hai **affine theo (s0, g)**, nên barrier trên vị trí có bậc tương đối 1.

## (4) Công cụ an toàn
QP (6): chi phí ((s0 − s0,nom)/J_ceil)² + (r_max‖g − g_nom‖/J_ceil)², không có trọng số. Ba nhóm ràng buộc cứng, **mỗi robot một hàng**:
- **Tường:** h_i = nᵀ(x_i − p) − d_wall (7), và ḣ_i = nᵀF_i + s0(nᵀw_i) + gᵀ[q_i(nᵀw_i)] ≥ −γh_i (8). Ở đây F_i là phần vận tốc **không phụ thuộc điều khiển**.
- **Ngân sách:** |s0 + gᵀq_i| ≤ J_ceil/λ. Chỉ cần đặt ở các đỉnh của bao lồi, nên số hàng tăng như √N.
- **Gắn kết** (9): h_coh = r_cap(x) − ‖x_i − µ‖ ≥ 0. r_cap là nửa bề rộng tự do tại chỗ trừ d_wall, tức một chặn kích thước lấy từ hình học. Nhờ hàng này, tập thể co trước khi tới chỗ hẹp. Thiếu nó, robot ở mép vướng vào rìa lối vào (Hình 2).

## (5) Bất định
- Không xét sai số bám, tầng thấp hay nhiễu.
- Mục VII thừa nhận: CBF viết cho thời gian liên tục nhưng bộ điều khiển chạy rời rạc, và khoảng hở này chưa được hình thức hóa. Chưa có thí nghiệm phần cứng.
- Ánh xạ từ cường độ trường sang hệ số ghép chưa được kiểm.

## (6) Khả thi
- **Không có định lý khả thi cho QP** (6), cũng không có bàn luận về khả năng QP vô nghiệm.
- Mục V có một lập luận **tĩnh**: tịnh tiến thuần (g chung) không qua được hành lang hẹp hơn tập thể, vì hai robot sát hai tường đòi nᵀu ≥ b1 và −nᵀu ≥ b2, chỉ đồng thời thỏa khi b1 + b2 ≤ 0. Bài kiểm điều này bằng một LP.
- Mệnh đề 3: W_min là bề rộng mà bán kính cân bằng ở độ nén cực đại s0* = J_ceil/λ không còn lọt. Khi W → W_min, thời gian đi qua t ∝ 1/c(W), với c = J_ceil/λ − s0^req là phần dư cho lực đẩy.
- [suy luận] Ở (s0, g) = (0, 0), ḣ_i = nᵀF_i, tức phần động học tự tổ chức. Đại lượng này không nhất thiết ≥ −γh_i, nên **không có điểm khả thi hiển nhiên** kiểu "đứng yên" như ở ta.

## (7) Deadlock
- Không có cơ chế phát hiện hay thoát.
- Bảng I cho ba vùng. W ≤ 1.600: chặn gắn kết không thỏa, tập thể đứng yên. W từ 1.620 đến 1.670: không tới đích (thời gian phân kỳ). W ≥ 1.680: qua được, không va chạm.

## (8) Co giãn
- **Kích thước là biến quyết định của QP an toàn.** Nhận xét 1 ghi nguyên văn: "s0 becomes a decision variable of the same QP that enforces the wall conditions". Kích thước đổi ở mọi bước theo hình học tại chỗ, **không cần lịch định trước** (khác [16]).
- Đây là swarm tự tổ chức: **không giữ hình dạng**. Robot còn luân chuyển từ trước ra sau khi tập thể tiến (Hình 1(iii)).
- Co và đẩy **dùng chung một ngân sách** ghép, nên càng co thì tốc độ tối đa càng giảm (10).
- Bài phê phán cách đặt tham số kích thước vào HOCBF ([13], [17]): kích thước có quay lại vòng kín, nhưng phải trả bằng một đầu vào tích phân thêm. Đây cũng là kiểu làm của Zha24.

## (9) Kết quả chính
Năm mệnh đề, **không có định lý**:
- **Mệnh đề 1:** động học của tâm và mômen bậc hai, affine theo (s0, g).
- **Mệnh đề 2:** ma trận gain nội bộ M_a nửa xác định dương, và xác định dương khi các hướng cặp phủ R^D. Hạng tử chéo giữa hai tập thể bị bỏ khỏi QP.
- **Mệnh đề 3:** W_min và thời gian phân kỳ t ∝ 1/c.
- **Mệnh đề 4:** dải khả thi của tỉ lệ λ2/λ1, phần dư cực đại ở tỉ lệ bằng 1.
- **Mệnh đề 5:** chặn số tập thể tách được bằng nhãn pha (C = I chỉ khi M ≤ 2).

## (10) Mô phỏng
- **Hành lang thẳng, quét W:** W_min dự đoán là 1.636, quan sát rơi vào (1.670, 1.680], tức lệch dưới 3 %. Thời gian khớp t = 25.58/c − 2.37 với R² = 0.99993. min h_i = −2.2·10⁻⁵ (sai số của bộ giải).
- **Mê cung 2D và 3D**, so với cách "tịnh tiến chung và co theo lịch" của [16], cài lại trên mô hình của họ. Cách của [16] va tường và sàn hàng chục đến hơn trăm lần mỗi seed ở vách 3D; cách của họ không va lần nào.
- **Hai tập thể qua giao lộ** với lệch pha π: đạt 3/3 seed ở tỉ lệ bề rộng 3.5. Ở tỉ lệ 3.0 thì 1/3 seed va tường. Ba tập thể không qua được.
- Không có baseline CBF từng robot. [15] được nêu trong phần giới thiệu, không được chạy lại.

## (11) Không nói rõ
- Bảo đảm khả thi của QP.
- Quán tính và bậc tương đối 2.
- Sai số bám và tầng thấp.
- Biên cho lấy mẫu rời rạc.
- Phần cứng.
- Tính liên thông (mục VII: chặn gắn kết không đủ để bảo đảm liên thông).
- Ngưỡng vỡ J/B ≈ 0.5 chỉ là quan sát, chưa giải thích.

## (12) Liên hệ [suy luận]
- [suy luận] **Đụng trực tiếp ý "kích thước là biến quyết định của QP an toàn, CBF cứng cho từng tác tử, qua lối hẹp mà không cần lịch co giãn".** Ý này không còn là của riêng ta. Cấu trúc của hai bài cũng rất giống nhau:
  - µ̇ = −Mg ứng với ċ = κv_c;
  - ρ̇ affine theo s0 ứng với ṡ = βs;
  - hàng tường (8) affine theo (s0, g) ứng với hàng hazard g·(κv_c + βr_k) ≥ −αh.
- [suy luận] Điểm khác của ta, xếp theo độ chắc:
  1. **Định lý khả thi** (Định lý 1, thm:feasibility). Ở ta, đội hình đích là động học thuần, nên (β, κ) = (0, 0) làm đích đứng yên và luôn là một nghiệm; có thêm (ii) chặn dưới của κ* và (iii) điều kiện B1–B3 theo độ dốc của kênh. Ở Jang26, (0, 0) không làm tập thể đứng yên (còn F_i), nên không có điểm khả thi hiển nhiên, và bài cũng không có định lý khả thi. Mệnh đề 3 của họ là điều kiện tĩnh về bề rộng; B3 của ta là điều kiện động theo tốc độ thắt của kênh.
  2. **Giữ hình dạng:** đội hình bearing, đích tuyến tính theo leader, hình dạng giữ đúng (bổ đề động học của đích). Jang26 là swarm tự tổ chức, kèm điều kiện hiệu lực "còn gắn kết" (Nhận xét 1) chỉ kiểm bằng thực nghiệm.
  3. **Tàu ảo bậc 2 có HOCBF ở follower, tàu thật có tầng thấp học được, biên ε** (Định lý 2, thm:safety). Jang26 chỉ có điểm bậc 1 và tự nêu quán tính là việc chưa làm.
  4. **κ tách khỏi β:** tốc độ tiến là một biến riêng, cộng với phát hiện và thoát deadlock theo sự kiện. Ở Jang26, co và đẩy chia nhau một ngân sách, và khi kẹt thì tập thể đứng yên mà không có cơ chế thoát.
  5. Mô hình tàu 3 bậc tự do có nhiễu; có baseline CBF từng tàu.
- [suy luận] **Ý của Jang26 ta có thể mượn (có trích):** hàng gắn kết r_cap lấy từ hình học để co **trước** khi tới chỗ hẹp. Ta đang dùng hàng bậc 1 với α, nên co phản ứng; S1 hiện vẫn qua được nhờ đoạn vát đủ dài (B3).
- [suy luận] **Trong bài phải:**
  - trích Jang26;
  - không nhận "kích thước là biến của QP" là mới;
  - nhận phần "định lý khả thi + giữ hình dạng bearing + κ/deadlock + cascade với tầng thấp học được, có ε".
- [suy luận] **[15] của Jang26** (Xu, Xiao, Ceron, RA-L 11(2), 2026, "Navigation of robotic swarmalators with dynamics and constraints"): theo lời Jang26, bài này có động học (quán tính) và hai chế độ. Chế độ toàn cục coi tập thể là một quả cầu có biên cố định, chỉ tịnh tiến, nên không qua được lối hẹp. Chế độ cục bộ cho mỗi robot một lệnh vận tốc. Vậy [15] không có kích thước là biến QP; mức đụng ước là **trung bình** (CBF có động học cho tập thể). Nên có PDF trước khi viết related work, nhưng không chặn việc báo cáo thầy.
- Các bài khác của cùng nhóm, nêu theo lời Jang26 (chưa đọc):
  - [13] Ceron, Xiao, Rus, ICRA 2024: kích thước đặt trong HOCBF, có đầu vào tích phân.
  - [16] Ceron et al., Nat. Commun. 2026: co theo lịch định trước.
