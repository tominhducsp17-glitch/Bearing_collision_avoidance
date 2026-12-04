# Hình chọn lọc

Toàn bộ hình sinh lại được bằng các script trong `scripts/` (xem `docs/phase1_replication/replication_report.md`).

## Mốc 2: tầng cao riêng, tàu thật bám hoàn hảo tàu ảo

| Hình | Nội dung |
| --- | --- |
| ![](moc2/case1_kv0.1_trajectories.png) | Case 1 với **k_v = 0.1 như Paper A**: follower đi đường ngoằn ngoèo suốt 40 s; có lúc hai tàu cách nhau chỉ 0.29 m. |
| ![](moc2/case1_kv20_trajectories.png) | Case 1 với k_v = 20 (đã chọn): hội tụ trong khoảng 3 s, giữ hình vuông qua cả ba pha co giãn. |
| ![](moc2/case2_sweep_bearing_error.png) | Case 2, quét k_v: chỉ k_v = 40 dập được mode chậm (λ_min = 0.039). |
| ![](moc2/case1_sweep_min_distance.png) | Case 1, khoảng cách nhỏ nhất giữa hai tàu theo k_v. Cản kém thì tàu tiến sát nhau, đây là động lực cho phần CBF. |

## Mốc 3: chạy kín với plant thật và baseline M1 ([L21] (27) = (62) của Paper A)

| Hình | Nội dung |
| --- | --- |
| ![](moc3/case1_main_trajectories.png) | Case 1, M1: quỹ đạo và các ảnh chụp đội hình (so với Hình 3). |
| ![](moc3/case2_main_trajectories.png) | Case 2, M1 (so với Hình 14). |
| ![](moc3/case1_variants_bearing_error.png) | Sai số bearing của M1: cấu hình chính và các biến thể. ζ của Paper A cho RMSE gần như y hệt dù bám vận tốc kém: chỉ số bearing không nhạy với tầng thấp. |
| ![](moc3/case1_main_yaw.png) | Góc hướng: quá độ lớn ở 2 s đầu; xác lập ở khoảng 1.08 rad thay vì π/4, vì M1 không bù mô-men nhiễu δ_r. |
| ![](moc3/case1_main_zups_u.png) | Sai số vận tốc surge: xác lập khoảng δ_u/k_u ≈ 0.15 m/s (so với Hình 8). |
| ![](moc3/case1_main_tau_u.png) | Lực surge: khoảng 1100 N khi chạy đều, khớp mức lực ở Hình 9a. |



## Mốc 4: IRL trên bài toán đồ chơi

| Hình | Nội dung |
| --- | --- |
| ![](moc4/convergence.png) | Bài đồ chơi 2 chiều có nhiễu: Algorithm 2 (không dùng mô hình) trùng với phép lặp chính sách dùng mô hình ở từng vòng, và hội tụ về nghiệm ARE. |

## Mốc 6: Case 1 và Case 2, M1 so với IRL (10 seed)

Dải màu là min–max trên 10 seed IRL; đường xanh là seed đại diện (trung vị dưới của ε_max); đường cam là M1. Bảng số: `../moc6_table.md`.

| Hình | Nội dung |
| --- | --- |
| ![](moc6/case1_bearing_error.png) | Case 1: sai số bearing của IRL và M1 gần như trùng nhau (RMSE 0.117 so với 0.116). |
| ![](moc6/case2_bearing_error.png) | Case 2: giống Case 1. Sai số dao động quanh ngưỡng 0.01 ở các lần co giãn (t = 15 và 25 s), nên thời gian xác lập theo ngưỡng này không bền. |
| ![](moc6/case1_eps.png) | Bán kính sai số bám ε(t) = max_i ‖p_i − p_d,i‖: bị chặn ở mọi seed (≤ 0.6 m khi t ≥ 5 s), lớn hơn M1 (0.13 m). Đây là đầu vào của giai đoạn 2. |
| ![](moc6/case2_eps.png) | Case 2: ε ≤ 0.66 m khi t ≥ 5 s; đỉnh quá độ khoảng 0.85 m ở t ≈ 4 s. |
| ![](moc6/case1_tau_u.png) | Lực surge: đỉnh 10⁴–10⁵ N chỉ có ở bước t = 0 (ω_d nhảy bậc, nên z_r ≈ 7 rad/s); khi chạy đều thì khoảng 1100 N, giống M1. |
| ![](moc6/case2_tau_u.png) | Case 2, lực surge. |
| ![](moc6/case2_irl_trajectories.png) | Case 2, IRL seed đại diện: quỹ đạo (so với Hình 14). |

## Mốc 7: CBF giữa các tàu, kịch bản S0 (k_v = 0.1)

Bảng số: `../moc7_table.md`. Nét đứt là không lọc, nét liền là có CBF-QP.

| Hình | Nội dung |
| --- | --- |
| ![](moc7/case1_S0_min_distance.png) | Case 1: không lọc thì hai tàu tiến sát nhau tới 0.16 m (M1) và 0.24–3.6 m (IRL); có CBF thì ≥ 4.1 m ở mọi seed. |
| ![](moc7/case2_S0_min_distance.png) | Case 2, như trên. |
| ![](moc7/case1_S0_bearing_error.png) | CBF **giảm** sai số bearing (RMSE 1.43 → 0.41 với M1): HOCBF hãm vận tốc tiến lại gần, nên có tác dụng như thêm cản cho luật k_v = 0.1. |
| ![](moc7/case1_S0_intervention.png) | Mức can thiệp ‖Π − Π_nom‖, lên tới a_max. |
| ![](moc7/case1_S0_M1_none_traj.png) | M1, không lọc. |
| ![](moc7/case1_S0_M1_cbf_traj.png) | M1, có CBF. |

## Báo cáo tái tạo Paper A (28/11)

Sinh bằng `scripts/make_report_figures.py`; xem `../report_paperA.md`.

| Hình | Nội dung |
| --- | --- |
| ![](report/case1_overview.png) | Case 1, M1 so với IRL: quỹ đạo, sai số bearing, kích thước, ε(t), sai số vận tốc, lực surge. |
| ![](report/case2_overview.png) | Case 2, như trên. |
| ![](report/case1_yaw.png) | Góc hướng: IRL về gần π/4, M1 dừng ở khoảng 1.08 rad (không bù nhiễu). |
| ![](report/case1_learning.png) | Algorithm 2 kèm bước kiểm định: ‖Ŵ‖, sai số Bellman, chi phí kiểm định và vòng được chọn. |
| ![](report/case1_animation.gif) | Ảnh động Case 1, M1 và IRL chạy cạnh nhau. |
