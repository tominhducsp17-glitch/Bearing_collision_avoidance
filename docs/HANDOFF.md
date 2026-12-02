# Bàn giao cho phiên làm việc tiếp theo (27/11/2026)

Đọc theo thứ tự: `PROJECT_CONTEXT.md` → `PLAN.md` → file này → `docs/findings.md` → `docs/assumptions.md`.

## Trạng thái

| Mốc | Trạng thái |
| --- | --- |
| 0–4 | ✅ |
| 5. IRL trên tàu | ✅ 10/10 seed ở cả Case 1 và Case 2 (27/11) |
| 6. Case 1, Case 2 và báo cáo | ✅ làm gọn (`docs/moc6_table.md`, `docs/figures/moc6/`) |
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

0. **Báo cáo tái tạo Paper A cho thầy: `docs/report_paperA.md`** (28/11), kèm hình ở `docs/figures/report/` (sinh bằng `scripts/make_report_figures.py`) và `scripts/run_all.sh`. Đức đang chờ thầy trả lời 6 câu hỏi Q1–Q6 trong report. **Chưa bắt đầu Mốc 8 cho đến khi Đức chốt.** Nếu câu trả lời của thầy khác với lựa chọn của ta, làm theo cột cuối của bảng câu hỏi trong report.

Kế hoạch: `docs/PLAN_phase2.md`. Mốc 7 xong (`scripts/run_moc7.py`, `docs/moc7_table.md`).

1. ε: **phương án 1 đã chốt** (hiệu chuẩn riêng cho từng kịch bản). Đọc `docs/related_work.md` (so sánh với [Mol21], [Zha24], [NH26]) và `docs/PLAN_phase2.md` (bản cập nhật lần 1: chỉnh α, Mốc 9 thiết kế lại, Mốc 9b, §4 định lý). Làm Mốc 8: chạy lại S0 với ε = 2.0 m (IRL) và 0.2 m (M1), quét α, rồi bờ kênh và vật cản S1–S3.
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
