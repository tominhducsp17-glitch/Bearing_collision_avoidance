# QUY TRÌNH VIẾT TOÁN VÀ VIẾT BÀI (đọc file này đầu mỗi phiên mới)

**Dự án:** mở rộng Paper A (đội hình co giãn theo bearing, cascade, kèm H∞ IRL off-policy cho tàu mặt nước). Thêm lớp an toàn CBF ở tầng tàu ảo, và cho phép co giãn đội hình do an toàn quyết định.

**Người làm:** Tô Minh Đức. **Thầy hướng dẫn:** PGS. Đào Phương Nam (HUST).

**Bài viết:** LaTeX trên Overleaf, dùng template thầy gửi.
- Bài viết bằng **tiếng Anh**. Ghi chú, STATUS, HANDOFF và trao đổi với Đức bằng **tiếng Việt**.
- Agent chỉ sửa file trong repo. Đức tự upload lên Overleaf và tự biên dịch online.

---

## 0. Việc đầu tiên của mỗi phiên

1. Đọc theo thứ tự: file này → `docs/HANDOFF.md` → `docs/STATUS.md`.
2. Nhắc lại cho Đức trong 3–5 dòng: phiên trước dừng ở đâu, phiên này định làm gì.
3. Chờ Đức xác nhận rồi mới làm.
4. Mỗi phiên chỉ làm MỘT việc chính: một bổ đề hoặc định lý, hoặc một mục của bài, hoặc một nhóm hình. Cuối phiên làm theo mục 8.

## 1. Cấu trúc thư mục

**Template** của thầy nằm ở `Paper_1_draft/`, với file chính là `Main.tex`, dùng class `cas-dc` (Elsevier), `\bibliographystyle{elsarticle-num}` và `\bibliography{citation}`.
- KHÔNG sửa file class, style, bst (`*.cls`, `*.sty`, `*.bst`). Giữ nguyên các thư mục hình có sẵn (`Picture/`, `Simulation Figure/`, `thumbnails/`).
- Nội dung trong template là của một bài khác (quad-rotor). Chỉ giữ cấu trúc, preamble và định dạng; thay toàn bộ nội dung bằng nội dung của dự án.
- Template `cas-dc` hợp với JFI và Ocean Engineering. Nếu thầy chọn tạp chí IEEE thì phải đổi template (`IEEEtran.cls` có sẵn trong thư mục). Khi đó cập nhật lại mục này.

**Mọi thứ lên Overleaf đều nằm trong `Paper_1_draft/`**, để upload cả thư mục là biên dịch được ngay:
- `Paper_1_draft/macros.tex`: toàn bộ ký hiệu dưới dạng macro. `Main.tex` gọi bằng `\input{macros}`.
- `Paper_1_draft/math/`:
  - `notation.tex`;
  - `assumptions.tex`;
  - `lemmas/<label>.tex`;
  - `theorems/<label>.tex`.
- `Paper_1_draft/sections/<tên mục>.tex`: mỗi mục của bài một file. `Main.tex` gọi bằng `\input`.

**Đường dẫn** trong `\input` và `\includegraphics` là đường dẫn tương đối tính từ `Main.tex` (ví dụ `\input{math/theorems/thm_safety}`).

**Một nguồn duy nhất cho mỗi thứ:**
- `math/assumptions.tex` là bản chuẩn của mọi giả thiết. Giữ đúng nhãn đang dùng: B1–B3 cho thm:feasibility (Định lý 1), A0–A4 cho thm:safety (Định lý 2). Khi trao đổi, gọi định lý theo nhãn để khỏi nhầm số.
  - `docs/contribution_statement.md` chỉ là bản nháp để trình thầy. Khi hai file lệch nhau thì `assumptions.tex` thắng; ghi vào STATUS để sửa bản nháp.
- File trong `math/lemmas/` và `math/theorems/` là bản chuẩn của phát biểu và chứng minh. `sections/main_results.tex` chỉ `\input` các file đó, không chép lại nội dung.

**File theo dõi** (không lên Overleaf):
- `docs/STATUS.md`: bảng theo dõi, xem mục 3.
- `docs/HANDOFF.md`: trạng thái phiên.

**File `.bib`:** dùng `Paper_1_draft/citation.bib` và kiểu trích dẫn của template.
- Chỉ thêm mục cho những bài có ghi chú trong `docs/literature/` và có DOI đã kiểm từ PDF, hoặc mã arXiv nếu PDF không có DOI.
- Bỏ các mục của bài cũ không dùng tới.

## 2. Quy trình cho mỗi bổ đề hoặc định lý

Làm theo đúng thứ tự, không nhảy bước:

| Bước | Việc | Điều kiện để sang bước sau |
|---|---|---|
| a | Phát biểu, liệt kê giả thiết (trỏ `\ref` tới `assumptions.tex`) | Đức duyệt phát biểu |
| b | Phác thảo chứng minh thành các bước đánh số. Mỗi bước ghi căn cứ: bổ đề, giả thiết, bất đẳng thức, hoặc kết quả của bài khác kèm số định lý và trang | Không còn bước nào ghi "hiển nhiên" mà không có căn cứ |
| c | Kiểm bằng số: `scripts/check_<label>.py` kiểm các bất đẳng thức then chốt. Script phải **tự sinh lại** dữ liệu mô phỏng nó cần, chỉ thực hiện với các mục "then chốt" không làm toàn bộ một cách máy móc (thư mục `results/` không lên git) | Số không phản bác bước nào. Nếu có bước bị phản bác thì DỪNG, báo Đức, sửa phát biểu |
| d | Chứng minh đầy đủ bằng LaTeX | Mọi chỗ hở được ghi vào STATUS |

Mỗi phiên chỉ đọc `docs/STATUS.md`, `math/notation.tex`, `math/assumptions.tex`, và các file mà kết quả đang làm phụ thuộc vào. Không nạp cả bài.

**Khi chứng minh khó** (theo hướng của thầy): nâng hoặc hạ giả thiết, cân bằng giữa giả thiết và toán. Giả thiết mạnh quá thì khó thỏa trong kịch bản; yếu quá thì khó chứng minh.
- Mỗi lần đổi giả thiết, ghi rõ giả thiết đó mua được bước chứng minh nào.
- Kiểm bằng số rằng các kịch bản S1, S2 vẫn thỏa giả thiết mới.

## 3. `docs/STATUS.md`

Mỗi kết quả một dòng:

| Label | Loại | Phát biểu | Chứng minh | Phụ thuộc | Script kiểm số | Chỗ hở còn mở |
|---|---|---|---|---|---|---|
| thm:safety | Định lý | nháp / chốt | phác thảo / đầy đủ / đã kiểm | lem:..., A0–A4 | scripts/check_thm_safety.py | ... |

Thêm một mục "Giả thiết đổi gần đây" để biết code và config nào phải đổi theo.

## 4. Nối toán với code

- Mỗi hằng số hoặc điều kiện trong định lý (ε, α, κ̇_max, β_max, s_min, ...) được định nghĩa đúng một chỗ trong config. Comment ghi `\label` tương ứng.
- Mỗi hình trong bài do một script trong `scripts/` sinh ra, lưu vào thư mục hình của template (`Paper_1_draft/Simulation Figure/`). Ghi tên script trong comment ngay cạnh `\includegraphics`.
- Mọi số trong bảng hoặc văn bản phải lấy từ kết quả chạy thật trong `results/`. Ghi nguồn bằng comment `% source: results/...` cùng lệnh sinh ra nó.

## 5. Quy tắc chống bịa (bắt buộc)

- Không dùng định lý hay bổ đề của bài khác nếu chưa có ghi chú trong `docs/literature/` kèm số định lý và trang. Khi dùng thì chép nguyên giả thiết của nó vào file đang viết.
- Không thêm trích dẫn từ trí nhớ. Bài chưa có PDF thì ghi `% TODO cite` và báo Đức.
- Suy luận của agent trong ghi chú gắn [suy luận]. Chỗ không chắc gắn [không chắc].
- Không phát biểu mạnh hơn mức đã chứng minh. Ví dụ: tầng thấp IRL chỉ UUB theo thực nghiệm, như Paper A.

## 6. Nguyên tắc thí nghiệm và trình bày

Xem `CLAUDE.md`, mục "Nguyên tắc thiết kế thí nghiệm và trình bày kết quả".

## 7. Thứ tự viết bài (sau khi phần toán ổn)

1. Problem formulation và Preliminaries (lấy từ `math/notation.tex` và `math/assumptions.tex`).
2. Main results (định lý đã kiểm).
3. Simulation (hình và bảng từ script).
4. Introduction và related work (từ `docs/literature/overlap.md`; chỉ trích dẫn bài đã đọc).
5. Abstract, kết luận.

Mỗi mục một phiên.

## 8. Cuối mỗi phiên

1. Cập nhật `docs/STATUS.md` và `docs/HANDOFF.md`: đã làm gì, dừng ở đâu, việc tiếp theo, câu hỏi cho Đức.
2. Liệt kê các file trong `Paper_1_draft/` đã thay đổi, để Đức upload lên Overleaf.
3. Commit và push (khi Đức đồng ý).
