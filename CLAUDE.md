# CLAUDE.md: dự án mở rộng Paper A (đội tàu bearing, CBF, co giãn vì an toàn)

## Đầu mỗi phiên

- Bản đồ thư mục và "đọc gì khi muốn…": `README.md`.
- Quyết định đã chốt với thầy: `docs/DECISIONS.md`. Viết toán, viết bài phải bám vào file này; muốn làm khác thì hỏi Đức trước.

- Khi làm việc **viết toán hoặc viết bài**: đọc `WORKFLOW_PAPER.md` trước, rồi làm theo mục 0 của file đó.
- Khi làm việc **code hoặc mô phỏng**: đọc `docs/HANDOFF.md`, rồi `docs/findings.md` (phần cuối).

## Nguyên tắc chung

- Trao đổi với Đức bằng tiếng Việt. Bài báo viết bằng tiếng Anh.
- Không tin mọi khẳng định của bài gốc. Khi làm đúng như bài mà không ra kết quả, thì đổi cách làm và ghi lại lý do. Chỗ tự sửa của mình có thể là đóng góp.
- Sau mỗi mốc, cập nhật `docs/findings.md`.
- Commit và push chỉ khi Đức đồng ý.

## Nguyên tắc thiết kế thí nghiệm và trình bày kết quả

1. **Chọn sân chơi có lợi.** Được chọn kịch bản làm nổi bật điểm mạnh của phương pháp của ta; đây là việc bình thường khi viết báo.
   - Kịch bản chính hiện nay: S1 (kênh thắt) và S2 (vật cản chặn đường leader).
2. **Không tinh chỉnh đối thủ.** Baseline chạy với tham số của bài gốc hoặc tham số mặc định. Nếu kế hoạch có ghi thì chỉnh một lần theo tiêu chí khách quan, rồi giữ nguyên. Thời gian dành cho đóng góp của ta.
3. **Số liệu luôn trung thực.**
   - Mọi số lấy từ lượt chạy thật trong `results/`.
   - Kịch bản bất lợi (ví dụ S2b: vật cản trên đường đi của follower) vẫn ghi lại trong `docs/findings.md`.
   - Giới hạn của kịch bản đã chọn được nêu trong bài.
4. **Chỉ số phải đo được điều cần đo.** RMSE bearing không bắt được méo khi leader lệch hướng. Dùng thêm các chỉ số: kích thước đội hình, góc của cặp leader, thời gian qua vật cản, khoảng cách thật tới bờ, vật cản và giữa các tàu, và ε thật so với ε giả định.
5. **Cân bằng giả thiết và toán** (hướng của thầy). Chứng minh khó thì nâng hoặc hạ giả thiết. Giả thiết mạnh quá thì khó thỏa, yếu quá thì khó chứng minh. Ưu tiên giả thiết kiểm được bằng dữ liệu hoặc hình học, và kiểm bằng số trên S1, S2.
6. **Hình phải dễ nhìn.**
   - Vẽ bản đồ trong hệ trục của kênh. Chụp đội hình theo thời gian, nối các tàu bằng cạnh bearing; tàu vẽ thành mũi tên theo hướng mũi (leader đỏ, follower xanh).
   - Đánh dấu chỗ vi phạm.
   - Hàng dưới là các đồ thị theo thời gian, có vẽ ngưỡng.
   - Script mẫu: `scripts/run_moc9_closed.py`.

## Lệnh hay dùng

| Việc | Lệnh |
|---|---|
| Test | `.venv/bin/python -m pytest -q` |
| Mốc 9 với tàu thật, Case 1 | `.venv/bin/python scripts/run_moc9_closed.py` (thêm `--calib` để hiệu chuẩn ε; `--plot` để chỉ vẽ lại) |
| Mốc 9 với tàu thật, Case 2 | thêm `MOC9_CASE=case2` trước lệnh trên |
