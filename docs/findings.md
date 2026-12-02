# Những điểm cần biết

Sổ theo dõi các phát hiện quan trọng, cập nhật sau mỗi mốc. Mỗi mục ghi: phát hiện là gì, tại sao quan trọng, và đã xử lý thế nào (kèm số mục trong `assumptions.md`).

Chi tiết số liệu: `replication_report.md`. Bằng chứng từ tài liệu: `reports/Thông lệ IRL và bearing formation.md`.

Trạng thái: ✅ đã xử lý · ⚠️ còn mở hoặc cần theo dõi · 💡 ý cho bài báo của ta

---

## Mốc 0: đọc bài, khảo sát code và tài liệu

- ✅ **Code của nhóm tác giả xác nhận cách cài plant**: d11 dùng u², còn d22, d23, d32 dùng |u|. Nhiễu δ(t) của Paper A có sẵn trong khối Simulink, đang bị comment. Q = 100·blkdiag(I₆, 0).
- ✅ **Algorithm 2 và Remark 9–10 chép gần nguyên văn Modares 2015 [M15].** Dấu của ρ₂ in sai trong (58)–(59) (B-5).
- ✅ **Tầng cao và M1 lấy từ Lu 2021 [L21]:** leader dùng R_pᵀ (B-1); tâm c lấy theo đội hình đích của mọi tàu (B-2); M1 là luật (27) của [L21] (B-14); (14) là luật (6) của [L21].
- ✅ **Paper A là bước "model-free" mà bài [N24] hứa.** Vì vậy RL thuần, không có khâu bù mô hình; X(1..9) = [z; υ_d] (mục 10).
- ⚠️ **Bảng 1 của Paper A tự mâu thuẫn**: IAE = 37.2 trong 40 s không thể đi cùng RMSE = 0.0178. Chỉ so tỉ lệ giữa các phương pháp (B-8).
- ⚠️ **Thang đo của hàm chi phí:** τ ≈ 1100 N khi chạy đều, trong khi R = I. Nghiệm tối ưu thật có thể chấp nhận bám kém. Sẽ kiểm ở Mốc 5 (K4).
- ⚠️ **W_d có thể không xác định được** vì δ gần như hằng số (B-6). Sẽ kiểm hạng ρ₁ ở Mốc 5.
- ✅ Code gốc của Paper A đã mất: tự quyết, tinh chỉnh theo tiêu chí khách quan (assumptions §1).

## Mốc 1: mô hình tàu, hình học bearing

- ✅ B_ff khả nghịch, trị riêng nhỏ nhất 0.145 (Case 1) và 0.039 (Case 2). Từ (8) ra đúng hình vuông cạnh 9 và hình chữ nhật 18×9.
- ⚠️ **Ma trận cản D không tiêu tán năng lượng ở hai vùng:** khi u = 0 và |r| ≥ 1.75 rad/s (vì d23 dùng |u|), và khi |u| ≈ 20 m/s. Cả hai nằm ngoài vùng hoạt động; giữ nguyên mô hình, có test ghi nhận.
- 💡 Ở 5.66 m/s, mô hình chạy ngoài dải vận tốc thực của CyberShip II, nên lực lên tới cỡ 10³ N.

## Mốc 2: tầng cao riêng, bám hoàn hảo

- ✅ **k_v = 0.1 của Paper A gần như chắc chắn in sai.** Ba bằng chứng: hệ gần như không có cản (ζ ≈ 0.01); đội hình dao động suốt 40 s; bài [Z23] cùng dạng luật dùng k_v/k_p = 2.5. **Đã chọn k_v = 20 (Case 1) và 40 (Case 2)**, lệch bài (K2).
- 💡 **Với k_v = 0.1, hai tàu tiến sát nhau tới 0.29 m** (Case 1), ngay cả khi bám hoàn hảo. Cản kém thì khoảng cách nhỏ nhất tụt còn 3.6–6.6 m, trong khi cạnh đội hình là 9 m. Đây là động lực trực tiếp cho phần CBF.
- ⚠️ **Gia tốc tham chiếu ban đầu ‖Π‖ khoảng 300–470 m/s²**, do k_p = 30 nhân với sai lệch ban đầu 10–20 m. Nó gây quá độ lớn ở tầng thấp, giải thích các quá độ cỡ 10⁵ ở Hình 8, 17, 20.
- ⚠️ **Còn sai số dư khoảng 1e-3 trong các pha co giãn**, vì luật (13) không có thành phần bù gia tốc leader. Đây là hệ quả của việc Giả thiết 1 bị vi phạm (mục 12).
- ✅ Kích thước đội hình bám đúng lịch (63); khi bỏ hệ số 1/n thì khớp Hình 12a.
- ✅ Runner giữ Π (thay vì Ξ) không đổi trong mỗi bước, để p̈_d = Π đúng tuyệt đối.

## Mốc 3: chạy kín với plant thật và M1

- ✅ **Đã sửa luật (14).** Nếu dùng ψ của tàu thật với k_ω = 25, ψ_d trôi tới khoảng 12 rad (tàu quay gần 2 vòng). Hiện dùng ψ_d của tàu ảo và k_ω = 3 (mục 4).
- ⚠️ **M1 có sai số xác lập ≈ δ/k**, vì không bù nhiễu: z_u ≈ 0.15 m/s, z_r ≈ 0.6 rad/s. **Góc hướng xác lập là khoảng 1.08 rad thay vì π/4.** Hình 6 của Paper A thì cho M1 về π/4; chưa rõ vì sao.
- ✅ **Với ζ = (0.5, 0.7, 0.5) như Paper A in, M1 hỏng phần góc hướng** (tàu gần như chạy ngược). Cấu hình chính dùng hệ số (20, 12, 5) của [L21]; ζ của Paper A là biến thể.
- 💡 **Sai số bearing gần như không phụ thuộc tầng thấp tốt hay kém:** biến thể ζ có z_υ khoảng 3 m/s mà RMSE bearing vẫn bằng cấu hình chính. Lý do là (13) dùng vị trí tàu thật, nên tàu ảo tự bù phần trễ. **Khi so các phương pháp (Mốc 6) phải báo thêm z_υ, z_η và tổng lực.**
- ⚠️ Quá độ góc hướng trong 2 s đầu là lớn, do ‖Π‖ ban đầu rất lớn và do (62) bỏ qua m23. Dùng M đầy đủ giảm được khoảng 40 %.
- ✅ Lực surge khoảng 1100 N khi chạy đều, khớp Hình 9a.

## Mốc 4: IRL trên bài toán đồ chơi

- ✅ **Thuật toán 2 cài đúng.** Trọng số học được khớp nghiệm ARE H∞ có chiết khấu (sai số tương đối 1e-10 đến 1e-7) và khớp phép lặp chính sách dùng mô hình **ở từng vòng**. Phép kiểm này xác nhận cả việc sửa dấu ρ₂ (B-5).
- ✅ **T = 1 ms của Paper A không phải vấn đề** khi dữ liệu không có nhiễu đo: cả 36 cấu hình quét (T, thời lượng thu, biên độ thăm dò) đều đủ hạng và chính xác.
- ⚠️ **Đã tái hiện được rủi ro B-6 trên bài đồ chơi:** nhiễu nhiều kênh gần như hằng, cộng với W_d⁽⁰⁾ = 0, làm ρ₁ thiếu hạng. Ở Mốc 5 sẽ thử lần lượt: đo hạng với dữ liệu như bài, rồi W_d⁽⁰⁾ ≠ 0, rồi bơm thêm nhiễu thăm dò vào kênh d.
- ⚠️ Rủi ro chính của Mốc 5 chuyển sang việc **xấp xỉ hệ phi tuyến bằng cơ sở hàm bị cắt** (45 số hạng bậc hai, actor tuyến tính), và thang đo của R (K4).
- ✅ Hệ không ổn định cần khởi tạo từ một chính sách chấp nhận được. Code đã có sẵn phương án này (mục 8).

## Mốc 5: IRL trên tàu

- ✅ **K4 đã kích hoạt: R = I của Paper A làm nghiệm tối ưu *thật* chấp nhận bám kém.** Theo lời giải tham chiếu H∞ tuyến tính hóa, với R = I tàu trễ sau tàu ảo khoảng **123 m**, vì bù lực cản 1100 N bị phạt quá nặng dưới chiết khấu α = 0.1. Chọn R = diag(1/τ_nom²): trễ chỉ khoảng 4.5 mm, khuếch đại cỡ 10⁴, cùng bậc với mức khoảng 7000 suy ra từ Hình 8–9 của bài. *Hình bám chặt của Paper A không thể có được với R = I nếu thuật toán thực sự hội tụ về nghiệm tối ưu.*
- ✅ **Khởi tạo W = 0 của Paper A không phải chính sách chấp nhận được.** Với τ = 0, hệ sai số không ổn định (trị riêng +1.05, do số hạng +β_η của backstepping). Phép lặp chính sách từ 0, kể cả bản dùng mô hình, hội tụ về một nghiệm ARE **sai**. Đã sửa: khởi tạo từ chính sách hành vi (mục 8). Có test.
- ✅ **Thu dữ liệu trong lúc chạy kịch bản đội hình vi phạm giả thiết tự trị** của (20) và [M15]: Ω phụ thuộc thời gian, láng giềng và chính tàu thật qua (13). Bình phương tối thiểu khi đó vô nghĩa (dấu khuếch đại sai, phân kỳ). Ngay cả trên mô hình tuyến tính, tham chiếu biến thiên theo thời gian cũng phá hỏng việc học. Có test.
- ✅ **Thiết kế pha thu dữ liệu mới** (chi tiết cài đặt để baseline chạy được, *không phải đóng góp*, theo Đức 27/11): nhiều đợt, mỗi đợt một tham chiếu vận tốc thân tàu hằng (nên tự trị), ω_d = 0 (hệ trái đất nhất quán), chính sách hành vi PI (khử cộng tuyến giữa z_υ và υ_d), sai số ban đầu ngẫu nhiên (kích thích z_η). Trên tàu phi tuyến, khuếch đại học được khớp lời giải tham chiếu trong khoảng 1–3 %. Có test.
- ✅ **B-6 không xảy ra:** phần 0.1·rand của δ đủ để khối W_d xác định được.
- ⚠️ **Đặc trưng không được kích thích thì nhận trọng số khổng lồ**: θ_d,v gần hằng trong dữ liệu nhưng nhận trọng số cỡ 10⁶. Lúc triển khai thì bùng nổ. Bài học: dữ liệu phải phủ vùng mà bộ điều khiển sẽ gặp khi triển khai.
- ✅ **Đã thêm giới hạn ‖Π‖ ≤ 5 m/s² cho mọi phương pháp (B-16, Đức chốt).** Gia tốc 300 m/s² của (13) đẩy tầng thấp ra ngoài vùng dữ liệu. 💡 Ràng buộc gia tốc tàu ảo dùng lại được cho CBF.
- ⚠️ **Độ bền theo seed còn yếu.** Dữ liệu tàu thật chỉ khớp với hàm V bậc hai ở mức khoảng 1 % (lực cản và phép quay phi tuyến; nhiễu δ không ảnh hưởng). Sai lệch này đủ làm phép lặp **trôi dần sang một nghiệm Riccati sai dấu**, dù vài vòng đầu vẫn đúng; sai số Bellman *giảm* trong lúc trôi. Giảm chấn không giúp, vì vẫn rơi vào cùng nghiệm. Giảm biên độ kích thích còn làm tệ hơn. Lưới có v_d ≠ 0 tệ hơn lưới chỉ u.
- ✅ **Cách khắc phục được chấp thuận:** kiểm định từng vòng bằng một lần chạy thử không cần mô hình, chọn vòng tốt nhất, chỉ chấp nhận nếu tốt hơn chính sách hành vi, nếu không thì thu thêm lô (tối đa 5). Trên các seed khó: 0, 2, 3 ổn; 4 vẫn hỏng. Điều kiện "xong" là khoảng 80 % trên 10 seed (Đức, 27/11). Xem HANDOFF.md.
- 💡 **Đóng góp của bài nằm ở tầng cao (CBF trên tàu ảo).** Tầng thấp chỉ cần bán kính sai số bám ε bị chặn và đo được. Mốc 6 phải log ε(t). Nếu IRL chưa ổn, làm CBF trên M1 trước (Đức, 27/11).
- ✅ **Mốc 5 xong: Case 1 đạt 10/10 seed** (`results/moc5_irl/case1_seeds_table.md`, log `experiments/moc5/seeds_case1.log`). Tiêu chí đặt trước khi chạy: đủ 40 s không phân kỳ, và ε(t) = max_i ‖p_i − p_d,i‖ ≤ 1 m với t ≥ 5 s. Kết quả ε_max(t ≥ 5) = 0.12–0.60 m (M1: 0.13 m); RMSE bearing 0.114–0.118 (M1: 0.1165). 8/10 seed chấp nhận ở cả hai follower sau 1–3 lô. Seed 4 và 7: SV3 hết 5 lô vẫn không thắng chính sách hành vi (J/J_hv = 2.96 và 1.82), nhưng vòng tốt nhất vẫn ổn định và triển khai được, với ε lớn nhất trong nhóm (0.48 và 0.60 m).
- ✅ **Case 2 cũng đạt 10/10** (`results/moc5_irl/case2_seeds_table.md`): ε_max(t ≥ 5) = 0.11–0.66 m (M1: 0.13 m), RMSE 0.120–0.137 (M1: 0.122). Có 4 seed mà một follower hết 5 lô vẫn chưa được chấp nhận, nhưng vẫn triển khai ổn. Pha học không phụ thuộc case (cùng ψ₀ và cùng lưới), nên trọng số của SV3 và SV4 trùng nhau giữa hai case với cùng seed.
- ⚠️ **Đỉnh lực của IRL lớn hơn M1 nhiều:** max|τ| = 1.3·10⁴ đến 9.7·10⁴, so với khoảng 4·10³ của M1. Đỉnh nằm ở quá độ đầu (khuếch đại cỡ 10⁴, đúng như R = diag(1/τ_nom²) dự đoán). Tổng ∫|τ| chỉ lớn hơn M1 khoảng 7–15 %. Phải báo cáo ở Mốc 6; nếu cần, đây là chỗ để thêm bão hòa lực (chưa làm).
- ⚠️ **Sai số bám xác lập của IRL còn lớn:** |z_υ| t > 30 khoảng 0.1–0.5 m/s, cùng bậc với M1. ε bị chặn nhưng không về 0; đủ cho giai đoạn 2 (chỉ cần ε bị chặn và đo được).
- ✅ **Mốc 3 đã chạy lại với a_max = 5** (`results/moc3_m1/table.md`): Case 1 M1 RMSE 0.1165, xác lập 6.65 s, ε ≈ 0.13 m. 💡 Với k_v = 0.1 của Paper A, khoảng cách nhỏ nhất vẫn tụt còn 0.16 m (Case 1, t = 35.6 s) và 1.41 m (Case 2), dù đã giới hạn gia tốc. Đây là động lực trực tiếp cho CBF.

## Mốc 6: Case 1 và Case 2, M1 so với IRL (làm gọn)

- ✅ Bảng: `docs/moc6_table.md`. Hình: `docs/figures/moc6/`. ε(t) của M1 và 10 seed IRL lưu ở `results/moc6/<case>_eps.npz` (đầu vào cho giai đoạn 2).
- 💡 **IRL không thắng M1 về bearing** (RMSE 0.117 so với 0.116 ở Case 1; 0.122 so với 0.122 ở Case 2), trái với Bảng 1 của Paper A. Nó bám vị trí còn kém hơn: ε_max khoảng 0.2–0.5 m so với 0.13 m. Ưu điểm duy nhất thấy được là z_υ,r xác lập nhỏ hơn. Báo cáo trung thực; điều này không ảnh hưởng đóng góp chính, vốn nằm ở tầng cao.
- ✅ **Đỉnh lực 10⁴–10⁵ N của IRL chỉ nằm ở bước t = 0**: ω_d nhảy bậc nên z_r ≈ 7 rad/s, nhân với khuếch đại lớn. Với t ≥ 0.1 s, max|τ| bằng 1.5–6 lần M1.
- ⚠️ **Thời gian xác lập theo ngưỡng 0.01 không bền** (Case 2 IRL: trung vị 26 s, dù đường cong gần như trùng M1). Báo kèm, nhưng không dùng để kết luận.
- ⚠️ Chưa chạy lại bảng biến thể của IRL (basis_literal, R_identity, init_zero) với quy trình mới. Không bắt buộc cho giai đoạn 2.
- 💡 **Cho CBF:** với các tham số chính, d_min ≈ 9 m (bằng cạnh đội hình), nên kịch bản gốc không có xung đột. Giai đoạn 2 cần kịch bản có vật cản hoặc k_v = 0.1 (d_min = 0.16 m) để CBF có việc làm. Biên an toàn phải cộng thêm ε, khoảng 0.7 m cho IRL hoặc 0.15 m cho M1.

## Mốc 7: CBF giữa các tàu, kịch bản S0 (k_v = 0.1 của Paper A)

Code: `src/safety/cbf.py` (HOCBF bậc 2), `src/safety/qp_filter.py` (QP tập trung, giải bằng quadprog), `scripts/run_moc7.py`. Test: `tests/test_cbf.py`. Bảng: `docs/moc7_table.md`. Thông số: d_min = 2 m, ε = 0.15 m (M1) và 0.9 m (IRL), α₁ = 1, α₂ = 2, giới hạn ‖Π‖ ≤ a_max xấp xỉ bằng đa giác 16 cạnh ngoại tiếp (cho phép vượt a_max tối đa 2 %).

- ✅ **CBF giữ an toàn ở mọi lượt chạy.** Không lọc: khoảng cách thật nhỏ nhất là 0.16 m (M1, Case 1), 1.41 m (M1, Case 2); với IRL, 8/10 seed ở mỗi case vi phạm d_min (thấp nhất 0.03 m). Có lọc: ≥ 4.1 m ở cả 42 lượt có CBF; tàu ảo luôn giữ đúng biên D_ij. **Không có bước nào QP vô nghiệm.**
- ✅ **Khi không có xung đột, CBF gần như không can thiệp:** với k_v danh định, RMSE không đổi (0.1164 so với 0.1165). Bộ lọc chỉ hoạt động khoảng 550 bước ở quá độ đầu của Case 1, và 0 bước ở Case 2.
- 💡 **CBF làm sai số bearing giảm, chứ không tăng:** RMSE 1.43 → 0.41 (M1, Case 1), 0.89 → 0.40 (M1, Case 2). HOCBF hãm vận tốc tiến lại gần nhau, nên đóng vai trò như thêm cản cho luật (13) vốn gần như không có cản khi k_v = 0.1. Khi viết bài cần nói rõ đây là tính chất của S0, không phải ưu điểm chung.
- ⚠️ **CBF đang bảo thủ:** khoảng cách nhỏ nhất đạt được khoảng 4.8 m, trong khi biên chỉ là 2.3 m (M1). Lý do là h = ‖Δp‖² − D² kết hợp α nhỏ thì kích hoạt sớm khi hai tàu lao vào nhau nhanh. Có thể quét α₁, α₂ để giảm bớt (chưa làm).
- ⚠️ **ε phụ thuộc loại tham chiếu, không phải hằng số (rủi ro R1 xảy ra, nhưng không do CBF).** Ở S0, ε thật của IRL lên tới 1.05–1.8 m (vượt 0.9 m ở 1/10 seed Case 1 và 4/10 seed Case 2); M1 Case 2 là 0.155–0.176 m (vượt 0.15 m). **Mức vượt có cả khi không lọc**, nên nguyên nhân là tham chiếu dao động mạnh do k_v = 0.1, không phải CBF; CBF thậm chí làm ε giảm ở cuối lượt chạy. An toàn thật vẫn giữ nhờ biên dư lớn, nhưng *lập luận bảo đảm* (bất đẳng thức tam giác) chỉ đúng khi ε giả định ≥ ε thật. Cần Đức chốt cách xử lý trước Mốc 8.

## 30/11: chỉnh trước khi trình thầy (khởi động mềm ω_d, M1 khi mô hình sai)

- ✅ **Khởi động mềm cho ω_d (B-17, A4):** ω_d = smoothstep(t/1 s)·(14). Đỉnh lực của IRL ở t = 0 giảm từ 5·10⁴ N xuống 6–9·10³ N, cùng bậc với M1. RMSE và góc hướng gần như không đổi. Đã chạy lại Mốc 3, 6, 7 và hình báo cáo. Với k_v = 0.1 (S0), hệ rất nhạy với điều kiện đầu, nên khoảng cách nhỏ nhất khi không lọc đổi từ 0.16 m thành 0.78 m (M1, Case 1) và từ 1.41 m thành 0.72 m (Case 2); với IRL là 0.02–5.8 m, có 6–8/10 seed vi phạm d_min. Có CBF thì vẫn an toàn ở 100 % lượt chạy, và QP không lần nào vô nghiệm. Các số của Mốc 7 ở mục trên là số cũ; số mới: `docs/moc7_table.md`.
- ✅ **Hình log không còn cắt sàn ở 1e-6** (trước đây tạo ra một đoạn phẳng giả).
- 💡 **M1 khi mô hình sai** (`scripts/run_m1_mismatch.py`): khi mô hình đúng, M1 với k × 10 là tốt nhất (ε 0.017 m). Chỉ cần lệch 10 %, M1 (cả k của [L21] lẫn k × 10) đã kém IRL; bù lực cản quá tay (e_D > 0) thì phân kỳ, vì phần bù thừa là một lực cản âm cỡ k_u. IRL không đổi (ε 0.12–0.66 m). Thông điệp cho báo cáo: IRL **bền** với sai số mô hình, chứ không **tốt hơn** M1 khi mô hình đúng.
- 💡 **Vai trò của M1 trong bài mới:** chỉ là tầng thấp phụ (PLAN_phase2, Mốc 10). Tầng thấp chính là IRL; mọi so sánh chính là giữa các phương pháp an toàn ở tầng cao, với cùng một tầng thấp.

## 1/12/2026: prototype Mốc 9, lượt 1 (`scripts/proto_moc9.py`, `results/proto_moc9/`)

**Thiết lập:** Case 1, bám hoàn hảo (tàu ảo = tàu thật), kênh thẳng theo v_c.
- Nửa bề rộng 22.3 m → 5.38 m; nửa bề ngang của đội hình danh định là 6.36 m, nên đội hình danh định không lọt.
- Vát cosin dài 40 m, đoạn hẹp dài 30 m.
- QP vô hướng chọn β: ràng buộc bờ HOCBF bậc 1 cho mọi điểm đích, D = 1.0 m (leader) và 1.9 m (follower, có ε = 0.9); s ≥ 0.35 s_nom; |β| ≤ 0.6.
- Follower chỉ có CBF tàu–tàu (CBFFilter), chưa có CBF bờ.

**Kết quả:**

| Cách chọn β | Clearance nhỏ nhất | Kích thước s | QP leader vô nghiệm | Khoảng cách cặp nhỏ nhất | RMSE bearing (t > 10 s) |
|---|---|---|---|---|---|
| β = 0 | −0.98 m (chạm bờ) | giữ 6.36 | — | — | — |
| Lịch (63) của Paper A | −13.6 m | giãn lên 19 | — | — | — |
| QP | 1.90 m với mọi tàu (đúng bằng D) | co 6.36 → 3.29, giãn lại 6.34 | 0 / 401 | 4.44 m | 0.0026 |

**Quét độ dài đoạn vát L và β_max** (số bước QP leader vô nghiệm, trên 401 bước):

| L (m) | β_max = 0.3 | β_max = 0.6 |
|---|---|---|
| 15 | 21 | 18 |
| 25 | 17 | 10 |
| 40 | 11 | 0 |
| 60 | 0 | 0 |

Khi vô nghiệm, chọn β = cận dưới (co nhanh nhất). Clearance vẫn dương, trừ L = 15: còn 0.44 m với leader và 0.6 m với follower, đã ăn vào biên D.

Đây là bằng chứng số cho giả thiết B3 của Định lý 2: bờ áp vào nhanh hơn khả năng co thì mất khả thi.

**Chỗ cần ghi nhớ:**
- Follower chạm bờ ở t = 1.7–2.8 s trong bản đầu là do quá độ bearing ban đầu (follower xuất phát lệch đích), cộng kênh đặt quá sát. Đây là dạng U5, đã tránh bằng cách nới kênh đầu.
- Trong đoạn hẹp, follower bám đích tốt (sai số bearing khoảng 0.003), nên chưa cần CBF bờ riêng cho follower trong kịch bản này. Kết luận này chưa đúng khi có tầng thấp thật.

**Lượt sau:**
1. CBF bờ cho follower trong CBFFilter.
2. Kịch bản S2 (vật cản trên trục), cùng phát hiện và thoát deadlock.
3. Cắm tầng thấp IRL hoặc M1 vào, với ε đã hiệu chuẩn.

## 1/12/2026: prototype Mốc 9, lượt 2 (CBF bờ cho follower)

**Code:**
- `src/safety/environment.py`: `StraightChannel`, kênh thẳng có vát cosin. Có `first_order` (cho QP của leader) và `hocbf_rows` (HOCBF bậc 2 với bờ, (**): g·Π ≥ −w''(u·v)² − (a1 + a2)ḣ − a1a2 h).
- `CBFFilter`: thêm tham số `d_safe` và các hàng ràng buộc bờ lấy từ `env.banks`. Biên là d_safe + ε_i.
- Test mới trong `tests/test_cbf.py`: follower bị lệnh danh định đẩy thẳng vào bờ đang hẹp lại vẫn giữ clearance ≥ biên. Tổng 50 test qua.

**S1** (kênh như lượt 1, đoạn vát 40 m, β_max = 0.6):

| Cách | Clearance nhỏ nhất | Kích thước s | RMSE bearing | Số bước QP follower |
|---|---|---|---|---|
| β = 0 + CBF bờ cho follower | leader **−0.98 m** (leader là điểm động học, không được lọc); follower 1.89 m | giữ 6.36 | **0.061** (đội hình méo) | 1156 |
| QP β + CBF bờ | 1.90 m với mọi tàu | 6.36 → 3.29 → 6.34 | **0.0055** | 992 |

Nhận xét: chỉ lọc CBF ở follower thì không đủ. Nó chỉ dồn méo vào hình dạng đội hình, và tàu dẫn vẫn chạm bờ. Đây là luận cứ cho Đ1.

**S1-hẹp-đầu** (nửa bề rộng ban đầu 18.26 m; follower 3 bắt đầu cách bờ 2.71 m, lớn hơn D = 1.9 m nên A2 được thỏa):

| Cách | Clearance nhỏ nhất của follower |
|---|---|
| QP β, không CBF bờ | 1.32 m (thủng biên D lúc t ≈ 2.3 s, trong quá độ bearing, U5) |
| QP β + CBF bờ | **1.90 m** |

Nghĩa là QP của leader chỉ lo đội hình *đích*. CBF bờ ở follower lo phần tàu ảo lệch khỏi đích. Hai lớp cần nhau.

Không có bước nào vô nghiệm, ở cả hai QP và trong mọi cấu hình trên.

**Chưa làm:**
- Bản baseline "chỉ CBF, cả leader cũng được lọc" (để thấy kẹt hoặc méo).
- S2 (vật cản trên trục) và thoát deadlock: lượt 3.
- Tầng thấp thật: lượt 4.

## 1/12/2026: prototype Mốc 9, lượt 3 (S2: vật cản trên đường đi của một tàu; deadlock)

**Code:**
- `CircleObstacle` trong `src/safety/environment.py`. Bộ lọc follower nhận `env.obstacles`.
- `scripts/proto_moc9_s2.py`: QP của leader có 2 biến (β, κ), với κ ∈ [0, 1] là hệ số tốc độ tiến.
  - (β, κ) = (0, 0) luôn khả thi khi đang ở trong tập an toàn, nên **QP của leader không bao giờ vô nghiệm**; deadlock lộ ra dưới dạng κ → 0.
- **Thoát deadlock:**
  - phát hiện: κ < 0.2 liên tục 1 s;
  - thoát: co chủ động với β_nom = −0.15, tối đa 4 s, dừng sớm khi κ > 0.9;
  - hai lần kích hoạt cách nhau ít nhất 3 s.
- **Baseline "percbf":** kích thước cố định; mỗi leader lọc vận tốc riêng bằng CBF bậc 1; follower lọc HOCBF. Chạy với tham số mặc định, không chỉnh.

**S2** (vật cản R = 2 m trên đường đi của leader 2, ở mép đội hình):

| Cách | Tâm qua vật cản +20 m | Kích thước s | Góc leader lệch tối đa | Clearance |
|---|---|---|---|---|
| percbf | 31.5 s; leader 2 kẹt sau vật cản khoảng 17 s | 6.36 → **69**, không hồi lại | **43°** | ≥ D |
| Của ta | **19.6 s** | co 3.25, giãn lại 6.36 | 0° | ≥ D |

Ghi chú:
- Đội hình của percbf bị phá vĩnh viễn: leader 1 đi tiếp, đội hình đích bị kéo giãn theo.
- Ở của ta: κ xuống 0.08 trong khoảng 11–15 s; cơ chế thoát kích hoạt 1 lần nhưng không cần thiết (bản không có cơ chế thoát cũng qua).
- Ở S2, RMSE bearing **không phản ánh** được độ méo: 0.005 (percbf) so với 0.02 (của ta). Lý do là đội hình đích luôn được dựng lại từ hai leader, mà cặp leader không phải một cạnh bearing.
- Trong bài phải dùng thêm chỉ số hình dạng: kích thước, góc của cặp leader, và thời gian qua vật cản.

**S2b** (vật cản trên đường đi của follower 3), báo trung thực:

| Cách | Kết quả |
|---|---|
| percbf | qua lúc 18.9 s; follower tự trượt vòng qua vì lệnh bearing có thành phần ngang; RMSE 0.118 |
| Của ta, không có cơ chế thoát | **kẹt** (κ = 0, đứng yên trước vật cản; đây là deadlock đối xứng đúng nghĩa, vì đích của follower 3 lao thẳng vào tâm vật cản, nên g·r = 0 và β vô dụng) |
| Của ta, có cơ chế thoát | qua lúc 21.7 s; s nhỏ nhất 2.44; RMSE 0.131 (max 0.49): **không tốt hơn percbf** |

Kết luận cho bài:
1. Dùng S1 (kênh thắt) và S2 (vật cản chặn leader) làm kịch bản chính.
2. S2b cho thấy cơ chế thoát bằng co là cần (không có nó thì kẹt), nhưng cái giá là quá độ bearing lớn. Nếu muốn đưa vào bài, phải làm mượt (co chậm hơn, hoặc chỉ co tới khi g·r ≠ 0).
3. Chỉ số hình dạng phải thay cho RMSE bearing khi so với các phương pháp lọc từng tàu.

**Lượt 4:** cắm tầng thấp IRL hoặc M1 vào S1 và S2, với ε đã hiệu chuẩn; kiểm (c) ε thật ≤ ε giả định.

## 1/12/2026: prototype Mốc 9, lượt 4 (tàu thật, tầng thấp M1 và IRL seed 6)

**Code:**
- `src/high_level/safe_scaling.py`: `SafeScalingQP` (của ta), `PerLeaderCBF`, `FixedScale`.
- `run_closed_loop(..., leader_law=...)`: luật leader gọi mỗi bước và giữ hằng trong bước; gia tốc leader đưa vào bộ lọc follower lấy bằng sai phân.
- `scripts/run_moc9_closed.py`: 8 lượt chạy song song, khoảng 45 s. Kết quả ở `results/moc9/` (table.md, metrics.json, moc9_S1.png, moc9_S2.png).
- `CBFFilter._solve_slack`: thử lại với ρ nhỏ hơn khi quadprog báo vô nghiệm sai do thang đo; nếu vẫn lỗi thì trả lệnh danh định đã bão hòa và đếm `slack_failed`.

**Kết quả** (biên D = 1 m + ε giả định; ε giả định = 0.15 m với M1, 0.9 m với IRL):

| | S1 fixed | S1 của ta | S2 percbf | S2 của ta |
|---|---|---|---|---|
| bờ/vật cản min, tàu thật | **−0.98** (leader chạm bờ) | 1.15 (M1) / 1.90 (IRL) | 1.00 | 1.12 |
| giữa tàu min | 6.1–6.6 | 4.6–5.5 | 8.7 | 4.6 |
| kích thước s | 6.36 | co 4.00 (M1) / 3.30 (IRL), giãn lại 6.35 | **6.36 → 62** (đội hình vỡ) | co 3.24, giãn lại 6.36 |
| qua vật cản | — | — | 29.9 s | **19.4 s** |
| góc leader lệch max | — | — | **43°** | 0° |
| ε thật | 0.13 (M1), 0.30 (IRL) | như fixed | như fixed | như fixed |

Kiểm (c) đạt ở mọi lượt: ε thật luôn nhỏ hơn ε giả định.

Ghi chú:
- **M1 có ε nhỏ nên co ít hơn** (4.00 so với 3.30). Đây là minh họa cho vai trò (ii) của M1 trong PLAN Mốc 10: biên ε quyết định mức bảo thủ.
- **Còn mở:** ở S2 của ta, QP của follower vô nghiệm 90–91 bước trên 40001 (phải dùng slack), dù an toàn thật vẫn giữ. Cần xem cặp ràng buộc nào xung đột: có thể là CBF vật cản và CBF với leader 2 khi leader 2 lách sát vật cản. Đây là chỗ U3 (khả thi của follower).
- ε giả định 0.9 m của IRL bảo thủ so với ε thật 0.30 m ở các kịch bản này. Có thể hiệu chuẩn lại theo kịch bản (phương án 1 của Mốc 8) để giảm mức co.

Hình: bản đồ trong hệ trục kênh, có ảnh chụp đội hình mỗi 3 s; chấm đỏ là tàu thật vi phạm; 4 đồ thị thời gian ở hàng dưới.

## 1/12/2026: Mốc 9, lượt 5 (xử lý 90 bước QP follower vô nghiệm ở S2)

**Nguyên nhân** (gắn nhãn cho từng ràng buộc của `CBFFilter`, rồi chẩn đoán):
- Các ràng buộc xung đột là **leader–follower** (2–3, 1–4, 2–4), không phải vật cản. Tại thời điểm đó các cặp còn cách nhau xa (h = 75–155).
- Trong khoảng t = 13.2–13.3 s, QP của leader cho (β, κ) gần như bang-bang. Vận tốc leader vì vậy đổi gần tức thời, và gia tốc leader (sai phân) lên tới 25–35 m/s².
- Gia tốc này nằm ở vế phải của HOCBF leader–follower. Follower bị chặn ‖Π‖ ≤ 5 nên không theo kịp.

**Sửa:**
1. **Giới hạn tốc độ đổi trong QP của leader:** |β̇| ≤ 0.2/s², |κ̇| ≤ 0.5/s.
   - Với hai giới hạn này, ‖a_l‖ ≤ ‖v_c‖|κ̇| + ‖r‖|β̇| + |β|‖ṙ‖, khoảng ≤ 4.5 m/s².
   - Nếu giới hạn xung đột với ràng buộc an toàn, giới hạn bị bỏ một bước và bước đó được đếm.
   - Về lý thuyết, đây là "chặn độ giật" mà U1 cần: tham chiếu có gia tốc và độ giật bị chặn, nên ε của tầng thấp bị chặn.
2. **α của QP leader: 1 → 0.4.** Với α = 1, leader để tới sát vật cản mới đòi phanh khoảng ‖v_c‖·α = 5.7 m/s², vượt khả năng của κ̇ ≤ 0.5/s (2.8 m/s²), nên giới hạn tốc độ đổi bị bỏ 848 bước và gia tốc vọt tới 215 m/s². Với α = 0.4 thì leader phanh sớm hơn.

**Kết quả sau sửa** (8 lượt):
- QP follower vô nghiệm: **0** ở mọi lượt (trước đó 90–91).
- Gia tốc leader max: của ta **3.2–3.4 m/s²**; baseline CBF từng tàu 10.7 m/s².
- Kiểm (a) và (c) đạt ở mọi lượt của ta.

| | Bờ/vật cản min | Giữa tàu min | s nhỏ nhất | Qua vật cản |
|---|---|---|---|---|
| S1 của ta | 1.42 m (M1) / 2.04 m (IRL) | 3.3–3.5 m | 2.36–2.51 | — |
| S2 của ta | 2.08 m | 3.2 m | 2.26 | 20.75 s (percbf vẫn là 29.85 s) |

Cái giá: đội hình co sâu hơn (trước khoảng 3.3) và đi qua chậm hơn khoảng 1 s. Giới hạn tốc độ đổi vẫn bị bỏ ở 98 bước (S1, IRL) và 575 bước (S2), nhưng gia tốc leader vẫn nhỏ. Có thể đó là lúc s chạm cận s_min; chưa kiểm.

**Hệ quả cho bài:**
- Lớp leader phải có chặn tốc độ đổi, nếu không thì khả thi của follower (A1) hỏng, kể cả khi các tàu còn cách xa nhau.
- Đây là một điều kiện ghép giữa hai lớp. Nên ghi vào Định lý 1 (A1) và Định lý 2: giới hạn tốc độ đổi, cùng điều kiện α_leader·‖v_c‖ ≤ κ̇_max‖v_c‖.

## 1/12/2026: Mốc 9, lượt 6 (hiệu chuẩn ε theo kịch bản; cân bằng giả thiết)

**Lần 1, đúng phương án 1** (ε_cal = 1.1 · sup ε trên toàn lượt chạy, 10 seed IRL): **âm tính**.
- sup ε = 0.739 m (seed 4), nên ε_cal = 0.81, gần bằng 0.9; mức co không đổi.
- Hai lý do:
  1. ε lớn nhất rơi vào **quá độ ban đầu**: t = 2.75 s (seed 4), 4.0 s (seed 7). Sau 8 s chỉ còn ≤ 0.45.
  2. Với α_leader = 0.4, mức co chạm sàn s_min. Vậy độ co do α quyết định, không do ε.

**Quét (β̇_max, κ̇_max, α_leader)**, chỉ S1/S2, IRL seed 6:
- β̇_max không ảnh hưởng độ co. β̇_max ≥ 0.4 thì không còn bước nào phải bỏ giới hạn ở S1.
- Giới hạn bị bỏ đúng khi α > κ̇_max: (0.6, 0.5) bỏ 259 bước; (1.0, 0.5) bỏ 693; còn α ≤ κ̇_max thì 0.
  Điều kiện ghép **α_leader ≤ κ̇_max** vì vậy được xác nhận bằng số. Lý do: CBF bậc 1 để leader tới h ≈ ‖v_c‖/α rồi đòi giảm tốc α‖v_c‖, trong khi κ chỉ cho κ̇_max‖v_c‖.
- **Chốt mặc định:** α = 1, κ̇_max = 1, β̇_max = 0.4.

**Hạ A3** (theo hướng của thầy: cân bằng giả thiết và chứng minh):
- A3 chỉ đòi ‖p − p_d‖ ≤ ε với t ≥ T₀ = 8 s.
- Thêm A0: trong [0, T₀], đội ở xa bờ và vật cản. Giả thiết này được thỏa: clearance ≥ 5.3 m (S1), 17.7 m (S2).
- ε_cal (10 seed): IRL 0.485 (S1), 0.50 (S2); M1 0.144.
- Kiểm (c') (với t ≥ T₀) và (a) đạt ở mọi seed: `results/moc9/calib.md`.

**Kết quả chính sau hiệu chuẩn** (8 lượt; `results/moc9/table.md`, hình `moc9_S1.png`, `moc9_S2.png`):
- **S1, của ta:** bờ ≥ 1.15 m (M1) / 1.49 m (IRL); s nhỏ nhất 4.01 / 3.69; đội hình co ít hơn trước (3.30).
- **S2, của ta:** vật cản ≥ 1.09 m; s nhỏ nhất 2.98; qua lúc **19.95 s** (percbf: 29.85 s; đội hình của percbf vỡ, s → 62, góc leader lệch 43°).
- Mọi lượt: QP follower 0 bước vô nghiệm, 0 bước bỏ giới hạn tốc độ đổi.
- Gia tốc leader max: của ta 3.3 (S1) và 7.5 m/s² (S2); percbf 10.7.
- **Chưa giải thích:** ở S2, gia tốc leader 7.5 lớn hơn a_max = 5 của follower, nhưng follower vẫn khả thi. Một chặn chặt cho A4 chưa được chứng minh.

**Đã sửa trong `docs/contribution_statement.md`, Định lý 1:** A3 bản đã hạ, cùng A0 và A4 (giới hạn tốc độ đổi, α ≤ κ̇_max).
**Còn mở:** an toàn tàu–tàu trong [0, T₀] với A3 đã hạ, hiện cần ε toàn thời gian cho cặp tàu.

## 1/12/2026: Mốc 9, lượt 7 (Case 2: 6 tàu, 2 leader)

**Cách chạy:** `MOC9_CASE=case2 .venv/bin/python scripts/run_moc9_closed.py [--calib]` → `results/moc9_case2/`. Seed IRL đại diện là 5. Kịch bản dựng như Case 1, theo hình học đội hình của Case 2.

**Hiệu chuẩn** (A3 đã hạ, T₀ = 8 s, 10 seed): ε_cal của IRL là 0.489 (S1) và 0.50 (S2); của M1 là 0.144. Kiểm (c') và (a) đạt ở mọi seed. A0 thỏa: clearance trong [0, T₀] ≥ 3.7 m.

**Kết quả** (seed đại diện, M1 và IRL):

| | Bờ/vật cản min | Kích thước s | Qua vật cản | Ghi chú |
|---|---|---|---|---|
| S1 fixed | **−2.57 m** (leader chạm bờ) | giữ 8.62 | — | |
| S1 của ta | 1.15 (M1) / 1.39 (IRL) | co 4.88 (M1) / 4.64 (IRL), giãn lại 8.59 | — | |
| S2 percbf | 1.00 | 8.62 → **76** (đội hình vỡ) | 34–38 s | góc leader lệch 43°; với IRL, ε sau T₀ lên **1.98 m**, vượt ε giả định 0.5 m: (c') trượt |
| S2 của ta | 2.08 | co 4.65, giãn lại 8.61 | **17.3 s** | |

Mọi lượt: QP follower 0 bước vô nghiệm, 0 bước bỏ giới hạn tốc độ đổi. Gia tốc leader max: của ta 3.9–4.1 m/s² (S1), 8.3 m/s² (S2).

**Kết luận:**
- Thiết kế đứng được khi lên 6 tàu mà không cần chỉnh gì.
- Thêm một luận cứ: khi đội hình vỡ (percbf), tầng thấp IRL bám kém hẳn. Đây là vòng U1 theo chiều xấu: tham chiếu méo làm ε lớn, nên giả thiết A3 sụp.

Bảng `table.md` của cả hai case giờ kiểm (c') (t ≥ T₀) và in ε toàn thời gian kèm ε sau T₀.

## 1/12/2026: chuẩn bị báo cáo thầy (lượt 8)

**Code:** biên bờ của follower thành d_safe + L_w ε (L_w = √(1 + w'²)max = 1.20 / 1.235), theo thm:safety. Đã chạy lại Mốc 9 cho Case 1 và Case 2 cùng hai script kiểm. Kết quả gần như không đổi, mọi kiểm vẫn đạt.

**Tài liệu:**
- **Zha24** (TASE 2024) đọc toàn văn: kích thước do kích thích kiểu trường thế quyết định; HOCBF chỉ ràng buộc biến tỉ lệ (κ ≥ κ_min và chặn biên độ); không có định lý an toàn với vật cản; phân tán.
- **Lu20** (TNNLS, [3] của Paper A): kích thước khi qua luồng hẹp được lập trình trước; không có CBF.
- **Jang26** (arXiv 2611.17859, 13/11/2026, đọc bản HTML): **đã có ý kích thước là biến quyết định của QP an toàn**, với CBF cứng cho từng tác tử, qua lối hẹp. Khác ta: swarm bậc 1, không giữ hình dạng, không có định lý khả thi, không có tầng thấp. → Đ1 phải định vị lại; đã sửa `docs/contribution_statement.md`. Cần PDF của Jang26 và của [15] trong Jang26 (Xu, Xiao, Ceron, RA-L 2026).

**Jang26, đọc PDF toàn văn (1/12):** bản HTML không bỏ sót điều gì quan trọng. Thêm ba điểm:
- Cấu trúc gần ta: µ̇ = −Mg, ρ̇ affine theo s0, hàng tường affine theo (s0, g).
- Ở (s0, g) = 0 tập thể vẫn chuyển động (F_i), nên không có điểm khả thi hiển nhiên. Bài không có định lý khả thi, chỉ có lập luận tĩnh về bề rộng (Mệnh đề 3).
- Họ có hàng gắn kết r_cap(x) lấy từ hình học để co trước khi tới chỗ hẹp. Ta có thể mượn ý này, có trích.

Kết luận: định vị Đ1 giữ nguyên. Điểm khác mạnh nhất là Định lý 1 (khả thi).
