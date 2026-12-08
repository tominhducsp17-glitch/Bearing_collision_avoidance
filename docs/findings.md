# Những điểm cần biết

Sổ theo dõi các phát hiện quan trọng, cập nhật sau mỗi mốc. Mỗi mục ghi: phát hiện là gì, tại sao quan trọng, và đã xử lý thế nào (kèm số mục trong `docs/phase1_replication/assumptions.md`).

Chi tiết số liệu: `docs/phase1_replication/replication_report.md`. Bằng chứng từ tài liệu: `docs/archive/reports/Thông lệ IRL và bearing formation.md`.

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
- ✅ **Mốc 5 xong: Case 1 đạt 10/10 seed** (`results/moc5_irl/case1_seeds_table.md`, log `docs/archive/experiments/moc5/seeds_case1.log`). Tiêu chí đặt trước khi chạy: đủ 40 s không phân kỳ, và ε(t) = max_i ‖p_i − p_d,i‖ ≤ 1 m với t ≥ 5 s. Kết quả ε_max(t ≥ 5) = 0.12–0.60 m (M1: 0.13 m); RMSE bearing 0.114–0.118 (M1: 0.1165). 8/10 seed chấp nhận ở cả hai follower sau 1–3 lô. Seed 4 và 7: SV3 hết 5 lô vẫn không thắng chính sách hành vi (J/J_hv = 2.96 và 1.82), nhưng vòng tốt nhất vẫn ổn định và triển khai được, với ε lớn nhất trong nhóm (0.48 và 0.60 m).
- ✅ **Case 2 cũng đạt 10/10** (`results/moc5_irl/case2_seeds_table.md`): ε_max(t ≥ 5) = 0.11–0.66 m (M1: 0.13 m), RMSE 0.120–0.137 (M1: 0.122). Có 4 seed mà một follower hết 5 lô vẫn chưa được chấp nhận, nhưng vẫn triển khai ổn. Pha học không phụ thuộc case (cùng ψ₀ và cùng lưới), nên trọng số của SV3 và SV4 trùng nhau giữa hai case với cùng seed.
- ⚠️ **Đỉnh lực của IRL lớn hơn M1 nhiều:** max|τ| = 1.3·10⁴ đến 9.7·10⁴, so với khoảng 4·10³ của M1. Đỉnh nằm ở quá độ đầu (khuếch đại cỡ 10⁴, đúng như R = diag(1/τ_nom²) dự đoán). Tổng ∫|τ| chỉ lớn hơn M1 khoảng 7–15 %. Phải báo cáo ở Mốc 6; nếu cần, đây là chỗ để thêm bão hòa lực (chưa làm).
- ⚠️ **Sai số bám xác lập của IRL còn lớn:** |z_υ| t > 30 khoảng 0.1–0.5 m/s, cùng bậc với M1. ε bị chặn nhưng không về 0; đủ cho giai đoạn 2 (chỉ cần ε bị chặn và đo được).
- ✅ **Mốc 3 đã chạy lại với a_max = 5** (`results/moc3_m1/table.md`): Case 1 M1 RMSE 0.1165, xác lập 6.65 s, ε ≈ 0.13 m. 💡 Với k_v = 0.1 của Paper A, khoảng cách nhỏ nhất vẫn tụt còn 0.16 m (Case 1, t = 35.6 s) và 1.41 m (Case 2), dù đã giới hạn gia tốc. Đây là động lực trực tiếp cho CBF.

## Mốc 6: Case 1 và Case 2, M1 so với IRL (làm gọn)

- ✅ Bảng: `docs/phase1_replication/moc6_table.md`. Hình: `docs/figures/moc6/`. ε(t) của M1 và 10 seed IRL lưu ở `results/moc6/<case>_eps.npz` (đầu vào cho giai đoạn 2).
- 💡 **IRL không thắng M1 về bearing** (RMSE 0.117 so với 0.116 ở Case 1; 0.122 so với 0.122 ở Case 2), trái với Bảng 1 của Paper A. Nó bám vị trí còn kém hơn: ε_max khoảng 0.2–0.5 m so với 0.13 m. Ưu điểm duy nhất thấy được là z_υ,r xác lập nhỏ hơn. Báo cáo trung thực; điều này không ảnh hưởng đóng góp chính, vốn nằm ở tầng cao.
- ✅ **Đỉnh lực 10⁴–10⁵ N của IRL chỉ nằm ở bước t = 0**: ω_d nhảy bậc nên z_r ≈ 7 rad/s, nhân với khuếch đại lớn. Với t ≥ 0.1 s, max|τ| bằng 1.5–6 lần M1.
- ⚠️ **Thời gian xác lập theo ngưỡng 0.01 không bền** (Case 2 IRL: trung vị 26 s, dù đường cong gần như trùng M1). Báo kèm, nhưng không dùng để kết luận.
- ⚠️ Chưa chạy lại bảng biến thể của IRL (basis_literal, R_identity, init_zero) với quy trình mới. Không bắt buộc cho giai đoạn 2.
- 💡 **Cho CBF:** với các tham số chính, d_min ≈ 9 m (bằng cạnh đội hình), nên kịch bản gốc không có xung đột. Giai đoạn 2 cần kịch bản có vật cản hoặc k_v = 0.1 (d_min = 0.16 m) để CBF có việc làm. Biên an toàn phải cộng thêm ε, khoảng 0.7 m cho IRL hoặc 0.15 m cho M1.

## Mốc 7: CBF giữa các tàu, kịch bản S0 (k_v = 0.1 của Paper A)

Code: `src/safety/cbf.py` (HOCBF bậc 2), `src/safety/qp_filter.py` (QP tập trung, giải bằng quadprog), `scripts/run_moc7.py`. Test: `tests/test_cbf.py`. Bảng: `docs/phase1_replication/moc7_table.md`. Thông số: d_min = 2 m, ε = 0.15 m (M1) và 0.9 m (IRL), α₁ = 1, α₂ = 2, giới hạn ‖Π‖ ≤ a_max xấp xỉ bằng đa giác 16 cạnh ngoại tiếp (cho phép vượt a_max tối đa 2 %).

- ✅ **CBF giữ an toàn ở mọi lượt chạy.** Không lọc: khoảng cách thật nhỏ nhất là 0.16 m (M1, Case 1), 1.41 m (M1, Case 2); với IRL, 8/10 seed ở mỗi case vi phạm d_min (thấp nhất 0.03 m). Có lọc: ≥ 4.1 m ở cả 42 lượt có CBF; tàu ảo luôn giữ đúng biên D_ij. **Không có bước nào QP vô nghiệm.**
- ✅ **Khi không có xung đột, CBF gần như không can thiệp:** với k_v danh định, RMSE không đổi (0.1164 so với 0.1165). Bộ lọc chỉ hoạt động khoảng 550 bước ở quá độ đầu của Case 1, và 0 bước ở Case 2.
- 💡 **CBF làm sai số bearing giảm, chứ không tăng:** RMSE 1.43 → 0.41 (M1, Case 1), 0.89 → 0.40 (M1, Case 2). HOCBF hãm vận tốc tiến lại gần nhau, nên đóng vai trò như thêm cản cho luật (13) vốn gần như không có cản khi k_v = 0.1. Khi viết bài cần nói rõ đây là tính chất của S0, không phải ưu điểm chung.
- ⚠️ **CBF đang bảo thủ:** khoảng cách nhỏ nhất đạt được khoảng 4.8 m, trong khi biên chỉ là 2.3 m (M1). Lý do là h = ‖Δp‖² − D² kết hợp α nhỏ thì kích hoạt sớm khi hai tàu lao vào nhau nhanh. Có thể quét α₁, α₂ để giảm bớt (chưa làm).
- ⚠️ **ε phụ thuộc loại tham chiếu, không phải hằng số (rủi ro R1 xảy ra, nhưng không do CBF).** Ở S0, ε thật của IRL lên tới 1.05–1.8 m (vượt 0.9 m ở 1/10 seed Case 1 và 4/10 seed Case 2); M1 Case 2 là 0.155–0.176 m (vượt 0.15 m). **Mức vượt có cả khi không lọc**, nên nguyên nhân là tham chiếu dao động mạnh do k_v = 0.1, không phải CBF; CBF thậm chí làm ε giảm ở cuối lượt chạy. An toàn thật vẫn giữ nhờ biên dư lớn, nhưng *lập luận bảo đảm* (bất đẳng thức tam giác) chỉ đúng khi ε giả định ≥ ε thật. Cần Đức chốt cách xử lý trước Mốc 8.

## 30/11: chỉnh trước khi trình thầy (khởi động mềm ω_d, M1 khi mô hình sai)

- ✅ **Khởi động mềm cho ω_d (B-17, A4):** ω_d = smoothstep(t/1 s)·(14). Đỉnh lực của IRL ở t = 0 giảm từ 5·10⁴ N xuống 6–9·10³ N, cùng bậc với M1. RMSE và góc hướng gần như không đổi. Đã chạy lại Mốc 3, 6, 7 và hình báo cáo. Với k_v = 0.1 (S0), hệ rất nhạy với điều kiện đầu, nên khoảng cách nhỏ nhất khi không lọc đổi từ 0.16 m thành 0.78 m (M1, Case 1) và từ 1.41 m thành 0.72 m (Case 2); với IRL là 0.02–5.8 m, có 6–8/10 seed vi phạm d_min. Có CBF thì vẫn an toàn ở 100 % lượt chạy, và QP không lần nào vô nghiệm. Các số của Mốc 7 ở mục trên là số cũ; số mới: `docs/phase1_replication/moc7_table.md`.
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

## 3/12/2026: tuần 3–10/12, bước 1 (khảo sát) và bước 2 (quy tắc chốt, ghi TRƯỚC khi chạy)

### Bước 1: tóm tắt khảo sát (chi tiết: `docs/literature/survey_2026-12-03.md`)

- Đã đọc toàn văn 5 PDF đang chờ: Zhao18 (TAC, affine), Su22 (ICRA, choke-point), Liu24 (arXiv 2310.00238, khả thi HOCBF), Xiao22 (TAC, HOCBF), Xu26 (RA-L, swarmalator). Quét web cho (a) và (b); các bài MDPI/Wiley bị chặn, ghi là chưa đọc.
- Không bài nào đã đọc sinh quỹ đạo leader trực tuyến bằng QP an toàn có định lý khả thi cho đội hình giữ hình dạng. Zhao18 nêu đúng việc này là chuyện để ngỏ (quỹ đạo leader của họ sinh trước). Tổ hợp "H∞ học được + đội hình + CBF với bờ/vật cản" vẫn chưa thấy ai làm.
- A1 không suy ra được từ Xiao22 (Định lý 5, Hệ quả 1) hay Liu24: cả hai chỉ xử lý **một** HOCBF cộng chặn đầu vào; Liu24 tự nêu xung đột nhiều ràng buộc là việc để sau.

### Ba điều tự kiểm, khác với điều ghi trong HANDOFF

1. **"Bearing có độ trễ" không phải là bản chất của bearing.** (13) của Paper A đúng là luật (7) của Zhao–Zelazo (TCNS 2017): không có tiếp dẫn gia tốc láng giềng, và định lý gốc chỉ cho vận tốc leader hằng. Luật (10) của cùng bài thêm số hạng −v̇_j:
   Π_i = −K_i⁻¹ Σ_j P_g*ij [k_p(p_i − p_j) + k_v(ṗ_i − ṗ_j) − p̈_j],  K_i = Σ_j P_g*ij.
   Tự kiểm lại: (Bp)_f = B_ff e với e = p_f − p*_f, và Σ_j P_ij p̈_j = K_i p̈_i − (Bp̈)_i. Từ đó B_ff(ë + k_v ė + k_p e) = 0, mà B_ff khả nghịch nên **ë = −k_p e − k_v ė**. Đây đúng là phương trình sai số của VS trong kế hoạch. Vậy biến số quyết định là "follower có bám đích chính xác không", chứ không phải "bearing hay VS".
2. **"Cùng k_p, k_v" chưa có nghĩa là cùng băng thông.** Với (13), sai số thỏa ë = −k_p B_ff e − k_v B_ff ė − p̈*_f. Mode chậm nhất có hệ số k_p λ_min(B_ff), với λ_min(B_ff) = **0.145** (Case 1) và **0.039** (Case 2). Độ trễ tĩnh khi đích có gia tốc 1 m/s² là ≤ 1/(k_p λ_min) = 0.23 m (Case 1) và 0.85 m (Case 2). VS dùng k_p vô hướng nên nhanh hơn nhiều với cùng con số k_p. Còn luật (10) Zhao–Zelazo chuẩn hóa bằng K_i⁻¹ nên có cùng băng thông với VS.
3. **(13) trong code dùng vị trí tàu thật** (đúng Paper A; `high_level_uses="actual"`), còn VS trong kế hoạch dùng p_d (tàu ảo). Hai khác biệt chồng lên nhau, nên phải có nhánh chẩn đoán để tách.

Thêm hai điều kiểm bằng số (cấu hình hiện tại, `config/case*.yaml`):
- Với leader nhất quán (luật leader của ta giữ p_ℓ = c + λ r_ℓ), đích bearing và đích VS **trùng nhau**: T_bearing p_ℓ = T_VS p_ℓ. Vậy QP leader và Định lý 1 áp nguyên văn cho cả hai.
- Chặn ‖p̈*_i‖ ≤ κ̇_max‖v_c‖ + β̇_max r_max + β_max² r_max: 10.49 (Case 1), 13.3 (Case 2) với (1, 0.4, 0.6). Số hạng β_max² r_max đóng góp 2.3 / 3.6 m/s², nên muốn ≤ a_max = 5 thì phải hạ cả β_max chứ không chỉ κ̇_max. Ví dụ (κ̇, β̇, β_max) = (0.4, 0.1, 0.6) cho 5.19 / 6.89, vẫn chưa đạt.

### Bước 2: quy tắc chốt (ghi trước khi chạy; không sửa sau khi có số)

**Các nhánh.** Cả bốn nhánh đều dùng chung: k_p, k_v theo config của case; bão hòa ‖Π_nom‖ ≤ a_max = 5; `SafeScalingQP` mặc định (α = 1, κ̇_max = 1, β̇_max = 0.4, β_max = 0.6); `CBFFilter` mặc định; luật hướng (14); tầng thấp IRL seed đại diện (Case 1: 6, Case 2: 5) và M1; ε_cal theo `results/moc9*/calib.json`; T0 = 8 s.

| Mã | Luật tàu ảo follower | Phản hồi | Vai trò |
|---|---|---|---|
| **B13** | (13) của Paper A | tàu thật | nhánh "bearing" của quy tắc |
| **VS** | Π = p̈* − k_p(p_d − p*) − k_v(ṗ_d − ṗ*), với p̈* = T p̈_ℓ (cùng p̈_ℓ đưa vào bộ lọc follower) | tàu ảo | nhánh "VS" của quy tắc |
| B13v | (13) | tàu ảo | chẩn đoán: tách ảnh hưởng của phản hồi |
| BFF | (10) Zhao–Zelazo, bão hòa như mọi nhánh; vòng đại số giữa các follower giải chung bằng một hệ tuyến tính | tàu ảo | chẩn đoán: bearing có tiếp dẫn |

**Lưới chạy.**
- S1, S2, S2b × 4 nhánh × {IRL, M1}, Case 1; S1, S2 × 4 nhánh × {IRL, M1}, Case 2.
- Quét β_max ∈ {0.3; 0.6; 0.9}: S1, S2, Case 1, IRL, nhánh B13 và VS.
- Test trước khi chạy (bước 3): không vật cản, đích khởi tạo đúng, thì VS và BFF có max‖p_d − p*‖ ≤ 1e−3 m.

**Chỉ số** (mọi số lấy từ `results/`):
- Độ trễ L = max_{i∈F, t≥T0} ‖p_d,i − p*_i‖. Ghi thêm bản toàn thời gian.
- Mức can thiệp của bộ lọc follower: tỉ lệ bước có ‖Π − Π_nom‖ > 1e−6, và trung bình ‖Π − Π_nom‖ với t ≥ T0.
- Số bước QP follower vô nghiệm, số bước bỏ giới hạn tốc độ đổi.
- ε thật (t ≥ T0); khoảng cách nhỏ nhất (bờ/vật cản, giữa tàu thật); thời gian qua; s nhỏ nhất.

**Quy tắc** (biên an toàn = d_safe = 1.0 m, nên 20 % là **0.20 m**):

- **(R1) Bearing làm chính** nếu cả hai điều sau đều đúng:
  - (R1a) L(B13) − L(VS) ≤ 0.20 m ở **mọi** lượt chạy S1, S2 (cả hai case, cả IRL và M1, β_max = 0.6);
  - (R1b) điều kiện (V) dưới đây **không** đạt.
- **(R2) VS làm chính, bearing là ví dụ thứ hai** nếu (V) đạt.
- **(V) "VS loại được A1"** khi cả ba điều sau cùng đúng:
  - (V-toán) Có phát biểu và phác thảo chứng minh tới bước b của WORKFLOW (mỗi bước có căn cứ) cho mệnh đề sau. Với VS, nếu sai số tại T0 nhỏ hơn δ_e và ‖p̈*‖ ≤ a_max − k_p δ_e − k_v δ̇_e trên [T0, ∞), thì ‖p_d − p*‖ ≤ δ_e, và an toàn của follower với bờ, vật cản và giữa các tàu suy ra từ Định lý 1 cộng ε, cộng δ_e, **không cần A1**.
  - (V-số) Điều kiện trên ‖p̈*‖, tính từ (κ̇_max, β̇_max, β_max, ‖v_c‖, r_max) như ở trên, thỏa với tham số mặc định; hoặc thỏa với bộ tham số mới làm thời gian qua và s nhỏ nhất ở S1, S2 xấu đi không quá 10 % (tính trên nhánh VS).
  - (V-mô phỏng) Ở mọi lượt chạy VS của S1, S2: 0 bước QP follower vô nghiệm, và với t ≥ T0 các hàng bờ/vật cản của bộ lọc follower can thiệp ở ≤ 1 % số bước.
- **(R3) Ngoài hai trường hợp trên** (VS không loại được A1 và (R1a) trượt): quy tắc của Đức không phủ trường hợp này. Không tự quyết; báo Đức kèm số.
- Nhánh chẩn đoán B13v, BFF **không** vào quy tắc. Chúng chỉ dùng để giải thích nguyên nhân.

**Đề xuất sửa quy tắc (chờ Đức duyệt; chưa áp dụng).** Nếu BFF đạt (V) giống VS, thì "loại A1" là tính chất của lớp "follower bám đích chính xác", không riêng gì VS. Khi đó có thể giữ **bearing làm chính, dùng luật (10) Zhao–Zelazo** (cũng là bài gốc của (9) trong Paper A), và phát biểu hệ quả bỏ A1 cho cả lớp, với hai ví dụ là BFF và VS. Cái giá: phải lấy gia tốc của láng giềng; khác (13) của Paper A; vòng đại số giữa các follower.

**Giới hạn đã biết trước:**
- (R1a) đặt ngưỡng theo d_safe, không theo biên bờ của follower d_safe + L_w ε.
- Ở Case 2, λ_min(B_ff) = 0.039 nên (R1a) gần như chắc trượt nếu đích có gia tốc ≥ 0.3 m/s². Dự đoán này ghi ở đây trước khi chạy.

### Bước 3: cài VS và BFF (3/12)

**Code:**
- `src/high_level/followers.py`: thêm `vs_accel` và `bff_accel` (luật (10) Zhao–Zelazo; bản phân tán dùng Π đã lọc của láng giềng ở bước trước).
- `src/sim/runner.run_closed_loop(..., follower_law="b13"|"vs"|"bff")`; mặc định "b13" nên mọi script cũ không đổi. Nhánh VS lấy p*, ṗ*, p̈* = T(p_ℓ, v_ℓ, a_ℓ), với cùng a_ℓ đưa vào bộ lọc follower. Runner ghi thêm ở mọi bước `filter_dev`, `viol_hazard`, `viol_pair`.
- `src/safety/qp_filter.py`: thêm cờ `viol_hazard`/`viol_pair` (lệnh danh định vi phạm hàng bờ/vật cản, hay hàng giữa các tàu). Hành vi của bộ lọc không đổi.
- Test `tests/test_follower_laws.py`; toàn bộ 53/53 test đạt.

**Kết quả test:**
- **BFF giải chung trùng VS đến 1e−9 với mọi trạng thái leader** (cả hai case). Tự kiểm đại số: Π_f = −B_ff⁻¹[k_p(B_fℓ p_ℓ + B_ff p_f) + k_v(…) + B_fℓ a_ℓ] = p̈*_f − k_p e − k_v ė.
  Vậy trong code, "VS" thực chất là **bearing có tiếp dẫn, giải tập trung**. BFF chỉ khác VS ở chỗ phân tán (trễ một bước Jacobi, ρ = 0.87 / 0.97) và ở bão hòa từng tàu.
- Vòng kín không vật cản, leader co giãn β(t) = 0.3 sin(0.4t) (‖p̈*‖ ≈ 1 m/s²), M1, phản hồi tàu ảo, độ trễ max với t ≥ 12 s:
  - VS **0.42 mm**;
  - BFF **0.47 mm** (phần dư do giữ hằng trong mỗi bước, dt = 1 ms);
  - (13): **0.247 m**, khớp dự đoán 1/(k_p λ_min(B_ff)) = 0.23 m cho mỗi 1 m/s².
- Chạy thử 10 s cho thấy đuôi quá độ ban đầu (sai số đầu 12–16 m, bão hòa a_max = 5) có thể kéo quá T0 = 8 s. L theo định nghĩa đã chốt vẫn tính từ T0; khi báo cáo sẽ nói rõ phần nào là đuôi quá độ.

### Bước 4: thí nghiệm (3/12), áp quy tắc đã chốt

`scripts/run_week_bvs.py`: 48 lượt, khoảng 3 phút. Kết quả ở `results/week_bvs/table.md` và `metrics.json`. ε của S2b lấy theo S2 (chưa hiệu chuẩn riêng).

**Áp quy tắc đúng như đã ghi:**
- **(R1a) trượt** ở 6/8 lượt. Hiệu L(B13) − L(VS):
  - Case 1: S1 0.04 / −0.01 m (đạt); S2 0.41 / 0.36 m;
  - Case 2: S1 1.78 / 0.57 m; S2 2.33 / 0.58 m.
  Dự đoán ghi trước (Case 2 trượt) đúng.
- **(V-mô phỏng) trượt** với tham số mặc định: 0 bước vô nghiệm, nhưng các hàng bờ/vật cản bị lệnh danh định của VS vi phạm ở tới 28 % số bước (S1).
- **(V-số) trượt** với tham số mặc định (chặn 10.5 / 13.3 > 5). Chưa chạy bộ tham số thay thế.
- (V-toán) chưa làm.
- ⇒ Với dữ liệu hiện có, kết quả rơi vào **(R3): ngoài phạm vi quy tắc, báo Đức, không tự quyết.**

**Vì sao VS chưa loại được hàng bờ/vật cản** (chẩn đoán trên `*_VS_M1_b0.6.npz`):
1. **Biên lệch giữa hai tầng** (lỗi nhất quán của khung chung, mọi nhánh đều chịu):
   - QP leader đặt biên cho đích follower là d_safe + ε, nên đích đi sát tới 1.145 m (Case 1, S1, M1).
   - Bộ lọc follower đòi d_safe + L_w ε = 1.173 m (L_w = 1.2).
   - Bộ lọc vì vậy buộc phải đẩy tàu ảo khỏi đích. Riêng điều này đã cho L ≈ 0.2 m ở S1, ở **mọi** nhánh (B13 0.19–0.27, VS 0.20–0.23).
2. **HOCBF bậc hai bảo thủ hơn CBF bậc một của QP leader.** Ở S2, đích cách vật cản ≥ 4.4 m mà hàng vật cản vẫn bị vi phạm 130 bước (t = 14–15.3 s). Đích an toàn không kéo theo việc lệnh bám đích thỏa điều kiện HOCBF.
3. **Bão hòa.** Gia tốc đích của follower lên 5.96 (Case 1, S2) và 6.81 m/s² (Case 2, S2), vượt a_max = 5. Đây là phần lớn của L ≈ 1 m của VS ở S2.

**Điều chắc chắn từ số liệu:**
- **An toàn của tàu thật đạt ở cả 48 lượt, mọi nhánh:**
  - bờ/vật cản ≥ 1.05 m, giữa các tàu ≥ 3.76 m (với t ≥ T0);
  - 0 bước QP follower vô nghiệm, 0 bước bỏ giới hạn tốc độ đổi;
  - ε thật ≤ ε giả định.
  Khác biệt giữa các nhánh nằm ở độ lệch so với đích và mức can thiệp, không nằm ở an toàn.
- **Bám chính xác có lợi rõ khi phản hồi giống nhau:**
  - Case 2, S1: B13v 0.66 / 0.59 m, còn VS 0.15 / 0.14 m;
  - S2b (bất lợi cho bearing): B13 3.7–4.4 m, còn VS 1.2–1.3 m.
- **BFF phân tán gần bằng VS** khi không có vật cản cắt ngang (Case 2, S1: 0.22 so với 0.15). Ở S2, S2b thì BFF kém hơn VS (0.7–1.1 và 4.4–5.1 m), vì bộ lọc can thiệp lan qua gia tốc của láng giềng.
- **Phản hồi tàu thật làm B13 xấu thêm** khi IRL bám kém: Case 2, S2: B13 3.44 so với B13v 1.51 m.
- **Quét β_max:** ở S1 kết quả của 0.3, 0.6, 0.9 trùng nhau, nên ở S1 |β| không chạm 0.3 (lý do chưa kiểm). Ở S2, β_max = 0.3 hạ L của VS từ 1.06 xuống 0.12 m (gia tốc đích vẫn 5.9; chưa phân tích).

**Đề xuất cho Đức (cần duyệt vì đụng vào quy tắc đã chốt):**
- (a) **Sửa lỗi khung chung:** QP leader dùng biên d_safe + L_w ε cho đích follower, khớp eq:h-fb. Áp cho mọi nhánh, chạy lại cả lưới. Đây là sửa lỗi, không phải chỉnh để có lợi.
- (b) **Chạy bộ tham số của (V-số)** (β_max = 0.3, β̇_max = 0.1, κ̇_max = α = 0.45, cho chặn ‖p̈*‖ ≤ 4.5 ở cả hai case) và đo cái giá theo tiêu chí 10 %.
- (c) **(V-mô phỏng) đang đo sai thứ cần đo.** Mệnh đề của VS nói hàng bờ/vật cản của bộ lọc follower **không cần nữa** (an toàn suy từ Định lý 1 + ε + δ_e), chứ không nói lệnh danh định thỏa điều kiện HOCBF. Phép kiểm đúng là chạy VS **bỏ các hàng bờ/vật cản** ở follower, rồi kiểm an toàn thật và δ_e. Muốn đổi định nghĩa này thì cần Đức duyệt.

### Bước 4, lượt 2 (3/12): (a) sửa biên, (b) bộ tham số V, (c) VS bỏ hàng bờ/vật cản

`.venv/bin/python scripts/run_week_bvs.py --fix`: 88 lượt. Kết quả ở `results/week_bvs_fix/table.md` và `metrics.json`. Lượt 1 vẫn giữ ở `results/week_bvs/`.

**(a) Sửa biên.** QP leader giờ dùng d_safe + L_w ε cho đích follower, khớp eq:h-fb.
- **Sửa chẩn đoán ở lượt 1:** biên lệch **không** phải nguyên nhân chính.
  - Sau khi sửa, VS (bộ mặc định, còn hàng bờ) ở Case 1 S1 vẫn vi phạm hàng bờ ở 27.9 % số bước, và L chỉ giảm từ 0.195 xuống 0.184 m (M1).
  - Bỏ hàng bờ thì L = **0.001 m**.
  - Vậy nguyên nhân chính là điều kiện HOCBF của follower (a1 = 1, a2 = 2) chặt hơn CBF bậc một của QP leader. Đích an toàn, nhưng lệnh bám đích không thỏa điều kiện HOCBF.
- (R1a) vẫn trượt 6/8, với số gần như cũ.

**(b) Bộ V** (β_max = 0.3, β̇_max = 0.1, κ̇_max = α = 0.45): **(V-số) trượt.**
- **QP leader có giới hạn tốc độ đổi chặt thường xuyên vô nghiệm.** Giới hạn bị bỏ ở 1216 bước (Case 1, S2 và S2b), 42–793 bước (Case 2, S1), 242–314 bước (Case 2, S2). Mỗi lần bỏ, gia tốc đích vọt lên **116–823 m/s²**.
  Đây là chỗ hở 2 của thm:feasibility (khả thi khi có giới hạn tốc độ đổi), nay lộ ra bằng số. Với bộ mặc định (β̇_max = 0.4) thì giới hạn không bị bỏ bước nào.
- Cái giá vượt 10 %: s nhỏ nhất giảm 20–37 % (ví dụ 3.98 → 2.43, Case 1 S1 M1). Thời gian qua chỉ tăng 2–4 %.
- Ở những đoạn giới hạn còn giữ, gia tốc đích nằm dưới chặn (2.2–2.8 m/s²), và B13 cũng hưởng lợi: ở S2b, L của B13 giảm từ 3.7–4.4 xuống 0.44 m.

**(c) VS bỏ hàng bờ/vật cản ở follower** (vẫn giữ hàng giữa các tàu):
- Bộ mặc định, S1 và S2 (8 lượt): an toàn thật đạt (bờ/vật cản ≥ 1.09 m, giữa tàu ≥ 4.21 m), 0 bước vô nghiệm. Nhưng δ_e = max L = **1.03 m** ở S2, do bão hòa (gia tốc đích 6–6.8 > a_max).
- **Bộ mặc định, S2b, M1: tàu thật chạm 0.85 m < d_safe = 1.0, vi phạm an toàn.** Với IRL là 1.07 m.
  Đúng như mệnh đề dự báo: khi (C1) không thỏa, bỏ hàng bờ/vật cản là không an toàn.
- Bộ V: an toàn thật đạt ở mọi kịch bản kể cả S2b (≥ 1.72 m), nhưng có 1 bước vô nghiệm (Case 2 S1, hàng giữa các tàu, lúc bỏ giới hạn tốc độ đổi).

**Áp quy tắc:** (R1a) trượt; (V) trượt (V-số trượt; V-mô phỏng theo định nghĩa đã chốt trượt; theo định nghĩa đề xuất thì đạt ở bộ mặc định cho S1, S2 nhưng S2b vi phạm). ⇒ vẫn là **(R3): báo Đức.**

**Kết luận kỹ thuật:**
1. Bám chính xác (VS, tương đương bearing có tiếp dẫn giải tập trung) loại được nhu cầu về hàng bờ/vật cản ở follower **khi gia tốc đích nằm dưới a_max** (bằng chứng số; chiều ngược lại chỉ thấy ở S2b, chưa chứng minh). Khi đó L ≈ 0.001 m. Luật (13) không có tính chất này.
2. Điều kiện "gia tốc đích ≤ a_max" không ép được bằng giới hạn hộp trên (β̇, κ̇), vì QP leader có giới hạn tốc độ đổi không luôn khả thi.
   - Chỗ thật sự còn thiếu là **một định lý khả thi cho QP leader có giới hạn tốc độ đổi**: coi (β, κ) là trạng thái, cần biên "quãng phanh" theo κ̇_max.
   - Chỗ thiếu này nằm ở tầng leader, chung cho cả bearing và VS.
3. Cho đến khi có định lý đó, VS chỉ **đổi A1 (khả thi của bộ lọc follower) lấy A4' (gia tốc đích ≤ a_max − m)**. A4' chỉ phụ thuộc đầu ra của QP leader, nên kiểm trên dữ liệu dễ hơn A1, nhưng vẫn là giả thiết.

## 3/12/2026: QUYẾT ĐỊNH HƯỚNG CỦA ĐỨC (sau bước 4)

**Đức chọn phương án 2, giới hạn 2 ngày (đến hết 5/12/2026).**

**Ví dụ chính của bài:**
- Đội hình đích **định nghĩa bằng bearing**: p* = T p_ℓ, với T = [I; −B_ff⁻¹B_fℓ] (Paper A, (8)).
- Follower **bám chính xác có tiếp dẫn gia tốc**, theo luật (10) của Zhao–Zelazo.
- **Luật (13) của Paper A là phương pháp so sánh.**
- Trong cài đặt vẫn giữ các hàng bờ/vật cản ở bộ lọc follower làm **lớp dự phòng**, nhưng **định lý không dựa vào chúng**.

**Nguồn, đã kiểm trên bản chính thức** (PDF bản in TCNS, có header "IEEE TRANSACTIONS ON CONTROL OF NETWORK SYSTEMS, VOL. 4, NO. 3, SEPTEMBER 2017", trang 429–438; đối chiếu thêm bản arXiv 1506.05636, đánh số trùng nhau):
- S. Zhao, D. Zelazo, "Translational and scaling formation maneuver control via a bearing-based approach", *IEEE Trans. Control Netw. Syst.*, vol. 4, no. 3, pp. 429–438, Sept. 2017. DOI 10.1109/TCNS.2015.2507547 (đăng trực tuyến sớm năm 2015).
- **Paper A và `citation.bib` ghi năm 2015.** Đã sửa bib thành 2017 và thêm DOI; giữ khóa `zhao2015translational`.
- Mục III-A: **luật (7)**, u_i = −Σ_j P_g*ij [k_p(p_i − p_j) + k_v(v_i − v_j)]. **Định lý 3:** hội tụ mũ **chỉ khi vận tốc leader hằng**. Bài viết rõ: khi vận tốc leader thay đổi, "the tracking errors may not converge to zero … additional acceleration feedback is required". **(13) của Paper A chính là luật (7).**
- Mục III-B: **luật (10)**, u_i = −K_i⁻¹ Σ_j P_g*ij [k_p(p_i − p_j) + k_v(v_i − v_j) − v̇_j], K_i = Σ_j P_g*ij. Bổ đề 3: K_i khả nghịch nếu đích duy nhất. **Định lý 4:** với mọi vận tốc leader thay đổi theo thời gian, sai số hội tụ mũ toàn cục.
- Mục IV-B: **luật (18)**, bản bão hòa (chỉ phần phản hồi bị bão hòa, phần tiếp dẫn K_i⁻¹ΣP v̇_j giữ nguyên). **Định lý 8:** hội tụ tiệm cận toàn cục.
- Mục IV-C: **Định lý 10, điều kiện không va chạm cho luật (10)**: ‖p_i − p_j‖ > γ với mọi t nếu sai số ban đầu đủ nhỏ so với min‖p*_i − p*_j‖ − γ. Chứng minh dựa trên ‖p_i − p_j‖ ≥ ‖p*_i − p*_j‖ − √n_f‖δ_p‖ và V = k_p δ_pᵀδ_p + δ_vᵀδ_v không tăng.

**Hệ quả cho phần đóng góp** (sửa nháp `docs/math_drafts/prop_exact_tracking.md`):
- **Phần "giữa các tàu" (bước 4 của mệnh đề nháp) về bản chất là Định lý 10 của Zhao–Zelazo**: phải trích, không nhận là của ta.
- Phần của ta gồm:
  - (i) đích có ràng buộc **bờ/vật cản**, bảo đảm bởi QP leader (Định lý 1); Zhao–Zelazo coi quỹ đạo leader là cho trước và không có môi trường;
  - (ii) **bão hòa** a_max cộng điều kiện gia tốc đích (C1);
  - (iii) bán kính bám ε của tầng thấp H∞ học được;
  - (iv) min‖p*_i − p*_j‖ được bảo đảm **bởi chính QP leader** (s ≥ s_min), thay vì là giả thiết trên quỹ đạo leader cho trước.
- **Cài đặt hiện tại khác luật (10) ở bão hòa:** ta bão hòa cả lệnh (gồm phần tiếp dẫn), còn (18) chỉ bão hòa phần phản hồi. Khi (C1) thỏa và trạng thái nằm trong Ω_m thì không có bão hòa, nên hai cách trùng nhau. Khi bài cần nhắc tới bão hòa, ghi rõ khác biệt này.
- Bản giải tập trung (nhánh "VS" trong code) trùng luật (10) theo đại số (test `test_bff_fixed_point_equals_vs`). Bản phân tán trễ một bước là nhánh "BFF".

**Kế hoạch 2 ngày (4–5/12):**
- **Mục tiêu:** chứng minh khả thi cho QP leader có giới hạn tốc độ đổi (chỗ hở 2 của thm:feasibility), để (C1) suy ra từ tham số.
- **Hết 5/12 mà chưa xong:** dừng; ghi A4' (‖p̈*_i‖ ≤ a_max − m trên [T0, ∞)) là giả thiết kiểm bằng dữ liệu; viết bản ghi quyết định 1–2 trang cho thầy.

## 4/12/2026: ngày 1/2, QP leader có giới hạn tốc độ đổi, khả thi bằng chứng nhận phanh

**Ý tưởng** (nháp toán: `docs/math_drafts/thm_rate_feasibility.md`):
- (β, κ) là trạng thái. Mỗi lựa chọn x được kèm "kế hoạch phanh": giảm |β| và κ về 0 với tốc độ tối đa cho phép.
- Nhờ đích co đều, quỹ đạo phanh của mỗi đích nằm trong một **hình bình hành tường minh** Q_k(x), với một cạnh theo v_c và một cạnh theo r_k.
- Kế hoạch "phanh tiếp" là đuôi của kế hoạch bước trước, nên các Q_k lồng nhau. Từ đó có khả thi đệ quy với **mọi** hình dạng bờ hay vật cản, an toàn của đích **cả giữa hai lần lấy mẫu**, và giới hạn tốc độ đổi không bao giờ phải bỏ.

**Code:** `SafeScalingBrake` (`src/high_level/safe_scaling.py`).
- Đề xuất bằng QP cũ, giới hạn trong hộp tốc độ đổi. Nếu đề xuất không được chứng nhận thì chiếu (chia đôi) về đoạn [x_b, đề xuất].
- Chứng nhận: khoảng cách đúng từ tâm vật cản tròn tới hình bình hành; với bờ thì dùng lưới 7×7 cộng biên Lipschitz.
- Script: `scripts/run_week_bvs.py --brake` (60 lượt), kết quả ở `results/week_bvs_brake/`.

**Hai lỗi gặp khi cài, đã sửa:**
1. **Biên Lipschitz của lưới quá thô với vật cản tròn.** Khi đích đứng sát biên, mọi chuyển động đều bị từ chối, nên đội kẹt ở S2. Sửa: tính khoảng cách đúng từ điểm tới hình bình hành.
2. **Mô hình kế hoạch không khớp ZOH.** Runner giữ hằng *vận tốc* leader, nên thang co mỗi bước nhân (1 + βδ), không phải e^{βδ}. Khi β < 0, đội co lố một chút mỗi bước, trôi dưới s_min khoảng 1e−4, và từ đó không bước nào chứng nhận được nữa. Sửa: E = Π(1 + δβ_j).

**Kết quả** (60 lượt; bộ "Bdef" = tốc độ đổi mặc định; bộ "BV" = β_max 0.3, β̇ 0.1, κ̇ = α = 0.45, thỏa (C1)):
- **Cả 60 lượt: 0 bước bỏ giới hạn tốc độ đổi, 0 lần chứng nhận x_b thất bại, đích luôn ngoài biên** (khoảng cách đích − biên nhỏ nhất = 1.7e−5 m > 0, ở Case 2 S1 Bdef IRL; đo trên log 50 ms).
  Với QP cũ, bộ V phải bỏ giới hạn ở 42–1216 bước, và gia tốc đích vọt lên 116–823 m/s².
- **BV:**
  - gia tốc đích max 2.57–3.56 m/s², dưới chặn (C1) là 3.75 / 4.46 như dự báo của Định lý R(iv);
  - **VS bỏ hàng bờ/vật cản an toàn ở mọi kịch bản kể cả S2b**: bờ/vật cản ≥ 1.45 m, giữa tàu ≥ 3.00 m, 0 bước vô nghiệm;
  - L = 0.0007–0.033 m ở Case 1. Ở Case 2, L = 0.135 m ở mọi kịch bản, là đuôi quá độ ban đầu tại T0 (sai số đầu 12–17 m) — (C2), sẽ hết nếu khởi tạo tàu ảo tại đích;
  - bám chính xác hơn hẳn (13) trên cùng leader: ví dụ Case 2 S1 IRL, VS 0.135 m so với B13 4.97 m.
- **Bdef** (vi phạm (C1), gia tốc đích 5.7–8.1): vẫn không bỏ giới hạn bước nào, nhưng **chứng nhận rất bảo thủ**:
  - Case 1 S1 IRL không qua được trong 40 s;
  - Case 2 S1 bị kẹt (κ → 0) một lần rồi thoát, qua lúc 34.4–34.7 s (QP cũ: 28.3 s).
- **Cái giá của BV:** co quá đà. Ví dụ Case 1 S1 M1: QP cũ co tới s = 4.0; BV co tới **2.46** rồi mới giãn lại, vì β̇_max = 0.1 quá chậm để dừng co.
  - s nhỏ nhất giảm 25–38 % so với QP cũ bộ mặc định;
  - thời gian qua: −3 % (Case 1 S2) đến +18 % (Case 2 S1 IRL).
  - **Theo tiêu chí 10 % đã chốt, BV trượt về cái giá.**
- Đang thử thêm BV2 (β_max 0.3, β̇ 0.18, κ̇ = α = 0.3) và BV3 (β_max 0.2, β̇ 0.23, κ̇ = α = 0.3); cả hai thỏa (C1) với chặn 3.41 / 4.41. Mọi bộ đã thử đều báo ở đây.

**BV2, BV3** (`scripts/run_week_bvs.py --brake2`, 40 lượt, `results/week_bvs_brake2/`). So với QP cũ bộ mặc định (`results/week_bvs_fix`, VS):

| | BV | BV2 | BV3 |
|---|---|---|---|
| an toàn thật (VS bỏ hàng bờ/vật cản), 0 vô nghiệm, 0 bỏ giới hạn, 0 lỗi chứng nhận | 10/10 | 10/10 | 10/10 |
| gia tốc đích max (chặn (C1)) | 2.57–3.56 (3.75 / 4.46) | 1.99–2.84 (3.41 / 4.41) | 2.04–3.72 (3.41 / 4.41) |
| thời gian qua so với QP cũ | −6 % … +18 % | **−11 % … +11 %** | +5 % … +21 % |
| s nhỏ nhất so với QP cũ | −16 % … −38 % | −6 % … −36 % | −16 % … −35 % |
| đạt tiêu chí cái giá 10 % | 0/10 | 1/10 | 0/10 |

**Kết luận về (V-số):**
- (C1) thỏa **theo thiết kế** với cả ba bộ, nhờ Định lý R. Gia tốc đích đo được luôn dưới chặn.
- **Tiêu chí cái giá 10 % đã chốt thì trượt** với cả ba bộ. Cái giá chủ yếu nằm ở **độ co**: đội co sâu hơn 6–38 %, vì β̇ nhỏ khiến pha co không dừng kịp. Thời gian qua với BV2 nằm trong −11 % … +11 %, gần ngưỡng.
- Cái giá này không phải về an toàn: cả 30 lượt bỏ hàng bờ/vật cản đều an toàn. Nó là méo về **kích thước** (hình dạng vẫn giữ).
- **Đề xuất chọn BV2** (β_max 0.3, β̇_max 0.18, κ̇_max = α = 0.3) làm bộ của bài, và nêu "co sâu hơn" là giới hạn.
- Đã thử 3 bộ (BV, BV2, BV3) và báo đủ cả ba; không thử thêm.
- Hướng giảm co quá đà, chưa làm: cho QP đề xuất biết trước giới hạn tốc độ đổi của β, tức dừng co sớm.

## 4/12/2026: Đức duyệt phát biểu Định lý R và mệnh đề bám chính xác, kèm sửa; đổi quy tắc

**Duyệt kèm sửa:**
1. **(iv) của Định lý R:** hiệu vận tốc đúng là (Δκ/δ) v_c + (Δβ/δ + β_n β_{n+1}) r_k(t_n). Bản nháp cũ đếm trùng số hạng Δβ·β_n.
   - Chặn mới: ā = κ̇_max‖v_c‖ + (β̇_max + β_max²) · (s_max/s_nom) · max_k‖r̄_k‖.
   - BV2: 3.41 (Case 1) và 4.41 (Case 2) m/s², vẫn dưới a_max − m = 4.5.
2. **Tên thuật toán leader:** "QP đề xuất + bộ lọc chứng nhận kiểu backup (dò trên đoạn [x_b, đề xuất])". Cert không lồi, nên câu "QP luôn có nghiệm" đổi thành **"luôn tồn tại lệnh an toàn (phanh tiếp)"**.
3. **Mệnh đề:** đưa ZOH vào phát biểu. Sai số O(δ) gộp vào δ_e, không để thành chỗ hở.

**Đức đổi quy tắc có ý thức (4/12):** chấp nhận co sâu hơn để có bảo đảm A1/A4 theo tham số; tiêu chí 10 % được đặt trước khi có Định lý R.
- Trước khi chốt BV2: thử tối đa nửa ngày thay hình bình hành phanh bằng bao lồi của đường cong (a(t), b(t)) để giảm độ co thừa, và báo cả kết quả không đạt.
- Sau đó làm bước c, bước d, STATUS, và bản ghi quyết định cho thầy.

**Nhận xét khi cài (agent, 4/12):** bất biến của Định lý R chỉ cần là "đường phanh thật của lệnh đang dùng không chạm vùng nguy hiểm".
- Đường phanh thật của x_b là đuôi của đường phanh thật bước trước.
- Vì vậy chứng nhận chỉ cần là một phép bao ngoài **đủ** của đường phanh: hình bình hành, bao lồi, hay hợp các hộp dọc đường cong đều được, và các phép bao **không cần lồng nhau**.
- Nhờ đó Bổ đề R2 gọn hơn, và trường hợp "x_b không qua được phép kiểm bằng lưới" không còn là ngoại lệ.

## 4/12/2026: ngày 2/2, bao chặt đường phanh (bậc thang), bước c, bước d

**Bao chặt** (`SafeScalingBrake(cert="stair")`, 12 hộp dọc đường phanh; `run_week_bvs.py --brake3`, 30 lượt, `results/week_bvs_brake3/`):
- **Mục tiêu Đức đặt (giảm co thừa của BV2): không đạt.**
  - s nhỏ nhất không đổi so với hình bình hành: 2.30 / 3.72 / 2.48 / 3.08 / 3.35.
  - Thời gian qua cải thiện nhẹ (Case 1 S1 M1: 31.4 → 29.75 s); số bước phải chiếu giảm 1.2–5 lần.
  - Nguyên nhân co thừa là β̇_max nhỏ cộng QP đề xuất không biết giới hạn tốc độ đổi, không phải phép bao.
- **Phát hiện có lợi: với bộ mặc định (Bdef), bậc thang cho kết quả gần trùng QP cũ không giới hạn**, mà vẫn giữ giới hạn ở mọi bước:

  | | QP cũ (bỏ giới hạn khi cần) | Bdef hình bình hành | Bdef bậc thang |
  |---|---|---|---|
  | Case 1 S1 IRL: qua / s min | 28.35 / 3.60 | không qua / 3.76 | **28.95 / 3.60** |
  | Case 2 S1 IRL | 28.35 / 4.55 | 34.65 / 4.47 | **28.75 / 4.55** |
  | Case 1 S2 | 19.95 / 2.98 | 20.5 / 3.04 | **19.95 / 2.98** |

  Vậy **Định lý R (luôn có lệnh an toàn, không bao giờ bỏ giới hạn, đích an toàn giữa hai lần lấy mẫu) có được mà gần như không mất hiệu năng.** Hai chế độ cho bài:
  - (a) **bộ mặc định + bậc thang:** Định lý R + Định lý 2 (bộ lọc follower, A1);
  - (b) **bộ BV2:** Định lý R + Mệnh đề bám chính xác (**bỏ A1, bỏ bộ lọc follower**); cái giá là co sâu hơn.
- **Minh họa (C1) là cần:** Bdef bỏ hàng bờ/vật cản ở S2b M1 có gia tốc đích 6.4 > a_max, bám trễ 0.52 m, và tàu thật chạm **0.90 m < d_safe**. BV2 cùng kịch bản an toàn.

**Bước c** (`scripts/check_thm_rate.py`, `results/check_thm_rate.md`; BV2, bám chính xác, không có hàng bờ/vật cản ở follower, M1, 5 kịch bản): **mọi mục đạt.**
- [R-ii]: giới hạn tốc độ đổi chạm đúng mức tối đa, 0 bước bỏ.
- [R-iii]: đích − biên ≥ 0.486 m ở t_n và ở điểm giữa bước.
- [R-iv]: đồng nhất thức sai ≤ 3e−14 m/s; gia tốc đích 2.56–3.37 ≤ ā = 3.42 / 4.41.
- [P]: ‖Π_nom‖ ≤ 2.52 (không bão hòa); tàu thật cách bờ/vật cản ≥ 1.66 m, giữa tàu ≥ 3.38 m.
- **Chỗ còn mở:** ‖e‖ (t ≥ 20 s) = 4.2e−4 m ở Case 1 S1, lớn hơn riêng c₁āδ = 2.9e−4. Phần dư khoảng 1.3e−4 thuộc c₂δ (giữ hằng phần phản hồi); hằng số c₂ chưa tính tường minh.

**Bước d** (Đức tự upload và biên dịch trên Overleaf):
- mới: `math/theorems/thm_rate.tex` (Định lý R) và `math/theorems/prop_exact.tex` (mệnh đề);
- sửa: `math/notation.tex` (biên đích theo kết quả; luật (10) Zhao–Zelazo là ví dụ chính), `sections/main_results.tex` (thêm hai file), `citation.bib` (năm 2017 và DOI của Zhao–Zelazo, sửa trước đó).

## 7/12/2026: việc làm trước buổi gặp thầy (không phụ thuộc quyết định hướng)

Đức giao: làm những gì code được ngay mà không cần chờ thầy chốt hướng.

**1. Test bất biến cho Định lý R** (`tests/test_brake_cert.py`, 28 test, ~35 s).
- Mô phỏng riêng leader với δ = 10 ms trên Case 1 S1, S2 (BV2), S2b (bộ mặc định) và Case 2 S1 (BV2).
- Kiểm:
  - (ii): không bao giờ bỏ giới hạn tốc độ đổi;
  - (iii): đích an toàn cả trên đoạn thẳng giữa hai mẫu;
  - (iv): đẳng thức nhảy vận tốc và chặn ā;
  - chứng nhận (hình bình hành và bậc thang) không bao giờ khẳng định sai so với đường phanh thật, ở những trạng thái gần vật cản nhất;
  - tính chất đuôi (Bước 2 của chứng minh).
- Tất cả đạt.

**2. Tăng tốc.**
- Viết lại `_dist_point_parallelogram` bằng số thực thuần: nhanh hơn 6.5 lần, khớp bản cũ tới 2e−14. Lưới của chứng nhận được lưu sẵn.
- Thêm `run_closed_loop(..., leader_period=)`: leader cập nhật mỗi δ_L, giữ (v_l, a_l).
- So 1 ms với 10 ms (BV2, M1, không có hàng bờ/vật cản ở follower):

| | thời gian chạy | ‖e‖ sau 20 s | bờ/vc min | s min | t qua | max‖Π_nom‖ |
|---|---|---|---|---|---|---|
| C1 S1 | 125 → 56 s | 0.42 → 0.66 mm | 1.66 → 1.61 | 0.584 → 0.583 | 31.4 → 31.7 | 2.18 → 2.63 |
| C1 S2 | 70 → 45 s | 0.018 → 0.019 mm | 1.80 → 1.80 | 0.389 → 0.389 | 18.37 → 18.37 | 2.04 → 2.44 |
| C1 S2b | 63 → 43 s | 0.018 → 0.019 mm | 1.87 → 1.88 | 0.389 → 0.389 | 18.41 → 18.42 | 2.04 → 2.42 |
| C2 S1 | 191 → 95 s | 0.31 → 0.38 mm | 1.95 → 1.92 | 0.493 → 0.493 | 29.2 → 29.2 | 2.38 → 3.38 |
| C2 S2 | 86 → 78 s | 0.049 → 0.050 mm | 3.77 → 3.77 | 0.389 → 0.389 | 17.58 → 17.58 | 2.52 → 3.43 |

- Kết quả gần như không đổi, nhưng xem mục 3: ở Case 2 với 10 ms thì prop:exact không còn được bảo đảm. Vì vậy mọi lượt của bài vẫn chạy 1 ms (mặc định).

**3. c₂ tường minh và chặn chặt phần lấy mẫu của prop:exact** (`scripts/compute_prop_constants.py`, `results/prop_constants.md`; nháp: `docs/math_drafts/prop_exact_tracking.md`; test `tests/test_sampling.py`).
- Cách tách w (nhảy vận tốc của đích) và d (phản hồi giữ hằng) rồi dùng bất đẳng thức tam giác cho c₂ = ē + (k_v/k_p)Π̄, khoảng 2.6 (Case 1) và 6.6 (Case 2). Đúng nhưng thô: μ (phần ‖k_p e + k_v ė‖ do lấy mẫu) vượt m ở Case 2.
- **Cách dùng:** chuẩn ℓ¹ chính xác của vòng lấy mẫu. Hệ tuyến tính theo dãy â_n và ‖â_n‖ ≤ ā, nên sup‖e‖ ≤ G_e ā, sup‖k_p e + k_v ė‖ ≤ G_y ā. Test xác nhận chặn đúng và đạt được (chặt).
  - 1 ms: G_e ā = 1.19 mm (Case 1) và 2.98 mm (Case 2); μ = 0.14 và 0.36; **(C1) đạt ở cả hai case** (dư 1.45 và 0.23 m/s²).
  - 10 ms: Case 1 đạt (dư 0.53), **Case 2 trượt** (μ = 2.68).
- **Phát hiện:** phát biểu hiện tại có chỗ không nhất quán ("δ_c = 0 khi khởi tạo tại đích" trái với định nghĩa δ_c = max_{Ω_m}‖e‖). Đề xuất sửa bằng phép chồng chất, kèm (C1') ā(1 + G_y) + m_c ≤ Π_max. **Chờ Đức duyệt; .tex chưa sửa.**

**4. Đường ống thí nghiệm của bài.**
- `src/scenarios.py`: S1, S2, S2b, khớp hệ cũ 100 %.
- `src/experiments.py`: một lượt chạy cộng toàn bộ chỉ số. Thêm chỉ số thoát kẹt: t qua, thời gian κ < 0.2, sự kiện kẹt.
- `config/experiments/methods.yaml`: 8 phương pháp, gồm cả hai chế độ (a)/(b) và các baseline với tham số mặc định.
- `scripts/run_paper.py`: chạy song song, chạy tiếp được, hiệu chuẩn ε, bảng.
- `scripts/plot_paper.py`: hình theo nguyên tắc 6, nhãn tiếng Anh.
- Biên đích follower là d_safe + L_w(ε + δ_e), với δ_e = G_e ā cho các phương pháp bám chính xác.

**5. Hiệu chuẩn lại ε** (`config/experiments/calib.yaml`, 440 lượt; 8 phương pháp × 5 kịch bản × (10 seed IRL + M1)).
- ε hiện dùng ở `run_week_bvs.py` là ε của Mốc 9 (QP cũ, luật (13)), không phải của đường ống mới. S2b mượn ε của S2.
- Đang chạy; kết quả ở mục dưới.

**6. Trích dẫn:** wang2017safety (TRO 33(3):661–674), gurriet2020scalable (IEEE Access 8:187249–187275), chen2021backup (CDC 2021, pp. 6835–6841). Đã kiểm DOI trên Crossref, thêm vào citation.bib và Remark rem:rate (e).

### 7/12, kết quả hiệu chuẩn ε và calib_verify (Monte Carlo 10 seed IRL + M1, 440 lượt)

Nguồn:
- `results/paper/calib/` (bước 1, ε theo config) và `results/paper/calib/eps.json`;
- `results/paper/calib_verify/table.md` (bước 2, ε_cal).

**ε_cal** (1.1 × max ε đo, t ≥ T0):
- Các phương pháp của ta (brake_*): IRL 0.47–0.50 ở mọi case và kịch bản; M1 0.144 (bff ở S2b: 0.162).
- Baseline: fixed_cbf 0.48–0.86; percbf 0.50–**2.18** (Case 2 S2). Baseline đẩy tầng thấp IRL ra ngoài vùng dữ liệu.

**An toàn** (tàu thật, t ≥ T0):
- 6 biến thể của ta: 55/55 lượt an toàn mỗi biến thể, 0 kẹt, 0 lần bỏ giới hạn tốc độ đổi, 0 lần follower vô nghiệm.
- fixed_cbf: 0/11 an toàn ở mỗi kịch bản S1, S2 (cả hai case), vì leader không được lọc nên đi xuyên bờ hoặc vật cản (−0.98 đến −2.57 m). Ở S2b thì an toàn.
- percbf: an toàn, nhưng:
  - ở S2 qua chậm: 29.9 s (Case 1) và 34.0 s (Case 2), so với 18.4 và 17.6 s của mode (b);
  - lệch đích rất lớn: lag 15 m (Case 1 S2), 120 m (Case 2 S2), 37 m (S2b);
  - ε lớn: 2.18 ở Case 2 S2.

**A3 khi kiểm lại với ε_cal: trượt ở S2b, IRL:**

| phương pháp | đạt | ε đo max / ε_cal |
|---|---|---|
| qp_b13 | 8/10 | 0.511 / 0.493 |
| brake_b13 | 8/10 | 0.504 / 0.493 |
| mode (b) có hàng bờ/vc | 8/10 | 0.532 / 0.473 |
| bff | 7/10 | 0.894 / 0.471 |

- Mode (a), mode (b) không có hàng bờ/vc ("nohaz") và mọi kịch bản khác: đạt hết.
- Lý do: ε_cal đo ở bước 1 với biên lớn hơn (ε = 0.9), nên quỹ đạo ở bước 2 khác đi. Phép hiệu chuẩn chưa phải điểm bất động.
- Việc cần làm: lặp hiệu chuẩn thêm một vòng cho các khóa trượt (ε_cal ← 1.1 × max của hai bước), rồi kiểm lại.

**Phát hiện có lợi cho chế độ (b):**
- Ở S2b, cùng leader và cùng luật follower:
  - có hàng bờ/vc ở follower: A3 trượt 2/10, bộ lọc can thiệp 14.3 % số bước;
  - bỏ hàng bờ/vc: A3 đạt 10/10, can thiệp 5.8 %, ε đo 0.430.
- Vậy hàng bờ/vc của HOCBF follower không những thừa (prop:exact) mà còn làm tầng thấp bám kém hơn.
- Bản phân tán (bff) kém ở S2b: M1 bị can thiệp 52.5 %, lag 45 m. Bản giải chung (vs) tốt hơn rõ.

**Hàng giữa tàu vẫn can thiệp ở mode (b) với IRL** (3.7–9.8 % số bước), làm ‖Π_nom‖ chạm 5.0 sau T0. Kiểm (C3):
- λ_min d̄ = 0.35 × 9 = 3.15, cần 2.95 (Case 1) và 2.98 (Case 2). Đạt nhưng chỉ dư khoảng 0.2 m.
- HOCBF giữa tàu tác động sớm hơn cần thiết.
- Theo prop:exact thì bỏ được toàn bộ bộ lọc follower. Đã thêm biến thể `brake_exact_bv2_nofilter` (`config/experiments/nofilter.yaml`, 55 lượt, chạy sau `main`) để kiểm đúng phát biểu đó.

**Thoát kẹt ở S2b (bước 1, ε IRL = 0.9):** bff kẹt 6/10 lượt ở ξ ≈ 70 m (κ → 0 trong 25 s), trong khi vs (biên chỉ khác 1.2 mm) qua 10/10 với κ min 0. Đội nằm sát ranh giới kẹt khi ε lớn so với khe hở. Với ε_cal thì không còn lượt kẹt nào. Đây là giới hạn của bài: thoát kẹt không được bảo đảm (rem:rate (d)).

### 7/12, mode (b) không có bộ lọc follower (`results/paper/nofilter/`, 55 lượt)

Biến thể `brake_exact_bv2_nofilter`: không có bất kỳ hàng nào ở follower, kể cả hàng giữa tàu. ε lấy theo `brake_exact_bv2_nohaz`. Đây là phép kiểm đúng phát biểu của prop:exact.

| | Case 1 S1 | Case 1 S2 | Case 1 S2b | Case 2 S1 | Case 2 S2 |
|---|---|---|---|---|---|
| an toàn | 11/11 | 11/11 | 11/11 | 11/11 | 11/11 |
| A3 | 11/11 | 11/11 | 11/11 | 11/11 | 11/11 |

- Bờ/vật cản min (IRL): 2.14 / 1.80 / 1.75 / 2.22 / 3.77 m (cần ≥ 1). Giữa tàu min: 2.99 / 3.15 / 3.16 / 2.96 / 3.13 m (cần ≥ 2).
- ‖Π_nom‖ max sau T0: 2.03–2.88 < 5, tức **không bão hòa**, đúng như prop:exact (i). Khi còn hàng giữa tàu thì giá trị này chạm 5.0.
- Không có lượt kẹt; t qua bằng biến thể nohaz.
- **S2b đạt A3 10/10**, trong khi biến thể còn hàng bờ/vc chỉ đạt 8/10.
- Lag sau T0: 0.017 m (Case 1) và 0.135 m (Case 2). Đây là quá độ ban đầu, vì tàu ảo khởi tạo tại vị trí tàu thật chứ không tại đích, nên δ_c > 0 ở T0, tức (C2). Phần lấy mẫu chỉ cỡ mm.

**Kết luận dùng cho bài:** với tham số thỏa (C1), bỏ toàn bộ bộ lọc follower thì vẫn an toàn 55/55 lượt, không bão hòa, và A3 tốt hơn. Đây là bằng chứng số trực tiếp cho prop:exact. Điểm này đối thủ (HOCBF ở từng tàu) không có.

## 7/12/2026: thầy chốt qua Zalo (trước buổi gặp)

- **Giữ bearing**, đổi luật follower sang luật (10) Zhao–Zelazo (có tiếp dẫn gia tốc), chỉ đặt CBF ở leader: thầy đồng ý ("Cũng được nhé").
- **ε lấy từ miền UUB**, không chỉ hiệu chuẩn: thầy nói "UUB cũng cho được miền cụ thể, dựa vào miền hấp dẫn có thể luận ra ε".
  - Paper A, Định lý 1: Z hội tụ về {‖Z‖ ≤ √(σc₁/λ)}. σ, θ₁, θ₂, λ, c₁ chỉ được nói là "tồn tại"; c₁ chặn ‖αV*([0,Ω]) + γ²dᵀd‖.
- **Giữ Giả thiết 1 (vận tốc leader hằng) và lập luận như Paper A**: thầy đồng ý. Ghi chú: chính Paper A cũng vi phạm Giả thiết 1 khi co giãn (luật (9): ϑ_i = v_c + β(p_i − c), β ≠ 0 trong 30/40 s mô phỏng theo (63)) và viết "from an engineering perspective… p̈_d negligible sau T₁" (trang 6). Bài mới dùng cùng cách viết, kèm số liệu ε đo được thỏa cả trong đoạn leader đổi tốc độ.
- **Việc tiếp theo:** tính √(σc₁/λ) bằng số (critic đã học ở `results/moc5_irl/`, chặn nhiễu, chọn σ, θ₁, θ₂ thỏa (31) của Paper A), so với ε đo; viết A3 thành hệ quả của Định lý 1 Paper A.

## 7/12/2026: giai đoạn 3, bước A1 (lưu critic): DỪNG theo quy tắc của plan

- Thêm chế độ `scripts/run_irl.py all --critic` (`train()` trả thêm W_c, W_d của vòng được chọn). Chế độ này huấn luyện lại từng seed, so W_a với `results/moc5_irl/<case>_seed<s>_W.npz` và chỉ lưu `_Wc.npz` khi max|ΔW_a| ≤ 1e−10. Log: `results/moc5_irl/critic_A1.log`.
- Case 1, seed 0–3: max|ΔW_a| = 3.9e−10, 9.7e−10, 8.9e−10, 3.6e−10, vượt ngưỡng tuyệt đối 1e−10.
- Đã dừng ngay; không lưu file nào.
- Độ lớn: |W_a| max khoảng 7·10³ đến 1.7·10⁴, nên sai khác tương đối khoảng 1e−13, tức cỡ sai số làm tròn (BLAS đa luồng; hồi quy thiếu hạng 70/99, cond = inf).
- Chờ Đức quyết ngưỡng.
- Song song đã viết: nháp `docs/math_drafts/eps_uub.md`, `src/analysis/eps_uub.py`, `tests/test_eps_uub.py` (2 test đạt), `scripts/compute_eps_uub.py` (chưa chạy, cần W_c). Phép kiểm hình học S1 (không cần critic): ε lớn nhất để S1 còn khả thi là 1.13 m (Case 1) và 1.14 m (Case 2), với δ_e của BV2.

## 7/12/2026: GHI TRƯỚC bản mô phỏng cuối (B1, Đức duyệt; DECISIONS.md K1–K6). Ghi trước khi chạy, không sửa sau khi có số

Cấu hình: `config/experiments/final.yaml`.

- **Phương pháp (7):**
  - `brake_exact_bv2_nofilter` ("Ours, mode (b), no follower filter", chính);
  - `brake_exact_def` ("Ours, mode (a)");
  - `fixed_cbf`, `percbf`, `qp_b13` (baseline, tham số mặc định, không chỉnh);
  - `brake_b13` (ablation);
  - `brake_bff_bv2` (bản phân tán).

  Bỏ "Ours, mode (b)" có lớp dự phòng.
- **Lưới:** Case 1, Case 2 × S1, S2, S2b × (10 seed IRL + M1) = 462 lượt.
- **Biên:** d_safe + L_w(ε_UUB + δ_e), cùng một ε_UUB cho mọi phương pháp (K1, K3), lấy từ `results/eps_uub.json`. Hình học kịch bản theo kết quả Cổng A (K2).
- **Chỉ số báo:**
  - an toàn (tỉ lệ lượt), khoảng cách nhỏ nhất tới bờ, vật cản và giữa các tàu;
  - thời gian qua, s_min, số lượt kẹt;
  - ε đo so với ε_UUB;
  - ‖Π_nom‖ max.

  S2b vẫn báo đủ.
- **A1, K4:** ngưỡng kiểm W_a đổi thành tương đối ≤ 1e−10 × max|W_a|. Chạy lại `run_irl.py all --critic` (4 worker).

## 7/12/2026: giai đoạn 3, A1–A3 xong, ⛔ Cổng A (`results/eps_uub.md`, `results/eps_uub.json`)

**A1 (K4):** 20/20 seed đạt ngưỡng tương đối. Sai khác lớn nhất là 1.1e−12 × max|W_a|. Đã lưu `results/moc5_irl/<case>_seed<s>_Wc.npz` (W_c, W_d, W_a); mọi lượt chạy vẫn dùng W_a cũ.

**A2:** nháp `docs/math_drafts/eps_uub.md`, đã cập nhật mục 8 theo K5. Các chặn dùng:
- chặn nhiễu đúng theo mô hình: sup‖δ‖² = 27.37 (chặn thô 30.41);
- ngưỡng chính xác r\*;
- chặn vị trí b_pos (chiếu tập mức lên vị trí), và b_pos(GT1) dùng Giả thiết 1 của Paper A theo Q5.

**A3:**
- Code: `src/analysis/eps_uub.py`, `tests/test_eps_uub.py` (2 test đạt), `scripts/compute_eps_uub.py`.
- Đã chạy 96 lượt kiểm IRL có ghi X (`results/eps_uub_checks.json`): 7 phương pháp × 6 (case, kịch bản) ở seed đại diện, cộng mode (b) với cả 10 seed.

**ε_UUB = b_pos(GT1), max theo seed (chỉ các seed có chặn):**

| | chỉ mode (b) | miền riêng | miền chung (K3) | ε đo max | S1 cho phép |
|---|---|---|---|---|---|
| Case 1 | 8.08 m | 12.9 m | 15.2 m | 0.89 m | 1.13 m |
| Case 2 | 10.6 m | 10.9 m | 20.4 m | 0.45 m (ta) / 1.95 m (mọi pp) | 1.14 m |

Nguồn của độ lớn:
1. **Sàn của (D):** r\* ≥ γD̄/√q ≈ 2.6 m kể cả khi critic hoàn hảo; đo được r\* = 3.3–12 m.
2. **ρ̄ lớn:** critic học được không thỏa (D) dọc quỹ đạo thật.
   - Mode (b): ρ̄ = 321 (Case 1) và 1.95e3 (Case 2, seed 5, S2b).
   - Miền chung: ρ̄ = 2.0e3 (Case 1) và 7.3e3 (Case 2), lớn nhất ở percbf Case 2 S2, nơi ‖υ_d‖ tới 10.8 m/s. Dữ liệu học chỉ có u_d ∈ [5, 6.3], v_d = ω_d = 0.
   - So sánh: γ²D̄² = 684.
3. **Phần bù và phần chéo của P** (αV₀⁺, ‖P_zυ‖U), cùng P_zz lệch (λ ≈ 0.07–0.2 theo vận tốc, 25–100 theo vị trí và hướng).

**Critic không xác định dương ở phần lớn seed:** P_zz có trị riêng âm (tới −42) ở Case 1 seed 2, 4, 5, 6, 7, 9 và Case 2 seed 0, 1, 2, 4–9. Các seed này **không có chặn UUB nào**; số ở bảng trên chỉ lấy trên 4 seed (Case 1) và 1 seed (Case 2). Nguyên nhân có thể là hồi quy thiếu hạng (70/99).

**Hình học:**
- Với mọi ε_UUB ở trên, S1, S2, S2b đều không khả thi. Ví dụ σ_pair = 3.6 > 1, nghĩa là đích danh định đã vi phạm d_min + 2ε.
- Bước (2) của K2 (phóng cả cảnh theo k): cần k = 6.7 (Case 1, mode (b)) đến 14.7 (Case 2, miền chung). Khi đó d̄ danh định 60–130 m và nửa bề rộng đoạn hẹp 24–72 m.

**Kết luận cho Cổng A:**
- Bước (1) và (2) không đưa được ε_UUB về mức dùng được với kịch bản hiện tại.
- Muốn đi tiếp theo K1 thì cần bước (3), hoặc một quyết định khác. Chờ Đức.

## 8/12/2026: K7, ε_cal cho bản cuối, chạy B2 (quy trình ghi trước khi có số)

- **K7** (thay K1): trong định lý, ε là tham số; ε_UUB giữ làm hệ quả của Định lý 1 Paper A (`docs/math_drafts/eps_uub.md`, mục 9). Mô phỏng dùng ε_cal. ε_UUB (miền riêng, b_pos(GT1)) chỉ là cột đối chiếu trong bảng.
- **Theo tin nhắn của Đức:** mỗi phương pháp tự hiệu chuẩn ε của mình bằng cùng một quy trình. DECISIONS.md K7 có câu "ε_cal, chung cho mọi phương pháp (K3)"; đã báo Đức chỗ vênh này.
- **Quy trình** (`results/paper/chain_final.sh`):
  1. **Bước 1:** `config/experiments/calib_final.yaml`, cùng thư mục `results/paper/calib/`, nên chỉ chạy 132 lượt thiếu: mode (b) không bộ lọc tự hiệu chuẩn (trước đây mượn ε của nohaz), và 7 phương pháp × Case 2 S2b. `eps.json` từ nay được gộp, không ghi đè.
  2. **Điểm bất động cho khóa cũ trượt A3 ở calib_verify** (`scripts/calib_fixpoint.py`): ε ← max(ε_cal, 1.1 × max ε đo).
     - Case 1 S2b IRL brake_b13: 0.493 → 0.554;
     - qp_b13: 0.493 → 0.562;
     - brake_bff_bv2: 0.471 → 0.983.
  3. **B2** = `config/experiments/final.yaml` (462 lượt, ε_cal), đồng thời là lượt kiểm A3.
  4. Khóa trượt A3 trong B2 được nâng ε một vòng và chạy lại riêng các lượt của khóa đó. Nếu vẫn trượt thì dừng và báo Đức.

### 8/12, kết quả B2 (`results/paper/final/table.md`, `table.tex`; 462 lượt; chuỗi 23:35 → 01:06)

**Hiệu chuẩn:**
- Bước 1 cho 132 khóa thiếu. Mode (b) không bộ lọc: ε_cal = 0.473–0.489 (IRL), 0.144 (M1). Case 2 S2b: fixed_cbf và percbf 1.732, các phương pháp còn lại 0.478–0.484.
- Điểm bất động cho 3 khóa cũ: xem mục trên.
- **B2: A3 đạt 462/462 lượt.** `calib_fixpoint.py final` báo "no change", nên không có khóa nào phải lặp và không còn khóa trượt.

**An toàn (t ≥ T0, tàu thật):**
- Mọi phương pháp của ta và baseline percbf, qp_b13: 11/11 ở mọi kịch bản.
- fixed_cbf: 0/11 ở S1, S2 của cả hai case (bờ/vật cản −0.98, −1.98, −2.57, −1.98 m), an toàn ở S2b.

**Mode (b) không bộ lọc, IRL (bờ/vc min; giữa tàu min; t qua; s min):**

| | bờ/vc min | giữa tàu min | t qua | s min |
|---|---|---|---|---|
| C1 S1 | 2.14 | 2.99 | 30.95 | 0.36 |
| C1 S2 | 1.80 | 3.15 | 18.37 | 0.39 |
| C1 S2b | 1.75 | 3.16 | 18.51 | 0.39 |
| C2 S1 | 2.22 | 2.96 | 30.34 | 0.36 |
| C2 S2 | 3.77 | 3.13 | 17.58 | 0.39 |

- ‖Π_nom‖ max 2.0–2.9: không bão hòa, bộ lọc follower 0 %.
- So với mode (a) và qp_b13: các phương pháp đó qua S1 nhanh hơn (28.3–28.9 s, so với 30.3–31.0 s) và co ít hơn (0.53–0.57), nhưng sát bờ hơn (1.42–1.69 m) và Π_nom bão hòa ở 5.
- S2: Case 1 mode (b) qua nhanh nhất trong các phương pháp an toàn (18.4 s, so với 19.9 s của mode (a), brake_b13, qp_b13 và 29.9 s của percbf). Case 2: mode (a), brake_b13 và qp_b13 nhanh hơn một chút (17.3 s so với 17.6 s); percbf 34.0 s.

**Bất lợi (nguyên tắc 3):**
1. **Case 2 S2b: mọi phương pháp co giãn đều kẹt 11/11 lượt** (mode (b), mode (a), bff, brake_b13, qp_b13). Leader dừng an toàn: κ → 0 từ khoảng 15 s, ξ_end ≈ 69 m, vẫn an toàn.
   - Nguyên nhân hình học: ở Case 2, tàu 3 chỉ cách trục tâm 3.18 m. Co giãn quanh tâm với σ ∈ [0.35, 1] chỉ dời tàu 3 được ≤ 2.07 m, nhỏ hơn R + biên ≈ 3.5 m. Vì vậy không có σ nào cho đường đi khả thi (`compute_eps_uub.geometry`: S2b = không khả thi với mọi ε).
   - fixed_cbf và percbf qua được (18.3 s), vì bộ lọc follower đưa tàu 3 vòng qua vật cản. Đổi lại lag tới 29–50 m và ε_cal 1.73.
   - Đây là giới hạn đã biết: thoát kẹt không được bảo đảm (rem:rate (d)), và co giãn đồng dạng không tránh được vật cản sát trục tâm. Kịch bản Case 2 S2b mới thêm theo plan, chọn agent = 3 như Case 1 mà chưa kiểm hình học.
2. **Case 1 S2b, bản phân tán (bff) với IRL: kẹt 10/10.** ε của nó bị điểm bất động nâng lên 0.983 (do lượt calib_verify có ε đo 0.894), nên biên lớn và đội nằm ngoài ranh giới kẹt. Bộ lọc can thiệp 93.8 %. Với M1 (ε 0.162) thì qua.
3. **ε_UUB (miền riêng) = 12.9 m (Case 1) và 10.9 m (Case 2)**, so với ε đo 0.43–0.45 m, tức bảo thủ khoảng 25–30 lần.

**Hình** (`results/paper/figs/`, bản chọn ở `docs/figures/paper/`):
- `fig_case2_S1_IRL` (mode (b), mode (a), Fixed);
- `fig_case1_S2_IRL` (mode (b), mode (a), Per-leader);
- `fig_case2_S2b_IRL` (chỗ kẹt);
- `fig3_leader_case{1,2}` (s, κ, β, tốc độ đổi so với giới hạn);
- `fig4_tracking_eps` (‖p − p_d‖ của 10 seed so với ε_cal và ε_UUB);
- `fig5_montecarlo`.

Script: `scripts/plot_paper.py` (màu cố định theo phương pháp, thêm `--out`), `scripts/plot_paper_extra.py`, `scripts/table_tex.py`.
