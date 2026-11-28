# Mạch nguồn USB-C PD dùng CH224Q (5/9/12/20/28 V)
> Cập nhật: 2026-11-28 · Nguồn: SCH_Schematic_2026-11-26.pdf, USB-C Advanced Power Supply - Schematic.pdf (FEDEVEL, V1.0) · session chat · Liên quan SPEC: — · PLAN: —

## Câu hỏi
Đọc và phân tích schematic "USB-C Advanced Power Supply" trong project mach-nguon-tich-hop.

## Trả lời ngắn
Đây là board "PD trigger / PD sink": CH224Q thương lượng USB PD với adapter để adapter đẩy VBUS lên 5/9/12/20/28 V (chọn bằng DIP switch), VBUS đưa thẳng ra cầu đấu J2. LDO TPS70933 tạo 3,3 V cho pull-up và mạch LED. Một LED đỏ báo lỗi (PG), 5 LED xanh báo mức áp đã chọn qua mux MC14051.

## Giải thích

### Các khối
| Khối | Linh kiện | Chức năng |
|---|---|---|
| Cổng USB-C | J1 (16 pin), C1, C2 100 nF, D1/D2 GG0402052R542P | VBUS → +V_USB; CC1/CC2 → CH224Q; D+/D− (gộp 2 hướng cắm) → DP/DM; D1/D2 chống ESD cho D+/D− |
| Bộ điều khiển PD | U1 CH224Q, C3 1 µF (VHV) | Thương lượng PD/EPR trên CC; đọc CFG1..3 để chọn áp; PG open-drain |
| Chọn áp | SW1 DIP 3 vị trí, R4/R5/R6 10 kΩ kéo lên +3V3 | Gạt ON = kéo CFG xuống 0 |
| Nguồn 3,3 V | U2 TPS70933 (Vin tới 30 V, 150 mA), C6..C9 1 µF | EN chỉ nối tới R9 10 kΩ (NF) xuống GND, **không** nối IN |
| LED lỗi | R2 10 kΩ (pull-up PG), Q1 2N7002, LED1 đỏ + R1 1 kΩ | PG cao (chưa đạt/ lỗi) → Q1 dẫn → LED đỏ sáng |
| LED báo áp | U3 MC14051 (mux 8:1), LED2..6 xanh + R10..R14 1 kΩ | Chân chung X = +3V3; A/B/C = CFG3/CFG2/CFG1; INH = PG |
| Ngõ ra | J2 Phoenix MKDSN 1,5/2-5,08, C4 100 nF | Chân 2 = +V_USB, chân 1 = GND |
| Thử nghiệm (NF) | R3 100 kΩ, R7 6,8 kΩ (CFG1), R8 1 kΩ (CC2), J3 header I2C | Cấu hình bằng điện trở / chế độ I2C |

### Bảng chọn áp (1 = hở, 0 = gạt ON xuống GND)
| CFG1 | CFG2 | CFG3 | Áp ra | Kênh mux (C B A) |
|---|---|---|---|---|
| 1 | X | X | 5 V | X4..X7 (nối chung → LED 5 V) |
| 0 | 0 | 0 | 9 V | X0 |
| 0 | 0 | 1 | 12 V | X1 |
| 0 | 1 | 1 | 20 V | X3 |
| 0 | 1 | 0 | 28 V | X2 |

28 V là mức EPR (PD 3.1): cần adapter EPR ≥ 140 W và cáp 5 A có e-marker EPR.

### Logic LED
- PG của CH224Q tích cực mức thấp: đạt áp → PG = 0 → Q1 tắt → LED đỏ tắt, đồng thời INH = 0 → mux bật → LED xanh tương ứng sáng.
- Chưa đạt/ lỗi → PG = 1 (qua R2) → LED đỏ sáng, INH = 1 → tắt hết LED xanh.
- Dòng LED đỏ ≈ (3,3 − 2,0) / 1 kΩ ≈ 1,3 mA. LED xanh còn cộng điện trở Ron của MC14051 ở VDD = 3,3 V (vài trăm Ω tới ~1 kΩ) → khoảng 0,5–1 mA, sáng mờ nhưng đủ báo.

### Công suất LDO
P = (Vin − 3,3 V) · I. Với Vin = 28 V, I ≈ 5 mA: P ≈ 0,12 W, SOT-23-5 (θJA ≈ 200 °C/W) tăng ≈ 25 °C, chấp nhận được.

## Áp dụng cho board này
Điểm mạnh: ít linh kiện, chọn áp bằng DIP, có báo lỗi và báo áp không cần MCU, tụ dùng loại 50 V (CL05B104KB5…, CL10B105KB8…).

Điểm cần lưu ý:
1. **Không có công tắc tải (load switch)**: VBUS nối thẳng J2. Khi cắm, tải nhận 5 V trước rồi mới nhảy lên áp đã chọn; nếu thương lượng thất bại, tải vẫn có 5 V. Nên thêm P-MOSFET/eFuse điều khiển bằng PG nếu tải nhạy.
2. **Không có TVS trên VBUS, không cầu chì, không chống ngược** ở ngõ ra. Cắm nóng, cáp dài có thể gây quá áp đột biến; ngõ ra ra cầu đấu nên dễ đấu ngược/ ngắn mạch.
3. **TPS70933 chỉ chịu Vin tối đa 30 V (khuyến nghị)**, ở 28 V EPR biên độ dự trữ chỉ ~2 V (28 V + 5 % = 29,4 V). Gai áp khi chuyển mức có thể vượt.
4. **CC1/CC2 không có ESD riêng**; chỉ D+/D− có D1/D2.
5. Dòng ra tới 5 A: đường VBUS/GND trên PCB và cầu đấu phải đủ rộng.
6. Khi dùng chế độ I2C (J3) thì CFG2/CFG3 là SCL/SDA, LED báo áp sẽ chập chờn/ sai và DIP phải để hở.
7. Tụ ngõ ra nhỏ (≈ 0,2 µF + tụ LDO): không có tụ bulk; nếu tải có dòng xung lớn nên thêm tụ bulk ở phía tải (giữ tổng ≤ 10 µF lúc cắm theo chuẩn USB nếu đặt trên board).

## Cần kiểm tra thêm
- ❓ Mức chịu áp tối đa chân VHV/VBUS/CC của CH224Q và bảng giá trị điện trở cho chế độ cấu hình một điện trở trên CFG1 (R3/R7) — đối chiếu datasheet CH224Q.
- ❓ Mục đích chính xác của R8 1 kΩ trên CC2 (giống Ra – tải VCONN của cáp) — tác giả ghi chỉ lắp khi biết rõ.
- Kết nối mux đã dò lại khi vẽ KiCad: X0→9 V, X1→12 V, X2→28 V, X3→20 V, X4..X7→5 V (khớp bảng chọn áp).
- ❓ Khi R9 không lắp, chân EN của TPS70933 để hở: cần xác nhận trong datasheet TPS709 rằng EN có pull-up nội (nếu không, LDO có thể không bật hoặc bật không ổn định).
