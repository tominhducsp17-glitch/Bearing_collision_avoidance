# Kế hoạch giai đoạn 3 cho session coding: ε từ miền UUB và mô phỏng cuối của bài (từ 7/12/2026)

Đọc trước: `docs/DECISIONS.md` (Q1–Q5, bắt buộc), mục "Sau khi thầy chốt (7/12)" cuối `docs/HANDOFF.md`, mục 7/12 cuối `docs/findings.md`.
Phần toán (Định lý R, prop:exact, viết .tex) **không** thuộc plan này; session toán làm theo `WORKFLOW_PAPER.md`.

Phương pháp đề xuất đã code xong (luật leader có chứng nhận phanh `SafeScalingBrake`, follower luật (10), tầng thấp IRL, đường ống `scripts/run_paper.py`). Việc còn lại: (A) tính ε từ miền UUB, vì ε vào biên an toàn của mọi lượt chạy; (B) chạy bản cuối và vẽ hình.

Quy tắc chung: không commit khi Đức chưa đồng ý; dừng và báo Đức ở các **cổng** (⛔); mọi số lấy từ `results/`; cập nhật `docs/findings.md` và `results/README.md` sau mỗi bước có kết quả.

---

## A. ε từ miền UUB (Q4)

### Bước A1. Lưu trọng số critic (~0.5 ngày)

Hiện `results/moc5_irl/<case>_seed<s>_W.npz` chỉ có **actor** W_a (9×3 mỗi tàu). Critic W_c (45 hệ số, cơ sở bậc hai trên ξ = [z_η; z_υ; υ_d], `BASIS_MAIN` trong `src/low_level/augmented_state.py`) không được lưu.

- Sửa `scripts/run_irl.py`: lưu thêm `W_c` và `W_d` của vòng được chọn (`res.history[k_best]`) vào file **mới** `results/moc5_irl/<case>_seed<s>_Wc.npz`. Không ghi đè file W cũ.
- Chạy lại 10 seed × 2 case (chạy nền).
- **Kiểm:** W_a chạy lại phải trùng W_a đã lưu (sai khác ≤ 1e−10). Nếu không trùng thì ⛔ dừng, báo Đức (mọi kết quả cũ dùng W_a cũ).

### Bước A2. Nháp suy luận `docs/math_drafts/eps_uub.md` (tiếng Việt, viết **trước** khi code; ~0.5 ngày)

Đi theo đúng chứng minh Định lý 1 Paper A (trang 8–9, (31)–(42)), áp vào cascade của ta:

1. **Không có ghép ngược.** Tầng cao của ta tính Π từ trạng thái tàu ảo (`feedback: virtual`, mặc định ở `src/experiments.py`), nên hệ sai số đội hình δ không phụ thuộc z: Q₂ = 0 trong (39). Khi đó (31) thỏa với mọi σ > 0, và chặn quy về từng tàu: V̇ᵢ* ≤ −(1 − θ₁)λ_min(Qᵢ)‖zᵢ‖² + c₁ᵢ. Ghi rõ đây là điểm ta đơn giản hơn Paper A.
2. **Critic bậc hai làm mọi hằng tính được.** V(X) = ξᵀPξ với ξ = [z; υ_d], P = [[P_zz, P_zυ]; [P_υz, P_υυ]] (dùng `QuadraticBasis.P_from_weights`).
   - V*([0, Ω]) = υ_dᵀP_υυυ_d.
   - Ṽ = zᵀP_zz z + 2zᵀP_zυυ_d, nên L_V(‖z‖) = λ_max(P_zz)‖z‖ + 2‖P_zυ‖·sup‖υ_d‖.
   - c₁ᵢ = sup (α υ_dᵀP_υυυ_d + γ²‖d‖²), sup lấy trên miền υ_d thực tế (đo từ các lượt `results/paper/main/`, gồm cả đoạn leader đổi tốc độ) và chặn nhiễu d. Đọc `src/models/` để biết nhiễu δ(t) đi vào kênh d của (21) thế nào và lấy chặn của nó.
3. **Bán kính.**
   - μᵢ = √(c₁ᵢ / ((1 − θ₁)λ_min(Qᵢ))): đây là miền Ω theo cách viết của Paper A.
   - Chặn cuối đúng theo Khalil Thm 4.18 là bᵢ = α₁⁻¹(α₂(μᵢ)). Với V bậc hai theo z thì bᵢ = μᵢ·√(λ_max(P_zz)/λ_min(P_zz)).
   - Báo **cả hai** (μ là cách viết Paper A, b là chặn chặt chẽ).
   - Kiểm điều kiện miền hiệu lực Φ: L_V(‖z‖)‖z‖ ≤ θ₁λ_min(Q)‖z‖²/α. Chọn θ₁ cho bán kính nhỏ nhất mà vẫn có Ω ⊆ Φ.
4. **Từ z sang vị trí:** ‖p − p_d‖ ≤ ‖z_η‖ ≤ ‖z‖, nên ε_UUB = maxᵢ bᵢ (và maxᵢ μᵢ).
5. **Ghi chú, không tự sửa:** report_paperA.md (dòng 159) đã nêu V*([0, Ω]) ≠ 0, nên V* không xác định dương theo z. Ghi cách ta xử lý (dùng P_zz) và đưa vào danh sách hỏi Đức. Nếu P_zz không xác định dương ở seed nào thì báo seed đó.

### Bước A3. Script `scripts/compute_eps_uub.py` + test (~0.5 ngày)

- Đầu vào: W_c (A1), `config/case*.yaml` (q, γ, α), miền υ_d, chặn nhiễu.
- Đầu ra: `results/eps_uub.md` + `results/eps_uub.json`. Mỗi case × seed gồm: λ_min, λ_max của P_zz, ‖P_zυ‖, c₁, θ₁ đã chọn, μ, b, Ω ⊆ Φ (có/không). Thêm cột so với ε_cal (`results/paper/calib/eps.json`) và ε đo max (`results/paper/calib_verify/`).
- Test `tests/test_eps_uub.py`: trên bài tuyến tính đồ chơi, P chính xác lấy từ `src/analysis/hinf_reference.game_are`; mô phỏng với nhiễu bị chặn rồi kiểm ‖z(t)‖ ≤ b sau quá độ, và μ ≤ b.

### ⛔ Cổng A: báo Đức trước khi dùng ε_UUB

Bảng so sánh ε_UUB (μ, b) với ε_cal (≈ 0,47–0,50 m IRL, 0,144 m M1), kèm phép kiểm hình học: biên d_safe + L_w(ε + δ_e) có còn vừa kênh S1 ở s_min không.
- Nếu ε_UUB ≤ khoảng 2 × ε_cal và S1 còn khả thi: đề xuất chạy bản cuối với ε_UUB.
- Nếu lớn hơn hoặc S1 không khả thi: đề xuất chạy bản cuối với ε_cal và trình bày ε_UUB như bảo đảm lý thuyết bảo thủ.
- **Không tự chọn.** Đức quyết.

---

## B. Mô phỏng cuối của bài

### Bước B1. Chốt danh sách phương pháp và ghi trước (nguyên tắc 2 của CLAUDE.md; ~1 giờ)

Đề xuất (Đức duyệt rồi ghi vào `docs/findings.md` **trước khi chạy**, sửa `config/experiments/main.yaml`). Nhãn lấy theo `config/experiments/methods.yaml`:
- **Ours (chính, Q3):** "Ours, mode (b), no follower filter": CBF chỉ ở leader, follower luật (10), không bộ lọc.
- **Ours, chế độ (a) (Đức chốt 7/12: chạy cả hai, chọn cách kể khi viết):** "Ours, mode (a)" (bộ mặc định, có bộ lọc follower, cần A1). Xem DECISIONS.md mục "Chưa chốt".
- **Ours (biến thể dự phòng, tùy chọn):** "Ours, mode (b)" (BV2 nhưng còn bộ lọc dự phòng ở follower).
- **Baseline, tham số mặc định, không chỉnh:**
  - "Fixed scale + CBF";
  - "Per-leader CBF";
  - "Scaling QP (no rate guarantee) + Eq. (13)" (gần với Paper A + lớp an toàn thô).
- **Ablation:** "Ours (leader) + Eq. (13)" (cho thấy vai trò của luật (10)).
- **Tùy chọn:** "Ours, mode (b), distributed Eq. (10)". Đưa vào nếu kể về phân tán; ở S2b nó kém (findings 7/12), nên nêu trung thực.

### Bước B2. Chạy (~1 ngày máy, chạy nền, chạy tiếp được khi bị ngắt)

Lưới: Case 1 (4 tàu), Case 2 (6 tàu) × S1, S2, S2b × (10 seed IRL + M1).
1. Nếu cổng A chọn ε_UUB: đặt ε theo `results/eps_uub.json` (thêm khóa trong config, không sửa tay số), rồi chạy `calib_verify` (kiểm A3 với ε mới) và `main`.
2. Nếu chọn ε_cal: sửa chỗ hở đã ghi ở findings 7/12. Lặp hiệu chuẩn thêm một vòng cho các khóa S2b trượt A3 (ε_cal ← 1,1 × max của hai bước), rồi chạy `calib_verify` và `main`.
3. Bảng: `results/paper/<tên>/table.md`. Thêm bảng LaTeX sẵn dán (`table.tex`) cho các chỉ số chính:
   - an toàn (tỉ lệ lượt), khoảng cách nhỏ nhất tới bờ, vật cản và giữa các tàu;
   - thời gian qua, s_min, số lượt kẹt;
   - ε đo so với ε dùng;
   - ‖Π_nom‖ max (bão hòa hay không).

S2b (bất lợi) vẫn chạy và ghi đủ (nguyên tắc 3).

### Bước B3. Hình (~0.5 ngày)

Dùng `scripts/plot_paper.py`, theo nguyên tắc 6 của CLAUDE.md:
- bản đồ trong hệ trục của kênh;
- chụp đội hình theo thời gian, tàu vẽ thành mũi tên (leader đỏ, follower xanh), nối bằng cạnh bearing;
- đánh dấu chỗ vi phạm;
- hàng dưới là các đồ thị theo thời gian, có vẽ ngưỡng.

Bộ hình tối thiểu:
- (1) S1 Case 2: Ours (a) và (b) so với Fixed scale + CBF;
- (2) S2 Case 1: Ours so với Per-leader CBF;
- (3) κ(t), s(t), β(t) của leader, kèm giới hạn tốc độ đổi;
- (4) ‖p − p_d‖ so với ε_UUB và ε_cal;
- (5) Monte Carlo: box plot khoảng cách nhỏ nhất và thời gian qua.

Nhãn tiếng Anh. Lưu ở `results/paper/figs/`, chép bản chọn vào `docs/figures/paper/`.

### Bước B4. Khép lại

- `.venv/bin/python -m pytest -q` phải đạt hết.
- Cập nhật `docs/findings.md` (mục mới, số thật), `results/README.md` (đánh dấu thư mục ĐANG DÙNG), `docs/STATUS.md` (A3 đã tính số), và mục cuối của `docs/HANDOFF.md`.
- Báo Đức: bảng chính, hình, các chỗ bất lợi. **Không commit** khi Đức chưa đồng ý.

---

## Thứ tự và thời gian dự kiến

A1 → A2 → A3 → ⛔ Cổng A → B1 (Đức duyệt) → B2 → B3 → B4. Tổng cộng khoảng 3–4 ngày làm việc.
B1 làm song song được với A1–A3, vì chỉ cần Đức duyệt danh sách.
