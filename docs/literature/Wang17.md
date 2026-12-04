# Wang17: chứng nhận barrier an toàn cho hệ nhiều robot không va chạm

L. Wang, A. D. Ames, M. Egerstedt, "Safety Barrier Certificates for Collisions-Free Multirobot Systems", IEEE Trans. Robotics 33(3), 2017, tr. 661–674. DOI 10.1109/TRO.2017.2659727.
File: `papers/2_lien_quan/SafetyBarrierCertificatesForCollisionFreeMultiRobotSystems-WangEtAl.pdf`.
[không chắc] Trang cuối là 674: suy ra từ số trang PDF (14 trang bắt đầu từ 661). Tiêu đề trong file ghi "Collisions-Free".

## (1) Bài toán
Sửa tối thiểu bộ điều khiển danh định (nominal) của nhiều robot để đảm bảo không va chạm. Bài giải ba vấn đề: phân tán hóa, khả thi của QP, và deadlock.

## (2) Mô hình ở từng tầng
- Tích phân kép phẳng ṗ_i = v_i, v̇_i = u_i (4), với ‖v_i‖∞ ≤ β_i và ‖u_i‖∞ ≤ α_i. Không nhiễu, không bất định.
- Thí nghiệm trên robot Khepera III (unicycle). Một phép đồng phôi (diffeomorphism) theo [34] xấp xỉ unicycle thành tích phân kép (mục VIII). Sai số của phép xấp xỉ này không được phân tích.

## (3) Kiến trúc
Bộ lọc an toàn bọc ngoài bộ điều khiển danh định û_i, cùng một tầng gia tốc.
- Có bản tập trung (9), (11) và bản phân tán (12).
- Ràng buộc đặt lên gia tốc u_i. Với vật cản, vật cản được xem như tác tử không có đầu vào (mục III).

## (4) Công cụ an toàn
ZCBF (zeroing CBF), ràng buộc cứng trong QP.
- **h_ij (6):** h_ij = √(2(α_i + α_j)(‖Δp_ij‖ − D_s)) + Δp_ijᵀΔv_ij/‖Δp_ij‖. Hàm này được dẫn từ điều kiện phanh tối đa (5): khoảng cách còn lại sau khi phanh phải ≥ D_s.
- **Hàm lớp K:** κ(h) = γh³ (3).
- **Ràng buộc (7):** tuyến tính theo (u_i, u_j), viết dạng A_ij u ≤ b_ij.
- **QP:** min Σ‖u_i − û_i‖² với (7) và ‖u_i‖∞ ≤ α_i (9).
- **Láng giềng rút gọn:** chỉ cần xét cặp trong bán kính D_N (10) (Định lý III.2).
- **Phân tán (12):** chia vế phải theo tỉ lệ gia tốc, α_i/(α_i + α_j) · b_ij.
- **Relaxed ZCBF (Định lý V.1):** ḣ ≥ −k_r(t)κ(h) với k_r ≥ 1 là biến quyết định của QP, có phạt c_K‖K_r − 1‖² (13).
- **CBF khả thi (15)–(16):** ĥ_ij dựa trên điểm giữa quãng phanh.

## (5) Bất định đối với an toàn
- Không xét nhiễu hay sai số bám. Bài chỉ nhắc rằng ZCBF có tính bền: nó kéo trạng thái về C khi bị vi phạm (mục VI).
- Lấy mẫu rời rạc: không phân tích. Mô phỏng tính theo "time step".

## (6) Khả thi khi có giới hạn đầu vào
- Có chặn ‖u‖∞ ≤ α_i trong QP. Bài nói rõ: tập chấp nhận được có thể rỗng khi N lớn (sau (8)).
- **Giải pháp (mục VI):** chuyển sang chế độ phanh khi QP vô nghiệm (17).
  - Bổ đề VI.1: nếu ĥ_ij ≥ 0 khi bắt đầu phanh tối đa thì ‖Δp_ij(t)‖ ≥ D_s trên toàn quãng phanh.
  - Định lý VI.2: bộ điều khiển phanh lai (17) giữ an toàn nếu xuất phát an toàn.
  - Bài thừa nhận QP (16) vẫn có thể vô nghiệm; chế độ phanh là phương án khả thi cuối cùng.
- Bảng III so sánh: nominal có không gian chấp nhận được chuẩn; relaxed có không gian mở rộng; feasible có không gian thu hẹp nhưng bảo đảm khả thi.

## (7) Deadlock
- **Phát hiện (Định nghĩa VII.1):** u_i = 0, v_i = 0 và û_i ≠ 0.
- **Phân loại** bằng LP độ rộng tập khả thi δ_LP:
  - loại 1: u = 0 ở đỉnh của P_i;
  - loại 2: u = 0 trên cạnh của P_i;
  - loại 3: δ_LP ≥ 0, tức tập rỗng.
- **Thoát bằng nhiễu loạn nhất quán** (luật giao thông, quay theo chiều kim đồng hồ):
  - loại 1: nới ràng buộc bên trái, siết bên phải;
  - loại 2: thêm δ⊥ vuông góc bên trái û_i;
  - loại 3: không xử lý được.
- Mệnh đề VII.1 (loại 1, 2 được giải) và Thuật toán 1.
- Bài nói livelock vẫn có thể xảy ra.

## (8) Co giãn/biến dạng đội hình
Không có biến co giãn. Đội hình leader–follower bị CBF làm biến dạng gần vật cản (mục VIII-B): "the shape of the formation was deformed".

## (9) Các định lý/bổ đề
- **Định lý [26]:** u Lipschitz và u ∈ S(x) thì C bất biến tiến và ổn định tiệm cận trong D.
- **Định lý III.1 (tập trung):** u thỏa (7) và trạng thái ban đầu trong C thì an toàn.
- **Định lý III.2:** chỉ cần xét láng giềng ‖Δp‖ ≤ D_N.
- **Định lý IV.1 (phân tán):** an toàn được giữ.
- **Định lý V.1:** CBF nới với k_r(t) ≥ 1 liên tục vẫn giữ bất biến.
- **Bổ đề VI.1 và Định lý VI.2:** phanh lai.
- **Mệnh đề VII.1:** deadlock loại 1, 2 được thoát.

## (10) Mô phỏng
- **Hoán đổi vị trí 20 robot trên vòng tròn,** D_s = 10. Bộ danh định PD û = −k1(p − r) − k2 v. Chạy bản tập trung (Hình 3) và phân tán (Hình 4).
- **Thời gian tính (Bảng II):** tập trung có láng giềng: 11.8 / 28.8 / 238.3 ms với N = 20 / 60 / 100. Phân tán: 6.00 / 5.99 / 8.05 ms. Giải bằng MATLAB quadprog.
- **Hai robot đi tới đích** với ba loại chứng nhận, D_s = 0.4 (Hình 6–7). Chỉ số: thời gian can thiệp 4.5 / 2.9 / 5.4 s.
- **Thí nghiệm:** 8 Khepera hoán đổi vị trí; 5 Khepera đội hình leader–follower qua vật cản tĩnh.
- **Chỉ số:** khoảng cách giữa các cặp, thời gian can thiệp, thời gian tính. Không có baseline từ bài khác.

## (11) Những gì bài không nói rõ
- Giá trị γ, k1, k2, α_i, β_i trong mô phỏng. [không chắc] Có thể nằm trong hình mà PDF không trích được.
- Chặn vận tốc β_i chỉ dùng trong (10), không phải ràng buộc trong QP. Bài không nêu cách giữ ‖v‖∞ ≤ β.
- Cách tham số k_γ(left), k_γ(right), k_δ trong Thuật toán 1 được chọn.
- Ảnh hưởng của sai số xấp xỉ unicycle → tích phân kép lên an toàn.

## (12) Liên hệ với dự án [suy luận]
- [suy luận] Bộ lọc tập trung của ta (QP trên Π của tàu ảo tích phân kép, ràng buộc cặp, chặn gia tốc) cùng khung với mục III của Wang17. Hàm h của ta khác: HOCBF ‖Δp‖² − D², không phải h dạng phanh (6). Phần "CBF-QP tập trung cho tích phân kép" vì vậy không mới.
- [suy luận] Wang17 đã chỉ ra QP có thể vô nghiệm khi có chặn gia tốc. Bài đưa chế độ phanh và CBF dạng phanh làm lời giải. Đây là baseline tự nhiên cho mục "khả thi" của ta.
- [suy luận] Định nghĩa deadlock (u = 0, v = 0, û ≠ 0) và cách thoát bằng nhiễu loạn nhất quán là baseline cho thoát deadlock. Ta dự kiến thoát bằng co đội hình, tức cùng mục tiêu nhưng biến khác.
- [suy luận] Baseline code được ngay: (6), (7), (12), (13), (15)–(17) đều có công thức đầy đủ. Cần tự chọn γ và c_K, vì bài không ghi.
