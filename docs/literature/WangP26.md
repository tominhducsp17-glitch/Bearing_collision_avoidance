# WangP26: RL tối ưu cho bám đội hình UAV có ràng buộc an toàn

P. Wang, C. Yu, F. Deng, J. Chen, "Reinforcement Learning-Based Optimal Formation Tracking for UAVs With Safety Constraints", IEEE Trans. Neural Networks and Learning Systems 37(6), 2026, tr. 2969–2980. DOI 10.1109/TNNLS.2025.3643630.
File: `papers/2_lien_quan/Reinforcement_Learning-Based_Optimal_Formation_Tracking_for_UAVs_With_Safety_Constraints.pdf`.
Mã ngắn "WangP26" để phân biệt với Wang17 (L. Wang, Ames, Egerstedt).

## (1) Bài toán
N UAV cánh cố định phải bám đội hình quanh một leader ảo, có nhiễu ngoài và giới hạn đầu vào bất đối xứng. Va chạm giữa các UAV được tránh gián tiếp bằng cách chặn sai số bám vị trí (5).

## (2) Mô hình ở từng tầng
- **Động học vị trí (1):** tốc độ v_i, góc hướng ψ_i, góc chúc θ_i, cộng nhiễu bị chặn d_x, d_y, d_z.
- **Autopilot (2):** bậc 1 có hằng số thời gian bất định ρ + Δρ. Đầu vào (v_ci, ψ_ci, θ_ci) bị chặn trong Ω_ui.
- **Hệ sai số tăng cường (11):** Ẋ_i = F_i + G_i u_i + d_i, với G_i xem như đã biết (ρ_v, ρ_ψ, ρ_θ). Bất định Δρ được gộp vào d_i.
- **Giả thiết 1:** F_i Lipschitz với F_i(0) = 0, và G_i bị chặn trên tập compact.
- Một tầng duy nhất. Không có tầng tham chiếu riêng: tham chiếu ζ_r của leader lấy từ "bộ sinh quỹ đạo" (tr. 2971).

## (3) Kiến trúc
Một tầng: mỗi UAV có một bộ điều khiển trò chơi tổng không (ZS) học bằng critic-only RL. Ràng buộc an toàn đặt lên sai số bám vị trí e_i của từng UAV, ở tầng điều khiển trực tiếp.

## (4) Công cụ an toàn
Hàm barrier đặt trong chi phí, tức phạt mềm theo nghĩa thiết kế. Bài lại phát biểu là ràng buộc cứng qua Định lý 1.
- **Barrier (17):** B_ci = Σ_o (k_ieo e_oi)² / ((k_ieo + e_oi)(k_ieo − e_oi)). Hàm này tiến tới ∞ ở biên.
- **Chi phí tăng cường (18):** L_ic = XᵀRX + U(u) + κ_i B_ci − δ²dᵀd, với κ_i là "hệ số giảm chấn" chọn bằng thử (Nhận xét 5).
- **Hàm phạt đầu vào bất đối xứng (16):** dạng tanh⁻¹, cho chính sách u* = −α tanh(·) + β̄ (25).
- **Chuyển an toàn giữa các cặp về từng tác tử (Nhận xét 1, (6)–(10)):** ‖Δη_ij‖ ≥ ‖η_ir − η_jr‖ − ‖e_i‖ − ‖e_j‖. Vì vậy chỉ cần k_i + k_j ≤ ‖η_ir − η_jr‖ − d_min (8).
  - Khi thực hiện, (10) thay vế phải bằng khoảng cách tức thời: k_i < ‖η_i − η_j‖/2.

## (5) Bất định đối với an toàn
- Nhiễu được xem là người chơi cực đại hóa (ZS game). Định lý 1 nói chính sách Nash tối ưu (u*, d*) giữ S_i bất biến tiến.
- Lập luận: tích phân của B_ci → ∞ nếu chạm biên, mâu thuẫn với V_ic hữu hạn ((62)–(63), Phụ lục A).
- Bài dùng sai số xấp xỉ của critic, nhưng chỉ có kết quả UUB (Định lý 3). Kết luận "an toàn trong cả quá trình học" (cuối chứng minh Định lý 3) dựa trên X̄_i ⊂ X_i ⊂ S_i. Bao hàm này được khẳng định, không được chứng minh. [suy luận]
- Không xét lấy mẫu rời rạc.

## (6) Khả thi khi có giới hạn đầu vào
- Có giới hạn đầu vào, xử lý bằng hàm phạt (16). Chính sách tanh tự nằm trong chặn, nên không có QP và không có câu hỏi khả thi.
- Không có kết quả nào bảo đảm rằng trong giới hạn đầu vào vẫn giữ được an toàn. Định lý 1 cần điều kiện (28) sup|L_i| < ∞ trên S_i, và cần u* "chấp nhận được" (admissible).

## (7) Deadlock
Không bàn. Không có vật cản.

## (8) Co giãn/biến dạng đội hình
Không có biến co giãn. Đội hình η_ir cố định. Chặn k_i(t) thay đổi theo khoảng cách tức thời tới láng giềng gần nhất (10), tức là "vùng an toàn" co giãn chứ không phải đội hình.

## (9) Các định lý/bổ đề
- **Định lý 1:** nếu sup_{X∈S}|L_i(X, u*, d*)| < ∞ (28), thì chính sách Nash (25)–(26) cho UUB và S_i bất biến tiến.
- **Định lý 2:** sai số trọng số critic w̃_i bị chặn cuối cùng đều (UUB), dưới Giả thiết 2–3. Giả thiết 4 là dữ liệu đủ hạng, thay cho kích thích liên tục (PE).
- **Định lý 3:** hệ kín (X_i, w̃_i) là UUB dưới Giả thiết 1–4; (û, d̂) về gần (u*, d*) trong một chặn chỉnh được ((56)–(57)).
- Phụ lục A dùng V_ic* làm hàm Lyapunov với lý do "V_ic* > 0 với X_i ≠ 0" theo định nghĩa (21).

## (10) Mô phỏng
- **Cấu hình:** 5 UAV, đội hình η_ir cho ở tr. 2977; ρ_v = 1, ρ_ψ = ρ_θ = 10.
- **Nhiễu:** trong khoảng [20, 60] s có nhiễu sin cộng nhiễu trắng chuẩn.
- **Chặn đầu vào:** 0 ≤ v_c ≤ 25, −26 ≤ ψ_c ≤ 35, −26 ≤ θ_c ≤ 69. [không chắc] Đơn vị của ψ_c, θ_c (độ hay rad) không ghi.
- **Tham số:** Bảng I. [không chắc] Không trích được số từ PDF. Critic có 19 trọng số, khởi tạo bằng 1.
- **Baseline:** cùng chính sách Nash nhưng học theo [30], không đưa B̄ vào xấp xỉ hàm giá. Theo bài, baseline an toàn nhưng "đi vòng rộng hơn" (Hình 11–13).
- **Chỉ số:** đồ thị sai số so với chặn (Hình 8), khoảng cách nhỏ nhất tới láng giềng (Hình 9), lệnh điều khiển so với chặn (Hình 4–6), trọng số critic (Hình 10). Không có bảng số.

## (11) Những gì bài không nói rõ
- k_i(t) theo (10) phụ thuộc trạng thái của chính các UAV. Barrier (17) với k_i thay đổi theo thời gian: đạo hàm theo thời gian của k_i không xuất hiện trong phân tích.
- Không nêu cách chọn κ_i, cũng không có định lượng đánh đổi.
- Thiếu một bước: an toàn của chính sách xấp xỉ û (không phải u*). Xem mục 5.
- Bài dựa vào việc X̄_i nằm trong S_i, nhưng không nêu điều kiện trên tham số để chặn UUB X̄_i (53) nhỏ hơn k_i.
- Không có vật cản ngoài môi trường.

## (12) Liên hệ với dự án [suy luận]
- [suy luận] Nhận xét 1 dùng đúng lập luận bất đẳng thức tam giác mà margin D_ij = d_min + ε_i + ε_j của ta dựa vào: khoảng cách thật ≥ khoảng cách danh định − sai số i − sai số j. Hướng dùng ngược nhau:
  - WangP26 cố định đội hình và chặn sai số bám k_i bằng barrier trong chi phí của tầng điều khiển;
  - ta lấy sai số bám ε như dữ liệu đo được và nới khoảng cách ở tầng tàu ảo bằng CBF-QP.

  Vì vậy ý "chuyển ràng buộc cặp về sai số bám của từng tác tử qua bất đẳng thức tam giác" đã có người dùng. Không nên trình bày nó như đóng góp mới.
- [suy luận] Cùng nhóm "RL tối ưu + barrier" như Paper A ở tầng thấp, nhưng an toàn nằm trong chi phí học. Ta đặt an toàn ngoài phần học (tầng cao), nên tầng IRL không phải học lại khi môi trường đổi.
- [suy luận] Khó làm baseline đầy đủ, vì mô hình UAV khác và Bảng I không trích được. Bản đơn giản hóa khả thi: thêm κB(e) vào Q của IRL tầng thấp của ta, rồi so với CBF tầng cao.
