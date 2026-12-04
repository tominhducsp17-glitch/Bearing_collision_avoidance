# Liu24: thuật toán tránh vật cản nhanh cho đội hình UAV dựa trên trường thế nhân tạo

Y. Liu, C. Chen, Y. Wang, T. Zhang, Y. Gong, "A fast formation obstacle avoidance algorithm for clustered UAVs based on artificial potential field", Aerospace Science and Technology 147 (2024) 108974. DOI 10.1016/j.ast.2024.108974.
File: `papers/2_lien_quan/1-s2.0-S127096382400107X-main.pdf`. PDF 17 MB; trích chữ được, nhưng nhiều công thức bị vỡ.

## (1) Bài toán
Đội hình quadrotor leader–follower hình thành trong thời gian hữu hạn, và tránh nhanh các vật cản tĩnh và động. Trong đó có vật cản nhanh hơn tốc độ tối đa của UAV (Tóm tắt, mục 1).

## (2) Mô hình ở từng tầng
- **Vị trí (15):** ẍ = u_a − k ẋ/m, có lực cản khí động. Tư thế (19), (20). Không nhiễu. [không chắc] Mô hình đầy đủ (10)–(11) bị vỡ khi trích chữ.
- **Giới hạn:** v_max = 10 m/s, a_max = 10 m/s² (mục 4). [không chắc] Không rõ các giới hạn này được ép trong bộ điều khiển hay chỉ dùng cho hàm ρ_duo.

## (3) Kiến trúc
- Bộ điều khiển đồng thuận thời gian hữu hạn cho vị trí (16)–(18), cộng bộ điều khiển tư thế (21).
- Lực đẩy APF được cộng vào lệnh vị trí. [không chắc] Cách cộng cụ thể không đọc được.
- Tránh va chạm giữa UAV và với vật cản cùng đặt ở tầng vị trí, lên lực hoặc gia tốc lệnh.

## (4) Công cụ an toàn
APF (trường thế nhân tạo), tức phạt mềm qua lực đẩy, không phải ràng buộc cứng.
- **Thế giữa UAV:** dạng hàm Morse tổng quát, tiến tới +∞ khi khoảng cách → |ρ_ij|_min (mục 3.2).
- **Vùng cân bằng ρ_bal:** trong vùng này lực đẩy giữa UAV tắt, để không đánh nhau với bộ điều khiển đội hình.
- **Thế vật cản:** nhân với g_o, hàm tăng theo vận tốc vật cản. Bán kính ảnh hưởng ρ_duo phụ thuộc v_ok so với v_max.
- **Thế phụ:** dùng nhiễu loạn ngẫu nhiên D_rov (39) để thoát cực tiểu cục bộ, và quay lực về vùng vuông góc với vận tốc vật cản (S_rov, R_rov(β_rov)) ((41)–(44)).

## (5) Bất định đối với an toàn
Không xét nhiễu. Không có chứng minh an toàn. An toàn chỉ được kiểm bằng khoảng cách nhỏ nhất trong mô phỏng (Bảng 4–7).

## (6) Khả thi khi có giới hạn đầu vào
Không có định lý. Có v_max và a_max, nhưng không chứng minh lực APF tôn trọng chúng.

## (7) Deadlock
Bài gọi đây là bài toán cực tiểu cục bộ của APF, và xử lý bằng nhiễu loạn ngẫu nhiên D_rov (39). Không có định nghĩa deadlock hình thức, không có cơ chế phát hiện, không có chứng minh thoát.

## (8) Co giãn/biến dạng đội hình
Không có biến co giãn. Đội hình bị vỡ khi tránh vật cản, rồi tái lập sau đó (mục 4.2, Hình 12(c)–(e)).

## (9) Các định lý/bổ đề
- **Bổ đề 2.1, 2.2:** hệ đồng nhất (homogeneous); ổn định thời gian hữu hạn khi V̇ + CV^a ≤ 0.
- **Định lý 1:** đội đạt đồng thuận vị trí trong thời gian hữu hạn T_p, với topo cố định và liên thông. Không có định lý về tránh va chạm.

## (10) Mô phỏng
- **Cấu hình:** 1 leader ảo, 9 follower (Hình 9). 5 vật cản tĩnh (trụ và cầu, Bảng 2), 3 vật cản động MO1–MO3 (Bảng 3). MO2 nhanh hơn v_max.
- **Tham số:** ρ_dij = 2.8 m, |ρ_ij|_min = 0.5 m, s1 = 2 m.
- **Chỉ số:** khoảng cách nhỏ nhất tới vật cản và giữa UAV (Bảng 4–7; ví dụ 4.71 m tới vật cản trụ), thời điểm đồng thuận độ cao và vận tốc, biên độ dao động độ cao.
- **Baseline:** APF truyền thống. Bảng 7 cho thấy follower không tránh được với APF truyền thống. [không chắc] Chi tiết Bảng 6–7 chỉ đọc được một phần.
- **Thí nghiệm** trên nền tảng thực (mục 5).

## (11) Những gì bài không nói rõ
- Cách cộng lực APF với bộ điều khiển thời gian hữu hạn, và ảnh hưởng của nó tới Định lý 1.
- Không có bảo đảm an toàn hình thức.
- Nhiễu loạn ngẫu nhiên D_rov làm hệ không tất định. Bài không phân tích.

## (12) Liên hệ với dự án [suy luận]
- [suy luận] Đây là baseline APF tiêu biểu: phạt mềm, không có chứng minh. Paper B cũng dùng APF làm baseline (trích [8] của Paper B, không phải bài này).
- [suy luận] Code được baseline APF tối giản: lực đẩy Morse giữa các tàu ảo và với vật cản, cộng vào Π. Không cần phần thế phụ và nhiễu loạn ngẫu nhiên. Cần tự chọn k_rep, ρ_d, vì công thức trích ra không đầy đủ.
