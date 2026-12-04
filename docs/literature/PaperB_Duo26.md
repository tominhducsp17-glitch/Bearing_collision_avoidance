# PaperB_Duo26: điều khiển an toàn cho nhiều quadrotor có nhiễu và bão hòa đầu vào bằng RHTF-CBF

L. Duo, H. Yin, P. Fu, A. Li, "Safety-critical control of multi-QUAVs under external disturbances and input saturation using RHTF-CBF", Journal of the Franklin Institute 363 (2026) 109129. DOI 10.1016/j.jfranklin.2026.109129.
File: `papers/1_goc/1656_JFI 26_Safety-critical control of multi-QUAVs under external disturbances and input saturation using RHTF-CBF.pdf`. Trong dự án gọi là "Paper B" hoặc "bài 6".

## (1) Bài toán
N quadrotor bay tới điểm đích trên quỹ đạo mong muốn riêng, tránh va chạm lẫn nhau: ‖ΔP_ij‖ ≥ l_i + l_j (5). Có nhiễu gió và bão hòa đầu vào. Có ba mục tiêu phụ: QP luôn khả thi, tránh deadlock, và không cần giả thiết chặn nhiễu hay chặn đạo hàm nhiễu (Tóm tắt, mục 1).

## (2) Mô hình ở từng tầng
- **Vị trí (1):** P̈_i = −G − F_pi + U_pi + D_pi, với lực cản tuyến tính F_pi đã biết và nhiễu D_pi không biết.
- **Bão hòa (2)–(3):** từng trục, |U_pi,j| ≤ U_pi,max.
- **Tư thế (4):** Θ̈_i = −F_Θi + U_Θi + D_Θi. Giả thiết 1: các góc nằm trong (−π/2, π/2) và (−π, π).
- **Bộ quan sát nhiễu (DOB) (16)–(17):** D̂_pi = δ_pi V̂_ei + V̇_ei, với V_ei = Ṗ_i − V_pi. Định lý 1 cho ‖D̃_pi‖ ≤ E_Dpi(t) = δ_pi‖Ṽ_ei(0)‖e^{−k_pr t}.
  - [suy luận] Bộ quan sát dùng V̇_ei, tức gia tốc P̈_i. Vì vậy sai số Ṽ_e có động học tuyến tính thuần −k_pr Ṽ_e (19) mà không cần chặn nhiễu.
  - Nhận xét 3 thừa nhận E_D cần ‖D̃(0)‖, đại lượng không đo được, nên "chọn theo kinh nghiệm".
- **Mô phỏng nhiễu:** gió cắt cộng nhiễu loạn Dryden ((82)–(85)).

## (3) Kiến trúc
- Mỗi QUAV có bộ điều khiển trượt danh định U_pi,nom (69), có hệ phụ chống bão hòa (66).
- Bộ lọc QP an toàn (54) đặt ở tầng vị trí.
- Tầng tư thế có bộ điều khiển riêng (mục 3.3.2).
- Ràng buộc an toàn đặt lên U_pi, tức gia tốc của tầng vị trí (Hình 2). Mỗi QUAV tự giải QP với các QUAV khác trong bán kính cảm biến R_i (phân tán).

## (4) Công cụ an toàn
CBF làm ràng buộc cứng trong QP; ràng buộc khả thi là mềm (có slack).
- **RHT-CBF (Định nghĩa 7, (31)–(35)):** HOCBF thay đổi theo thời gian, với h_i = ‖P_i − P_j‖² − (l_i + l_j)² (31).
  - [không chắc] Bình phương ở hai vế: ký hiệu bị vỡ khi trích chữ.
  - Vị trí P_j(t) của QUAV khác được xem là tín hiệu thời gian, nên có các số hạng ∂^r h/∂t^r.
  - Nhiễu được bù bằng L_{G2}L^{r−1}h·D̂ − ‖L_{G2}L^{r−1}h‖E_D (34).
- **RFCS-CBF (Định nghĩa 8, (44)–(49)), từ ý FCS-CBF [28]:** h_V = V_f, với V_f là "thể tích" quả cầu Chebyshev của tập khả thi U_f.
  - Quả cầu Chebyshev tìm bằng LP (44).
  - Công thức thể tích (45) ghi V_f = π^{3/2}/Γ(5/2) · r_f. [suy luận] Thể tích cầu 3 chiều phải là r_f³, nên công thức viết sai, nhưng dấu của h_V không đổi.
- **QP (54):** min ½‖U − U_nom‖² + Mδ², với ràng buộc RHT-CBF cứng (54b) và RFCS-CBF ≥ δ có slack (54c), M ≫ 1.
- **Hàm lớp K:** tuyến tính (Nhận xét 9).

## (5) Bất định đối với an toàn
- Nhiễu: qua DOB cộng chặn sai số E_D(t) (Nhận xét 4). Định lý 2 chứng minh bất biến tiến dựa trên ‖D̃‖ ≤ E_D.
- Sai số bám: không liên quan, vì CBF đặt trực tiếp lên vị trí thật.
- Lấy mẫu rời rạc: không phân tích. Bước mô phỏng 0.01 s.
- Ước lượng vận tốc: Nhận xét 2 nói vận tốc cần ước lượng (EKF), nhưng sai số ước lượng không đưa vào CBF.

## (6) Khả thi khi có giới hạn đầu vào
- **Định lý 3:** nếu U_pi ∈ K(X) (49) thì S_i = {V_f ≥ 0} bất biến tiến, "nghĩa là tập khả thi luôn tồn tại".
- Nhưng trong QP (54) ràng buộc này bị nới bằng slack δ (54c). Nhận xét 6 thừa nhận: (54b) và (54c) "không nhất thiết có nghiệm chung".
  - [suy luận] Vì vậy khả thi không được bảo đảm cho bộ điều khiển thực dùng. Định lý 4 vẫn kết luận bất biến của cả ∩C ∩ S.
- [suy luận] S_i = {V_f ≥ 0} chứa mọi trạng thái, vì thể tích không âm. Điều kiện có nghĩa phải là V_f > 0.
- [suy luận] Bài không bàn tính khả vi của r_f (nghiệm LP) theo trạng thái, trong khi Định nghĩa 8 cần h_V khả vi liên tục.
- Mô phỏng (Hình 9): không có ràng buộc khả thi thì QP vô nghiệm tại t = 18.25 s.

## (7) Deadlock
- **Định nghĩa 9 (theo [32]):** Ṗ = 0, U_p = 0 và U_nom ≠ 0.
- **Phát hiện theo sự kiện:** Q_i = ‖Ṗ_i‖ + ‖U_pi‖ + f(‖U_nom‖) (57); kích hoạt khi Q_i = 0 (58).
  - [suy luận] Đẳng thức tuyệt đối khó xảy ra trong số học dấu phẩy động. Bài không nêu ngưỡng.
- **Thoát:** xoay điểm đích P_di bằng R_d, góc π/5 quanh trục z (59), (61). [không chắc] Ma trận (59) trích ra có cos(−π/5) lẫn sin(π/5), có thể không phải ma trận quay đúng.
- **Không Zeno:** Nhận xét 7 lập luận Q̇ bị chặn nên có thời gian dừng τ_i > 0 giữa hai lần kích hoạt.
- Mô phỏng Hình 10 bỏ nhiễu, vì nhiễu "có thể cản trở phân tích deadlock" (Nhận xét 10).

## (8) Co giãn/biến dạng đội hình
Không có đội hình, mỗi QUAV có quỹ đạo riêng. Biến được điều chỉnh khi deadlock là điểm đích P_di, do từng QUAV tự xoay.

## (9) Các định lý/bổ đề
- **Định lý 1:** D̃ → 0 với chặn E_D(t). Không cần giả thiết chặn nhiễu, nhưng cần đo Ṽ_e (xem mục 2).
- **Định lý 2:** U ∈ U_ci (35) thì ∩C_ik(t) bất biến tiến. Giả thiết: trạng thái ban đầu trong ∩C_ik(t0), và ‖D̃‖ ≤ E_D.
- **Định lý 3:** U ∈ K(X) thì S_i bất biến tiến.
- **Định lý 4:** QP (54) thì trạng thái nằm trong ∩C ∩ S, và sai số bám về 0 sau mỗi pha tránh. Lập luận chia pha "bám" và "tránh", không có hàm Lyapunov chung.
- **Định lý 5, 6:** bộ điều khiển trượt danh định cho vị trí và tư thế hội tụ, với k_psi > 1/2 và k_pr > 1/2.
- **Bổ đề 1 (theo [35]):** ḣ ≥ −α(h) và h(t0) ≥ 0 thì h ≥ 0.

## (10) Mô phỏng
- **Kịch bản:** 8 QUAV trên vòng tròn, bay đổi chỗ sang điểm đối diện (Bảng 5–6). Bước 0.01 s, thời gian 40 s. Khoảng cách an toàn 1 m.
- **Tham số:** mô hình ở Bảng 2 (theo [37, 38]); nhiễu ở Bảng 3 (v20 = 12 m/s).
  - [không chắc] Giá trị Bảng 4 (tham số bộ điều khiển) không trích được từ PDF.
  - [không chắc] Biểu thức quỹ đạo mong muốn ở Bảng 6 bị vỡ khi trích ("1 − 20t").
- **Baseline:** R-HO-CBF [17], HO-TV-CBF [13] (Xiao–Belta), và APF [8]. Cùng mô hình, nhiễu và bộ danh định.
- **Chỉ số:**
  - Khoảng cách nhỏ nhất theo cặp (Bảng 7): R-HO-CBF và HO-TV-CBF có cặp < 1 m; APF và RHTF-CBF ≥ 1 m.
  - Chiều dài quỹ đạo (86) (Bảng 8): APF khoảng 36–38 m, RHTF-CBF khoảng 32–33 m.
  - Thể tích tập khả thi (Hình 8–9) và đầu vào so với chặn (Hình 7).

## (11) Những gì bài không nói rõ
- Giá trị tham số ở Bảng 4. [không chắc] Có thể chỉ do lỗi trích chữ.
- Cách chọn ‖Ṽ_e(0)‖ trong E_D (Nhận xét 3).
- Ngưỡng thực tế để phát hiện Q_i = 0.
- Tính khả vi của h_V.
- Khả thi khi slack δ > 0.
- R-HO-CBF và HO-TV-CBF được điều chỉnh thế nào để "cùng tham số" mà vẫn vi phạm (Bảng 7).

## (12) Liên hệ với dự án [suy luận]
- [suy luận] Ta lấy từ bài này: HOCBF bậc 2 và hàm h dạng bình phương khoảng cách. Định nghĩa deadlock dựa theo [32], tức Wang17. Phần khả thi có cùng cấu trúc "ràng buộc cứng cộng ràng buộc mềm".
- [suy luận] Hai chỗ yếu đáng tránh khi ta làm mục khả thi và deadlock:
  - "bảo đảm khả thi" bị slack (54c) vô hiệu hóa;
  - phát hiện deadlock bằng Q_i = 0 tuyệt đối.

  Nếu ta có kết quả khả thi chặt cho tàu ảo tích phân kép có chặn gia tốc, ta có thể so trực tiếp với điểm này của Duo26.
- [suy luận] Duo26 đặt CBF lên tàu thật và bù nhiễu bằng DOB. Ta đặt CBF lên tàu ảo không nhiễu, rồi bù sai số bám bằng margin ε. Hai cách xử lý bất định này khác nhau rõ, đáng đưa vào bảng so sánh.
- [suy luận] Ba baseline của bài (HOCBF thường, R-HOCBF có DOB, APF) đều code được trên tàu ảo của ta. APF cần hàm thế: bài trích [8] nhưng không ghi công thức trong văn bản.
