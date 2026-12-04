# Nháp: luật leader có giới hạn tốc độ đổi, Định lý R (bản 2, 4/12/2026)

**Trạng thái:** phát biểu đã được Đức duyệt ngày 4/12, kèm 3 sửa; bản này đã áp cả 3. Bước b xong. Bước c: `scripts/check_thm_rate.py`. Bước d: `Paper_1_draft/math/theorems/`.

**Mục đích:**
- Lấp chỗ hở 2 của thm:feasibility (giới hạn tốc độ đổi).
- Lấp chỗ hở 1 (an toàn giữa hai lần lấy mẫu) ở tầng leader.
- Làm cho (C1) của mệnh đề bám chính xác suy ra được từ tham số.

**Cài đặt:** `SafeScalingBrake` trong `src/high_level/safe_scaling.py`.

## Mô hình lấy mẫu (đúng như code)

- Chu kỳ δ. Ở bước n, leader chọn x_n = (β_n, κ_n) và **giữ hằng vận tốc** trên [t_n, t_{n+1}):
  ṗ_ℓ = κ_n v_c + β_n (p_ℓ(t_n) − c(t_n)).
- Vì p* = T p_ℓ tuyến tính, và T tương thích với tịnh tiến và co đều (lem:target_dynamics), mọi đích k đi trên đoạn thẳng:
  p*_k(t_n + τ) = p*_k(t_n) + τ(κ_n v_c + β_n r_k(t_n)),  τ ∈ [0, δ],  với r_k = p*_k − c.
- Từ đó: c(t_{n+1}) = c(t_n) + δκ_n v_c, r_k(t_{n+1}) = (1 + δβ_n) r_k(t_n), s(t_{n+1}) = (1 + δβ_n) s(t_n).
- Giả thiết δβ_max < 1.

**Tập lệnh chấp nhận được:**
X(x_{n−1}) = {x : |β − β_{n−1}| ≤ δβ̇_max, |κ − κ_{n−1}| ≤ δκ̇_max, |β| ≤ β_max, κ ∈ [0, 1]}.

**Kế hoạch phanh từ x:**
- β^(j) = sgn(β) max(|β| − jδβ̇_max, 0) và κ^(j) = max(κ − jδκ̇_max, 0), với j ≥ 0.
- Tọa độ tích lũy: a_j = δ Σ_{i<j} κ^(i) và b_j = Π_{i<j} (1 + δβ^(i)). Trong mỗi bước, (a, b) đi thẳng từ (a_j, b_j) tới (a_{j+1}, b_{j+1}).
- **Đường phanh** Γ(x) là đường gấp khúc nối các (a_j, b_j). Nó đơn điệu theo cả hai tọa độ (mọi β^(j) cùng dấu) và dừng ở (K(x), E(x)).
- **Đường phanh của đích k:**
  P_k(x) = { p*_k(t_n) + a v_c + (b − 1) r_k(t_n) : (a, b) ∈ Γ(x) }.

**An toàn phanh** Safe_n(x): với mọi đích k và mọi vùng nguy hiểm H (tập đóng bất kỳ), dist(P_k(x), H) ≥ D_k; và s(t_n) E(x) ∈ [s_min, s_max].

**Chứng nhận:** mọi phép kiểm đủ cho Safe_n, tức kiểm trên một tập chứa P_k(x). Ba cách đã cài:
1. hình bình hành {a ∈ [0, K], b ∈ conv{1, E}}: bao ngoài của Γ;
2. hợp N hộp nhỏ dọc Γ (bậc thang): vì a, b đơn điệu nên đoạn Γ giữa hai điểm mẫu nằm trong hộp do hai điểm đó căng ra;
3. trên mỗi hình: khoảng cách đúng tới vật cản tròn, hoặc lưới cộng biên Lipschitz cho bờ.

## Thuật toán leader

**"QP đề xuất + bộ lọc chứng nhận kiểu backup":**
1. Đề xuất x_q: QP cũ (CBF bậc một trên đích, các hàng thang co), giới hạn trong X(x_{n−1}). Nếu vô nghiệm thì bỏ các hàng CBF; hộp X luôn khác rỗng.
2. Phanh tiếp: x_b = (β^(1), κ^(1)) của x_{n−1}.
3. Nếu chứng nhận được x_q thì chọn x_q. Nếu không, chọn điểm xa nhất tìm được bằng phép dò chia đôi trên đoạn [x_b, x_q] mà chứng nhận được. Nếu không có điểm nào thì chọn x_b.
   Điểm tìm được an toàn nhưng không nhất thiết xa nhất, vì tập chứng nhận trên đoạn có thể không liền.

## Phát biểu (bước a, đã duyệt)

**Bổ đề R1 (quỹ đạo nằm trên đường phanh).** Nếu x_n = x, thì trên [t_n, t_{n+1}] đích k nằm trên đoạn đầu của P_k(x). Nếu từ đó áp kế hoạch phanh, đích k nằm trên P_k(x) với mọi t ≥ t_n, tức là cả giữa hai lần lấy mẫu.

**Bổ đề R2 (đuôi).** x_b ∈ X(x_n); P_k(x_b) tại t_{n+1} là **đuôi** của P_k(x_n) tại t_n, nên là tập con; và s(t_{n+1}) E(x_b) = s(t_n) E(x_n).

**Định lý R.** Giả sử Safe_0(x_{−1}) đúng (đội xuất phát ở trạng thái phanh được an toàn; trong code x_{−1} = (0, 1)). Khi đó luật leader ở trên:
- (i) luôn **tồn tại lệnh an toàn (phanh tiếp)**: Safe_n(x_n) đúng với mọi n;
- (ii) không bao giờ vi phạm giới hạn tốc độ đổi, nên A4 đúng theo cấu trúc;
- (iii) giữ dist(p*_k(t), H) ≥ D_k và s(t) ∈ [s_min, s_max] với **mọi t ≥ 0 liên tục**;
- (iv) vận tốc của đích nhảy ở các mốc lấy mẫu:
  ṗ*_k|_{n+1} − ṗ*_k|_n = Δκ v_c + (Δβ + δβ_nβ_{n+1}) r_k(t_n).
  Do đó gia tốc rời rạc bị chặn bởi
  ā = κ̇_max‖v_c‖ + (β̇_max + β_max²) · (s_max/s_nom) · max_k‖r̄_k‖,
  vì ‖r_k‖ = λ‖r̄_k‖ với λ = s/s_nom ≤ s_max/s_nom.
  Đây là (C1) của mệnh đề bám chính xác. **A4' thành điều kiện trên tham số.**

## Phác thảo chứng minh (bước b)

1. **R1.**
   - Trong bước j của kế hoạch: c tăng tuyến tính theo τ một lượng δκ^(j) v_c, và r_k = b r_k(t_n) với b tuyến tính theo τ từ b_j tới b_{j+1}.
   - Vậy p*_k(t) = p*_k(t_n) + a(t) v_c + (b(t) − 1) r_k(t_n), với (a(t), b(t)) ∈ Γ.
   - Căn cứ: lem:target_dynamics (mọi đích theo cùng luật ṗ*_k = κ v_c + β r_k).
2. **R2.** Kế hoạch phanh từ x_b chính là kế hoạch từ x_n bỏ đi bước đầu. Đổi tọa độ:
   - a = δκ_n + a′ và b = (1 + δβ_n) b′;
   - p*_k(t_{n+1}) + a′ v_c + (b′ − 1) r_k(t_{n+1}) = p*_k(t_n) + a v_c + (b − 1) r_k(t_n).
   Vậy P_k(x_b) tại t_{n+1} là đuôi của P_k(x_n). Phần thang co và x_b ∈ X(x_n): theo cách xây dựng.
3. **Định lý R (i)–(iii):** quy nạp theo n.
   - Lệnh chọn ở bước n hoặc được chứng nhận (tức Safe_n đúng, vì chứng nhận là điều kiện đủ), hoặc là x_b.
   - Với x_b, Safe_n đúng nhờ R2 và Safe_{n−1}(x_{n−1}), vì tập con của tập an toàn thì an toàn.
   - (iii) suy từ R1.
   - **Không cần các phép bao ngoài lồng nhau.**
4. **(iv):**
   - ṗ*_k|_n = κ_n v_c + β_n r_k(t_n) và ṗ*_k|_{n+1} = κ_{n+1} v_c + β_{n+1}(1 + δβ_n) r_k(t_n).
   - Trừ hai vế: Δκ v_c + (Δβ + δβ_nβ_{n+1}) r_k(t_n).
   - Áp |Δκ| ≤ δκ̇_max, |Δβ| ≤ δβ̇_max, |β_nβ_{n+1}| ≤ β_max².

## Nhận xét

- **Liên hệ tài liệu:**
  - Lập luận tập phanh / backup: Wang17 (khoảng cách phanh); backup CBF của nhóm Ames **[chưa kiểm nguồn, kiểm trước khi trích]**; khả thi đệ quy của MPC có tập kết thúc.
  - **Điểm riêng của ta:** nhờ đích co đều, đường phanh của cả đội là N đường gấp khúc tường minh, chung một tham số hóa (a, b) với dạng đóng. Không cần tích phân ODE hay dự báo quỹ đạo. Đây là hệ quả thứ ba của tính chất cấu trúc trong Đ1.
- **Chưa làm lại cho bản có giới hạn tốc độ đổi:** (ii) chặn dưới của κ, và (iii) điều kiện hình học B1–B3 của thm:feasibility. Thoát kẹt chưa có bảo đảm.
- **Số liệu:** 100 lượt (bản hình bình hành, `results/week_bvs_brake*/`), 0 bước bỏ giới hạn tốc độ đổi, đích luôn an toàn.
