# Tuyên bố đóng góp dự kiến của bài mới (bản để thầy duyệt, cập nhật 1/12/2026)

**Cập nhật 7/12/2026:** hướng đã được thầy chốt (giữ bearing, luật follower (10) Zhao–Zelazo, CBF chỉ ở leader, ε từ miền UUB của Paper A). Xem `docs/DECISIONS.md`; khi file này lệch với DECISIONS.md thì DECISIONS.md thắng.

**Bản chuẩn của giả thiết và định lý** là `Paper_1_draft/math/` (assumptions.tex, theorems/). File này chỉ tóm tắt bằng tiếng Việt; khi lệch nhau thì các file .tex thắng.

**Tài liệu đối chiếu:** `docs/literature/`, gồm 17 bài liên quan có ghi chú, đều đọc PDF, cộng 13 bài sàng lọc qua quét trên web.

## 1. Bài toán

Đội tàu mặt nước theo đội hình bearing, cascade như Paper A: tầng cao sinh tàu ảo p̈_d,i = Π_i; tầng thấp H∞ học off-policy, không cần mô hình.

Đội phải đi qua luồng hẹp có bờ và vật cản mà không va chạm (giữa các tàu, với bờ, với vật cản). Đội hình được **co lại khi cần** và giãn lại sau đó, **giữ nguyên hình dạng** bearing.

## 2. Những gì đã có người làm (sẽ trích, không nhận là của ta)

| Ý | Đã có ở |
|---|---|
| CBF-QP, HOCBF hoặc ISSf-CBF cho tránh va chạm giữa tàu, có chặn đầu vào, cho đội ASV | Gu23 (TNNLS), Jiang24a (TFS, là [20] của Paper A), Wang17 (TRO), Paper B |
| Lớp lọc CBF ở **tầng lệnh hoặc tham chiếu** cho đội ASV, tầng thấp bám lệnh | Jiang24b (TSMC 2024, command governor), Lyu24 (TCYB 2024) |
| Chuyển an toàn từ mô hình đơn giản sang hệ thật nhờ chặn sai số bám | Cohen24 (một tác tử, tích phân bậc 1); ống thắt trong MPC (Koulong 2026, arXiv) |
| Bearing + CBF-QP | Zhou 2026 (quadrotor, Acta Aeronautica) |
| Co đội hình theo vật cản | Li26 (TIE 2026, tối ưu barrier mềm, tích phân bậc 1); Zha24 (TASE 2024: kích thích kiểu trường thế, HOCBF chỉ trên biến tỉ lệ, phân tán); các bài dùng luật hoặc APF (JMSE 2026, Sensors 2026) |
| **Kích thước là biến quyết định của một QP an toàn, CBF cứng cho từng tác tử, qua lối hẹp không cần lịch co giãn** | **Jang26** (arXiv 2611.17859, 13/11/2026): swarm bậc 1, một trường affine phát chung, QP trung tâm. Không giữ hình dạng, **không có định lý khả thi** (ở đầu vào 0 tập thể không đứng yên, nên không có điểm khả thi hiển nhiên), không có cơ chế thoát kẹt, không có tầng thấp hay sai số bám |
| Phát hiện và thoát deadlock | Wang17 (nhiễu loạn nhất quán), Paper B (xoay điểm đích), FORMULA 2026 (đổi tham chiếu) |

**Khoảng trống còn lại** (trong tập đã đọc):
- Jiang24b và Lyu24 đặt CBF lên lệnh, nhưng kết luận an toàn cho tàu thật mà không tính sai số bám.
- Không bài nào có **định lý khả thi** cho QP an toàn có chặn đầu vào: Paper B tự làm mất bảo đảm bằng slack; Jang26 và nhóm Peng không có định lý khả thi.
- Không bài nào co giãn một đội hình **giữ hình dạng** bằng một biến của QP an toàn, có định lý khả thi và có tầng thấp học được.

## 3. Đóng góp dự kiến

**Đ1 (lõi). Hai tính chất cấu trúc của đội hình đích bearing làm cho QP an toàn giải được và kiểm được.**

> *"Two structural properties of the bearing target formation make the safety QP tractable: it is kinematic, so stopping the target is always safe and the QP is always feasible; and it scales without changing shape (Lemma 1), so whether the formation must slow down reduces to a scalar condition on the scaling rate, which yields explicit conditions on the channel width and its slope (Theorem 1)."*

- **Tính chất 1, đích là động học thuần.** "Dừng đích" luôn an toàn, nên QP luôn có nghiệm theo cấu trúc, không cần slack hay biến phụ (Định lý 1(i)).
- **Tính chất 2, co giãn không đổi hình dạng** (bổ đề động học của đích, r_k = λ(a_k u + b_k n)).
  - Câu hỏi "có phải giảm tốc không" thu về một điều kiện một biến trên tốc độ co giãn.
  - Từ đó có điều kiện tường minh B2–B3 theo bề rộng và độ dốc của kênh, kiểm được bằng một lượt quét một chiều (Định lý 1(iii)).
- **Cơ chế:** leader giải một QP nhỏ với hai biến, tốc độ co giãn β và hệ số tốc độ tiến κ ∈ [0, 1]. Mọi ràng buộc với bờ và vật cản của toàn bộ đội hình đích đều tuyến tính theo (β, κ). Đưa kích thước vào QP là **công cụ**; điểm mới nằm ở hai hệ quả trên.
- **Định lý 1 (thm:feasibility):**
  - (i) QP **không bao giờ vô nghiệm** (đứng yên luôn là một nghiệm), và tập an toàn của đội hình đích bất biến tiến;
  - (ii) κ* ≥ 1 − 2β_max/√w_κ hễ còn một nghiệm với κ = 1;
  - (iii) điều kiện hình học B1–B3 theo độ dốc của kênh, đủ để luôn có nghiệm với κ = 1. Các điều kiện này kiểm được bằng số và bắt đúng ngưỡng mô phỏng.
- Deadlock lộ ra dưới dạng κ → 0, phát hiện theo sự kiện, và thoát bằng co chủ động.
- **Khác Jang26:**
  - Ở Jang26, khi đầu vào bằng 0 tập thể vẫn tự chuyển động, nên QP không có nghiệm hiển nhiên và bài không có định lý khả thi.
  - Điều kiện qua lối hẹp của họ (W_min) là điều kiện tĩnh về bề rộng, có một hệ số hình dạng đo bằng mô phỏng. Điều kiện của ta là động, theo tốc độ thắt của kênh, và tính hoàn toàn từ tham số thiết kế.
  - Ngoài ra ta có κ cùng cơ chế deadlock, tàu ảo bậc hai với HOCBF ở follower, và tàu thật có tầng thấp học được.
- **Khác Li26 và Zha24:** ràng buộc cứng trên toàn bộ đội hình đích, thay vì phạt mềm hay kích thích kiểu trường thế; có định lý an toàn và khả thi.

**Đ2. An toàn của tàu thật khi lớp lọc CBF đặt ở tàu ảo và tầng thấp là bộ H∞ học được (Định lý 2, thm:safety).**
- Biên d_min + ε_i + ε_j (tàu–tàu) và d_safe + L_w ε_i (tàu–bờ), với ε hiệu chuẩn theo kịch bản cho t ≥ T₀.
- Đây là chỗ lấp đúng lỗ hổng của Jiang24b và Lyu24.
- Giới hạn tốc độ đổi của (β, κ) là điều kiện cần cho tính trơn của HOCBF leader–follower. Thiếu nó, bộ lọc follower vô nghiệm (đã thấy bằng số).

**Đ3 (ứng viên).** Biên động lấy từ hàm Lyapunov của tầng thấp (critic học được). Chỉ đưa vào bài nếu kiểm bằng số đạt.

**Không tuyên bố:**
- HOCBF hay ISSf-CBF cho đội ASV;
- "kiến trúc an toàn cascade";
- bất đẳng thức tam giác;
- quét α;
- kích thước là biến của QP (đã có ở Jang26).

## 4. Hai định lý (tóm tắt; bản chuẩn ở `Paper_1_draft/math/`)

- **Định lý 1** (`thm_feasibility.tex`): (i) khả thi và bất biến; (ii) chặn dưới của κ; (iii) với kênh thẳng, dưới B1–B3 thì không bị buộc giảm tốc.
  - B1: (a) trục kênh trùng quỹ đạo của tâm, gốc o_c = c(0); (b) w ∈ C¹ với w' bị chặn và Lipschitz.
  - B2: m(ξ) = α(w − D_max) + w'V − β_max|w'|a_max ≥ 0, và α ≥ β_max.
  - B3: với các tàu không ở gần trục: (a) điều kiện độ dốc; (b1) ở kích thước nhỏ nhất, hàng phía gần không critical; (b2) F_k(λ_hi) ≥ 0.
  - Kiểm bằng số: `scripts/check_thm_feasibility.py`. Đoạn vát ≥ 40 m thì đạt và κ = 1 luôn khả thi; đoạn vát ≤ 25 m thì trượt và thực tế có bước κ = 1 không khả thi. Đúng ở cả Case 1 và Case 2.
- **Định lý 2** (`thm_safety.tex`): với A0–A4, mọi tàu thật cách bờ và vật cản ≥ d_safe, và cách nhau ≥ d_min, với mọi t.
  - A0: an toàn trong [0, T₀].
  - A1: bộ lọc follower luôn khả thi.
  - A2: điều kiện đầu, và λ_min·δ_ll ≥ d_min.
  - A3: ‖p − p_d‖ ≤ ε với t ≥ T₀.
  - A4: (β, κ) thỏa mọi ràng buộc của QP leader và Lipschitz (giới hạn tốc độ đổi); bộ lọc follower dùng đúng p̈_ℓ. (Điều kiện α ≤ κ̇_max chuyển sang phần nhận xét, như một quy tắc thiết kế.)
  - Kiểm bằng số: `scripts/check_thm_safety.py`. Mọi giả thiết và kết luận đạt ở 8/8 lượt.
- **Đã qua một lượt soát độc lập (1/12):** không có lỗi đại số hay lỗi dấu; đã sửa các giả thiết ẩn và ký hiệu trùng.
- **Chỗ hở chính:** A1 chưa chứng minh (chặn gia tốc leader suy từ A4 là 10.5 m/s², lớn hơn a_max = 5); A3 là chặn hiệu chuẩn; định lý viết cho thời gian liên tục. Danh sách đầy đủ ở `docs/STATUS.md`.

## 5. Kế hoạch kiểm chứng (tóm tắt)

**Kịch bản:**
- S1: kênh thắt;
- S2: vật cản chặn đường leader;
- thêm S3 (vật cản động) nếu tạp chí đòi.

**Thiết lập:** tầng thấp IRL (chính), M1 (phụ). Monte Carlo trên 10 seed IRL. Case 1 (4 tàu) và Case 2 (6 tàu).

**Baseline cùng tầng thấp:**
- Paper A không lọc;
- CBF từng tàu (kiểu command governor);
- APF;
- CBF đặt trong hàm chi phí;
- co giãn kiểu Li26 hoặc Zha24;
- Wang17;
- có thể thêm kiểu Jang26 (kích thước là biến QP nhưng không có κ và không có HOCBF ở follower).

**Ablation:** bỏ ε; tỉ lệ cố định; bỏ giới hạn tốc độ đổi.

## 6. Câu hỏi xin thầy quyết

1. **Tạp chí và thí nghiệm.** JFI hoặc Ocean Engineering với dạng hiện tại, hay IEEE TCYB, TIE, TNNLS (cần thêm điều kiện đủ cho A1, kênh cong hoặc vật cản động, và HIL hoặc thí nghiệm)? Phòng có điều kiện làm HIL không?
2. **Jang26** (arXiv 13/11/2026, trước ta khoảng 3 tuần) đã có ý "kích thước là biến QP an toàn". Thầy có đồng ý định vị lại Đ1 như mục 3 không (giữ hình dạng bearing, định lý khả thi, κ và deadlock, cascade với tầng thấp học được)?
3. **A1 và A3.** Chấp nhận để A1 (bộ lọc follower khả thi) và A3 (ε hiệu chuẩn, t ≥ T₀) là giả thiết kiểm được bằng dữ liệu, hay cần cố chứng minh?
4. **Kiến trúc tập trung ở leader.** Giữ và nêu là giới hạn, hay làm bản phân tán?
5. **Đ3:** giữ làm ứng viên, hay bỏ?
