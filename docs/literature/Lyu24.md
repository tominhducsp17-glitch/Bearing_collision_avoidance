# Lyu24: lập kế hoạch cuốn chiếu an toàn và điều khiển đội hình ASV bằng tối ưu nơ-ron cộng tác

G. Lyu, Z. Peng, J. Wang, "Safety-Critical Receding-Horizon Planning and Formation Control of Autonomous Surface Vehicles via Collaborative Neurodynamic Optimization", IEEE Trans. Cybernetics 54(12), 2024, tr. 7236–7246. DOI 10.1109/TCYB.2024.3474714.
File: `papers/2_lien_quan/Safety-Critical_Receding-Horizon_Planning_and_Formation_Control_of_Autonomous_Surface_Vehicles_via_Collaborative_Neurodynamic_Optimization.pdf`.

## (1) Bài toán
Đội ASV thiếu cơ cấu chấp hành, có bất định mô hình và nhiễu môi trường, phải giữ đội hình dịch chuyển (displacement) quanh một leader ảo. Đội phải tránh vật cản tĩnh biết trước, vật cản động, và tránh va chạm lẫn nhau (Tóm tắt, mục I).

## (2) Mô hình ở từng tầng
- **Tầng cao (quỹ đạo tham chiếu):** tích phân kép rời rạc (10)–(11), p_r(t+T_s) = p_r + T_s q_r + T_s²/2 u_r, có chặn u_r. Không nhiễu.
- **Tầng giữa (dẫn đường):** động học (16) với tổng tốc độ U_i và góc hướng đi ϕ_i = ψ_i + β_i. Góc trượt β_i không biết; đạo hàm bậc 1 và 2 của β_i bị chặn (giả thiết, tr. 7239). Bộ dự báo (17)–(18) ước lượng β̇_i.
- **Tầng thấp:** mô hình động lực (9) có bất định phi tuyến σ(·) không biết và nhiễu w bị chặn. Đạo hàm của f_ui, f_ri bị chặn (giả thiết, tr. 7240). Bộ quan sát thời gian hữu hạn (31) ước lượng f.

## (3) Kiến trúc
Ba tầng (Hình 2): sinh quỹ đạo đội hình cuốn chiếu, rồi dẫn đường LOS không va chạm, rồi điều khiển kháng nhiễu.
- **Vật cản tĩnh:** ràng buộc đặt ở tầng cao, lên chuỗi trạng thái dự báo z_ri của tích phân kép (14)–(15).
- **Vật cản động và các tàu khác:** ràng buộc đặt ở tầng giữa, lên lệnh vận tốc dẫn đường q_i = [ẋ_i, ẏ_i] (24)–(26).
- **Tầng thấp:** không có ràng buộc an toàn.

## (4) Công cụ an toàn
Cả hai tầng dùng CBF làm ràng buộc cứng; riêng đội hình là phạt mềm qua biến slack δ_ij.
- **Tầng cao, CBF rời rạc (Định nghĩa 2):** l_s = ‖p_ri − p_o‖² − (R_o + D_s)² (13). Ràng buộc Δl_s + γ_s l_s ≥ 0 tại mọi bước trong chân trời dự báo (14).
  - Bài toán (15): min Σδ_ij + ‖U_ri‖²_Q, với đội hình là ràng buộc đẳng thức có slack δ_ij (12) và có chặn đầu vào.
  - Giải bằng CNO: hai mạng nơ-ron chiếu (6) cộng quy tắc PSO (7), vì có ràng buộc không lồi.
- **Tầng giữa, CBF bậc 1 trên vận tốc:** l_m = ‖p_i − p_j‖ − D_s (24), ràng buộc l̇_m + γ_m(l_m) ≥ 0 (25).
  - QP (26): min ‖q_i − q_ni‖², giải bằng PNN.
  - Mỗi tàu tự giải, với các vật cản động và tàu khác trong tầm phát hiện O_m.

## (5) Bất định đối với an toàn
- Tầng thấp chỉ cho ISS và sai số bám hội tụ về lân cận 0 (Bổ đề 2–4).
- Định lý 1 kết luận C_si và C_mi bất biến tiến, chỉ dựa trên việc lời giải của (15) và (26) thỏa (14), (25), cùng Bổ đề 1.
  - Không có số hạng nào bù sai số bám giữa lệnh (q_si, z_ri*) và trạng thái thật.
  - [suy luận] Kết luận an toàn được phát biểu cho tàu thật, nhưng ràng buộc chỉ đặt lên lệnh hoặc quỹ đạo tham chiếu.
- Lấy mẫu rời rạc: tầng cao dùng CBF rời rạc cho mô hình rời rạc, nên tự nhất quán. Tầng giữa dùng CBF liên tục; bài không bàn việc thực thi theo chu kỳ lấy mẫu.

## (6) Khả thi khi có giới hạn đầu vào
- Tầng cao có chặn u_r trong (15), nhưng không có định lý khả thi. Đội hình là ràng buộc mềm (slack), còn CBF và chặn đầu vào là cứng.
- Tầng giữa (26) không có chặn đầu vào và không chứng minh khả thi.
- Định lý 1 viện dẫn [32] cho việc PNN hội tụ tới tối ưu, ngầm giả thiết bài toán khả thi.

## (7) Deadlock
Không bàn.

## (8) Co giãn/biến dạng đội hình
Không có biến co giãn. Đội hình được phép lệch qua slack δ_ij trong (12)–(15). Bộ tối ưu cuốn chiếu của từng tàu (phân tán, dùng chuỗi trạng thái giả định của láng giềng) quyết định độ lệch đó.

## (9) Các định lý/bổ đề
- **Bổ đề 1 (trích [30]):** u thỏa (3) thì C bất biến tiến.
- **Bổ đề 2:** hệ sai số dự báo (19) là ISS nếu k1i k2i ≥ 0 và k2i/2 − 1/(2k3i) ≥ 0.
- **Bổ đề 3:** sai số quan sát (37) về lân cận 0 trong thời gian hữu hạn, nếu tồn tại P1i, Q1i thỏa (38).
- **Bổ đề 4:** hệ sai số dẫn đường và điều khiển (36) là ISS, với các điều kiện trên k4i, k1i, kui, kri.
- **Định lý 1:** hệ kín là ISS; C_si và C_mi bất biến tiến. Lập luận dùng ổn định của hệ nối tầng (cascade), cộng việc PNN hội tụ tới tối ưu [32].

## (10) Mô phỏng
- **Cấu hình:** 4 ASV, tham số mô hình lấy theo Skjetne và cộng sự (2005) [42]. Leader ảo p0 = [−5 + 0.3t, 0.3t].
- **Vật cản:** 3 vật cản tĩnh và 2 tàu cản động. Tham số nằm ở Bảng I. [không chắc] Bảng I không trích được thành chữ từ PDF.
- **Đội hình và nhiễu:** D_s = R_o = 3; nhiễu Gauss–Markov bậc 1 [43]. Đội hình dạng hàng, cách nhau 6 m.
- **Tham số:** N_p = 4T_s, T_s = 0.1, γ_s = 0.03, γ_m = 0.4 l_m². Các hệ số k1i…kri cho ở tr. 7242.
- **HIL:** 3 ASV mô phỏng trên Raspberry Pi; N_p = 2T_s.
- **Baseline:** MPC phân tán với ràng buộc khoảng cách Euclid của Wen và cộng sự, T-IV 2024 [21], N_p = 5T_s.
- **Chỉ số:** đồ thị khoảng cách tới vật cản tĩnh và động (Hình 5, 6, 12–15), sai số bám (Hình 7, 16), lực và mô men (Hình 9, 17).
  - Theo bài: baseline [21] có lúc vi phạm biên an toàn (Hình 13); phương pháp đề xuất thì không.
  - Không có bảng số tổng hợp.

## (11) Những gì bài không nói rõ
- Sai số bám ảnh hưởng thế nào tới khoảng cách an toàn thật (xem mục 5).
- Không có chặn đầu vào ở tầng giữa và tầng thấp. Hình 9, 17 cho thấy lực điều khiển nhưng không có giới hạn.
- Khả thi của (15) khi slack chỉ có ở đội hình.
- Thời gian tính của CNO: bài chỉ nói "xử lý được trên PC" và cần GPU nếu chạy thời gian thực (mục IV-A).
- Lựa chọn γ_m = 0.4 l_m² không phải hàm lớp K∞ tuyến tính. Không có lý do được nêu.

## (12) Liên hệ với dự án [suy luận]
- [suy luận] Kiến trúc gần ta nhất trong tập tài liệu: tầng cao là tích phân kép có chặn gia tốc, mang CBF cho vật cản tĩnh; tầng dưới là ASV có bất định. Khác ta ở bốn điểm:
  - đội hình dịch chuyển (displacement), không phải bearing;
  - không co giãn đội hình;
  - tránh va chạm giữa các tàu đặt ở tầng dẫn đường, không ở tầng tàu ảo;
  - không có bán kính sai số bám ε trong ràng buộc.
- [suy luận] Kết luận an toàn của Định lý 1 có đúng lỗ hổng mà margin ε của ta nhắm tới: ràng buộc đặt lên lệnh, còn tàu thật chỉ ISS.
- [suy luận] Có thể làm baseline "CBF rời rạc trên tích phân kép, MPC cuốn chiếu, đội hình phạt slack". Bản đơn giản hóa: thay CNO bằng QP hoặc NLP chuẩn, và dùng MPC tập trung. Thiếu tham số vật cản ở Bảng I, nhưng ta dùng kịch bản riêng nên không cần.
