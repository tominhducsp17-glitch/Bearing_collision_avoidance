# Cong25: điều khiển đội hình phân tán có chứng nhận an toàn cho đội ASV nối mạng, hợp nhất CLF và CBF

S. Cong, N. Gu, H. Wang, D. Wang, Z. Peng, "Safety-Certified Distributed Formation Control of Networked Autonomous Surface Vehicles by Unifying Control Lyapunov and Control Barrier Functions", J. Syst. Sci. Complex. 38(2), 2025, tr. 837–856. DOI 10.1007/s11424-025-4494-8.
File: `papers/2_lien_quan/Safety-Certified Distributed Formation Control of ...pdf`.

## (1) Bài toán
Đội ASV đi theo đường cho trước (path-guided), giữ đội hình displacement d_i, tránh vật cản tròn tĩnh, và chịu chặn đầu vào (8)–(11).

## (2) Mô hình
- ASV đủ cơ cấu chấp hành (6), đổi sang dạng bậc hai trong hệ Trái Đất (7): ẋ2 = u + f + w.
- Bộ dự báo nơ-ron với high-order tuner xấp xỉ f + w ((14)–(16), Bổ đề 3.1–3.2).

## (3) Kiến trúc
- **Tầng động học:** luật ι_{i,2} (35), ghép ISS-CLF (28) và ISSf-CBF (33) bằng trọng tâm Gauss.
- **Tầng động lực:** dùng backstepping, rồi giải QP (46) bằng tối ưu nơ-ron (47).

An toàn đặt trên tàu thật, qua backstepping, với barrier h_{i2} = h_{i1} − ‖s_{i,2}‖²/(2ξ_b) (40).

## (4) Công cụ an toàn
- **ISSf-CBF** (Định nghĩa 2.3), với h = ‖x_{i,1} − x_l‖² − R_l² (31).
- **CBF backstepping** để khỏi phải đạo hàm nhiều lần phi tuyến (40)–(44). Đây là cùng ý với "h − V" của Cohen24 và Molnar.
- **QP (46):** min ½uᵀQu, với Aᵀu ≤ min{C^l, C^b} và chặn u. CLF và CBF có chung hệ số A_i = s_{i,2}.

## (5) Bất định đối với an toàn
Sai số dự báo x̃_{i,2} được xem là nhiễu, nên chỉ có ISSf (49).

## (6) Khả thi
Có chặn đầu vào (11). **Không có kết quả khả thi**.

## (7) Deadlock
Không có.

## (8) Co giãn đội hình
Không có (d_i cố định).

## (9) Định lý
- **Định lý 3.3:** dưới GT 2.5–2.6, hệ ISSf và ổn định. Chứng minh ngắn (48)–(49).
- **Bổ đề 3.1–3.2:** tuner bị chặn; bộ dự báo ISS.

## (10) Mô phỏng
- **Cấu hình:** 5 ASV, 1 leader ảo, đường y_r(θ_r), 2 vật cản (R = 2 m và 1 m).
- **Giới hạn và tham số:** chặn u = ±[15, 5, 2]; α = 0.05h.
- **Baseline:** chỉ so bộ dự báo (với [45]), không so phương pháp an toàn.

## (11) Không nói rõ
- **Không tránh va chạm giữa các ASV.** Mục 5 ghi đây là hướng tương lai.
- Khả thi.

## (12) Liên hệ [suy luận]
- [suy luận] Đe dọa thấp. Bài cho thấy nhóm Peng năm 2025 vẫn chưa làm tàu–tàu kèm co giãn trong khung này.
- [suy luận] Cấu trúc CBF backstepping (h − ‖s‖²/2ξ) gần với ý h_V (C3) của ta. Cần trích khi viết C3.
