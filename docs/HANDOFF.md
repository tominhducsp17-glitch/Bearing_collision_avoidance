# Bàn giao cho phiên làm việc tiếp theo (27/11/2026)

> **Mới nhất (7/12/2026):** thầy đã chốt hướng qua Zalo, xem `docs/DECISIONS.md` (giữ bearing, luật follower (10) Zhao–Zelazo, CBF chỉ ở leader, ε từ miền UUB của Paper A, giữ Giả thiết 1) và mục "Sau khi thầy chốt (7/12)" ở cuối file này. Các mục phía trên là lịch sử.

Đọc theo thứ tự: `docs/archive/PROJECT_CONTEXT.md` → `docs/archive/PLAN_phase1.md` → file này → `docs/findings.md` → `docs/phase1_replication/assumptions.md`.

## Trạng thái

| Mốc | Trạng thái |
| --- | --- |
| 0–4 | ✅ |
| 5. IRL trên tàu | ✅ 10/10 seed ở cả Case 1 và Case 2 (27/11) |
| 6. Case 1, Case 2 và báo cáo | ✅ làm gọn (`docs/phase1_replication/moc6_table.md`, `docs/figures/moc6/`) |
| 7. CBF giữa các tàu (S0) | ✅ an toàn ở mọi lượt chạy; còn mở câu hỏi về ε (findings Mốc 7) |
| 8–11 (docs/PLAN_phase2.md) | ⏳ **làm tiếp từ Mốc 8** |

## Quyết định của Đức (27/11/2026)

1. **Đóng góp của bài nằm ở tầng cao (CBF trên tàu ảo), không nằm ở tầng thấp.** Tầng thấp chỉ cần có bán kính sai số bám ε bị chặn và đo được. Không mở nhánh cải tiến cơ sở hàm, và không coi các sửa đổi ở tầng thấp là đóng góp.
2. **Quy trình Mốc 5 được chấp thuận:** học bằng Algorithm 2 từ chính sách hành vi; **sau mỗi vòng, kiểm định bằng một lần chạy thử không cần mô hình** (5 s, tham chiếu chạy đều, sai số ban đầu cố định, không nhiễu thăm dò, chi phí có chiết khấu (22) bỏ số hạng d); chọn vòng có chi phí kiểm định thấp nhất; **chỉ chấp nhận nếu chi phí đó thấp hơn chi phí của phần P trong chính sách hành vi** (J ≈ 282); nếu không đạt thì thu thêm một lô dữ liệu (seed mới, nối vào dữ liệu cũ), tối đa 5 lô.
3. **Điều kiện "xong" của Mốc 5:** chạy 10 seed; đạt nếu khoảng 80 % seed triển khai đủ 40 s, hệ bị chặn, và ε bị chặn. Seed hỏng thì báo cáo đúng như vậy, không chỉnh tiếp cho đến khi đạt 100 %.
4. **Giới hạn thời gian:** tối đa 1 phiên nữa cho Mốc 5. Hết thời gian thì dùng quy trình tốt nhất đang có và chuyển tiếp.
5. **Mốc 6 làm gọn:** Case 1 và Case 2 với M1 và IRL; hình, bảng chỉ số, các điểm lệch; **log thêm ε(t) = max_i ‖p_i − p_d,i‖** cho giai đoạn 2. Không tái tạo từng hình của bài.
6. **Nếu IRL vẫn chưa ổn, phát triển CBF trên M1 trước**, vì bộ lọc đặt trên Π độc lập với tầng thấp; cắm IRL vào sau.

## Đã làm ở phiên 27/11 (chiều)

- Kiểm định và chấp nhận đã vào code chính thức: `src/sim/episodes.validation_cost` và `scripts/run_irl.train` (vòng lặp lô). Config: lưới chỉ u, `repeat: 3`, `max_batches: 5`, `select: true`, ε = 1e-5, tối đa 40 vòng. Có test `test_validation_cost_ranks_policies`.
- `scripts/run_irl.py <case> --seeds 10 --workers 10` chạy quét seed. Kết quả ở `results/moc5_irl/<case>_seeds_table.md` và `_seeds.json`; trọng số ở `<case>_seed<s>_W.npz`. Tiêu chí đạt (đặt trước khi chạy): đủ 40 s, và ε(t) ≤ 1 m với t ≥ 5 s. **Case 1: 10/10, Case 2: 10/10.** Mỗi lần quét mất khoảng 10–25 phút với 10 tiến trình.
- `evaluate()` đã log ε(t) = max_i ‖p_i − p_d,i‖ (`tracking_radius`).
- Mốc 3 (M1) đã chạy lại với a_max = 5.
- Mốc 6: `scripts/run_moc6.py` chạy M1 và 10 seed IRL trên cả hai case (khoảng 5 phút). IRL ngang M1 về bearing, kém hơn về ε (0.2–0.5 m so với 0.13 m). Đỉnh lực 10⁴–10⁵ N chỉ có ở bước t = 0. Chuỗi ε(t) lưu ở `results/moc6/<case>_eps.npz`. Xem findings.md, mục Mốc 6.

## Việc cần làm ngay ở phiên mới

0. **Báo cáo tái tạo Paper A cho thầy: `docs/phase1_replication/report_paperA.md`** (28/11), kèm hình ở `docs/figures/report/` (sinh bằng `scripts/make_report_figures.py`) và `scripts/run_all.sh`. Đức đang chờ thầy trả lời 6 câu hỏi Q1–Q6 trong report. **Chưa bắt đầu Mốc 8 cho đến khi Đức chốt.** Nếu câu trả lời của thầy khác với lựa chọn của ta, làm theo cột cuối của bảng câu hỏi trong report.

Kế hoạch: `docs/PLAN_phase2.md`. Mốc 7 xong (`scripts/run_moc7.py`, `docs/phase1_replication/moc7_table.md`).

1. ε: **phương án 1 đã chốt** (hiệu chuẩn riêng cho từng kịch bản). Đọc `docs/archive/related_work.md` (so sánh với [Mol21], [Zha24], [NH26]) và `docs/PLAN_phase2.md` (bản cập nhật lần 1: chỉnh α, Mốc 9 thiết kế lại, Mốc 9b, §4 định lý). Làm Mốc 8: chạy lại S0 với ε = 2.0 m (IRL) và 0.2 m (M1), quét α, rồi bờ kênh và vật cản S1–S3.
3. Lưu ý: bộ giải QP là `quadprog`, cài bằng `uv pip install --python .venv/bin/python quadprog` (venv không có pip).

## Lưu ý kỹ thuật

- Code nặng nên chạy nền và theo dõi (Đức muốn được cập nhật chủ động). Mỗi seed mất khoảng 40–250 s.
- Đừng dùng `pkill -f <tên script>` trong cùng lệnh với tên đó: nó tự giết chính shell (exit 144). Tương tự, `pgrep -f <tên script>` trong vòng chờ sẽ khớp với chính lệnh chờ, nên vòng chờ không bao giờ thoát; hãy chờ theo PID (`while kill -0 <pid>`).
- `results/` nằm trong `.gitignore`. Hình chọn lọc để xem trên GitHub đặt ở `docs/figures/`.

## Cập nhật 1/12/2026 (cuối ngày)

- Prototype Mốc 9 xong và chạy với tàu thật (Case 1 và Case 2): `scripts/run_moc9_closed.py`, `results/moc9*`, `docs/findings.md` (các lượt 1–7).
- Đã gửi thầy bản báo cáo (artifact https://claude.ai/artifact/4bUNmUJbrvXm1ZT3VcS7gv). Đang chờ thầy trả lời 4 câu hỏi (tạp chí và HIL, A3 đã hạ, kiến trúc tập trung, Đ3).
- **Quy trình viết toán và viết bài:** `WORKFLOW_PAPER.md` (đọc đầu mỗi phiên). Theo dõi ở `docs/STATUS.md`. Khung LaTeX ở `Paper_1_draft/` (`macros.tex`, `math/`, `sections/`).
- **Việc tiếp theo:** bước a (phát biểu và giả thiết) của thm:feasibility (Định lý 2), chờ Đức duyệt.

## Cập nhật 1/12/2026 (phiên viết toán đầu tiên)

**Đã viết** (tiếng Anh, bản nháp):
- `Paper_1_draft/macros.tex`;
- `math/notation.tex`: bản đồ đích, luật leader, QP (eq:leader-qp);
- `math/assumptions.tex`: B1–B3; A0–A4 còn để trống;
- `math/lemmas/lem_target_dynamics.tex`;
- `math/theorems/thm_feasibility.tex`: Định lý 2, phần (i)–(iii), chứng minh và nhận xét về giới hạn;
- `sections/main_results.tex`;
- `draft_math.tex`: file biên dịch tạm để xem riêng phần toán;
- `citation.bib`: thêm Paper A và Breeden21.

**Kiểm bằng số:** `scripts/check_thm_feasibility.py`, kết quả ở `results/check_thm_feasibility.md`. Không bước nào bị phản bác. Chỗ hở: xem `docs/STATUS.md`.

**Tiếp theo:** Định lý 1 (thm:safety): điền A0–A4 vào assumptions.tex, rồi làm bước a và b.

## Cập nhật 1/12/2026 (Định lý 1)

- **Đã viết:** `math/theorems/thm_safety.tex`; A0–A4 trong `math/assumptions.tex` (B1 thêm w' Lipschitz); đoạn về bộ lọc follower trong `math/notation.tex` (eq:follower-qp, eq:h-ff đến eq:h-fb); thêm Xiao19 vào bib.
- **Kiểm bằng số:** `scripts/check_thm_safety.py`, kết quả ở `results/check_thm_safety.md`: 8/8 lượt đạt.
- **Biên dịch** `Paper_1_draft/draft_math.tex` trên Overleaf (đặt làm Main document).
- **Tiếp theo:** sửa biên bờ của code (L_w); đồng bộ `docs/contribution_statement.md` với `assumptions.tex`; tìm điều kiện đủ cho A1 nếu thầy yêu cầu.

## Cập nhật 1/12/2026 (chuẩn bị báo cáo thầy, xong)

**Đã làm:**
- Soát độc lập phần toán (agent không có ngữ cảnh): không có lỗi đại số hay lỗi dấu. Đã sửa mọi mục, xem `docs/STATUS.md`.
- Đổi đánh số: Định lý 1 = thm:feasibility, Định lý 2 = thm:safety.
- Code: biên bờ của follower dùng L_w. Đã chạy lại Mốc 9 (2 case) và 2 script kiểm; vẫn đạt.
- Đọc Zha24 (ghi chú mới) và Lu20.
- Phát hiện **Jang26** (arXiv 2611.17859): đụng ý "kích thước là biến của QP an toàn". Đã định vị lại Đ1 trong `docs/contribution_statement.md` và trang báo cáo.
- Trang báo cáo gửi thầy: https://claude.ai/artifact/4bUNmUJbrvXm1ZT3VcS7gv (bản 2, đã chia sẻ bằng link).

**Chờ:**
- Thầy trả lời 5 câu hỏi (mục 6 của contribution_statement, mục 5 của trang báo cáo).
- Jang26: đã có PDF và đã đọc toàn văn (1/12). Định vị không đổi. Còn nên có PDF của [15] trong Jang26 (Xu, Xiao, Ceron, RA-L 2026) trước khi viết related work; việc này không chặn báo cáo thầy.

**Sau khi thầy trả lời:** chốt phạm vi (tạp chí, A1/A3, tập trung hay phân tán, Đ3), rồi code toàn bộ (Mốc 8–10), rồi viết bài theo WORKFLOW_PAPER.md mục 7.

## Cập nhật 3/12/2026: ý kiến thầy sau buổi báo cáo lần 1

- Thầy đồng ý hướng đi, đã xem cả tính khả thi của prototype.
- Thầy nhận định: tránh va chạm bằng CBF sẽ là xu hướng.
- **Ba thứ cốt lõi phải giữ:** H∞ (tầng thấp), đội hình, tránh va chạm (CBF).
- **Bearing không bắt buộc.** Thầy lo bearing đã là một ràng buộc (giữ hình dạng suốt quá trình), giờ chồng thêm tránh va chạm thì có thể quá khó. Nếu khó quá thì bỏ bearing.
- **Thầy cho 1 tuần** khảo sát và làm thử kỹ hơn, để chốt: có giữ bearing không, và có viết theo hướng này không.

## Kế hoạch tuần 3–10/12/2026 (chốt với Đức ngày 3/12)

**Khung lý thuyết (đã chốt).** Phát biểu bổ đề, Định lý 1 và Định lý 2 cho lớp **"đội hình đích tuyến tính theo leader, co đều quanh tâm"** (p* = T p_ℓ, T tương thích với tịnh tiến và co đều). Lớp này có hai ví dụ cụ thể:
- **bearing** (luật (13) của Paper A, follower tự hội tụ về đích, có độ trễ);
- **virtual structure** (p*_i = c + λ r_i do leader phát; tàu ảo bám đích bằng Π = p̈* − k_p(p_d − p*) − k_v(ṗ_d − ṗ*), bão hòa a_max, cùng k_p, k_v, a_max với bearing).

Ghi chú về phạm vi: (i) và (ii) của Định lý 1 đúng cho mọi T tuyến tính. Bổ đề giữ hình dạng và (iii) cần co đều. Affine (ép lệch, xoay) nằm ngoài lớp, chỉ để ở Remark hoặc làm hướng mở rộng.

**Chưa chốt: ví dụ nào làm chính trong mô phỏng và trong cách kể.** Quyết định theo quy tắc dưới, ghi vào `docs/findings.md` **trước khi chạy** (bước 2).

**Các bước:**
1. **Khảo sát (~1.5 ngày).** (a) H∞/RL + đội hình + CBF, 2024–2026; (b) virtual structure và affine formation + CBF hoặc qua lối hẹp, bắt đầu từ Zhao TAC 2018; (c) các PDF đang chờ: Liu–Xiao–Belta arXiv 2310.00238, Su–Lanzon ICRA 2022, Xu–Xiao–Ceron RA-L 2026, HOCBF bản TAC 2022.
2. **Ghi trước quy tắc chốt** vào `findings.md`.
3. **Cài virtual structure** trong prototype (~1 ngày). Dùng chung QP leader, bộ lọc HOCBF follower, tầng thấp IRL. Test: không có vật cản thì độ trễ ‖p_d − p*‖ → 0.
4. **Thí nghiệm (~1 ngày).** S1, S2, S2b × {bearing, VS} × {IRL seed đại diện, M1}; quét β_max ∈ {0.3; 0.6; 0.9}. Chỉ số: độ trễ max‖p_d − p*‖, mức can thiệp của bộ lọc follower, số bước vô nghiệm, ε, khoảng cách nhỏ nhất, thời gian qua.
5. **Kiểm toán (~1 ngày).** (a) Viết lại bổ đề và Định lý 1 cho lớp chung. (b) Với VS: thử thay A1 bằng điều kiện kiểm được, tức giới hạn tốc độ đổi của (β, κ) đủ nhỏ để ‖p̈*‖ ≤ a_max, khi đó an toàn của follower với bờ và vật cản suy từ Định lý 1 cộng ε. Tính bằng số xem điều kiện có thỏa với tham số hiện tại không (hiện chặn là 10.5 > 5).
6. **Bản ghi quyết định cho thầy** (1–2 trang) và cập nhật `contribution_statement.md`.

**Quy tắc chốt:**
- **Bearing làm chính** nếu cả hai điều sau đều đúng: độ trễ thêm nhỏ (dưới 20 % biên an toàn), và VS không biến A1 thành điều kiện kiểm được.
- **VS làm chính, bearing là ví dụ thứ hai** (vẫn chạy mô phỏng, nêu lợi ích phân tán và mạch nối Paper A) nếu VS loại được A1.
- Cả hai đường đều giữ đủ 3 thứ thầy cần: H∞, đội hình, CBF.

**Cấu trúc toán (phần chính của bài; code chỉ để kiểm chứng):**
- Bổ đề động học của đích, Định lý 1 và Định lý 2: chứng minh **một lần** cho lớp chung (T trừu tượng). Chứng minh hiện tại gần như không đổi, vì nó chỉ dùng p* = T p_ℓ và tính co đều.
- Mỗi ví dụ có một **bổ đề ngắn** chứng minh nó thuộc lớp. Bearing: T = [I; −B_ff⁻¹B_fl] tương thích với tịnh tiến và co đều (cần chứng minh từ tính bất biến của bearing). VS: hiển nhiên.
- Định lý 2 không phụ thuộc luật danh định của follower, vì bộ lọc HOCBF tác động lên Π bất kể Π_nom, nên dùng chung cho cả hai ví dụ.
- **Riêng cho VS (nếu bước 5 thành công):** một hệ quả hoặc mệnh đề, trong đó A1 được thay bằng điều kiện kiểm được trên tốc độ đổi của (β, κ). Đây là kết quả chỉ ví dụ VS có.

**Tiến độ (3/12, tối):** bước 1 và bước 2 xong. Khảo sát: `docs/literature/survey_2026-12-03.md`. Quy tắc chốt đã ghi vào cuối `docs/findings.md` (mục 3/12), có thêm 2 nhánh chẩn đoán (B13v, BFF) và **một đề xuất sửa quy tắc đang chờ Đức duyệt** (bearing theo luật (10) Zhao–Zelazo cũng bám đích chính xác như VS). Tiếp theo: bước 3 (cài VS và BFF trong `src/high_level/followers.py` + runner, test độ trễ → 0).

**Tiến độ (3/12, khuya):** bước 3 xong (`follower_law="vs"|"bff"` trong runner; test `tests/test_follower_laws.py`). Bước 4 đã chạy (`scripts/run_week_bvs.py`, `results/week_bvs/table.md`). Áp quy tắc thì kết quả rơi vào **(R3), chờ Đức**. Ba đề xuất (a) sửa biên lệch giữa QP leader và bộ lọc follower, (b) chạy bộ tham số (V-số), (c) đổi phép kiểm (V-mô phỏng): xem cuối `docs/findings.md`.
**Tiến độ (3/12, lượt 2):** đã chạy (a)(b)(c) (`results/week_bvs_fix/`). Vẫn rơi vào (R3). Kết luận: bám chính xác bỏ được hàng bờ/vật cản ở follower khi gia tốc đích ≤ a_max, nhưng điều này chưa ép được, vì QP leader có giới hạn tốc độ đổi không luôn khả thi (chỗ hở 2 của thm:feasibility). Nháp mệnh đề: `docs/math_drafts/prop_exact_tracking.md`. **Chờ Đức chọn hướng** (3 phương án, xem trả lời trong phiên).
**Quyết định (3/12, Đức):** phương án 2, hạn 5/12. Đội hình đích bearing (p* = T p_ℓ) + bám chính xác có tiếp dẫn (luật (10), Zhao–Zelazo TCNS 2017, đã kiểm bản in) làm chính; (13) làm so sánh; hàng bờ/vật cản ở follower chỉ là lớp dự phòng. Việc đang làm: chứng minh khả thi QP leader có giới hạn tốc độ đổi. Hết hạn mà chưa xong thì ghi A4' là giả thiết dữ liệu, rồi viết bản ghi quyết định cho thầy. Chi tiết: cuối `docs/findings.md`.
**Tiến độ (4/12, ngày 1/2):**
- `SafeScalingBrake` (chứng nhận phanh) chạy 100 lượt: 0 bỏ giới hạn tốc độ đổi, đích luôn an toàn. VS bỏ hàng bờ/vật cản an toàn ở 30/30 lượt với bộ thỏa (C1).
- Cái giá: co sâu hơn 6–38 %, nên tiêu chí 10 % trượt. Đề xuất bộ BV2.
- Nháp toán: `docs/math_drafts/thm_rate_feasibility.md` (Định lý R) và `docs/math_drafts/prop_exact_tracking.md`. Chờ Đức duyệt phát biểu (bước a), rồi làm bước c/d và bản ghi cho thầy.
**Tiến độ (4/12, ngày 2/2, xong):**
- Bao chặt (bậc thang) không giảm co thừa của BV2, nhưng làm bộ mặc định gần trùng QP cũ mà vẫn giữ giới hạn tốc độ đổi.
- Bước c (`check_thm_rate.py`) đạt. Bước d: `thm_rate.tex`, `prop_exact.tex`.
- STATUS đã cập nhật. Tiếp: bản ghi cho thầy (artifact).
**Tiến độ (7/12, trước buổi gặp thầy 8/12):** làm các việc không phụ thuộc quyết định hướng; chi tiết ở `docs/findings.md`, mục 7/12.
- Đã có:
  - test bất biến Định lý R;
  - c₂ và chặn ℓ¹ chặt của prop:exact (đề xuất sửa (C1'), δ_e **chờ Đức duyệt**);
  - đường ống thí nghiệm `scripts/run_paper.py` + `config/experiments/`;
  - script hình `scripts/plot_paper.py`;
  - trích dẫn backup CBF / Wang17 đã kiểm.
- **Đang chạy qua đêm** (`results/paper/chain.sh`): `calib` (440 lượt) → `calib_verify` (440) → `main` (40). Xong khi có `results/paper/chain.log` ghi "XONG". Bảng ở `results/paper/<tên>/table.md`.
- **Sau buổi gặp thầy:**
  - chốt danh sách phương pháp trong `config/experiments/main.yaml` và ghi trước vào findings.md (nguyên tắc 2);
  - chọn chế độ (a)/(b) làm chính;
  - vẽ hình bằng `plot_paper.py main --case … --scen … --methods …`.

## Sau khi thầy chốt (7/12/2026)

Quyết định: `docs/DECISIONS.md` (Q1–Q5). **Plan chi tiết cho session coding: `docs/PLAN_phase3.md`.** Thứ tự việc:
1. **ε từ miền UUB** (làm trước, vì ε vào biên an toàn của mọi lượt chạy): script tính √(σc₁/λ) cho Case 1, 2 từ critic ở `results/moc5_irl/` và chặn nhiễu; chọn σ, θ₁, θ₂ thỏa (31) của Paper A; so với ε_cal ở `results/paper/calib/eps.json`.
2. **Toán:** Định lý R (còn chặn κ và B1–B3 cho bản có giới hạn tốc độ đổi), prop:exact (duyệt (C1'), δ_e), hệ quả A3 từ Định lý 1 Paper A, Remark về Giả thiết 1 (cách viết ở DECISIONS.md).
3. **Mô phỏng cuối:** phương pháp đề xuất đã code xong (mode (b), `config/experiments/methods.yaml`). Còn: chốt danh sách phương pháp và ghi trước vào findings.md (nguyên tắc 2), chạy lại `calib_verify`/`main` nếu ε đổi, vẽ hình bằng `scripts/plot_paper.py`.
4. **Viết bản thảo:** hẹn thầy bản nháp đầy đủ khoảng đầu tháng 1/2027.

## Giai đoạn 3 xong phần mô phỏng (8/12/2026)

- **ε:** K7 (DECISIONS.md).
  - ε_UUB tính xong (`results/eps_uub.md`; nháp `docs/math_drafts/eps_uub.md`, mục 9 có ghi chú nội bộ về critic).
  - Mô phỏng dùng ε_cal (`results/paper/calib/eps.json`, có một vòng điểm bất động).
- **Bản cuối B2:** `results/paper/final/` (462 lượt, A3 đạt hết; bảng `table.md`, `table.tex`). Hình B3: `results/paper/figs/`, bản chọn ở `docs/figures/paper/`. Kết quả và các chỗ bất lợi: mục 8/12 cuối `docs/findings.md`.
- **Chờ Đức:**
  - Case 2 S2b kẹt với mọi phương pháp co giãn, do hình học: tàu 3 sát trục tâm. Có đổi agent của S2b ở Case 2 hay giữ làm giới hạn?
  - Case 1 S2b, bản phân tán kẹt vì ε = 0.983 sau điểm bất động.
  - Chỗ vênh "ε_cal chung hay riêng" giữa K7 trong DECISIONS và tin nhắn.
- **Việc tiếp theo:** viết toán và bài (`WORKFLOW_PAPER.md`); bước (3) của K2 (tăng q, học lại IRL) chỉ làm khi thầy yêu cầu.
