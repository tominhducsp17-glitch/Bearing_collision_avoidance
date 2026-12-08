# STATUS phần toán (WORKFLOW_PAPER.md mục 3)

## Cập nhật 7/12/2026 (thầy chốt qua Zalo; chi tiết `docs/DECISIONS.md`)

- **A3 (8/12, K7):** trong định lý ε là tham số; ε_UUB (công thức cho critic bậc hai, `docs/math_drafts/eps_uub.md`) là hệ quả của Định lý 1 Paper A. **Đã tính số:** 12.9 m (Case 1) và 10.9 m (Case 2), miền riêng (`results/eps_uub.md`), bảo thủ khoảng 25–30 lần so với ε đo 0.43–0.45 m. Mô phỏng dùng ε_cal từng phương pháp; A3 đạt 462/462 lượt của bản cuối (`results/paper/final/`).
- **Giữ Giả thiết 1 của Paper A** (vận tốc leader hằng), lập luận như Paper A ("engineering perspective", p̈_d không đáng kể sau T₁), thêm Remark kèm số liệu.
- Ví dụ chính không đổi: bearing + luật (10) Zhao–Zelazo, CBF chỉ ở leader.

## Cập nhật 4/12/2026 (hướng mới, Đức chốt 3–4/12)

- **Ví dụ chính:** đích bearing p* = T p_ℓ, follower bám chính xác theo luật (10) Zhao–Zelazo (TCNS 2017). (13) của Paper A làm so sánh.
- **thm:rate (mới, Định lý R):** luật leader có giới hạn tốc độ đổi, "QP đề xuất + bộ lọc chứng nhận kiểu backup". Phát biểu đã được Đức duyệt kèm 3 sửa (đã áp). Bước d có bản nháp. Bước c: `scripts/check_thm_rate.py`, mọi mục đạt.
  **Lấp chỗ hở 1 và 2 của thm:feasibility ở tầng leader.**
- **prop:exact (mới):** bám chính xác bỏ được A1, với (C1) ā ≤ Π_max − m kiểm trên tham số. Đã duyệt; ZOH gộp vào δ_e. Bước d có bản nháp. Bước c: đạt.

| Label | Loại | Phát biểu | Chứng minh | Phụ thuộc | Script kiểm số | Chỗ hở còn mở |
|---|---|---|---|---|---|---|
| thm:rate | Định lý | đã duyệt 4/12 | nháp (bước d) | lem:target_dynamics | check_thm_rate.py [R-ii..iv]: đạt 5/5 | (ii) chặn κ và (iii) B1–B3 chưa làm lại cho bản có giới hạn tốc độ đổi; thoát kẹt không bảo đảm; ~~trích Wang17 và backup CBF~~ đã kiểm 7/12 |
| prop:exact | Mệnh đề | đã duyệt 4/12 | nháp (bước d) | thm:rate, Zhao–Zelazo Đl 10 (phần giữa tàu), A0, A3 | check_thm_rate.py [P]: đạt 5/5 | ~~c₂~~ đã tính 7/12 (chặn ℓ¹ chặt G_e, G_y); còn chờ duyệt cách sửa δ_c và (C1') |

**Cập nhật 7/12 (làm trong lúc chờ buổi gặp thầy, không đổi phát biểu đã duyệt):**
- **c₂ đã tính tường minh**, kèm một chặn chặt hơn (chuẩn ℓ¹ chính xác của vòng lấy mẫu, G_e và G_y). Xem `docs/math_drafts/prop_exact_tracking.md` mục "c₂ tường minh" và `results/prop_constants.md`.
  - Với δ_L = δ_f = 1 ms, (C1) đạt ở BV2 cả hai case (dư 1.45 và 0.23 m/s²); δ_e lấy mẫu = 1.19 mm và 2.98 mm.
  - Với δ_L = 10 ms thì Case 2 trượt.
  - **Phát hiện chỗ không nhất quán:** "δ_c = 0 khi khởi tạo tại đích" mâu thuẫn với định nghĩa δ_c = max_{Ω_m}‖e‖. Đã có đề xuất sửa (C1'), δ_e, **chờ Đức duyệt**; .tex chưa sửa.
- **Trích dẫn đã kiểm trên Crossref** và thêm vào citation.bib: wang2017safety, gurriet2020scalable, chen2021backup. Đã thêm Remark rem:rate (e) trong thm_rate.tex.
- **Test bất biến của thm:rate:** `tests/test_brake_cert.py`, 28 test đạt. Kiểm (ii), (iii) giữa hai mẫu, (iv), tính đủ của chứng nhận (hình bình hành và bậc thang) so với đường phanh thật, và tính chất đuôi.
- `run_moc9_closed.py` vẫn dùng d_safe + ε. Không sửa, vì đó là bản lưu của báo cáo 1/12. Đường ống mới (`scripts/run_paper.py`) dùng d_safe + L_w(ε + δ_e).

**Giả thiết đổi 4/12:** biên đích follower trong QP leader thành d_safe + L_w ε (thm:safety) hoặc d_safe + L_w(ε + δ_e) (prop:exact). Code: `run_week_bvs.py --fix/--brake*`. `run_moc9_closed.py` **chưa** đổi (vẫn d_safe + ε).
**Chỗ hở 1 và 2 của thm:feasibility bên dưới:** đã có lời giải ở tầng leader qua thm:rate.


Cập nhật: 1/12/2026. Bổ đề, thm:feasibility (Định lý 1) và thm:safety (Định lý 2) đã có bản nháp đầy đủ, **và đã qua một lượt soát độc lập**. Kết quả soát: không có lỗi đại số hay lỗi dấu; đã sửa tất cả các mục.

**Đánh số mới (1/12):** Định lý 1 = thm:feasibility (khả thi), Định lý 2 = thm:safety (an toàn), đúng thứ tự trong `sections/main_results.tex`.

## Soát độc lập 1/12: các sửa đổi đã áp dụng
- Thêm giả thiết đứng về sự tồn tại nghiệm vòng kín liên tục tuyệt đối (cả hai định lý). **Còn mở:** chứng minh nghiệm QP liên tục theo trạng thái.
- Bổ đề: "hầu khắp nơi", nghiệm Carathéodory, s(0) > 0.
- Lập luận liên tục tuyệt đối không còn vòng (dùng s(t) ≤ s(0)e^{β_max t}).
- B1 tách thành (a) hình học với o_c = c(0) và (b) độ trơn; thm:safety chỉ dùng B1(b).
- B3(b) viết lại thành (b1) và (b2) (tương đương bản cũ); nói rõ hệ số dương trong lập luận tính lõm; đánh lại số các bước thành 1–5.
- thm:safety: chặn p̈_ℓ thêm hệ số s_max/s_nom; A4 phát biểu lại (Lipschitz cộng thỏa mọi ràng buộc cộng p̈_ℓ đúng); α ≤ κ̇_max chuyển sang Nhận xét (d); nói rõ khoảng cách tới bờ là khoảng cách ngang, khoảng cách Euclid ≥ d_safe/L_w (Nhận xét (e)); "any low-level controller satisfying A3".
- Ký hiệu: Π_max (không còn a_max), γ₁, γ₂ cho HOCBF, ν là vectơ ngang, o_c là gốc kênh, ā = max|a_k|, h^ff, h^lf, h^o, h^b.
- draft_math.tex: `\section{Setup}`; xóa rác trong citation.bib.

| Label | Loại | Phát biểu | Chứng minh | Phụ thuộc | Script kiểm số | Chỗ hở còn mở |
|---|---|---|---|---|---|---|
| lem:target_dynamics | Bổ đề | nháp | đầy đủ | B_ff khả nghịch (Paper A, (8)) | check_thm_feasibility.py [L]: sai số khoảng 1e−8 | — |
| thm:feasibility | Định lý 1 | nháp, gồm (i) khả thi và bất biến, (ii) chặn κ, (iii) kênh thẳng | đầy đủ (nháp) | lem:target_dynamics, B1–B3 (chỉ cho (iii)) | check_thm_feasibility.py [i] [ii] [iii]: không bị phản bác | xem dưới |
| thm:safety | Định lý 2 | nháp (A0–A4 đã viết vào assumptions.tex) | đầy đủ (nháp) | lem:target_dynamics, thm:feasibility (i) (lập luận bất biến), B1 (w' Lipschitz), A0–A4, Xiao19 Đl5 (bản viết cho ψ1 liên tục tuyệt đối) | check_thm_safety.py: A0, A1, A3, A4 và kết luận đúng ở 8/8 lượt | xem "Chỗ hở của thm:safety" |

## Chỗ hở của thm:feasibility

1. **Thời gian liên tục.** Định lý phát biểu cho QP giải liên tục theo thời gian, còn code giữ (β, κ) hằng trong mỗi bước lấy mẫu (ZOH). Cần biên lấy mẫu theo Breeden21; hiện chỉ có bằng chứng số: h_min ≥ 0 với dt = 5 ms. (Nhận xét rem:feasibility-limits (a).)
2. **Giới hạn tốc độ đổi (A4)** không nằm trong định lý. Khi có giới hạn, (0, 0) không đạt được trong một bước, nên phần (i) không còn đúng nguyên văn. Cần một bản (i) có giới hạn tốc độ đổi, hoặc lập luận rằng chỉ bỏ giới hạn khi cần (code đang làm vậy).
3. ~~B3(a) bảo thủ ở Case 2.~~ **Đã sửa ngày 1/12.** Thêm khái niệm tàu "gần trục" (m_k(ξ) ≥ 0 với mọi ξ); các hàng phía gần của tàu loại này đúng với mọi β ∈ [−β_max, 0] (Bước 2a), nên B3 chỉ đòi cho các tàu còn lại. Kết quả: Case 2 với đoạn vát 40 m và 60 m giờ thỏa B3 (tàu 1, 3, 4, 6 được miễn). Ngưỡng vẫn đúng: vát ≤ 25 m thì trượt.
4. **(iii) chỉ cho kênh thẳng** có trục trùng quỹ đạo của tâm (B1). Kênh cong chưa có.
5. **(iii) là điều kiện đủ.** Ở Case 1 nó bắt đúng ngưỡng (vát ≥ 40 m thì đạt và κ = 1 luôn khả thi; vát ≤ 25 m thì trượt và có bước κ = 1 không khả thi). Chưa chứng minh được nó cũng là điều kiện cần.

## Chỗ hở của thm:safety

1. **A1 chưa chứng minh** (U3). Chặn gia tốc leader suy từ A4 (10.5 m/s² ở Case 1, 13.3 ở Case 2) lớn hơn a_max = 5, nên A4 không kéo theo A1. Thực nghiệm: 0 bước vô nghiệm ở mọi lượt.
2. **A3 là chặn hiệu chuẩn bằng dữ liệu,** không chứng minh từ Paper A (Paper A chỉ cho UUB).
3. **A0 giả thiết thẳng an toàn trong [0, T0].** Đây là cái giá của việc hạ A3. Thay thế khả dĩ: dùng ε toàn thời gian (0.74 m) riêng cho các hàng tàu–tàu.
4. ~~Biên bờ của follower trong code dùng L_w = 1.~~ **Đã sửa ngày 1/12:** `StraightChannel.lip` và `CBFFilter` dùng d_safe + L_w ε. Đã chạy lại Mốc 9 (2 case) và hai script kiểm; kết quả gần như không đổi, vì ràng buộc chặn ở đoạn hẹp là ràng buộc của QP leader.
5. **Lấy mẫu rời rạc** (ZOH), như chỗ hở 1 của thm:feasibility.
6. **Khoảng cách tới bờ** được đo bằng khoảng cách ngang q_σ, không phải khoảng cách Euclid. Khoảng cách Euclid ≥ q_σ/√(1 + μ²). Cần chọn một định nghĩa và ghi rõ trong mục Problem formulation.

## Giả thiết đổi gần đây

| Ngày | Đổi gì | Code/config phải đổi theo |
|---|---|---|
| 1/12 | A3 hạ thành t ≥ T0 = 8 s, thêm A0 | `scripts/run_moc9_closed.py` (T0, kiểm (c')) |
| 1/12 | Thêm A4: \|β̇\| ≤ 0.4, \|κ̇\| ≤ 1, α_leader ≤ κ̇_max | `src/high_level/safe_scaling.py` (mặc định α = 1, rate_beta = 0.4, rate_kappa = 1) |
| 1/12 | B1 thêm w' Lipschitz (cho hàng bờ của follower); A0–A4 viết chính thức; biên bờ follower d_safe + L_w ε (eq:h-fb) | `src/safety/environment.py` hocbf_rows (chưa sửa); `docs/contribution_statement.md` (chưa sửa) |
| 1/12 | B3 thêm điều kiện miễn cho tàu gần trục (m_k(ξ) ≥ 0); chứng minh thêm Bước 2a | `scripts/check_thm_feasibility.py` (cột "miễn B3") |
| 1/12 | Định lý 2 viết lại thành (i) luôn khả thi và bất biến, (ii) chặn κ* ≥ 1 − 2β_max/√w_κ, (iii) B1–B3 mới (B2: hàm m(ξ); B3: độ dốc và F_k tại hai đầu λ) | `docs/contribution_statement.md` §4 cần sửa theo (chưa sửa) |

## Thứ tự

1. thm:feasibility: bản nháp xong; chờ Đức đọc qua `Paper_1_draft/draft_math.tex`.
2. thm:safety: bản nháp xong; chờ Đức đọc.
3. Tiếp theo: sửa code theo chỗ hở 4 (L_w) và đồng bộ contribution_statement; hoặc tìm điều kiện đủ cho A1.
