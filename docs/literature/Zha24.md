# Zha24: thiết kế tham số biến đổi đội hình phân tán cho thao tác đội hình động với ràng buộc bearing

X. Zhang, Q. Yang, J. Lyu, X. Zhao, H. Fang, "Distributed Variation Parameter Design for Dynamic Formation Maneuvers with Bearing Constraints", IEEE Trans. Automation Science and Engineering 21(3), 2024, tr. 3664–3677.
Thông tin xuất bản lấy từ danh mục tài liệu của Li26 ([25]) và trang IEEE Xplore 10149046. [không chắc] Bản PDF có trong máy là bản tác giả, không có trang bìa của tạp chí.
File: `papers/2_lien_quan/2023TASE_scaling.pdf`. Ghi chú đọc ngày 1/12/2026.

## (1) Bài toán
Thiết kế trực tuyến, phân tán, tham số co giãn κ và tịnh tiến q của toàn đội hình theo "kích thích" từ môi trường, sao cho các bearing được giữ nguyên (Tóm tắt, mục II-C).

## (2) Mô hình
- Robot là tích phân kép p̈_i = u_i trong ℝ³ (3).
- Quỹ đạo tham chiếu p* cho trước, mọi robot đều biết. Đội hình danh định r* cố định.
- Vị trí mong muốn p_di = p* + q_i + κ_i r*_i, được một bộ điều khiển đội hình phân tán cổ điển [10] bám theo (mục V).
- Không nhiễu, không bất định.

## (3) Kiến trúc
1. Mỗi robot nhận một kích thích f_i (bị chặn, GT2), rồi chiếu f_i lên các cạnh của đội hình danh định (5).
2. Từ đó sinh ra một chính sách co cục bộ ρ_i bằng tích phân bậc ba ảo, với luật trượt danh định (4), (6)–(7).
3. Chính sách này được lọc bằng HOCBF trong QP (18).
4. Bộ lọc đồng thuận DAT gộp các ρ_i thành một κ chung, theo trung bình có trọng số (15)–(16).
5. Tịnh tiến q làm tương tự (mục IV).

## (4) Công cụ an toàn
- **HOCBF chỉ ràng buộc chính biến tỉ lệ:**
  - h1 = ε_κ² − [ρ̈ + a_κρ̇ + b_κ(ρ − κ_min)]²: chặn biên độ để DAT hội tụ (8);
  - h2 = ρ − κ_min ≥ 0: kích thước tối thiểu để tránh va chạm giữa robot (9).
- **Tránh vật cản không dùng CBF:** dùng kích thích f_i theo luật (35), f_i = 4·n̄_i,min khi ‖n̄_i,min‖ ≤ 5, và f_i = 0 khi xa hơn. Đây là luật kiểu trường thế đẩy, bật khi vật cản gần nhất vào trong 5 m.

## (5) Bất định đối với an toàn
Không xét. Sai số bám của bộ điều khiển đội hình [10] không có trong phân tích. Mô phỏng có thêm nhiễu đo Gauss, xử lý bằng bộ lọc thông thấp (Hình 6).

## (6) Khả thi
Định lý 2: nếu các tham số của hàm lớp K thỏa (14), thì luôn tồn tại µ thỏa cả hai ràng buộc HOCBF, tức chúng chia sẻ được điều khiển (control-sharing, theo [40]). Kết quả này chỉ cho các ràng buộc **trên biến tỉ lệ**, không cho ràng buộc với vật cản.

## (7) Deadlock
Không bàn.

## (8) Co giãn đội hình
- κ do kích thích f_i quyết định: chỉ phần f_i làm co đội hình được tính (5). Nhỏ nhất là κ_min.
- Phân tán: mỗi robot có một ρ_i riêng, rồi DAT đưa về đồng thuận (Định lý 3).
- Tịnh tiến q cũng dùng để né vật cản.

## (9) Định lý
- **Định lý 1:** chính sách co cục bộ hội tụ về κ* = 1 khi v_iκ = 0.
- **Định lý 2:** các HOCBF h1, h2 chia sẻ được điều khiển, với điều kiện (14).
- **Định lý 3:** DAT đạt đồng thuận, với điều kiện (17).
- **Định lý 4, 5:** tương tự cho tịnh tiến.
- **Không có định lý an toàn nào với vật cản.**

## (10) Mô phỏng
- **Cấu hình:** 7 robot trong ℝ³, vật cản hình trụ, kích thích theo (35), nhiễu đo kèm lọc thông thấp. Tham số cho ở mục V-A (κ_min = 0.3, k_κf = 70, ...).
- **Thí nghiệm:** tối đa 4 robot.
- **Chỉ số:** hình quỹ đạo, các tham số κ và q, khoảng cách. [không chắc] Không thấy bảng số tổng hợp trong phần đã đọc.

## (11) Không nói rõ
- Khoảng cách thật tới vật cản có được bảo đảm hay không.
- Ảnh hưởng của sai số bám.
- Cách chọn ngưỡng 5 m và hệ số 4 trong (35).

## (12) Liên hệ với dự án [suy luận]
- [suy luận] Đây là bài gần nhất với Đ1, cùng với Li26. Cùng ý: kích thước do môi trường quyết định, không định trước. Khác ta ở bốn điểm:
  1. Kích thước do kích thích kiểu trường thế (35) quyết định; HOCBF chỉ giữ κ ≥ κ_min. Ở ta, β được chọn **trực tiếp** sao cho ràng buộc HOCBF/CBF với bờ và vật cản của **toàn bộ đội hình đích** được thỏa.
  2. Không có định lý an toàn với vật cản; ta có Định lý 1, 2.
  3. Không xét sai số bám; ta có biên ε cho tầng thấp học được.
  4. Zha24 phân tán (DAT); ta tập trung ở leader. Đây là điểm yếu của ta, phải nêu thẳng.
- [suy luận] Định lý 2 của Zha24 (chia sẻ được điều khiển) là loại kết quả khả thi mà reviewer sẽ so với Định lý 2 của ta. Của ta mạnh hơn ở chỗ phủ cả ràng buộc với bờ và vật cản, nhưng yếu hơn ở chỗ tập trung.
- [suy luận] Baseline B11 (co giãn kiểu Zha24) code được: luật (35), tích phân bậc ba (4)–(7), HOCBF (8)–(9). Tham số có đủ ở mục V-A. Đơn giản hóa: bỏ DAT, vì leader quyết định.
