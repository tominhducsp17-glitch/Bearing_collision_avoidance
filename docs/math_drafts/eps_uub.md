# ε từ miền UUB của Định lý 1 Paper A (nháp, 7/12/2026; bước A2 của docs/PLAN_phase3.md)

Mục đích: tính bằng số một bán kính ε_UUB sao cho ‖p_i(t) − p_{d,i}(t)‖ ≤ ε_UUB sau quá độ, đi đúng theo chứng minh Định lý 1 của Paper A (trang 8–9, (31)–(42)), rồi dùng ε_UUB trong biên an toàn d_safe + L_w(ε + δ_e) (DECISIONS.md, Q4).
Viết trước khi code. Script: `scripts/compute_eps_uub.py`, kết quả `results/eps_uub.md`.

Ký hiệu (một follower i, bỏ chỉ số i khi không lẫn):
- X = [z; Ω], z = [z_η; z_υ] ∈ ℝ⁶ (sai số backstepping (15)–(17)), Ω = [η_d; υ_d; υ̇_d].
- Critic dùng cơ sở bậc hai trên ξ = [z; υ_d] ∈ ℝ⁹ (`BASIS_MAIN`), nên V̂(X) = Ŵ_cᵀσ(ξ) = ξᵀPξ với P = `QuadraticBasis.P_from_weights(Ŵ_c)`. Ta tách
  P = [[P_zz, P_zυ]; [P_υz, P_υυ]], với P_zz ∈ ℝ⁶ˣ⁶ và P_υυ ∈ ℝ³ˣ³.
- Q = q I₆ (q = 100), nên λ_min(Q) = q. Kênh nhiễu d = δ (đơn vị N, đúng như (21) và như dữ liệu học, `src/sim/episodes.py`). γ = 5, α = 0.1.

## 1. Không có ghép ngược: Q₂ = 0

Ở các phương pháp của ta (`feedback: virtual`, `src/sim/runner.py`, nhánh `high_level_uses == "virtual"`), mọi tín hiệu tầng cao đều tính từ tàu ảo và leader, không dùng vị trí hay vận tốc của tàu thật:
- Π (luật (10) hoặc (13));
- bộ lọc follower (nếu có);
- luật hướng (14) (ψ_v là hướng tàu ảo).

Vì vậy Ω_i(t) là tín hiệu ngoại sinh đối với z. Trong (36) của Paper A, các số hạng có z_η, z_v biến mất, nên Q₂ = 0 trong (39).

Hệ quả:
- (31) thành σ(1 − θ₁)λ_min(Q) > 0, đúng với mọi σ > 0. Không cần chọn σ, θ₂.
- Chặn UUB tách được theo từng tàu: chỉ cần V̇ᵢ* cho từng follower.
- Đây là chỗ ta **đơn giản hơn** Paper A. Ở Paper A, (13) dùng vị trí tàu thật nên có ghép ngược Q₂ ≠ 0, và chặn phụ thuộc σ, θ₂.

Chú ý cho phần so sánh: các baseline dùng `feedback: actual` (fixed_cbf, percbf, qp_b13, brake_b13) **có** ghép ngược. Với chúng, ε_UUB theo từng tàu dưới đây không còn là chặn chặt chẽ; phải dùng dạng đầy đủ của Paper A với σ, θ₂. Đề xuất: baseline vẫn dùng ε_cal như cũ, ghi rõ trong bài (hỏi Đức).

## 2. Bất đẳng thức tiêu tán (từ HJI)

Với V* nghiệm của HJI (30), u* = −½R⁻¹GᵀV*_X và d* = (1/(2γ²))KᵀV*_X, đạo hàm dọc (21) với nhiễu thật d là:

V̇* = −zᵀQz − u*ᵀRu* + γ²‖d*‖² + αV* + 2γ²d*ᵀ(d − d*)
   = −zᵀQz − u*ᵀRu* − γ²‖d − d*‖² + γ²‖d‖² + αV*(X)
   ≤ −zᵀQz + αV*(X) + γ²‖d‖².                                  (D)

Đây đúng là dòng "V̇ᵢ* ≤ −zᵢᵀQᵢzᵢ + αᵢL_V‖zᵢ‖ + αV*([0, Ω]) + γ²dᵀd" của Paper A, trước khi tách V* thành V*([0, Ω]) + Ṽ.
- Đạo hàm là đạo hàm toàn phần, gồm cả Ω̇ theo (20). Như vậy (D) dựa vào Giả thiết 1 của Paper A (vận tốc leader hằng), đúng như Paper A (DECISIONS.md, Q5).
- Dữ liệu học dùng tham chiếu vận tốc hằng, nên critic cũng chỉ mô tả trường hợp này.

## 3. Critic bậc hai làm mọi hằng số tính được

V(X) = zᵀP_zz z + 2zᵀP_zυ υ_d + υ_dᵀP_υυ υ_d.

Đặt:
- U := sup‖υ_d‖ trên miền thực tế;
- V₀⁻ := inf υ_dᵀP_υυυ_d và V₀⁺ := sup υ_dᵀP_υυυ_d trên miền đó;
- D̄ := sup‖δ(t)‖.

Theo trang 18 của Paper A, mỗi thành phần của δ bị chặn: |δ₁|, |δ₃| ≤ 3.4 và |δ₂| ≤ 2.7, nên D̄² ≤ 30.41.

Theo cách viết của Paper A:
- V*([0, Ω]) = υ_dᵀP_υυυ_d.
- Ṽ = zᵀP_zz z + 2zᵀP_zυυ_d, nên |Ṽ| ≤ L_V(‖z‖)‖z‖ với L_V(r) = λ_max(P_zz) r + 2‖P_zυ‖U.
- c₁ = α V₀⁺ + γ² D̄².

Lưu ý: L_V(0) = 2‖P_zυ‖U > 0, nên L_V **không** thuộc lớp K như Paper A viết. Hệ quả ở mục 4.

## 4. Bán kính

**(a) Dạng Paper A (μ).** Thay vào (D):
V̇ ≤ −q‖z‖² + αL_V(‖z‖)‖z‖ + c₁.

Trên Φ := {z : αL_V(‖z‖)‖z‖ ≤ θ₁q‖z‖²} thì V̇ ≤ −(1 − θ₁)q‖z‖² + c₁, nên V̇ < 0 khi ‖z‖ > μ(θ₁) := √(c₁ / ((1 − θ₁)q)).

Vì L_V(0) > 0, nên Φ **không phải một hình cầu quanh 0** như trong Paper A. Nó là phần ngoài một hình cầu:
- Φ = {‖z‖ ≥ r₀(θ₁)}, với r₀(θ₁) = 2α‖P_zυ‖U / (θ₁q − αλ_max(P_zz));
- điều này cần θ₁q > αλ_max(P_zz).

Điều kiện "Ω ⊆ Φ" của Paper A được thay bằng {‖z‖ ≥ μ} ⊆ Φ, tức r₀(θ₁) ≤ μ(θ₁). Chính điều này bảo đảm V̇ < 0 ở mọi nơi ngoài miền Ω.

Chọn θ₁ ∈ (αλ_max(P_zz)/q, 1) cho μ nhỏ nhất mà vẫn có r₀ ≤ μ. (Nếu P_zυ = 0 thì r₀ = 0 và θ₁ → αλ_max/q.) Script quét θ₁ trên lưới mịn.

**(b) Chặn cuối chặt chẽ (b), theo Khalil Thm 4.18.** V không xác định dương theo z, vì có số hạng bù υ_dᵀP_υυυ_d và số hạng tuyến tính. Thay cho α₁(‖z‖) ≤ V ≤ α₂(‖z‖), ta dùng một phép kẹp affine theo r = ‖z‖, đều theo t (cần P_zz ≻ 0):

ℓ(r) := λ_min(P_zz) r² − 2‖P_zυ‖U r + V₀⁻ ≤ V(X) ≤ λ_max(P_zz) r² + 2‖P_zυ‖U r + V₀⁺ =: 𝓊(r).

Lập luận:
- 𝓊 tăng trên r ≥ 0. Nếu V(X(t)) > 𝓊(μ) thì 𝓊(‖z‖) ≥ V > 𝓊(μ), nên ‖z‖ > μ, nên V̇ < 0.
- Vậy sau một thời gian hữu hạn, V ≤ 𝓊(μ), và tập này bất biến.
- Khi đó ℓ(‖z‖) ≤ 𝓊(μ). Giải ra:

  **b := [k + √(k² + 4λ_min(P_zz)(𝓊(μ) − V₀⁻))] / (2λ_min(P_zz))**, với k = 2‖P_zυ‖U.

- Khi P_zυ = 0 và V₀⁻ = V₀⁺, công thức thành b = μ√(λ_max(P_zz)/λ_min(P_zz)), đúng với α₁⁻¹(α₂(μ)) của Khalil.

Báo **cả hai**: μ là cách viết của Paper A (chặn cho miền V̇ < 0), b là chặn cuối chặt chẽ.

**Ghi chú về Φ:** nếu z(T0) đã nằm trong {V ≤ 𝓊(μ)} thì chặn b đúng ngay từ T0, không cần thời gian quá độ. Script kiểm điều này bằng số trên quỹ đạo (cột "trong miền từ T0").

## 5. Từ z sang vị trí

‖p − p_d‖ = ‖χz_η‖ ≤ ‖z_η‖ ≤ ‖z‖.

Vậy ε_UUB := maxᵢ bᵢ (bản chặt chẽ), hoặc maxᵢ μᵢ (bản Paper A). Bán kính bảo thủ vì z còn gồm sai số hướng và sai số vận tốc.

## 6. Critic học được không phải V* chính xác: phép kiểm (D) bằng số

(D) chỉ đúng với cặp (V*, u*) chính xác. Ta có một xấp xỉ:
- cơ sở bậc hai hữu hạn;
- hồi quy thiếu hạng: rank 70 trên 99 ẩn trong mọi lượt học (log A1), vì dữ liệu chỉ có u_d ∈ {5, 5.66, 6.3}, v_d = ω_d = 0. Các hệ số của P theo v_d, ω_d là nghiệm chuẩn nhỏ nhất, không được dữ liệu xác định;
- actor Ŵ_a được chọn theo kiểm định, không nhất thiết khớp với −½R⁻¹GᵀV̂_X.

Vì vậy script kiểm trực tiếp (D) với V̂ dọc quỹ đạo kín thật (tàu thật, actor đã triển khai, nhiễu δ thật):

ρ(t) := dV̂(X(t))/dt + zᵀQz − αV̂(X(t)) − γ²‖δ(t)‖² ≤ 0 ?

Đạo hàm lấy bằng sai phân trên lưới dt = 1 ms; X(t) ghi bằng `record_irl`.
- Nếu ρ ≤ 0 (sau T0) trên các lượt kiểm: ε_UUB đáng tin trên các quỹ đạo đó.
- Nếu ρ > 0 ở đâu đó: báo, kèm max ρ. Có thể bù bằng cách cộng sup ρ⁺ vào c₁; đây là cách làm "dựa trên dữ liệu" và cần Đức quyết.

## 7. Miền υ_d

- U, V₀⁻, V₀⁺ lấy trên miền υ_d **đo** ở các lượt `results/paper/main/` (mọi phương pháp của ta, mọi kịch bản, t ≥ T0), gồm cả các đoạn leader đổi tốc độ.
- Cách đo: ‖θ_d‖ = ‖ṗ_d‖ (sai phân của p_d ở 20 Hz). ω_d xấp xỉ bằng ψ̇ của tàu thật (npz không lưu ψ_d).
- Cộng 10 % dự phòng cho U.

V₀± được chặn bằng λ_min/max(P_υυ)·‖υ_d‖² trên vỏ [U_min, U]. Cách này bảo thủ nhưng không phụ thuộc hướng của υ_d, nên không bị ảnh hưởng bởi các hệ số không xác định của P_υυ.

## 8. Cập nhật sau quyết định K1–K5 (7/12)

**Cách viết (K5):**
1. P_zz cùng phép kẹp affine ở mục 4(b) viết thành: "làm tường minh các hằng cho critic bậc hai". Các hằng σ, θ₁, λ, c₁ mà Paper A chỉ nói "tồn tại" được tính ra từ Ŵ_c.
2. Về Φ, chỉ một câu trong chứng minh, giọng bổ sung kỹ thuật: "vì L_V(0) = 2‖P_zυ‖U > 0, miền Φ chứa phần ngoài của quả cầu bán kính r₀, đủ cho kết luận V̇ < 0 ngoài Ω."
3. Baseline: dùng chung ε_UUB (K3). Bất đẳng thức (D) là tính chất của tầng thấp (critic, actor, tàu, nhiễu); nó không phụ thuộc cách tầng cao sinh tham chiếu. Vì vậy chỉ cần tính U trên miền υ_d chung của mọi phương pháp.
   - Ghép ngược (`actual`) chỉ ảnh hưởng tới việc Ω có bị chặn hay không. Điều này được kiểm bằng chính miền đo.
4. Sai số xấp xỉ: ρ̄ := sup ρ⁺ đo trên các lượt kiểm được cộng vào c₁. Đây là sai số xấp xỉ bị chặn, giả thiết chuẩn của ADP: V̂ thỏa (D) sai một lượng ≤ ρ̄. Khi đó c₁ = γ²D̄² + αV₀⁺ + ρ̄.

**Chặt hơn (K2, bước 1), vẫn theo lập luận Paper A:**
- **Chặn nhiễu theo mô hình.** D̄² := sup_{t∈[0,40], rand∈[0,1)} ‖δ(t)‖² = 27.37, thay cho 30.41 của chặn thô theo từng thành phần. Thành phần 1 và 3 luôn dương, nên rand = 1 là xấu nhất; thành phần 2 luôn âm, nên rand = 0 là xấu nhất.
- **Ngưỡng chính xác r\*** thay cho μ(θ₁) (bỏ phép tách θ₁): r\* là nghiệm dương của −a r² + αk r + c₁ = 0, với a = q − αλ_max(P_zz).
- **Chiếu tập mức lên vị trí** (thay cho chặn cả ‖z‖). Từ V ≤ 𝓊(r\*) và z = [z_η; z_υ], đặt w = P_zυυ_d, χ = [I₂ 0]:
  - (z + P_zz⁻¹w)ᵀP_zz(z + P_zz⁻¹w) ≤ 𝓊(r\*) − V₀⁻ + U²λ_max(P_υzP_zz⁻¹P_zυ) =: ϱ²;
  - suy ra ‖p − p_d‖ ≤ ‖χz‖ ≤ U‖χP_zz⁻¹P_zυ‖ + ϱ√λ_max(χP_zz⁻¹χᵀ) =: b_pos.
- **Theo Giả thiết 1 của Paper A (Q5)**, υ_d hằng sau T₁, nên số hạng bù υ_dᵀP_υυυ_d không đổi dọc quỹ đạo.
  - Hàm W = V − V([0, Ω]) có Ẇ = V̇, và ϱ² giảm còn 𝓊_W(r\*) + U²λ_max(P_υzP_zz⁻¹P_zυ), với 𝓊_W(r) = λ_max(P_zz)r² + k r. Ta gọi chặn này là b_pos(GT1).
  - Chặn này nhất quán với Q5 (lập luận như Paper A). Bản b_pos không dùng Giả thiết 1 được báo kèm.

**Nhận xét về sàn của chặn.** Ngay cả khi P_zυ = 0 và αV₀⁺ = 0:
- r\* ≥ γD̄/√q = 5·5.23/10 ≈ 2.6 (theo ‖z‖);
- b_pos ≥ r\*·√(λ_max(P_zz)·λ_max(χP_zz⁻¹χᵀ)) ≥ r\*.

Như vậy với q = 100 và γ = 5, mọi chặn theo (D) đều ≥ 2.6 m. Chặt hơn nữa chỉ có cách đổi q hoặc γ (K2, bước 3: cần Đức duyệt).

Số: `results/eps_uub.md`.

## 9. Kết luận 7/12 (DECISIONS.md K7)

- **Trong định lý:** ε là tham số. ε_UUB (mục 3–4, có công thức tường minh cho critic bậc hai) được giữ trong lý thuyết như hệ quả của Định lý 1 Paper A: tồn tại miền cụ thể cho ‖p − p_d‖, và nếu ε ≥ ε_UUB thì Định lý an toàn áp dụng được.
- **Trong mô phỏng:** biên dùng ε hiệu chuẩn (ε_cal). Mỗi phương pháp tự hiệu chuẩn ε của mình bằng cùng một quy trình:
  - ε_cal = 1.1 × max ε đo theo seed;
  - lặp điểm bất động một vòng cho các khóa trượt A3;
  - sau đó kiểm A3 ở mọi lượt.
- **Số đối chiếu:** ε_UUB (miền riêng) đặt cạnh ε_cal và ε đo trong bảng chính, để thấy chặn lý thuyết bảo thủ tới đâu. Số liệu: `results/eps_uub.md`.
- Không tăng q và không học lại IRL (bước 3 của K2) khi Đức chưa nói.

**Nội bộ (không đưa vào bài):**
- Critic học được có P_zz không xác định dương ở Case 1 seed 2, 4, 5, 6, 7, 9 và Case 2 seed 0, 1, 2, 4–9 (trị riêng âm tới −42). Với các seed đó không có chặn UUB nào theo mục 4.
- Phép kiểm (D) dọc quỹ đạo cho ρ̄ dương, từ 321 tới 7.3e3, nhất là khi υ_d ra ngoài miền dữ liệu học (u_d ∈ [5, 6.3], v_d = ω_d = 0).
- Nguyên nhân có thể: hồi quy thiếu hạng 70/99. Nếu sau này học lại IRL, cần kích thích cả v_d, ω_d và dải u_d rộng hơn.
