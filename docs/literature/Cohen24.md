# Cohen24: tổng hợp bộ điều khiển an toàn dùng mô hình bậc thấp (ROM)

M. H. Cohen, N. Csomay-Shanklin, W. D. Compton, T. G. Molnar, A. D. Ames, "Safety-Critical Controller Synthesis with Reduced-Order Models", arXiv:2411.16479v1 [eess.SY], 25/11/2024.
File: `papers/2_lien_quan/2411.16479v1.pdf`. Trang đầu không ghi nơi đăng và không có DOI.
PDF chứa nhiều khối "latexit" nhúng, nên văn bản trích bị lẫn rác. Tôi đã lọc trước khi đọc. [không chắc] Một vài ký hiệu trong (13), (14), (17) bị mất (ví dụ hệ số 1/µ trước V, các hệ số ε, σ).

## (1) Bài toán
Thiết kế CBF trên mô hình bậc thấp (ROM) đơn giản và chuyển bảo đảm an toàn sang mô hình đầy đủ (FOM). FOM có sẵn một bộ bám "hộp đen" hiệu năng cao, không sửa được (mục I). Đây là bài toán ngược với planner–tracker thông thường: bộ bám đã cố định, ta chỉ thiết kế lệnh tham chiếu an toàn.

## (2) Mô hình ở từng tầng
- **FOM (2):** ẋ = F(x, u), tổng quát, Lipschitz cục bộ.
- **ROM (5):** ẏ = f(y) + g(y)v + d, với y = π(x) và v = ψ(x) là các phép chiếu (3). d là sai lệch giữa FOM chiếu xuống và ROM lý tưởng.
- **Ví dụ 1:** quadrotor (6) được chiếu thành tích phân bậc nhất phẳng, y = (x, y), v = (ẋ, ẏ), và d ≡ 0.
- **Phần cứng:** robot nhảy ARCHER; ROM là tích phân bậc nhất có nhiễu d.

## (3) Kiến trúc
Hai tầng.
- **Tầng ROM:** bộ lọc an toàn κ(y) (QP hoặc bộ lọc trơn).
- **Tầng FOM:** interface k(x) (bộ bám có sẵn) đưa ψ(x) về gần κ(π(x)).

Ràng buộc an toàn đặt ở tầng ROM, lên lệnh v. Ở FOM, tập an toàn chỉ phụ thuộc π(x) (11).

## (4) Công cụ an toàn
CBF dạng an toàn trước nhiễu đầu vào (ISSf, input-to-state safe), ràng buộc cứng ở ROM.
- **Điều kiện (13):** L_f h + L_g h κ > −αh + ‖L_g h‖²/ε + ‖∇h‖²/σ. [không chắc] Mẫu số ε, σ suy từ ngữ cảnh: văn bản nói "α, ε, σ > 0", nhưng mẫu số không hiện. Hai số hạng cuối bù sai số bám ‖ψ(x) − κ(π(x))‖ và sai lệch d.
- **Barrier cho FOM (14):** B(x) = h(π(x)) − V(x)/µ, với V là simulation function. [không chắc] Hệ số 1/µ: văn bản nói "µ ∈ ℝ>0 được dùng", nhưng ký hiệu bị mất.
- **Simulation function (Định nghĩa 1):** V ≥ ρ‖ψ(x) − κ(π(x))‖² (8), và ∇V·F(x, k(x)) ≤ −λV + ι (9).
- **ARCHER:** QP min ‖v − κ_d‖² với ∇h·v ≥ −αh + ‖∇h‖²/ε. Nhiều vật cản được gộp thành một CBF theo [32].

## (5) Bất định đối với an toàn
Đây là trọng tâm của bài.
- **Sai số bám:** qua simulation function V. Bổ đề 1 cho ‖ψ(x) − κ‖² ≤ V(x0)e^{−λt}/ρ + ι/(λρ).
- **Sai lệch mô hình:** d bị chặn bởi δ = sup‖d‖ trên Ω_β.
- **Định lý 2:** nếu λ ≥ α + εµ/(4ρ) (18), thì W = S_δ ∩ Ω_β bất biến tiến cho FOM. Tập S_δ được nới theo δ và ι (17).
  - Nghĩa là tốc độ hội tụ λ của bộ bám phải lớn hơn tốc độ α của CBF, cộng một số hạng.
  - Khi không biết V (bộ bám hộp đen), bài đề nghị bắt đầu với α, ε rất nhỏ rồi tăng dần (Nhận xét 1, cuối).
- Không xét lấy mẫu rời rạc.

## (6) Khả thi khi có giới hạn đầu vào
Không xét chặn đầu vào trong bài này. Phần mở đầu nói [4] xử lý ROM có chặn đầu vào.

## (7) Deadlock
Không bàn.

## (8) Co giãn/biến dạng đội hình
Không áp dụng (một tác tử).

## (9) Các định lý/bổ đề
- **Định lý 1:** định lý Nagumo.
- **Bổ đề 1:** chặn sai số bám từ V (Bổ đề so sánh).
- **Bổ đề 2:** β là giá trị chính quy của V.
- **Định lý 2:** W = S_δ ∩ Ω_β bất biến tiến, với điều kiện (18). Giả thiết: tồn tại simulation function V cùng interface k Lipschitz cục bộ, và β > ι/λ. Nếu d ≡ 0 và ι = 0 thì S ∩ Ω_β bất biến.

## (10) Mô phỏng
- **Quadrotor tránh trụ tròn (Ví dụ 2, Hình 2):** α ∈ {0.5, 1.0, 2.0}, ε = 20. Với α = 2.0 thì vi phạm an toàn (đường xanh dương); α nhỏ hơn thì an toàn.
- **Phần cứng ARCHER (Hình 3–4):** vật cản hình hộp, lệnh joystick, α = 0.4. h(π(x(t))) > 0 trong suốt thí nghiệm.
- **Chỉ số:** h(t), quỹ đạo, sai số vận tốc. Không có baseline từ bài khác.

## (11) Những gì bài không nói rõ
- Cách lấy hằng số λ, ρ, ι khi bộ bám là hộp đen. Bài chỉ đề nghị điều chỉnh α, ε bằng thực nghiệm.
- ROM có bậc tương đối cao (tích phân kép) không được trình bày ở đây.
- Không có nhiều tác tử, không có ràng buộc cặp.

## (12) Liên hệ với dự án [suy luận]
- [suy luận] Khung này trùng về ý với kiến trúc của ta: CBF trên tàu ảo (ROM) và bộ bám IRL không cần mô hình (interface "hộp đen"); an toàn của tàu thật được suy ra từ chặn sai số bám. Khác ở bốn điểm:
  - Cohen24 chuyển an toàn bằng barrier ghép B = h − V/µ và điều kiện tốc độ (18). Ta chỉ nới khoảng cách D_ij = d_min + ε_i + ε_j bằng bất đẳng thức tam giác, với ε đo được.
  - ROM của Cohen24 là tích phân bậc nhất (lệnh vận tốc); của ta là tích phân kép (lệnh gia tốc Π).
  - Cohen24 có một tác tử; ta có nhiều tàu với ràng buộc cặp.
  - Cohen24 không có chặn đầu vào.
- [suy luận] Vì vậy ý "đặt CBF ở tầng tham chiếu cho bộ bám hộp đen, bảo đảm an toàn cho hệ đầy đủ nhờ chặn sai số bám" đã có ở Cohen24 (và các bài [2]–[4] mà nó trích). Đóng góp của ta phải nằm ở chỗ khác: nhiều tàu, đội hình bearing co giãn, bộ bám học không cần mô hình, chặn gia tốc. Ngoài ra cần so sánh margin ε với cách chuyển an toàn của Cohen24.
- [suy luận] Baseline tiềm năng: thay margin ε bằng số hạng ISSf ‖L_g h‖²/ε trong ràng buộc của tàu ảo, rồi so độ bảo thủ. Cần chuyển (13) sang HOCBF bậc 2 cho tích phân kép, việc này bài không làm sẵn.
