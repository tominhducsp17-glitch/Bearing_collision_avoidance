# Bảng đối chiếu mục (2)–(8)

## Cách đọc

- Mỗi ô ghi ngắn và trỏ về vị trí trong bài: số phương trình (n), định lý (Đl), nhận xét (Nx), mục (§).
- Chi tiết của từng bài nằm trong file ghi chú `<mã>.md` tương ứng.
- Ba bài ngoài phạm vi (Chen19, Zhang21, Yang26) không có trong bảng vì mọi ô đều là "không áp dụng".

## Các cột

| Cột | Mục trong ghi chú | Nội dung |
|---|---|---|
| (2) | Mô hình | Mô hình ở từng tầng |
| (3) | Kiến trúc | Ràng buộc an toàn đặt ở tầng nào, lên biến nào |
| (4) | Công cụ | Công cụ an toàn; ràng buộc cứng hay mềm |
| (5) | Bất định | Sai số bám, nhiễu, lấy mẫu rời rạc |
| (6) | Khả thi | Khả thi khi có giới hạn đầu vào |
| (7) | Deadlock | Phát hiện và thoát |
| (8) | Co giãn | Biến nào quyết định, ai quyết định |

## Bảng

| Bài | (2) Mô hình | (3) Kiến trúc | (4) Công cụ | (5) Bất định | (6) Khả thi | (7) Deadlock | (8) Co giãn |
|---|---|---|---|---|---|---|---|
| **PaperA_Duc26** | Tàu 3 bậc tự do, M, C, D, δ không biết (1); tham chiếu tích phân kép (10)–(11); leader tịnh tiến hằng (GT1) | 2 tầng: bearing (13), rồi backstepping + H∞ IRL (16), (21), Tt2. **Không có an toàn** | Không có | Chỉ UUB của Z (Đl1), không có bán kính số; δ bị chặn | Không có chặn đầu vào | Không | β(t) lập trình trước ở leader (9), (63) |
| **PaperB_Duo26** | Vị trí P̈ = −G − F + U + D (1), bão hòa (2)–(3); tư thế (4); DOB (16)–(17) | Bộ lọc QP ở tầng vị trí, lên U_p (lệnh gia tốc) (54); mỗi QUAV tự giải | HOCBF thay đổi theo thời gian, bù nhiễu bằng D̂ − ‖·‖E_D (34); RFCS-CBF = thể tích cầu Chebyshev (44)–(49); cứng + slack (54c) | DOB với chặn E_D(t), không cần chặn nhiễu (Đl1, Nx3); không xét lấy mẫu | Đl3 "luôn khả thi", nhưng slack (54c) làm mất bảo đảm (Nx6); (45) ghi r thay r³ | Q_i = 0 (57)–(58); xoay đích π/5 (59); không Zeno (Nx7) | Không có đội hình; điểm đích do từng QUAV xoay |
| **Li26** | Tích phân bậc 1 ṗ = v; tâm p0 cho trước (1) | 1 tầng; tọa độ cực quanh p0; an toàn lên ρ_i (8)–(9) | Barrier log trong chi phí tối ưu phân tán (9)–(10); **mềm** | Không xét; chỉ sai số DAC (Bđ2) | Không có chặn đầu vào | Không | **ρ̃_i do tối ưu phân tán quyết định** (20), đồng thuận Lρ̃ = 0; α chỉnh mức co (Nx2) |
| **Lyu24** | Tầng cao tích phân kép rời rạc, có chặn u_r (10)–(11); tầng giữa động học LOS (16); tầng thấp ASV bất định + nhiễu (9) | 3 tầng: vật cản tĩnh ở tầng cao lên quỹ đạo dự báo (14)–(15); vật cản động và tàu khác ở tầng giữa lên lệnh vận tốc (24)–(26) | CBF rời rạc trong MPC (CNO) (14); CBF bậc 1 trong QP (25); đội hình mềm qua slack δ_ij (12) | ISS và quan sát thời gian hữu hạn (Bđ2–4); Đl1 coi an toàn của tàu thật là của lệnh, **không bù sai số bám** | Có chặn u_r ở tầng cao, không có định lý khả thi | Không | Không; đội hình lệch qua slack |
| **WangP26** | UAV động học + autopilot bậc 1 bất định (1)–(2); hệ sai số (11), GT1 | 1 tầng; an toàn lên sai số bám e_i (5), (12) | Barrier (17) **trong chi phí** ZS game, κ_i (18); chặn đầu vào bằng phạt tanh (16) | Nhiễu = người chơi max; Đl1 cho u*, Đl3 UUB cho û. **Bất đẳng thức tam giác chuyển ràng buộc cặp thành chặn sai số** (Nx1, (6)–(10)) | Chính sách tanh tự nằm trong chặn; không có định lý "an toàn trong chặn" | Không | Không; vùng an toàn k_i(t) theo khoảng cách tức thời (10) |
| **Cohen24** | FOM tổng quát (2); ROM ẏ = f + gv + d (5), thí dụ tích phân bậc 1 | 2 tầng: CBF ở ROM lên lệnh v; interface hộp đen ở FOM | CBF dạng ISSf (13), cứng; barrier ghép B = h − V/µ (14) | **Simulation function V của bộ bám** (8)–(9); Đl2 với λ ≥ α + εµ/(4ρ) (18); d bị chặn bởi δ | Không xét (chỉ nhắc [4]) | Không | Không |
| **Wang17** | Tích phân kép phẳng, ‖v‖∞ ≤ β, ‖u‖∞ ≤ α (4) | Bộ lọc QP lên gia tốc u; tập trung (9), (11) và phân tán (12) | ZCBF dạng phanh (6), κ = γh³; relaxed ZCBF (13); CBF khả thi (15)–(16); cứng | Không xét nhiễu và sai số; ZCBF bền (§VI) | QP có thể rỗng (sau (8)); **phanh lai (17), Đl VI.2**; Bảng III | Định nghĩa VII.1; phân loại bằng LP độ rộng δ_LP; nhiễu loạn nhất quán; Mđ VII.1 (loại 1, 2) | Không; đội hình bị biến dạng gần vật cản (§VIII-B) |
| **Xiao19** | Affine tổng quát (2); ví dụ ACC (24)–(26) | 1 tầng QP: CLF mềm + HOCBF + chặn u (39) | HOCBF (11)–(14), có bản thay đổi theo thời gian; hệ số phạt p_i (23); cứng | Không xét; QP theo ZOH Δt nhưng không phân tích | Xung đột với u_min (§III-E-2); chọn p nhỏ, heuristic; Nx2: nếu ψ0 = 0, ψ̇0 < 0 thì không chọn được α | Không | Không áp dụng |
| **Breeden21** | Affine tổng quát (1); U compact | 1 tầng QP (20) | CBF + margin rời rạc ν (5), (7); bốn dạng ν0–ν3; cứng | **Lấy mẫu ZOH**: controller margin, physical margin δ(T) (Đn1–2); Đl1–4 | Không có định lý; margin lớn làm mất khả thi (§IV) | Không | Không áp dụng |
| **Ames19** | Affine tổng quát (1) | CBF-QP 1 tầng; CLF-CBF-QP có slack | CBF (7); CBF nghịch đảo (Nx3); CBF mũ (§IV); h_s = ‖Δp‖² − Δ² (25); cứng | C ổn định tiệm cận (Nx6); trích [22] | **h dựng từ thao tác né β, nên β luôn khả thi (12), Đl4**; SOS (Mđ5) | Không | Không áp dụng |
| **Liu24** | Quadrotor vị trí và tư thế (15), (19); v_max, a_max | Lực APF cộng vào lệnh vị trí (§3.2) | APF Morse (thế → ∞ ở d_min), g_o theo vận tốc vật cản, thế phụ; **mềm** | Không xét; không có chứng minh an toàn | Không có định lý | "Cực tiểu cục bộ", thoát bằng nhiễu ngẫu nhiên D_rov (39) | Không; đội hình vỡ rồi tái lập |
| **Gu23** | ASV thiếu cơ cấu chấp hành + ESO thời gian cố định | QP phân tán trên lực của **tàu thật** (31) | ISSf-CBF tàu–tàu (28) và tàu–vật cản (30); cứng | ESO → ISSf (Đl1) | Chặn đầu vào trong QP; **không có khả thi** | Không | Không |
| **Jiang24a** | ASV, động lực không biết, bộ dự báo mờ thời gian hữu hạn | QP trên lực của **tàu thật** (64) | **ISSf-HOCBF** (Đn9) tàu–tàu và tàu–vật cản; cứng | Sai số dự báo → ISSf (Đl1–2) | Chặn đầu vào; không có khả thi | Không | Không (bán kính cố định) |
| **Jiang24b** | ASV + bộ dự báo mờ; dẫn đường động học | **Command governor**: QP trên **lệnh vận tốc** (37), rồi tầng động lực bám | 3 loại CBF (rẽ phải/trái, tăng/giảm tốc) (32)–(36); cứng | Đl1 coi bám lệnh là an toàn, **không bù sai số bám** | Chặn vận tốc + lực (đổi thành chặn trạng thái); không có khả thi | Không | Không có biến; "co khi né vật cản" chỉ là hệ quả |
| **Cong25** | ASV đủ cơ cấu chấp hành bậc 2 (7) + bộ dự báo nơ-ron | CLF-CBF backstepping, QP (46) trên tàu thật | ISSf-CBF + h_{i2} = h − ‖s‖²/2ξ (40); cứng | Sai số dự báo → ISSf (49) | Chặn đầu vào; không có khả thi | Không | Không; **không có tàu–tàu** |

## Nhận xét chéo [suy luận]

- [suy luận] **Vị trí ràng buộc an toàn.** Chỉ Lyu24, Jiang24b và Cohen24 đặt ràng buộc an toàn ở tầng tham chiếu, với tầng thực thi khác mô hình. Trong ba bài này, chỉ Cohen24 có chứng minh tính tới sai số bám. Wang17, Paper B và Ames19 đặt CBF trực tiếp lên hệ được điều khiển.
- [suy luận] **Biến co giãn.** Chỉ Li26 có biến co giãn do thuật toán quyết định theo vật cản. Li26 phạt mềm, dùng tích phân bậc 1, và không xét va chạm giữa tác tử.
- [suy luận] **Khả thi có chứng minh.** Có ba cách trong tập tài liệu: phanh lai (Wang17); h dựng từ thao tác né (Ames19 §III); RFCS-CBF (Paper B), cách này bị slack làm yếu. Không bài nào có định lý khả thi cho nhiều ràng buộc cộng chặn gia tốc mà không dùng chế độ chuyển mạch.
- [suy luận] **Deadlock.** Chỉ Wang17 và Paper B có phát hiện hình thức. Cả hai thoát bằng cách đổi lệnh danh định hoặc đích, không bằng đổi hình dạng đội hình.

- [suy luận] **Khả thi trong nhóm Peng.** Cả 4 bài (Gu23, Jiang24a, Jiang24b, Cong25) đều có chặn đầu vào trong QP. Không bài nào có định lý khả thi.
