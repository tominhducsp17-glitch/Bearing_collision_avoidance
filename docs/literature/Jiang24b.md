# Jiang24b: bao vây nhiều mục tiêu có chứng nhận an toàn bằng ASV, dùng tối ưu phân tán chạy bằng mạng nơ-ron

Y. Jiang, Z. Peng, J. Wang, "Safety-Certified Multi-Target Circumnavigation With Autonomous Surface Vehicles via Neurodynamics-Driven Distributed Optimization", IEEE Trans. Syst. Man Cybern.: Syst. 54(4), 2024, tr. 2092–2103 [không chắc về trang cuối]. DOI 10.1109/TSMC.2023.3336200.
File: `papers/2_lien_quan/Safety-Certified_Multi-Target_Circumnavigation_...pdf`.

## (1) Bài toán
Đội ASV bao vây theo vòng tròn quanh tâm của một nhóm mục tiêu. Các ASV tránh vật cản tĩnh và động, tránh mục tiêu và tránh lẫn nhau. Có ràng buộc vận tốc và ràng buộc lực/mô men (Tóm tắt).

## (2) Mô hình
- ASV có phi tuyến và nhiễu (dạng Gauss–Markov khi mô phỏng). Bộ dự báo mờ thích nghi.
- Bộ quan sát mục tiêu phân tán, hội tụ trong thời gian hữu hạn (Bổ đề 4).

## (3) Kiến trúc
Ba mô-đun:
1. luật dẫn đường bao vây danh định (22);
2. **command governor phân tán**, sửa lệnh vận tốc (u_io, r_io) bằng QP (37), giải bằng nhiều RNN liên lạc theo sự kiện (39)–(40);
3. luật động lực (30) bám lệnh vận tốc an toàn.

Ràng buộc an toàn đặt lên **lệnh vận tốc**, tức tầng tham chiếu.

## (4) Công cụ an toàn
- **Ba luật tránh, mã hóa bằng CBF:**
  - vật cản: rẽ phải, (32)–(33);
  - mục tiêu: rẽ trái, (34)–(35);
  - tàu khác: tăng hoặc giảm tốc mà không đổi bán kính, h_a = ‖p_i − p_j‖ − R_a, (36).
- **QP tập trung theo tổng chi phí (37):** min Σ(υ_o − υ_n)ᵀQ(υ_o − υ_n), với các CBF trên và chặn vận tốc cùng lực (chặn lực được đổi thành chặn trạng thái).
- Ràng buộc cứng.

## (5) Bất định đối với an toàn
- **Định lý 1** kết luận các tập an toàn bất biến tiến, với lý do "bám lệnh tối ưu thì các ràng buộc (37) được thỏa" (Bổ đề 8, Bổ đề 1).
- [suy luận] Ràng buộc đặt lên lệnh vận tốc, còn tàu thật chỉ bám UUB. Chứng minh không có số hạng nào bù sai số bám. Đây là cùng lỗ hổng như Lyu24.

## (6) Khả thi
Có chặn vận tốc và lực (đóng góp 3). **Không có kết quả khả thi**. Bổ đề 8 chỉ nói RNN hội tụ tới nghiệm tối ưu (ngầm giả thiết có nghiệm).

## (7) Deadlock
Không có.

## (8) Co giãn đội hình
- Bán kính bao vây ρ_d cố định.
- Bài ghi nhận đội hình "co lại khi tránh vật cản và giãn ra khi tránh mục tiêu" (mục IV, sau Hình 5). Đây là hệ quả của luật rẽ trái/phải, **không phải biến co giãn** do ai quyết định.

## (9) Định lý
- **Định lý 1:** dưới GT1–3, hệ kín ISS, sai số bám UUB, và các tập C^o, C^t, C^a bất biến tiến.
- **Bổ đề 4:** quan sát mục tiêu hội tụ trong thời gian hữu hạn.
- **Bổ đề 6, 7:** các hệ con ISS.
- **Bổ đề 8 (theo [46]):** RNN hội tụ, không Zeno.

## (10) Mô phỏng
- **Cấu hình:** 2 mục tiêu, 4 ASV, 2 vật cản tĩnh, 2 vật cản động.
- **Giới hạn:** u ∈ [0, 3], r ∈ [−2, 2], τ_u ∈ [0, 40], τ_r ∈ [−10, 10].
- **Tham số:** R_a = 4, R_t = 3; α tuyến tính (0.1h, 2h, h).
- **Chỉ số:** khoảng cách (Hình 7–8); lệnh danh định so với lệnh tối ưu so với vận tốc thật (Hình 9); lực (Hình 10).

## (11) Không nói rõ
- Sai số bám giữa lệnh an toàn và vận tốc thật trong phần an toàn.
- Khả thi.
- Hình 9 cho thấy lệnh tối ưu bị gai ("spiky"). Bài chỉ nhắc, không phân tích.

## (12) Liên hệ [suy luận]
- [suy luận] Đây là bài gần nhất về kiến trúc **trên ASV**: lớp lọc CBF ở tầng tham chiếu (lệnh vận tốc) cho tầng thấp học hoặc thích nghi, có tàu–tàu và có chặn trạng thái và đầu vào. Ý "command governor bằng CBF cho đội ASV" vì vậy **đã có**.
- [suy luận] Chỗ hở sai số bám của bài này là luận cứ trực tiếp cho biên ε của ta. Có thể trích Jiang24b, Lyu24 làm ví dụ của "an toàn của lệnh ≠ an toàn của tàu".
- [suy luận] Hiện tượng "co khi né vật cản" xuất hiện ngẫu nhiên ở đây. Việc biến nó thành biến quyết định có bảo đảm (β) là điểm khác của C2.
