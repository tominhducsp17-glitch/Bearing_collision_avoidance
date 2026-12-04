# PaperA_Duc26: điều khiển đội hình co giãn theo bearing, cascade, cho nhiều tàu mặt nước bị nhiễu, dùng RL off-policy

H. A. N. Duc, M. H. Phung, P. N. Dao, "Bearing-based cascade formation scaling control for multiple perturbed surface vehicles via off-policy reinforcement learning", Journal of the Franklin Institute 363 (2026) 109193. DOI 10.1016/j.jfranklin.2026.109193.
File: `papers/1_goc/Bearing based.pdf`. Trong dự án gọi là "Paper A" hoặc "bài 3".

Ghi chú này đọc lại trực tiếp từ PDF. Các sai khác đã tìm thấy khi tái tạo nằm ở `docs/phase1_replication/report_paperA.md` và không được chép vào đây.

## (1) Bài toán
Đội tàu mặt nước (SV) gồm vài leader và các follower phải đạt đội hình theo bearing mục tiêu g*_ij. Đội hình co giãn theo kích thước do leader lập trình. Mỗi follower bám quỹ đạo tham chiếu bằng bộ điều khiển H∞ không cần mô hình, học bằng IRL off-policy (Tóm tắt, mục 1).

## (2) Mô hình ở từng tầng
- **Tàu thật (1):** 3 bậc tự do, η̇ = J(η)υ, Mυ̇ = −C(υ)υ − D(υ)υ + τ + δ(t). M, C, D và δ không biết (tr. sau (2)). Có nhắc g_i trong danh sách ma trận không biết, nhưng (1) không có g_i.
- **Tàu ảo / tham chiếu của follower (3)–(4), (10)–(11):** tích phân kép, ṗ_di = R_p(ψ_di)ϑ_di, ϑ̇_di = Ξ_pi, với Ξ_pi theo (12)–(13). Không nhiễu.
- **Leader (9):** vận tốc ϑ_i = R_p(ψ_i)·(v_c(t) + β(t)(p_i − c(p))), tức tịnh tiến cộng co giãn quanh tâm của các leader. [không chắc] Chỉ số trên của R_p (chuyển vị hay nghịch đảo) có thể bị mất khi trích chữ.
- **Giả thiết 1:** leader tịnh tiến với vận tốc hằng; góc tham chiếu bị chặn và có động học Lipschitz (5). Nhận xét 1 nói giả thiết này "quan trọng để giữ tính tự trị" của bài toán tối ưu.
- **Mô hình mô phỏng (mục 4):** M, C, D có số cụ thể. Nhiễu δ là hằng cộng sin cộng 0.1·rand.

## (3) Kiến trúc
Hai tầng (Hình 1).
- **Tầng cao:** sinh p_di bằng luật bearing (13), Π_i = −Σ_j P_g*_ij(k_p(p_i − p_j) + k_v(ṗ_i − ṗ_j)).
  - Bài nói rõ Π_i dùng vị trí của tàu thật, không dùng vị trí tham chiếu (sau (13)), nên có sai khớp giữa cấu hình mong muốn và cấu hình thật.
- **Tầng thấp:** backstepping cho z_η (16)–(17), cộng luật H∞ học được cho τ ((22)–(30), Thuật toán 2).
  - Trạng thái tăng cường X_i = [z_i; Ω_i] ∈ ℝ¹⁵ (20)–(21) được xem là tự trị khi t ≥ T1.
- **An toàn:** không có ràng buộc an toàn ở tầng nào.

## (4) Công cụ an toàn
Không có. Mục 1 nhắc luồng hẹp và tránh vật cản trong các bài khác ([10]–[13], [28]). Bài chỉ dùng điều này làm động lực cho co giãn, không xử lý trong phương pháp.

## (5) Bất định đối với an toàn
Không áp dụng. Về bám: Định lý 1 cho UUB của sai số Z, với V̇ ≤ −λ‖Z‖² + σc₁ trên Φ; vùng hút Ω = {‖Z‖ ≤ √(σc₁/λ)}. Bài không đưa ra số cụ thể cho bán kính Ω.

## (6) Khả thi khi có giới hạn đầu vào
Không có giới hạn đầu vào. Không nhắc bão hòa, ngoài việc trích [3] là bài có bão hòa.

## (7) Deadlock
Không áp dụng.

## (8) Co giãn/biến dạng đội hình
- Biến quyết định: tốc độ co giãn β(t) trong (9). Nó được lập trình trước từng đoạn, β_s = 0.073 / 0 / −0.073 trên 0–15 / 15–25 / 25–40 s (63).
- Leader quyết định (chỉ leader biết thông tin toàn cục). Follower đi theo qua bearing.
- Kích thước được định nghĩa là s(p) = (Σ‖p_i − c‖²/n_l)^{1/2} trên các leader. [không chắc] Ký hiệu trích từ PDF bị vỡ.

## (9) Các định lý/bổ đề
- **Định lý 1:** với luật (13) và chính sách tối ưu (28), nếu:
  - tồn tại V_i* khả vi, bán xác định dương, thỏa HJI (30);
  - δ bị chặn;
  - k_p, k_v > 0 và Q, R ≻ 0, γ > 0;
  - và điều kiện (31) trên Q1, Q2 thỏa với σ > 0, θ1, θ2 ∈ (0, 1),

  thì ‖Z‖ là UUB với mọi Z(0) ∈ Φ. Lập luận dùng Định lý 4.18 của [40] (Khalil).
- **Định lý 2:** nghiệm của phương trình Bellman (26) cũng là nghiệm của phương trình Bellman IRL (45), và Thuật toán 2 hội tụ như Thuật toán 1 (PI dựa trên mô hình).

## (10) Mô phỏng
- **Tàu:** M, C, D theo mục 4; nhiễu δ với hằng 3 / −2.5 / 3.
- **Năm phương pháp:**
  - M1: dựa trên mô hình (62), ζ = 0.5 / 0.7 / 0.5;
  - M2: adaptive neural [3];
  - M3: trượt tích phân thích nghi [42];
  - M4: ESO thời gian cố định [43];
  - M5: phương pháp đề xuất, α = 0.1, R = I, Q = 100I, γ = 5. Cơ sở actor 45 hàm (bậc hai của X(1..9)); critic và disturber mỗi cái 9 hàm tuyến tính. Trọng số khởi tạo bằng 0.
- **Tầng cao:** k_p = 30, k_v = 0.1, T = 0.001 s.
- **Case 1:** 4 tàu (2 leader); Case 2: 6 tàu (2 leader). v_c = [4, 4] m/s, 40 s, ψ0 = π/4. Điều kiện đầu cho ở mục 4.2–4.3.
- **Chỉ số (Bảng 1):** IAE, ITAE, RMSE của sai số bearing. Case 1, M5: IAE 37.2, ITAE 674.2, RMSE 0.0178. Case 2, M5: 80.6, 972.7, 0.0678.
  - [không chắc] Thứ tự cột M1–M4 trong Bảng 1 khi trích chữ không chắc chắn.
- **Hình:** quỹ đạo, ảnh chụp đội hình, góc yaw, công sức điều khiển (Hình 7), sai số vận tốc, trọng số hội tụ sau khoảng 15 vòng lặp (Hình 10), sai số Bellman (Hình 11), kích thước đội hình (Hình 12).

## (11) Những gì bài không nói rõ
(Chỉ ghi điều thấy khi đọc lại PDF. Danh sách đầy đủ có trong `docs/phase1_replication/report_paperA.md`.)
- Bán kính UUB của sai số bám dưới dạng số.
- Cách thu dữ liệu sao cho Ω_i "tự trị" khi t ≥ T1 trong lúc tầng cao vẫn đang hội tụ (đoạn trước (20)).
- Định lý 1 giả thiết V_i* bán xác định dương, nhưng dùng nó như hàm Lyapunov cho Z.
- Không có ràng buộc trạng thái hay đầu vào. Không có chỉ số khoảng cách giữa các tàu.

## (12) Liên hệ với dự án [suy luận]
- [suy luận] Kiến trúc cascade (tầng cao tích phân kép, tầng thấp không cần mô hình) là chỗ cho phép đặt CBF lên tàu ảo không nhiễu. Định lý 1 chỉ cho UUB của Z, không cho bán kính số, nên ε của ta phải đo, không suy ra được từ bài.
- [suy luận] Co giãn trong Paper A là β(t) lập trình trước ở leader. Một bộ chọn β theo môi trường (vật cản hoặc độ rộng luồng) là phần mở rộng tự nhiên. Li26 làm việc tương tự cho tích phân bậc nhất bằng tối ưu barrier. Zhang 2024 (TASE, ngoài tập này, `papers/2_lien_quan/2023TASE_scaling.pdf`) được Li26 trích là [25].
- [suy luận] Π_i dùng vị trí tàu thật của láng giềng (sau (13)). Vì vậy sai số bám của láng giềng đi vào tầng cao. Nếu ràng buộc CBF lấy vị trí tàu ảo mà Π lấy vị trí tàu thật, hai thứ không nhất quán. Cần ghi rõ ta dùng biến nào.
