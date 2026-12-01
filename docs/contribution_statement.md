# Tuyên bố đóng góp dự kiến của bài mới (bản để thầy duyệt, 1/12/2026)

Tài liệu đối chiếu: `docs/literature/` (15 bài liên quan đã đọc toàn văn, cộng 13 bài sàng lọc qua quét trên web). Các mã bài như Li26, Jiang24b nằm trong `docs/literature/INDEX.md`.

## 1. Bài toán

Đội tàu mặt nước theo đội hình bearing, cascade như Paper A: tầng cao sinh tàu ảo p̈_d,i = Π_i, tầng thấp H∞ học off-policy, không cần mô hình.

Đội tàu phải đi qua luồng hẹp có bờ và vật cản mà không va chạm. Có ba loại va chạm: giữa các tàu, với bờ, với vật cản. Đội hình được phép **co lại khi cần** và giãn lại sau đó.

## 2. Những gì đã có người làm (bài sẽ trích, không nhận là của ta)

| Ý | Đã có ở |
|---|---|
| CBF-QP hoặc HOCBF cho tránh va chạm giữa tàu, có chặn đầu vào, cho đội ASV | Gu23 (TNNLS), Jiang24a (TFS, là [20] của Paper A), Wang17 (TRO), Paper B |
| Lớp lọc CBF ở **tầng lệnh/tham chiếu** cho đội ASV, tầng thấp bám lệnh | Jiang24b (TSMC 2024, command governor), Lyu24 (TCYB 2024) |
| Chuyển an toàn từ mô hình đơn giản sang hệ thật nhờ chặn sai số bám | Cohen24 (một tác tử, tích phân bậc 1), ống thắt trong MPC (Koulong 2026, arXiv) |
| Bearing + CBF-QP | Zhou 2026 (quadrotor, Acta Aeronautica) |
| Co đội hình theo vật cản | Li26 (TIE 2026, tối ưu barrier mềm, tích phân bậc 1); Zhang TASE 2024 (heuristic); và các bài dùng luật hoặc APF (JMSE 2026, Sensors 2026) |
| Phát hiện và thoát deadlock | Wang17 (nhiễu loạn nhất quán), Paper B (xoay đích), FORMULA 2026 (đổi tham chiếu) |

**Khoảng trống quan sát được:**
- Jiang24b và Lyu24 phát biểu tàu thật an toàn, nhưng ràng buộc chỉ đặt lên lệnh; sai số bám không vào chứng minh.
- Không bài nào trong tập có **định lý khả thi** cho QP an toàn có chặn đầu vào. Các bài có chặn đầu vào đều giả thiết ngầm là QP có nghiệm. Paper B có "bảo đảm khả thi", nhưng tự làm mất bằng slack.
- Không bài nào dùng **kích thước đội hình** làm biến quyết định có ràng buộc an toàn cứng.

## 3. Đóng góp dự kiến (3 mục, xếp theo độ mạnh)

**Đ1 (lõi). Co giãn vì an toàn, có bảo đảm khả thi.**
- Tốc độ co giãn β của leader là biến quyết định của một QP. QP này chịu ràng buộc HOCBF cứng với bờ và vật cản cho *toàn bộ* đội hình đích. Đội hình đích là tuyến tính theo vị trí leader, nên mọi ràng buộc đều tuyến tính theo β.
- Dưới giả thiết hình học kênh, QP này luôn khả thi cho tới kích thước tối thiểu s_min (Định lý 2).
- Khi kẹt: phát hiện theo sự kiện (có ngưỡng, không đòi Q = 0 tuyệt đối), rồi co chủ động, có thời gian dừng tối thiểu giữa hai lần kích hoạt.
- Khác Li26 và Zhang 2024: ràng buộc cứng thay vì phạt mềm hay heuristic; có định lý khả thi; có tránh va chạm giữa tàu; chạy trên tàu có tầng thấp không cần mô hình.

**Đ2. An toàn của tàu thật khi lớp lọc CBF đặt ở tàu ảo và tầng thấp là bộ H∞ học được.**
- Biên D_ij = d_min + ε_i + ε_j, với ε đo được và hiệu chuẩn theo kịch bản (Định lý 1).
- Đây là chỗ lấp đúng lỗ hổng của Jiang24b và Lyu24.
- Điểm riêng so với Cohen24: tham chiếu bearing dùng vị trí tàu thật (luật (13) của Paper A), nên sai số bám quay lại làm méo tham chiếu. Vì vậy ε phải được kiểm trên chính lớp tham chiếu mà CBF sinh ra (kiểm (c) ở mọi lượt chạy).

**Đ3 (ứng viên, chỉ đưa vào nếu kiểm số đạt).** Thay ε cố định bằng biên động lấy từ hàm Lyapunov của tầng thấp, h_V = h − c·V. Cấu trúc này gần với Cohen24 và Cong25, nên điểm mới duy nhất là V lấy từ critic học được. Nếu không đạt thì bỏ hẳn, không đưa vào bài.

**Không tuyên bố:** HOCBF hay ISSf-CBF cho đội ASV; "kiến trúc an toàn cascade"; bất đẳng thức tam giác; quét α.

## 4. Phát biểu dự kiến của định lý

**Ký hiệu:**
- Tàu ảo của follower: p̈_d,i = Π_i, với ‖Π_i‖ ≤ a_max.
- Leader (điểm động học, ε_leader = 0): ṗ_l = v_c + β(p_l − c), ċ = v_c.
- Đội hình đích: p*_f = −B_ff⁻¹B_fl p_l. Kích thước s thỏa ṡ = βs.
- Biên:
  - D_ij = d_min + ε_i + ε_j (tàu–tàu);
  - D_w,i = d_safe + ε_i (tàu–bờ, tàu–vật cản).

**Định lý 1 (an toàn của tàu thật).** Giả sử:
- (A1) QP an toàn của follower khả thi tại mọi t;
- (A2) tàu ảo xuất phát trong tập an toàn bậc hai: h ≥ 0 và ḣ + α₁h ≥ 0 cho mọi ràng buộc;
- (A3, bản đã hạ 1/12) tầng thấp bảo đảm ‖p_i(t) − p_d,i(t)‖ ≤ ε_i với mọi t ≥ T₀ (sau quá độ hội tụ ban đầu);
- (A0) trong [0, T₀], mọi tàu thật cách bờ và vật cản ít nhất d_safe. Đây là giả thiết dễ kiểm về điều kiện đầu: đội xuất phát ở vùng thoáng;
- (A4) QP của leader có giới hạn tốc độ đổi |β̇| ≤ β̇_max, |κ̇| ≤ κ̇_max, và α_leader ≤ κ̇_max, nên gia tốc leader (đi vào HOCBF leader–follower) bị chặn. Đây là điều kiện để giữ A1 trong thực tế.

Khi đó, với mọi t ≥ 0: ‖p_i − p_j‖ ≥ d_min, và khoảng cách từ mọi tàu thật tới bờ và vật cản ≥ d_safe (với t < T₀ là nhờ A0; với tàu–tàu cần thêm tương tự cho [0, T₀], hoặc dùng ε toàn thời gian cho cặp tàu).

*Vì sao hạ A3* (theo hướng của thầy: cân bằng giả thiết và chứng minh): với 10 seed IRL, sup ε trên cả lượt chạy là 0.74 m, nằm ở quá độ ban đầu t ≈ 3 s, còn sau T₀ = 8 s chỉ là 0.45 m. Đòi A3 cho mọi t buộc biên lớn gần gấp đôi, nên đội co nhiều hơn cần thiết. Bản đã hạ cộng A0 vẫn kiểm được bằng dữ liệu (`results/moc9/calib.md`).

*Chứng minh:* HOCBF bậc 2 (Xiao–Belta) cho tập an toàn của tàu ảo bất biến tiến. Sau đó dùng bất đẳng thức tam giác; khoảng cách có dấu tới bờ là hàm 1-Lipschitz.

*Giới hạn, nói thẳng:*
- A3 được kiểm bằng thực nghiệm, không chứng minh. Paper A chỉ cho UUB, không cho bán kính số. Với IRL, ngay cả UUB cũng chỉ ở mức thực nghiệm.
- Π giữ hằng trong mỗi bước 1 ms. Có thể thêm biên lấy mẫu theo Breeden21, hoặc chỉ nêu bằng chứng số.
- A1 cho follower cũng chưa chứng minh. Định lý 2 chỉ lo phần của leader.

**Định lý 2 (khả thi của QP chọn β).** Giả sử:
- (B1) tâm c(t) luôn cách bờ ít nhất D_w,max + r_max·s_min;
- (B2) mọi mặt cắt của kênh chứa được đội hình ở kích thước s_min cộng biên hai bên;
- (B3) tốc độ bờ áp vào theo pháp tuyến, |n_wᵀv_c|, bị chặn bởi một hằng số hình học nhân với β_max và α_w.

Khi đó, với mọi s ∈ [s_min, s_nom], tồn tại β ∈ [−β_max, β_max] thỏa mọi ràng buộc bờ, vật cản và kích thước. Tại s = s_min, β = 0 là một nghiệm.

*Chứng minh:* Mỗi ràng buộc có dạng a_k β ≥ b_k. Các tàu nằm giữa c và bờ cho a_k < 0. Các tàu ở phía bên kia, nhờ B1, cho b_k ≤ 0 khi β ≤ 0. Vì vậy tập nghiệm là một nửa đường thẳng (−∞, β̄], và B2–B3 bảo đảm β̄ không nhỏ hơn cận dưới của ràng buộc kích thước.

*Giới hạn:*
- Định lý chỉ cho đội hình *đích*. Tàu ảo của follower lệch khỏi đích trong quá độ bearing.
- Vật cản nằm đúng trục đối xứng có thể làm QP khả thi mà đội vẫn kẹt (khả thi ≠ không deadlock). Phần thoát deadlock chỉ có bằng chứng số.

## 5. Kế hoạch kiểm chứng (tóm tắt)

**Kịch bản:**
- S0: chỉ tàu–tàu;
- S1: kênh thắt;
- S2: vật cản trên trục;
- S3: vật cản động.

**Thiết lập:** tầng thấp IRL (chính), M1 (phụ). Monte Carlo trên 10 seed IRL.

**Baseline cùng tầng thấp:**
- Paper A không lọc;
- APF;
- CBF đặt trong hàm chi phí;
- co giãn theo tối ưu barrier kiểu Li26;
- bộ lọc của Wang17 (khả thi bằng phanh, deadlock bằng nhiễu loạn).

**Ablation:**
- bỏ ε (tương đương cách của Jiang24b và Lyu24);
- tỉ lệ cố định.

## 6. Câu hỏi xin thầy quyết

1. **Tạp chí nhắm tới.**
   - JFI hoặc Ocean Engineering: dạng hiện tại, Định lý 1–2 cộng mô phỏng, có cửa.
   - IEEE TCYB, TIE hoặc TNNLS: cần lõi Đ1 mạnh hơn (ví dụ bản phân tán, hoặc khả thi cho cả follower), cộng thí nghiệm hoặc HIL như Lyu24 và Li26. Phòng mình có điều kiện làm HIL hoặc thí nghiệm không?
2. **A3 (ε hiệu chuẩn bằng số).** Phát biểu Định lý 1 như an toàn *có điều kiện* có chấp nhận được không? Hay thầy muốn cố chứng minh chặn ε theo a_max và độ giật (khó, chưa chắc làm được)?
3. **Kiến trúc tập trung ở leader** (Li26 và Zhang 2024 là phân tán). Giữ như vậy và nêu là giới hạn, hay phải làm bản phân tán?
4. **Đ3** (biên từ critic V̂): giữ làm ứng viên, hay bỏ hẳn để bài gọn?
