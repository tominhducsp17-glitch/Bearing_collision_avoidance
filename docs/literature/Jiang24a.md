# Jiang24a: bao vây mục tiêu hợp tác an toàn cho ASV, dùng bộ dự báo mờ thời gian hữu hạn và ISSf-HOCBF

Y. Jiang, Z. Peng, L. Liu, D. Wang, F. Zhang, "Safety-Critical Cooperative Target Enclosing Control of Autonomous Surface Vehicles Based on Finite-Time Fuzzy Predictors and Input-to-State Safe High-Order Control Barrier Functions", IEEE Trans. Fuzzy Syst. 32(3), 2024, tr. 816–830. DOI 10.1109/TFUZZ.2023.3309706.
File: `papers/2_lien_quan/Safety-Critical_Cooperative_Target_Enclosing_...pdf`. Đây là [20] của Paper A.

## (1) Bài toán
Đội ASV thiếu cơ cấu chấp hành bao vây một tàu mục tiêu đang cơ động, theo đội hình vòng tròn. Các ASV tránh vật cản và tránh lẫn nhau. Mô hình động lực, hệ số khuếch đại đầu vào và nhiễu đều không biết; đầu vào bị chặn (Tóm tắt).

## (2) Mô hình
- ASV thiếu cơ cấu chấp hành, động lực không biết. Bộ dự báo mờ thời gian hữu hạn học động lực từ tích phân dữ liệu quá khứ.
- Bộ ước lượng phân tán khôi phục vị trí mục tiêu.

## (3) Kiến trúc
- Luật bao vây danh định (47), (50), (54).
- QP lên lực và mô men (64), giải bằng mạng nơ-ron chiếu.
- Ràng buộc an toàn đặt ở tầng động lực của **tàu thật**.

## (4) Công cụ an toàn
- **ISSf-HOCBF** (Định nghĩa 9, (18)): HOCBF cho bậc tương đối m, với số hạng ∂φ_{m−1}/∂x·d và −ι(‖d‖).
- **Ràng buộc:** tàu–vật cản và tàu–tàu.
- **QP:** có chặn đầu vào. Ràng buộc cứng.

## (5) Bất định đối với an toàn
Sai số dự báo d được xem là nhiễu, nên chỉ có ISSf (Đl1, Đl2).

## (6) Khả thi
Có chặn đầu vào. **Không có kết quả khả thi** của QP.

## (7) Deadlock
Không có.

## (8) Co giãn đội hình
Không có. Bán kính vòng bao vây cố định.

## (9) Định lý
- **Định lý 1:** h là ISSf-HOCBF và u ∈ K_ihcbf thì hệ ISSf trên C. Chứng minh như Bổ đề 3.
- **Định lý 2:** hệ kín ISS, sai số UUB, hệ ISSf với C_ij và C_ik^o, và chặn đầu vào được tôn trọng.

## (10) Mô phỏng
**Bốn bộ điều khiển được so (Hình 12–14, Bảng so sánh số):**
1. danh định;
2. CBF [27];
3. HOCBF [30];
4. ISSf-HOCBF đề xuất.

## (11) Không nói rõ
Khả thi khi có cùng lúc nhiều HOCBF và chặn đầu vào.

## (12) Liên hệ [suy luận]
- [suy luận] HOCBF dạng ISSf cho đội ASV, gồm cả tàu–tàu, đã có. Ta không tuyên bố "HOCBF bậc 2 cho đội tàu" là mới.
- [suy luận] Baseline so sánh của bài (danh định / CBF / HOCBF / ISSf-HOCBF) là mẫu tốt cho bảng so sánh của ta.
- [suy luận] Đây là bài Paper A trích, nên reviewer của nhóm Paper A sẽ biết bài này.
