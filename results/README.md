# Mục lục kết quả chạy

Mọi số trong `docs/findings.md`, `docs/STATUS.md` và các bản báo cáo cho thầy đều lấy từ đây. Thư mục không commit (sinh lại được từ config + seed), trừ file này. **Đừng xóa**: số liệu đã trích dẫn phải truy được nguồn.

| Thư mục / file | Nội dung | Sinh bằng | Còn dùng? |
|---|---|---|---|
| `moc2_highlevel/` | Mốc 2: tầng cao riêng, quét k_v | `scripts/run_highlevel_only.py` | lịch sử (giai đoạn 1) |
| `moc3_m1/` | Mốc 3: vòng kín với M1 | `scripts/run_m1.py` | lịch sử |
| `moc4_toy/` | Mốc 4: Algorithm 2 trên bài đồ chơi | `scripts/toy_irl.py` | lịch sử |
| `moc5_irl/` | **Trọng số IRL đã học (10 seed × 2 case)** | `scripts/run_irl.py` | **ĐANG DÙNG**: mọi thí nghiệm IRL nạp trọng số từ đây |
| `moc6/` | Mốc 6: M1 so với IRL, ε(t) | `scripts/run_moc6.py` | dùng cho hiệu chuẩn ε, seed đại diện |
| `m1_mismatch/` | M1 khi mô hình sai ±10–30 % | `scripts/run_m1_mismatch.py` | báo cáo lần 1 |
| `report/`, `paperA_figs/` | Hình báo cáo tái tạo; bộ hình đánh số theo Paper A | `scripts/make_report_figures.py`, `scripts/make_paperA_figures.py` | báo cáo lần 1 |
| `moc7/` | Mốc 7: HOCBF giữa các tàu (S0) | `scripts/run_moc7.py` | lịch sử |
| `proto_moc9/` | Prototype Mốc 9, lượt 1–3 (tàu điểm) | `scripts/proto_moc9.py`, `proto_moc9_s2.py` | lịch sử |
| `moc9/`, `moc9_case2/`, `moc9*.log` | Mốc 9 với tàu thật, Case 1/2; hiệu chuẩn ε | `scripts/run_moc9_closed.py` | báo cáo 1/12 |
| `check_thm_feasibility.*`, `check_thm_safety.*` | Kiểm Định lý 1, 2 (bản 1/12) | `scripts/check_thm_feasibility.py`, `check_thm_safety.py` | bản cũ của định lý |
| `week_bvs/` | Tuần 3/12, lượt 1: bearing so với VS | `scripts/run_week_bvs.py` | lịch sử (lượt 2 thay) |
| `week_bvs_fix/` | Lượt 2 (đã sửa biên); QP cũ, bộ tham số mặc định | `run_week_bvs.py` | **mốc so sánh** của bản ghi 4/12 |
| `week_bvs_brake/` | Luật leader có chứng nhận phanh, bộ BV và Bdef | `run_week_bvs.py --brake` | bản ghi 4/12 |
| `week_bvs_brake2/` | Bộ BV2 (đã chọn), BV3 | `run_week_bvs.py --brake2` | **ĐANG DÙNG** |
| `week_bvs_brake3/` | Thử bao chặt đường phanh (`cert="stair"`) | `run_week_bvs.py --brake3` | bản ghi 4/12 |
| `check_thm_rate.*` | Kiểm Định lý R và mệnh đề bám chính xác (bước c) | `scripts/check_thm_rate.py` | **ĐANG DÙNG** |
| `prop_constants.md` | Hằng số của prop:exact: c₁, c₂ (chặn thô) và G_e, G_y (chặn ℓ¹ chặt) | `scripts/compute_prop_constants.py` | **ĐANG DÙNG** |
| `paper/smoke/` | Kiểm nhanh đường ống | `scripts/run_paper.py config/experiments/smoke.yaml` | kiểm code |
| `paper/calib/` (+ `paper/calib.log`, `paper/calib_final.log`) | Hiệu chuẩn ε, 440 + 132 lượt (8/12: mode (b) không bộ lọc, Case 2 S2b); `eps.json` (gộp), `eps_fixpoint.json` (khóa nâng theo điểm bất động) | `run_paper.py config/experiments/calib.yaml`, `calib_final.yaml`; `scripts/calib_fixpoint.py` | **ĐANG DÙNG** (8/12) |
| `paper/calib_verify/` | Monte Carlo 10 seed IRL + M1 với ε_cal, 8 phương pháp × 5 kịch bản (440 lượt) | `run_paper.py config/experiments/calib_verify.yaml` | cũ (7/12), thay bởi `paper/final/` |
| `paper/main/` | Seed đại diện + M1, có npz cho hình (80 lượt) | `run_paper.py config/experiments/main.yaml` | cũ (7/12), thay bởi `paper/final/` |
| `paper/nofilter/` | Mode (b) không có bộ lọc follower (55 lượt) | `run_paper.py config/experiments/nofilter.yaml` | cũ (7/12), thay bởi `paper/final/` |
| `eps_uub.md`, `eps_uub.json`, `eps_uub_checks.json` | ε từ miền UUB (Định lý 1 Paper A), giai đoạn 3 A3 / Cổng A, 7/12/2026; 96 lượt kiểm (D) dọc quỹ đạo IRL | `scripts/compute_eps_uub.py` (log `eps_uub.log`) |
| `moc5_irl/<case>_seed<s>_Wc.npz` | critic W_c, W_d (và W_a) của vòng được chọn, 20 seed (A1, 7/12/2026) | `scripts/run_irl.py all --critic` (log `moc5_irl/critic_A1.log`) |
| `paper/final/` (+ `paper/final.log`, `paper/chain_final.*`) | **Bản mô phỏng cuối (B2)**: 7 phương pháp × Case 1, 2 × S1, S2, S2b × (10 seed IRL + M1) = 462 lượt, ε_cal từng phương pháp (K7); `table.md`, `table.tex`, npz mọi lượt | `run_paper.py config/experiments/final.yaml`; `scripts/table_tex.py` | **ĐANG DÙNG** (8/12) |
| `paper/figs/` | Hình của bài (B3), từ `paper/final/` | `scripts/plot_paper.py final ... --out results/paper/figs`, `scripts/plot_paper_extra.py` | **ĐANG DÙNG** (8/12) |
