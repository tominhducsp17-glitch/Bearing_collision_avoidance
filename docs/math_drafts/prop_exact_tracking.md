# Nháp: mệnh đề bám chính xác bỏ được A1 (bản 2, 4/12/2026)

**Trạng thái:** phát biểu đã được Đức duyệt ngày 4/12, kèm sửa: đưa ZOH vào phát biểu và gộp vào δ_e. Bản này đã áp sửa đó. Bước b xong. Bước c: `scripts/check_thm_rate.py`. Bước d: `Paper_1_draft/`.

**Ví dụ chính của bài** (quyết định 3/12): đội hình đích bearing p* = T p_ℓ, follower theo **luật (10) của Zhao–Zelazo** (TCNS 2017, mục III-B, Định lý 4). Khi giải tập trung, luật này trùng đại số với Π = p̈* − k_p e − k_v ė (test `test_bff_fixed_point_equals_vs`). Luật (13) của Paper A, tức luật (7) của Zhao–Zelazo, là phương pháp so sánh.

## Mô hình (đúng như code)

- Tàu ảo của follower: p̈_d,i = Π_i. Π_i được giữ hằng trên mỗi bước δ, và **không có bộ lọc follower trong lập luận**. Trong cài đặt, các hàng bờ/vật cản vẫn giữ làm lớp dự phòng; định lý không dùng tới chúng.
- Π_i(t_n) = sat_{a_max}( â_i,n − k_p e_i(t_n) − k_v ė_i(t_n) ), trong đó:
  - e_i = p_d,i − p*_i;
  - â_i,n = (ṗ*_i|_n − ṗ*_i|_{n−1})/δ là gia tốc rời rạc của đích (cùng tín hiệu leader phát cho bộ lọc).
- Đích lấy từ luật leader của Định lý R: p*_i là đường gấp khúc, vận tốc nhảy δâ_i,n tại t_n, và ‖â_i,n‖ ≤ ā (Định lý R(iv)).
- Đặt A = [0 I; −k_p I −k_v I], chọn P ≻ 0 với AᵀP + PA ≺ 0, và V = [e; ė]ᵀ P [e; ė].
- Với m > 0: c_m = max{c : ‖k_p e + k_v ė‖ ≤ m trên {V ≤ c}}, Ω_m = {V ≤ c_m}, δ_c = max_{Ω_m} ‖e‖.
- **Sai số ZOH:**
  - δ_Z = c₁ ā δ + c₂ δ, với c₁ = ‖L⁻¹[s/(s² + k_v s + k_p)]‖_{L¹};
  - c₂ là hằng số của phần phản hồi giữ hằng (nhiễu loạn lấy mẫu của một vòng ổn định mũ, δ ≤ δ̄);
  - c₁ = 0.086 (Case 1: k_p = 30, k_v = 20) và 0.047 (Case 2: k_v = 40), tính số. Với ā = 3.4 / 4.4 và δ = 1 ms thì c₁āδ ≈ 0.3 / 0.2 mm.
- δ_e := δ_c + δ_Z.

## Phát biểu (đã duyệt, bản có ZOH)

**Mệnh đề (bám chính xác bỏ được A1).** Giả sử:
- luật leader thỏa Định lý R, với biên đích D_ℓ = d_safe cho leader và D_f = d_safe + L_w(ε + δ_e) cho follower;
- A0 và A3 (ε, t ≥ T0);
- **(C1)** ā ≤ a_max − m, kiểm trên tham số nhờ Định lý R(iv);
- **(C2)** (e_i, ė_i)(T0) ∈ Ω_m. Điều kiện này đúng theo thiết kế nếu khởi tạo tàu ảo tại đích, khi đó δ_c có thể lấy bằng 0;
- **(C3)** λ_min d̄_ff ≥ d_min + 2(ε + δ_e) và λ_min d̄_ℓf ≥ d_min + ε + δ_e.

Khi đó với mọi t ≥ T0 (liên tục, kể cả giữa hai lần lấy mẫu):
- (i) Π_i không bão hòa, và ‖e_i(t)‖ ≤ δ_e;
- (ii) mọi tàu thật có khoảng cách tới bờ/vật cản ≥ d_safe;
- (iii) mọi cặp tàu thật cách nhau ≥ d_min.

**Không dùng A1. Không dùng bộ lọc follower.**

## Phác thảo chứng minh (bước b)

1. **Tách sai số.** ë + k_v ė + k_p e = w(t) + (sai số do phần phản hồi giữ hằng), trong đó w(t) = â_n trên [t_n, t_{n+1}) trừ đi Σ_n δâ_n·δ_Dirac(t − t_n).
   - Tích phân W(t) = ∫w là răng cưa: nhảy −δâ_n tại t_n, rồi tăng tuyến tính về 0 cuối bước. Vậy ‖W‖_∞ ≤ āδ.
   - Do đó phần e do w gây ra bị chặn bởi ‖L⁻¹[s/(s² + k_v s + k_p)]‖_{L¹}·āδ = c₁āδ.
   - Căn cứ: bất đẳng thức tích chập, ‖h ∗ W‖_∞ ≤ ‖h‖_{L¹}‖W‖_∞.
2. **Ω_m bất biến và không bão hòa.** Trên Ω_m (nới thêm δ_Z): ‖â − k_p e − k_v ė‖ ≤ ā + m ≤ a_max, nên sat là đồng nhất và hệ là tuyến tính, V̇ < 0 ngoài lân cận δ_Z.
   - Lập luận thời điểm rời khỏi đầu tiên, như bản 1.
   - Căn cứ: (C1), (C2); Carathéodory.
3. **‖e‖ ≤ δ_c + δ_Z = δ_e.**
4. **Bờ và vật cản.** q(p_i) ≥ q(p*_i) − L_w(ε + δ_e) ≥ D_f − L_w(ε + δ_e) = d_safe, với mọi t liên tục.
   - Căn cứ: Định lý R(iii) (đích an toàn giữa hai lần lấy mẫu), B1(b), A3.
5. **Giữa các tàu.** ‖p_i − p_j‖ ≥ λ_min‖r̄_i − r̄_j‖ − (ε_i + δ_e) − (ε_j + δ_e).
   - **Lập luận này là của Zhao–Zelazo, Định lý 10 (luật (10), mục IV-C); trích, không nhận là của ta.** Phần của ta là λ ≥ λ_min được bảo đảm bởi chính luật leader (Định lý R(iii)), thay vì giả thiết trên quỹ đạo leader cho trước, cộng thêm ε của tầng thấp.
6. **[0, T0]:** A0.

## Góc chào hàng (điểm ta có mà bài khác không có)

- Zhao–Zelazo và Zhao18: quỹ đạo leader cho trước, không có môi trường, robot bám hoàn hảo. **Ta:** leader tự sinh quỹ đạo an toàn trực tuyến (Định lý R), và tàu thật có tầng thấp H∞ học được với bán kính ε.
- Jiang24b, Lyu24 (lọc ở tầng lệnh): kết luận an toàn cho tàu thật mà không tính sai số bám. **Ta:** tính ε và δ_e tường minh.
- Định lý 2 cũ (thm:safety) cần A1, tức khả thi của bộ lọc follower. **Mệnh đề này thay A1 bằng (C1), một bất đẳng thức trên tham số thiết kế.**

## c₂ tường minh và chặn chặt phần lấy mẫu (7/12, chưa duyệt)

Script: `scripts/compute_prop_constants.py` → `results/prop_constants.md`.

**Mô hình (đúng như runner, `follower_law="vs"`).** Có hai chu kỳ:
- δ_L là chu kỳ leader: giữ vận tốc đích, tiếp dẫn â_n = Δṗ*/δ_L;
- δ_f là chu kỳ follower: giữ Π.

Tại mỗi t_n của leader, ė nhảy −δ_L â_n. Trên mỗi bước follower, Π = â − k_p e(t_k) − k_v ė(t_k⁺) giữ hằng và ë = Π (trong bước p̈* = 0).

**Cách 1: tách w và d, dùng bất đẳng thức tam giác.**
- d(t) = k_p(e(t) − e(t_k)) + k_v(ė(t) − ė(t_k⁺)), nên ‖d‖ ≤ δ_f(k_p ē + k_v Π̄), với Π̄ = ā + m.
- Vì k_v² ≥ 4k_p (cản quá tới hạn), đáp ứng xung h₀ của 1/(s² + k_v s + k_p) không âm, nên ‖h₀‖₁ = 1/k_p. Suy ra **c₂ = ē + (k_v/k_p)Π̄**.
- Khi khởi tạo tại đích: c₂ = 2.6 (Case 1) và 6.6 (Case 2), tức c₂δ_f = 2.6 mm và 6.6 mm với δ_f = 1 ms.
- Đúng nhưng thô. Phần ‖k_p e + k_v ė‖ do lấy mẫu (μ) vượt m = 0.5 ở Case 2, vì cách tách bỏ mất sự triệt tiêu giữa bước nhảy của đích và phần phản hồi giữ hằng.

**Cách 2 (đề xuất dùng trong bài): chuẩn ℓ¹ chính xác của vòng lấy mẫu.**
- Hệ sai số lấy mẫu là tuyến tính, tuần hoàn theo dãy â_n, và ‖â_n‖ ≤ ā theo thm:rate (iv). Vì vậy
  sup‖e‖ ≤ G_e ā và sup‖k_p e + k_v ė‖ ≤ G_y ā,
  với G là tổng |nhân| (lấy max theo pha trong chu kỳ leader). Đây là chặn chặt, không có hằng số nào bị bỏ ngỏ.
- Kết quả với δ_L = δ_f = 1 ms:

| | G_e | G_y | δ_e lấy mẫu | μ = G_y ā | dư ā + μ ≤ Π_max |
|---|---|---|---|---|---|
| Case 1, BV2 | 0.349 mm·s²/m | 0.041 | 1.19 mm | 0.14 | 1.45 |
| Case 2, BV2 | 0.675 mm·s²/m | 0.081 | 2.98 mm | 0.36 | 0.23 |

- Số đo (`check_thm_rate`, lượt 7/12) nằm dưới chặn: ‖e‖ sau 20 s là 0.42 mm (Case 1 S1) và 0.31 mm (Case 2 S1).
- **Với δ_L = 10 ms** (tùy chọn `leader_period`, nhanh hơn 1.1–2.2 lần): μ = 1.05 ở Case 1 (vẫn đạt, dư 0.53) và 2.68 ở Case 2 (**trượt**). Kết luận: các lượt dẫn chứng prop:exact giữ δ_L = 1 ms; dùng 10 ms chỉ cho lượt khảo sát.

**Đề xuất sửa phát biểu prop:exact (chờ Đức duyệt; chưa sửa trong .tex):**
1. **Mâu thuẫn hiện có.** δ_c được định nghĩa là max_{Ω_m}‖e‖, tức một số cố định, nhưng (C2) lại nói "δ_c = 0 nếu khởi tạo tại đích". Sửa bằng phép chồng chất: hệ là tuyến tính khi không bão hòa, nên e = e_hom + e_lấy mẫu. Định nghĩa δ_c := max{‖e‖ : V ≤ V(T0)} (bằng 0 khi khởi tạo tại đích), và m_c tương tự cho ‖k_p e + k_v ė‖.
2. **Thay (C1) và δ_e:**
   - (C1') ā(1 + G_y) + m_c ≤ Π_max;
   - δ_e = δ_c + G_e ā.

   Không còn c₁ và c₂ riêng; ghi c₁ vào Nhận xét như một chặn liên tục gần đúng.
3. **Nêu rõ hai chu kỳ δ_L, δ_f**, và ghi rằng G_e, G_y được tính bằng số từ (k_p, k_v, δ_L, δ_f).
