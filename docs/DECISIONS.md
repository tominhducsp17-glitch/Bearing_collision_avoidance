# Quyết định đã chốt với thầy (bám vào khi viết toán và viết bài)

File này chỉ ghi **cái đã chốt** và nguồn. Lý do chi tiết và số liệu nằm ở `docs/findings.md`. Khi một quyết định đổi, sửa dòng tương ứng và ghi ngày, đừng xóa.

## Hướng bài

| # | Quyết định | Ngày, nguồn |
|---|---|---|
| Q1 | Ba thứ cốt lõi phải có: tầng thấp H∞ (Paper A), đội hình, tránh va chạm bằng CBF. | 3/12, gặp thầy |
| Q2 | **Giữ bearing.** Đội hình đích p* = T p_ℓ dựng từ bearing như Paper A (8). Virtual structure chỉ dùng để so sánh và nhắc trong Remark (khung đúng cho mọi T tuyến tính). | 7/12, Zalo (thầy thả tim) |
| Q3 | **Luật follower: luật (10) của Zhao–Zelazo** (TCNS 2017, có tiếp dẫn gia tốc), bám đích chính xác. **CBF chỉ đặt ở leader** (QP trên (κ, β) + chứng nhận phanh, Định lý R). Luật (13) của Paper A giữ làm phương pháp so sánh. | 7/12, Zalo: "Cũng được nhé" |
| Q4 | **ε lấy từ miền UUB** của Định lý 1 Paper A, ‖Z‖ ≤ √(σc₁/λ), rồi cộng vào khoảng cách an toàn (d_safe + L_w(ε + δ_e)). ε đo trong mô phỏng dùng để đối chiếu độ bảo thủ. A3 chuyển từ "giả thiết kiểm bằng dữ liệu" thành hệ quả của Định lý 1 Paper A. | 7/12, Zalo: "Thực ra UUB cũng cho được miền cụ thể… dựa vào miền hấp dẫn có thể luận ra ε" |
| Q5 | **Giữ Giả thiết 1 của Paper A** (vận tốc leader hằng) và lập luận như Paper A. | 7/12, Zalo: thầy trả lời "YES" |

## Cách viết suy ra từ các quyết định trên

- **Câu chào hàng của bearing (Q2):** giữ hình dạng thì khoảng cách mọi cặp tàu tỉ lệ với hệ số co giãn, nên tránh va chạm giữa các tàu chỉ còn một điều kiện s ≥ s_min. QP an toàn có 2 biến, không phụ thuộc số tàu. **Về phân tán (sửa 7/12):** luật (10) bản giải chung (`vs`, dùng trong định lý) cần leader phát p*, v*, a* cho mọi follower, nên **không** phân tán. Chỉ bản `bff` (Jacobi, dùng thông tin láng giềng) là phân tán, và bản này kém ở S2b. Cách viết: đội hình đích *định nghĩa* bằng bearing (chỉ cặp leader quyết định kích thước); "có thể cài đặt phân tán (bff), kèm số liệu thật" là nhận xét phụ, không phải đóng góp chính. Leader giải tập trung.
- **Luật follower (Q3):** bắt buộc trích Zhao–Zelazo TCNS 2017 cho luật (10) và cho lập luận an toàn giữa các tàu (Định lý 10 của họ). Điểm thêm của ta: khoảng cách giữa các đích được chính luật leader bảo đảm (s ≥ s_min), thay vì giả thiết trên quỹ đạo leader cho trước. Mô tả luật (13) của Paper A đúng sự thật: thiếu tiếp dẫn gia tốc nên trễ khi co giãn; không chê Paper A (bài của nhóm thầy), chỉ nói bài mới có ràng buộc an toàn nên cần bám chính xác.
- **Giả thiết 1 (Q5):** viết theo đúng cách của Paper A, trang 6: "from an engineering perspective… p̈_d negligible sau T₁". Thêm một Remark ngắn: leader chỉ đổi tốc độ trong các đoạn qua vật cản, kèm số liệu ε đo được vẫn thỏa ở các đoạn đó. Ghi chú nội bộ (không đưa vào bài): luật (9) của Paper A cũng đổi vận tốc leader khi β ≠ 0, tức 30/40 s mô phỏng theo (63). Cách "lách" cụ thể để thầy quyết khi sửa bản thảo; không tự mở thêm câu hỏi này với thầy.
- **ε (Q4):** ghi rõ các hằng σ, θ₁, θ₂ chọn thế nào để thỏa (31) của Paper A, và c₁ tính từ critic đã học cộng chặn nhiễu. Nếu chặn lý thuyết bảo thủ hơn nhiều so với ε đo, trình bày cả hai (lý thuyết bảo đảm, đo cho thấy biên thực tế nhỏ hơn).

## Quyết định kỹ thuật cho plan giai đoạn 3 (Đức duyệt 7/12, tối)

Nguyên tắc chung (Đức, 7/12): mọi quyết định bám sát điều đã chốt với thầy (Q1–Q5), và chọn góc nhìn có lợi cho phương pháp của ta.

| # | Quyết định | Bám vào |
|---|---|---|
| K1 | **ε_UUB là biên an toàn trong bản mô phỏng cuối**: d_safe + L_w(ε_UUB + δ_e). ε đo (≈ 0,43 m) chỉ để đối chiếu độ bảo thủ, không làm biên. | Q4, Q5: thầy chốt "ra miền cụ thể cho ε rồi cộng vào khoảng cách an toàn" |
| K2 | Nếu ε_UUB lớn hơn mức S1 cho phép (≈ 1,13 m), làm theo thứ tự: **(1)** chặn chặt hơn (chặn nhiễu sát thực tế, phép kẹp chặt hơn, vẫn theo lập luận Paper A); **(2)** chọn sân chơi vừa ε_UUB (nới kênh S1, khoảng trống S2; nguyên tắc 1); **(3) chỉ khi chưa đủ:** tăng q của tầng H∞ rồi học lại IRL. | Q4; CLAUDE.md nguyên tắc 1 |
| K3 | **Mọi phương pháp (cả baseline) dùng chung một ε_UUB**, tính c₁ trên miền υ_d chung của mọi phương pháp. Bất đẳng thức tiêu tán tầng thấp không phụ thuộc cách sinh tham chiếu, nên ε_UUB hợp lệ cho cả baseline có ghép ngược. Báo cả ε_UUB miền riêng của ta và miền chung. | Q4; nguyên tắc 2 (baseline không chỉnh, chỉ nhận chung biên) |
| K4 | Ngưỡng kiểm W_a ở A1: tương đối ≤ 1e−10 × max\|W_a\| (sai khác đo ≈ 1e−13, sai số làm tròn). Mọi lượt chạy vẫn dùng W_a cũ. | — |
| K5 | Câu hỏi ở `eps_uub.md` mục 8: (1) viết P_zz + phép kẹp affine thành "làm tường minh các hằng cho critic bậc hai"; (2) chuyện Φ là phần ngoài hình cầu: một câu trong chứng minh, giọng bổ sung kỹ thuật (không phải "sửa Paper A"); (3) xem K3; (4) cộng sup ρ⁺ đo được vào c₁, viết như sai số xấp xỉ bị chặn (giả thiết chuẩn của ADP). | Q5 (lập luận như Paper A; Paper A là bài của nhóm thầy) |
| K6 | Danh sách B1: mode (b) không có bộ lọc follower, mode (a), fixed_cbf, percbf, qp_b13, brake_b13, bff; bỏ mode (b) có lớp dự phòng; lưới có Case 2 S2b. | Q3; DECISIONS "Chưa chốt" (chạy cả hai chế độ) |

## Kế hoạch đã báo thầy (7/12)

1. Toán: hoàn thiện Định lý R (leader luôn có lệnh an toàn), mệnh đề bám chính xác (follower không cần CBF riêng), nối với Định lý 1 Paper A để ra ε từ miền UUB, thành định lý an toàn cho tàu thật.
2. Mô phỏng: Monte Carlo đội 4 và 6 tàu qua kênh hẹp (S1) và vật cản (S2), so với CBF đội hình cố định, CBF từng tàu và luật (13).
3. Viết bản thảo; hẹn gửi thầy bản nháp đầy đủ sau khoảng 3–4 tuần (đầu tháng 1/2027).

## Chưa chốt

- Lịch gặp thầy tuần này (đã hỏi 7/12).
- Tạp chí định gửi (hỏi khi gặp).
- Kể một hay hai chế độ. **Đức chốt 7/12: chạy cả hai trong bản cuối, chọn cách kể khi viết bài.**
  - Chế độ (a) "Ours, mode (a)": bộ tham số mặc định (giới hạn tốc độ đổi lỏng), follower luật (10) **có** bộ lọc CBF. Đội co ít, qua S1 nhanh hơn; follower bão hòa, an toàn cần A1 (bộ lọc follower khả thi; số: 0 bước vô nghiệm / 440 lượt).
  - Chế độ (b) "Ours, mode (b), no follower filter": BV2 thỏa (C1), **không** bộ lọc follower, đủ bảo đảm (Định lý R + prop:exact), không cần A1. Co sâu hơn ("co sớm, giữ biên lớn"), cách bờ xa hơn, qua S2 nhanh hơn.
  - Hai cách kể để chọn sau: (1) (b) chính, (a) là Remark "nới giới hạn thì co ít hơn nhưng cần A1"; (2) "một khung, hai cách dùng", hai chế độ ngang hàng.
  - Lưu ý thuật ngữ: **A1 (bộ lọc follower khả thi) khác Giả thiết 1 của Paper A (vận tốc leader hằng, Q5).**
