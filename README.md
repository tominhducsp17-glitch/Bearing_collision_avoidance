# Bearing_collision_avoidance

Mở rộng Paper A (Duc, Phung, Dao, *Bearing-based cascade formation scaling control for multiple perturbed surface vehicles via off-policy reinforcement learning*, J. Franklin Inst. 363 (2026) 109193). Thêm tầng an toàn CBF và co giãn đội hình do an toàn quyết định, để đội tàu đi qua luồng hẹp và vật cản. Giữ ba thứ cốt lõi: tầng thấp H∞, đội hình, tránh va chạm.

## Đọc gì khi muốn…

| Muốn | Đọc |
|---|---|
| Biết dự án đang ở đâu, việc tiếp theo | [docs/HANDOFF.md](docs/HANDOFF.md): **hai mục cuối file**; các mục trên là lịch sử |
| **Quyết định đã chốt với thầy (bám vào khi viết bài)** | [docs/DECISIONS.md](docs/DECISIONS.md) |
| Biết trạng thái từng định lý, chỗ hở | [docs/STATUS.md](docs/STATUS.md) |
| Biết vì sao một quyết định được đưa ra, số liệu từng lượt chạy | [docs/findings.md](docs/findings.md): sổ phát hiện, ghi theo thời gian |
| Đóng góp của bài, so với các bài khác | [docs/contribution_statement.md](docs/contribution_statement.md) |
| Viết toán, viết bài | [WORKFLOW_PAPER.md](WORKFLOW_PAPER.md), rồi `Paper_1_draft/` (compile `draft_math.tex` trên Overleaf) |
| Nháp toán chưa đưa vào LaTeX (tiếng Việt) | [docs/math_drafts/](docs/math_drafts/) |
| Tra một bài báo | [docs/literature/INDEX.md](docs/literature/INDEX.md) (ghi chú từng bài), PDF ở `papers/` |
| **Kế hoạch coding hiện tại: ε từ miền UUB, mô phỏng cuối** | [docs/PLAN_phase3.md](docs/PLAN_phase3.md) |
| Kế hoạch baseline, Monte Carlo (Mốc 8–11, cũ) | [docs/PLAN_phase2.md](docs/PLAN_phase2.md) |
| Chạy thí nghiệm của bài (phương pháp, kịch bản, hiệu chuẩn ε) | [config/experiments/methods.yaml](config/experiments/methods.yaml), `scripts/run_paper.py` (mục "Cài đặt và chạy") |
| Phần tái tạo Paper A (giai đoạn 1, đã xong) | [docs/phase1_replication/report_paperA.md](docs/phase1_replication/report_paperA.md) |
| Quy tắc làm việc cho agent | [CLAUDE.md](CLAUDE.md) |

## Thư mục

```
Paper_1/
├── README.md, CLAUDE.md, WORKFLOW_PAPER.md
├── Paper_1_draft/        bản thảo LaTeX, đồng bộ tay với Overleaf (không commit)
├── papers/               PDF (không commit)
│   ├── 1_goc/            Paper A, Paper B
│   ├── 2_lien_quan/      các bài có ghi chú trong docs/literature/
│   └── 3_phu/            đọc thêm, chưa ghi chú
├── docs/
│   ├── DECISIONS.md, HANDOFF.md, STATUS.md, findings.md, PLAN_phase3.md   ← đang dùng
│   ├── math_drafts/      nháp Định lý R, mệnh đề bám chính xác
│   ├── literature/       ghi chú từng bài, bảng đối chiếu, khảo sát
│   ├── figures/          hình chọn lọc cho báo cáo (paper/: hình bản cuối của bài, 8/12)
│   ├── phase1_replication/  tái tạo Paper A: báo cáo, giả thiết, ký hiệu, bảng Mốc 6–7
│   └── archive/          tài liệu cũ, không cần đọc (xem archive/README.md)
├── src/                  code chính (mô hình tàu, tầng cao, tầng thấp IRL, an toàn, mô phỏng)
│   ├── scenarios.py      kịch bản S1, S2, S2b của bài
│   └── experiments.py    một lượt chạy của bài + chỉ số (dùng bởi scripts/run_paper.py)
├── scripts/              script chạy thí nghiệm, kiểm định lý, vẽ hình
├── tests/                test tự động
├── config/               case1.yaml (4 tàu), case2.yaml (6 tàu)
│   └── experiments/      methods.yaml (các phương pháp) + một file .yaml cho mỗi thí nghiệm
└── results/              kết quả chạy (không commit; mục lục: results/README.md)
```

## Cài đặt và chạy

```bash
uv venv .venv && uv pip install -p .venv -r requirements.txt
.venv/bin/python -m pytest -q                       # toàn bộ test
.venv/bin/python scripts/run_week_bvs.py --brake2   # thí nghiệm bearing so với VS, luật leader có chứng nhận (bộ BV2)
.venv/bin/python scripts/check_thm_rate.py          # kiểm bằng số Định lý R và mệnh đề bám chính xác
```

Đường ống thí nghiệm của bài (từ 7/12/2026; chạy tiếp được nếu bị ngắt):

```bash
.venv/bin/python scripts/run_paper.py config/experiments/smoke.yaml          # kiểm nhanh (~20 s)
.venv/bin/python scripts/run_paper.py config/experiments/calib.yaml          # hiệu chuẩn ε (440 lượt) -> results/paper/calib/eps.json
.venv/bin/python scripts/run_paper.py config/experiments/calib_verify.yaml   # chạy lại với ε_cal, kiểm A3 (= Monte Carlo 10 seed)
.venv/bin/python scripts/run_paper.py config/experiments/main.yaml           # seed đại diện + M1, lưu npz cho hình
.venv/bin/python scripts/compute_prop_constants.py                           # hằng số G_e, G_y, δ_e của prop:exact
.venv/bin/python scripts/compute_eps_uub.py                                  # ε từ miền UUB (Định lý 1 Paper A) -> results/eps_uub.md
.venv/bin/python scripts/run_paper.py config/experiments/final.yaml          # BẢN CUỐI (462 lượt, ε_cal); chuỗi đầy đủ: results/paper/chain_final.sh
.venv/bin/python scripts/plot_paper_extra.py final && .venv/bin/python scripts/table_tex.py final   # hình (3)–(5), bảng LaTeX
```

Lệnh hay dùng khác nằm trong [CLAUDE.md](CLAUDE.md).

Repo code tham khảo của bên thứ ba đã xóa khỏi máy (5/12/2026). Cách tải lại: [docs/archive/reference_code_notes.md](docs/archive/reference_code_notes.md).
