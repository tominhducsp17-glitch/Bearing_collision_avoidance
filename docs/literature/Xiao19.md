# Xiao19: hàm barrier điều khiển cho hệ có bậc tương đối cao (HOCBF)

W. Xiao, C. Belta, "Control Barrier Functions for Systems with High Relative Degree", arXiv:1903.04706v2 [cs.SY], 13/3/2019.
File: `papers/2_lien_quan/1903.04706v2.pdf`. Trang đầu không ghi nơi đăng, cũng không có DOI; chỉ có mã arXiv.

## (1) Bài toán
Mở rộng CBF cho ràng buộc có bậc tương đối m ≥ 2 (HOCBF), tổng quát hơn CBF mũ của [13]. Bài cũng phân tích ảnh hưởng của việc chọn hàm lớp K lên miền khả thi, và xử lý xung đột giữa HOCBF và giới hạn đầu vào (Tóm tắt).

## (2) Mô hình ở từng tầng
- Hệ affine tổng quát ẋ = f(x) + g(x)u (2), với u ∈ U.
- **Ví dụ ACC (24)–(26):** m_i v̇ = u − F_r(v), F_r = f0 sgn(v) + f1 v + f2 v², xe phía trước chạy vận tốc hằng v0. Mô hình xác định, không nhiễu.

## (3) Kiến trúc
Một tầng: QP tại mỗi bước thời gian, với CLF mềm (slack δ_acc), HOCBF và giới hạn đầu vào (39).

## (4) Công cụ an toàn
HOCBF, ràng buộc cứng trong QP.
- **Chuỗi ψ:** ψ0 = b, ψ_i = ψ̇_{i−1} + α_i(ψ_{i−1}) (11); C_i = {ψ_{i−1} ≥ 0} (12).
- **Ràng buộc (14):** L_f^m b + L_g L_f^{m−1} b u + ∂^m b/∂t^m + O(b) + α_m(ψ_{m−1}) ≥ 0. Có bản thay đổi theo thời gian.
- **Hệ số phạt (23):** ψ_i = ψ̇_{i−1} + p_i α_i(ψ_{i−1}), dùng để giảm xung đột với giới hạn đầu vào.
- **Ví dụ ACC:** b = z − δ, ba dạng α (căn bậc hai, tuyến tính, bậc hai) ((33)–(38)).

## (5) Bất định đối với an toàn
- Không xét nhiễu.
- Lấy mẫu: bài nói rõ QP được giải tại mỗi Δt và giữ u hằng trên khoảng đó (mục II cuối, mục V-D). Bài không phân tích việc đảm bảo bất biến có còn giữ dưới zero-order hold hay không. [suy luận] Breeden21 xử lý đúng chỗ này.

## (6) Khả thi khi có giới hạn đầu vào
- Có bàn (mục III-E-2): (21) có thể xung đột với u_min và làm QP vô nghiệm.
- Giải pháp là chọn p đủ nhỏ (Nhận xét 6, 7). Đây là cách heuristic, không có định lý. Chọn bằng thử: p = 1 với dạng tuyến tính, p = 0.02 với dạng bậc hai (Hình 2–3).
- Nhận xét 2: nếu ψ0(x(t0)) = 0 và ψ̇0 < 0 thì không chọn được α nào. Cần "phương pháp ép khả thi, nằm ngoài phạm vi bài".
- Nhận xét 7: ràng buộc u_min không được đưa vào QP (39); bài dựa vào việc chọn p nhỏ.

## (7) Deadlock
Không bàn.

## (8) Co giãn/biến dạng đội hình
Không áp dụng.

## (9) Các định lý/bổ đề
- **Bổ đề 1 (theo [8]):** ḃ ≥ −α(b) và b(t0) ≥ 0 thì b ≥ 0. [không chắc] Văn bản trích ra ghi "ḃ(t) ≥ α(b(t))", có thể mất dấu trừ.
- **Định lý 4:** b là HOBF thì ∩C_i(t) bất biến tiến.
- **Định lý 5:** b là HOCBF, x(t0) ∈ ∩C_i(t0), và u Lipschitz thuộc K_hocbf thì ∩C_i(t) bất biến tiến.
- **Nhận xét 4:** với α tuyến tính, HOCBF trùng với CBF mũ.

## (10) Mô phỏng
- **ACC:** tham số ở Bảng I (m = 1650 kg, g = 9.81, f0 = 0.1, f1 = 5, f2 = 0.25, v0 = 13.89, v_d = 24, …).
  - [không chắc] Gán giá trị cho từng tên tham số trong Bảng I không chắc, vì bảng bị trích lệch.
- **Công cụ:** MATLAB quadprog và ode45.
- **Case 1:** miền khả thi theo ba dạng α. Dạng căn bậc hai làm ràng buộc hoạt động ngay từ đầu (b = 90) và quá ràng buộc.
- **Case 2:** xung đột với giới hạn phanh khi đổi p.
- **Chỉ số:** b(t) tại t = 15 và 20 s: 0.0193 / 0.0413 / 15.67 và 2.9e−7 / 4.5e−4 / 12.97 cho ba dạng (Hình 7). Thêm biên dạng vận tốc và lực.

## (11) Những gì bài không nói rõ
- Không có điều kiện đủ nào để p bảo đảm khả thi.
- Không phân tích lấy mẫu rời rạc.
- Không có trường hợp nhiều ràng buộc HOCBF cùng lúc (chỉ một xe phía trước).

## (12) Liên hệ với dự án [suy luận]
- [suy luận] Ràng buộc HOCBF bậc 2 của ta, 2Δpᵀ(Π_i − Π_j) ≥ −2‖Δv‖² − (a1 + a2)ḣ − a1 a2 h, chính là (14) với α1, α2 tuyến tính (Nhận xét 4). Không có gì mới ở dạng ràng buộc.
- [suy luận] Bài này nêu rõ: (i) p_i và α ảnh hưởng mạnh tới mức bảo thủ và khả thi; (ii) chưa có bảo đảm khả thi khi có giới hạn đầu vào. Quét α của ta ở Mốc 8 đúng là thứ Xiao19 làm cho ACC. Nếu làm, cần trình bày như kiểm nghiệm, không như đóng góp.
- [suy luận] HOCBF tuyến tính với hai α (a1, a2) là baseline mặc định, đã có trong code của ta.
