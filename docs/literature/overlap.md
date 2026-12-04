# Đối chiếu đóng góp dự kiến với tập tài liệu

## Phạm vi và quy ước

**Tập tài liệu:** 11 bài liên quan trong `INDEX.md`. Ba bài ngoài phạm vi (Chen19, Zhang21, Yang26) không dùng.

**Ba mức xếp hạng:**

| Mức | Nghĩa |
|---|---|
| **Đã có người làm** | Có bài trong tập này làm đúng điều đó |
| **Có phần đã làm** | Có bài làm phần lớn, hoặc làm cùng ý với khác biệt nhỏ |
| **Chưa thấy trong tập này** | Không tìm thấy trong 11 bài. **Không có nghĩa là mới**: tập này nhỏ, và chưa tính ba bài ở `papers/2_lien_quan/` ([Mol21], [Zha24], [Nae26]) |

**Nguồn danh sách đóng góp:** `docs/archive/related_work.md` §3 (mục 1–4) và `docs/PLAN_phase2.md` (Mốc 8–11, §4). Tôi chỉ lấy *nội dung đóng góp được nêu*. Các nhận định so sánh lấy từ đọc bài gốc, không chép từ hai file đó.

**Lưu ý về đánh số.** `PLAN_phase2.md` gọi "Đ1" cho hai thứ khác nhau:
- Mốc 9 gọi co giãn β là "đóng góp Đ1";
- Mốc 10 gọi biên ε cho tầng thấp học được là "đóng góp Đ1".

Trong `docs/archive/related_work.md` §3, biên ε là mục 1, còn β là mục 2. File này theo số của `docs/archive/related_work.md` (C1–C4) và cần thống nhất lại.

---

## C1. Bộ lọc an toàn ở tầng tàu ảo của đội hình bearing cascade, cùng định lý an toàn cho tàu thật dưới tầng thấp H∞ học được

Tách thành 4 ý nhỏ để xếp mức cho từng ý.

### C1a. CBF-QP tập trung trên tàu ảo tích phân kép, ràng buộc cặp, có chặn gia tốc
**Mức: đã có người làm.**
- **Wang17 §III:** tích phân kép (4), QP tập trung (9), (11), chặn ‖u‖∞ ≤ α_i, có cả vật cản tĩnh và động.
- **Ames19 (25):** h_s = ‖Δp‖² − Δ² cho cặp robot.
- **Xiao19 (11)–(14)** cho HOCBF bậc 2; ràng buộc của ta là trường hợp α tuyến tính (Xiao19 Nx4).
- **Paper B (31)–(35):** HOCBF bậc 2, h = ‖ΔP‖² − (l_i + l_j)², chạy phân tán trên tàu thật.
- **Riêng cho đội ASV (thêm 1/12):** Gu23 (ISSf-CBF tàu–tàu và tàu–vật cản, QP có chặn đầu vào, TNNLS 2023); Jiang24a (ISSf-HOCBF, TFS 2024, là [20] của Paper A).
- **Khác:** ta đặt lên *tàu ảo* (tham chiếu), còn các bài trên đặt lên hệ thật. Riêng điểm này thuộc C1c.

### C1b. Biên D_ij = d_min + ε_i + ε_j bằng bất đẳng thức tam giác
**Mức: có phần đã làm.**
- **WangP26 Nhận xét 1, (6)–(10):** cùng bất đẳng thức ‖Δη_ij‖ ≥ ‖η_ir − η_jr‖ − ‖e_i‖ − ‖e_j‖ để chuyển an toàn của cặp thành chặn sai số bám của từng tác tử. Nhưng hướng dùng ngược với ta:
  - WangP26 cố định khoảng cách danh định và *ép* sai số bám nằm trong k_i, bằng barrier trong chi phí;
  - ta *đo* ε và *nới* khoảng cách tham chiếu.
- **Lyu24 Đl1:** CBF trên lệnh tham chiếu nhưng không có biên nào cho sai số bám. Đây là chỗ hở mà ý C1b lấp; Lyu24 không làm.
- **Cohen24 Đl2:** chuyển an toàn bằng cơ chế khác (barrier ghép h − V/µ), không phải biên cộng.
- [suy luận] Bất đẳng thức tam giác tự nó không phải đóng góp. Cái có thể đứng được là đem nó vào *tầng tham chiếu của một cascade có bộ bám học được*, cùng quy trình hiệu chuẩn ε.

### C1c. Định lý: CBF ở tầng tham chiếu, cộng chặn sai số bám của bộ bám "hộp đen", cho an toàn của hệ thật
**Mức: có phần đã làm.**
- **Cohen24:** đúng bài toán này cho một tác tử.
  - ROM là tích phân bậc nhất; bộ bám được xem là hộp đen, mô tả qua simulation function V ((8)–(9)).
  - Đl2 cho bất biến của tập nới S_δ ∩ Ω_β, với điều kiện λ ≥ α + εµ/(4ρ) (18).
  - Nhận xét cuối bài: khi không biết V thì tăng α dần từ nhỏ.
- **Lyu24:** cùng kiến trúc phân tầng (tham chiếu tích phân kép có CBF, tầng dưới ASV có bất định), nhưng chứng minh an toàn bỏ qua sai số bám.
- **Jiang24b (TSMC 2024, thêm 1/12):** command governor phân tán dùng CBF trên lệnh vận tốc của đội ASV, có tàu–tàu, chặn vận tốc và lực. Tầng động lực học/thích nghi bám lệnh. Định lý 1 cũng bỏ qua sai số bám. Đây là bài gần nhất về kiến trúc cho ASV.
- **Khác ta:**
  - Cohen24 có một tác tử, không có ràng buộc cặp; ROM bậc 1 (ta bậc 2, HOCBF); không có chặn đầu vào.
  - Bộ bám của Cohen24 là bộ có sẵn, có hàm Lyapunov. Của ta là H∞ IRL off-policy, chỉ UUB theo thực nghiệm.
  - Định lý 1 dự kiến của ta (PLAN §4) dùng giả thiết A3 (‖p − p_d‖ ≤ ε, hiệu chuẩn bằng số). Cohen24 suy chặn từ V.

### C1d. Tham chiếu bearing phụ thuộc vị trí tàu thật (vòng kín: sai số bám làm méo tham chiếu)
**Mức: chưa thấy trong tập này.**
- **Paper A** ghi rõ Π_i dùng vị trí thật (sau (13)) nhưng không có an toàn.
- **Li26** dùng bearing so với tâm p0 cho trước, không phải bearing giữa các cặp, và không có tầng thấp.
- Không bài nào trong tập có CBF trên một tham chiếu mà động học của nó phụ thuộc trạng thái của hệ thật được bám.

---

## C2. Co giãn vì an toàn: β là biến quyết định trong QP của leader; khả thi khi kênh hẹp; thoát deadlock; chỉ leader quyết định

### C2a. Kích thước đội hình do thuật toán chọn theo vật cản (không lập trình trước)
**Mức: có phần đã làm.** Cập nhật 1/12: **Jang26** (arXiv 2611.17859, 13/11/2026) đã đặt kích thước làm biến quyết định của một QP trung tâm, với CBF cứng cho từng robot với tường. Đã đọc PDF: cấu trúc rất giống ta (tâm và mômen bậc hai affine theo (s0, g), hàng tường affine). Khác ta: swarm bậc 1, không giữ hình dạng, không có định lý khả thi (ở (s0, g) = 0 tập thể không đứng yên, nên không có điểm khả thi hiển nhiên), co và đẩy chung một ngân sách, không có cơ chế thoát kẹt, không có tầng thấp (xem `Jang26.md`).
- **Li26:** hệ số co ρ̃ được chọn bằng tối ưu phân tán để tránh vật cản lồi ((8)–(10), (20)). Bài nhấn mạnh: "tham số co giãn được dẫn xuất theo thời gian thực, không định trước" (đóng góp 1).
- **Khác ta:**
  - Li26 phạt mềm (barrier log trong chi phí); ta dùng ràng buộc HOCBF cứng, tuyến tính theo β.
  - Li26 dùng tích phân bậc 1, không có tầng thấp, không có ε.
  - Li26 không tránh va chạm giữa các tác tử khi co.
  - Tập an toàn của Li26 là đĩa quanh p0 (8), rất bảo thủ.
  - Li26 phân tán (DAC); ta đặt ở leader.
- **Jiang24b:** đội hình bao vây "co khi né vật cản" là hệ quả của luật rẽ, không phải biến quyết định.
- **Quét web 1/12** (`scan_web_2026-12-01.md`): co theo vật cản bằng luật hoặc APF, không có chứng minh an toàn (JMSE 2026 cho USV–UAV; Sensors 2026; Symmetry 2025).
- **Zha24 (đã đọc 1/12, `Zha24.md`):** kích thước do kích thích kiểu trường thế f_i quyết định (35); HOCBF chỉ ràng buộc κ ≥ κ_min và biên độ; tránh vật cản không có định lý; phân tán (DAT); không xét sai số bám. Định lý 2 của Zha24 (chia sẻ được điều khiển) chỉ cho ràng buộc trên biến tỉ lệ.
- **Li26 trích [25] = Zhang và cộng sự, TASE 2024**, chính là [Zha24] ở `papers/2_lien_quan/`. Cần đọc lại cả hai khi viết phần so sánh.

### C2b. Định lý khả thi cho QP có β dưới giả thiết hình học kênh (Định lý 2 dự kiến, B1–B3)
**Mức: chưa thấy trong tập này.**
- Bốn bài nhóm Peng (Gu23, Jiang24a, Jiang24b, Cong25) đều có chặn đầu vào trong QP, nhưng không có định lý khả thi.
- Các cách bảo đảm khả thi có trong tập đều khác loại:
  - **Wang17 §VI:** chế độ phanh lai (17), CBF dạng phanh (15)–(16), Đl VI.2.
  - **Ames19 §III Đl4:** h dựng từ một thao tác né β, nên β luôn khả thi.
  - **Paper B Đl3:** RFCS-CBF, nhưng slack (54c) làm mất bảo đảm (Nx6 của Paper B).
  - **Xiao19 §III-E:** chọn hệ số p nhỏ, heuristic.
- [suy luận] Không bài nào dùng *biến hình dạng đội hình* làm "bậc tự do thứ hai" để giữ khả thi. Đây là chỗ C2b khác.

### C2c. Thoát deadlock bằng co đội hình, phát hiện theo sự kiện
**Mức: chưa thấy trong tập này** (cho cơ chế co đội hình).
- Phát hiện deadlock **đã có:**
  - **Wang17** Định nghĩa VII.1 cùng LP độ rộng δ_LP;
  - **Paper B** (57)–(58), dựa theo Wang17 ([32] của Paper B).
- Cơ chế thoát **khác ta:**
  - Wang17: nhiễu loạn nhất quán lên ràng buộc hoặc lệnh danh định;
  - Paper B: xoay điểm đích π/5;
  - Liu24: nhiễu ngẫu nhiên.
- Thời gian tối thiểu giữa hai sự kiện (không Zeno): **Paper B Nx7** đã có lập luận, nhưng lập luận còn định tính.

### C2d. Chỉ leader quyết định
**Mức:** không phải tính mới, chỉ là lựa chọn kiến trúc. Li26 phân tán. Trong so sánh, đây là điểm yếu.

---

## C3. (Ứng viên) Biên an toàn động lấy từ hàm Lyapunov của tầng thấp (h_V), dùng critic V̂ học được

**Mức: có phần đã làm** (cho cấu trúc); **chưa thấy trong tập này** (cho V lấy từ critic học bằng IRL).
- **Cong25 (40):** h_{i2} = h_{i1} − ‖s_{i,2}‖²/(2ξ_b), tức CBF backstepping trừ đi sai số bám ở tầng sau. Cùng họ ý tưởng.
- **Cohen24 (14):** B = h(π(x)) − V(x)/µ, với V là simulation function của bộ bám. Cùng cấu trúc với h_V = h − (C_h/k₁)V trong PLAN Mốc 9b(iii). Điều kiện λ ≥ α + … (18) cũng là dạng "λ > α".
- **WangP26:** đưa barrier vào hàm giá trị critic (29)–(30). Đây là chiều ngược lại (an toàn đi vào critic), không phải dùng critic làm biên an toàn.
- [suy luận] Phần "V lấy từ critic của trò chơi H∞ có chiết khấu" không có trong tập. Rủi ro kỹ thuật đã ghi ở PLAN Mốc 9b. Cohen24 Đl2 cần V ≥ ρ‖·‖² và V̇ ≤ −λV + ι, hai điều mà critic có chiết khấu không tự có.

---

## C4. (Nếu kịp) An toàn trong pha thu dữ liệu nhiều tàu (Mốc 11)

**Mức: có phần đã làm** (ở mức ý tưởng "an toàn trong khi học").
- **WangP26:** khẳng định an toàn "trong toàn bộ quá trình học" (cuối chứng minh Đl3). Bài dùng barrier trong chi phí và critic trực tuyến, một tầng. Lập luận dựa vào X̄_i ⊂ S_i, điều này không được chứng minh.
- [suy luận] Lọc tín hiệu thăm dò của IRL off-policy qua CBF-QP, rồi kiểm điều kiện hạng của dữ liệu sau lọc: không thấy trong tập này.

---

## Các ý khác trong PLAN

| Ý | Mức | Bài | Ghi chú |
|---|---|---|---|
| Quét α, ngưỡng mất an toàn α*, đối chiếu λ > α (Mốc 8) | **Đã có** (về khái niệm) | Cohen24 (18) và nhận xét cuối; Xiao19 §III-E, §VI (ảnh hưởng của α và p) | Trình bày như kiểm nghiệm, không như đóng góp |
| Biên cho lấy mẫu ZOH (U2) | **Đã có** công cụ | Breeden21 Đl1–4 (ν1, ν3 cho tích phân kép tính được dạng đóng) | Chỉ áp dụng |
| ε(t) thay đổi theo thời gian, dùng HOCBF thay đổi theo thời gian (Mốc 9b-ii) | Công cụ **đã có**; ứng dụng **chưa thấy** | Xiao19 Đn8 (HOCBF thay đổi theo thời gian); Paper B (31)–(35) | |
| So sánh ba cách đưa sai số bám vào biên (Mốc 9b) | **Chưa thấy trong tập này** | Gần nhất: Cohen24 (một cách), WangP26 (cách ngược) | Có thể là đóng góp thực nghiệm |
| Ablation "không biên ε" (Mốc 10) | Không áp dụng | | Thực chất chính là Lyu24 Đl1 (CBF trên lệnh, bỏ qua sai số bám), nên dùng Lyu24 làm ví dụ trích dẫn |

---

## Baseline tiềm năng và việc cần làm để code

Mọi baseline đều chạy trên cùng tầng thấp (IRL chính, M1 phụ) và cùng tàu ảo, theo PLAN Mốc 10. "Đủ tham số?" chỉ xét những gì đọc được từ PDF.

| # | Baseline | Nguồn | Đủ tham số? | Phải đơn giản hóa hoặc tự quyết | Công sức ước tính [suy luận] |
|---|---|---|---|---|---|
| B1 | Paper A không lọc | Paper A | Có (đã chạy) | | 0 |
| B2 | HOCBF tuyến tính, D = d_min (không biên ε) | Xiao19 (14), Nx4 | Có | Chỉ bỏ ε, tức ablation Mốc 10 | Rất nhỏ |
| B3 | CBF dạng phanh + phanh lai (khả thi bằng chuyển mạch) + nhiễu loạn nhất quán cho deadlock | Wang17 (6), (7), (12), (13), (15)–(17), Tt1 | Công thức đủ; **thiếu γ, c_K, k_γ, k_δ** (không ghi trong bài) | Tự chọn γ, c_K theo tiêu chí khách quan (ví dụ chỉnh một lần trên S0); chặn ∞-norm của Wang17 thay cho 16-gon của ta, hoặc giữ 16-gon và ghi rõ | Nhỏ đến vừa |
| B4 | APF (lực đẩy Morse giữa các tàu và tới vật cản), cộng vào Π, bão hòa a_max | Liu24 §3.2; Paper B dùng APF [8] làm baseline | **Không đủ:** công thức Liu24 bị vỡ, không có giá trị k_rep | Dùng dạng APF Morse tối giản (thế → ∞ ở d_min, bán kính ảnh hưởng ρ_d); bỏ thế phụ và nhiễu ngẫu nhiên; chỉnh k_rep một lần trên S0 (như PLAN Mốc 10) | Nhỏ |
| B5 | CBF trong chi phí (phạt mềm) | WangP26 (17)–(18) | Barrier (17) đủ; **Bảng I (κ_i, δ, σ_w) không trích được** | Hai lựa chọn: (a) thêm κB(e) vào Q của IRL tầng thấp rồi học lại (sát WangP26 nhưng tốn); (b) bản tầng cao: min ‖Π − Π_nom‖² + κΣB(h_ij) không có ràng buộc. Bản (b) rẻ và cùng tầng với đề xuất | (a) vừa đến lớn; (b) nhỏ |
| B6 | Co giãn theo tối ưu barrier | Li26 (9)–(11), (20), Bảng I | **Có** cho bản tích phân bậc 1 (κ1…κ8, α đầy đủ) | Đổi ρ̃ thành s/β của leader; dùng bản đơn giản ở Nx10 của Li26 (bỏ DAC) vì ta tập trung ở leader; chuyển tập O0 (đĩa quanh tâm) sang bờ kênh, việc này phải tự thiết kế | Vừa |
| B7 | Ràng buộc khả thi RFCS-CBF (thể tích cầu Chebyshev) | Paper B (44)–(49), (54) | Công thức đủ; **Bảng 4 (α_i1, α_i2, β_i, M) không trích được** | Dùng r_f thay cho thể tích, vì cùng dấu và tránh lỗi r so với r³; gradient của r_f lấy bằng sai phân hoặc độ nhạy LP; giữ slack như bài để tái hiện đúng điểm yếu | Vừa |
| B8 | Biên lấy mẫu (sampled-data margin) | Breeden21 ν1, ν3 (Đl1, Đl3) | Có (cần chặn a_max, v_max của tàu ảo) | Chuyển từ bậc tương đối 1 sang HOCBF: áp vào ràng buộc cuối ψ1 + α2ψ1 ≥ 0. Phần này bài không làm sẵn [suy luận] | Nhỏ đến vừa |
| B9 | Thay ε bằng số hạng ISSf ‖L_g h‖²/ε | Cohen24 (13) | Có dạng, nhưng **bài cho ROM bậc 1** | Phải tự dẫn bản bậc 2 cho tàu ảo, phần này không có trong bài | Vừa (có rủi ro lý thuyết) |
| B10 | MPC cuốn chiếu với CBF rời rạc, đội hình mềm qua slack | Lyu24 (10)–(15) | Tham số tầng cao có (N_p = 4T_s, T_s = 0.1, γ_s = 0.03); **Bảng I, II không trích được** nhưng ta dùng kịch bản riêng | Thay CNO (PNN + PSO) bằng NLP hoặc QP chuẩn; dùng đội hình bearing thay cho displacement d_ij, việc này phải tự thiết kế | Lớn |
| B11 | Co giãn kiểu [Zha24] | Ngoài tập này (`papers/2_lien_quan/2023TASE_scaling.pdf`) | Chưa kiểm trong lượt này | Theo PLAN Mốc 10, mục 5 | Chưa ước tính |

[suy luận] Nếu phải chọn ít baseline nhất mà vẫn bao được các trục so sánh:
- **B1:** không lọc.
- **B2:** bỏ biên ε, cũng là ablation.
- **B4:** APF, phạt mềm phổ biến.
- **B3:** khả thi và deadlock kiểu Wang17.
- **B6:** co giãn theo tối ưu barrier, đối thủ trực tiếp của C2a.

B7 và B11 nên thêm nếu phần khả thi và co giãn là trọng tâm.
