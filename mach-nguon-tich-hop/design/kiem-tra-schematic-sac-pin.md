# Rà soát schematic: thông số linh kiện so với datasheet (bản sạc pin 3S + USB-C ra)
> Cập nhật: 2026-11-29 · Nguồn: [DS:CN3703] Rev.1.2, [DS:BM3451] WI-D06-J-0036, [DS:LM2596] SNVS124G, [DS:TPS709] SBVS186H, session chat · Liên quan SPEC: — · PLAN: —

## Câu hỏi
Schematic và PCB đã đồng bộ chưa? Schematic đã đúng thông số chưa?

## Trả lời ngắn
- **Đồng bộ:** 121/121 linh kiện, không lệch giá trị, DRC 0 lỗi lệch board/schematic, ERC 0 lỗi (đo bằng KiCad 10.0.7).
- **Đã sửa 3 chỗ:**
  - R15 0,13 Ω tỏa 0,31 W, vượt 0,25 W của cỡ 1206 → đổi sang 2010 (0,75 W).
  - D7 SMAJ5.0A có Vrwm 5,0 V, thấp hơn VBUS tối đa 5,5 V → đổi sang SMAJ6.0A.
  - R40/R41 ghi rõ dung sai 1 %.
- **Còn lại** đều đạt; một số điểm cần lưu ý ở mục cuối.

## Giải thích (kiểm từng khối)

### CN3703 (sạc pin 3S)
| Hạng mục | Thiết kế | Yêu cầu datasheet | Kết quả |
|---|---|---|---|
| VCC | 20 V | 7,5–28 V (tuyệt đối 30 V) | ✅ |
| Dòng sạc | RCS 0,13 Ω → 1,54 A | ICH = 0,2 V / RCS | ✅ |
| Công suất RCS | 0,2 V × 1,54 A = 0,31 W | — | ✅ sau khi đổi sang 2010 |
| Dòng ngắt sạc | EOC nối GND → 0,141 A | IEOC = 1,278·(14350 + Rext) / (RCS·10⁶) | ✅ |
| L1 | 33 µH, Isat ≥ 2,5 A; đỉnh 1,54 + 0,51/2 = 1,8 A | Bảng 2: 30–40 µH | ✅ |
| Q2 AO4459 | VDS −30 V, VGS ±20 V | DRV kẹp VCC − 8 V; MOSFET logic level | ✅ Pd ≈ 0,09 W |
| D3/D4 SS34 | 40 V, 3 A | ≥ ICH, ≥ VCC | ✅ |
| Bù vòng | 470 pF / 120 Ω + 220 nF / 100 nF | Đúng như datasheet | ✅ |
| NTC | 10 kΩ B3435: 3,5 kΩ ở 50 °C, 32 kΩ ở 0 °C | Cửa sổ 0–50 °C | ✅ |
| LED trạng thái | (20 − 2) / 6,8 kΩ = 2,6 mA; 0,05 W | Chân hút 7–18 mA, chịu 30 V | ✅ |
| R16 20 kΩ | Xả dòng rò của D1 | Theo khuyến nghị "Sleep mode" | ✅ |

### BM3451 (bảo vệ pin 3S)
| Hạng mục | Thiết kế | Yêu cầu datasheet | Kết quả |
|---|---|---|---|
| Cấu hình 3 cell | SET = VC1 = VC2 = B− | Chart 5, Figure 6(c) | ✅ |
| Ngưỡng (bản VJDC) | Quá nạp 4,30 V / quá xả 2,50 V | > CV 4,20 V của CN3703; < ngưỡng nhỏ giọt 2,8 V/cell | ✅ |
| Rsense | 20 mΩ: OC1 5 A, ngắn mạch 40 A, quá dòng sạc 5 A | 1–20 mΩ (Bảng 6) | ✅ |
| RVCC/R3–R5 | 1 kΩ | 100–1000 Ω | ✅ |
| RB | 4,7 MΩ | 3–10 MΩ | ✅ |
| R6/R7 (DOIN/COIN) | 1 MΩ | 1–2 MΩ | ✅ |
| RVM | 220 kΩ | 10–500 kΩ | ✅ |
| RCO, RS | 10 MΩ | 5–15 MΩ | ✅ |
| RDO | 2 kΩ | 1–10 kΩ | ✅ |
| RTRH | 6,98 kΩ (= 2 × RNTC ở 55 °C) | 7 kΩ | ✅ |
| Điện trở xả cân bằng | 100 Ω: 41 mA, P = 4,2²/100 = 0,18 W, cỡ 1206 (0,25 W) | 10–200 Ω | ✅ |
| CVCC | 10 µF / 50 V | 10–100 µF | ✅ |
| C cell | 1 µF / 50 V | 0,1–10 µF | ✅ (xem lưu ý) |
| Tụ trễ | 0,1 µF → TOV = TOVD = 1 s, TOC1 = 0,2 s, TOC2 = 20 ms | 0,1 µF | ✅ |
| Q7/Q8 AO4406A | 30 V; VGS ±20 V; DO/CO ≤ 12 V | — | ✅ |
| Q4–Q6 2N7002 | 60 V / 115 mA; VGS ≈ 4 V | — | ✅ |
| OCCT, BALUP/BALDN, BAL1/2 | Để hở | Figure 6(c) cũng để hở | ✅ |

### LM2596 + lọc LC + USB-C ra
| Hạng mục | Thiết kế | Yêu cầu datasheet | Kết quả |
|---|---|---|---|
| VIN | VSYS 7,5–19,6 V | 7–40 V | ✅ |
| Cin | 470 µF / 35 V | ≥ 1,5 × VIN max = 30 V | ✅ |
| L2 | 47 µH, Isat ≥ 3,5 A | Bảng 9-3: Vin > 15 V, 3 A → 47 µH | ✅ |
| Cout | 330 µF / 35 V | ≤ 820 µF, low-ESR | ✅ |
| D6 SK54 | 40 V / 5 A | ≥ 1,25 × VIN; chịu ngắn mạch đầu ra | ✅ |
| Lọc sau | L3 2,2 µH + C30 100 µF polymer + 22 µF + 100 nF, nằm ngoài vòng FB | Mục 9.1.6: 1–5 µH | ✅ fc ≈ 10 kHz, khoảng −47 dB ở 150 kHz |
| Rp USB-C | 22 kΩ 1 % trên CC1/CC2 | Mức 5 V / 1,5 A theo chuẩn USB Type-C | ✅ |
| TVS D7 | SMAJ6.0A | Vrwm ≥ 5,5 V | ✅ sau khi sửa |

### Power path, TPS70933, CH224Q
| Hạng mục | Kết quả |
|---|---|
| Q3 có adapter | VGS = +0,2 V → tắt ✅ |
| Q3 không có adapter | VGS = −12,6 V (giới hạn ±20 V) → dẫn ✅ |
| D5 | SS34; dòng vào khoảng 0,63 A ở 20 V ✅ |
| TPS70933 EN để hở | ✅ Datasheet: EN có nguồn dòng 300 nA kéo lên, được để hở. **Không** nối EN vào VIN (EN tối đa 7 V). |
| TPS70933 tụ ra | 3 × 1 µF ≥ 2,2 µF ✅ |
| TPS70933 nhiệt | (20 − 3,3) V × 5 mA ≈ 0,08 W × 212 °C/W ≈ +18 °C ✅ |
| CH224Q đặt 20 V | CFG1 = 0, CFG2 = 1, CFG3 = 1, theo bảng chọn áp trên schematic ✅ |

## Áp dụng cho board này (lưu ý khi dùng)
1. **SW1 phải gạt 20 V.** Ở 28 V (cộng sai số 5 % = 29,4 V) đã vượt dải làm việc 28 V của CN3703.
2. **Adapter PD phải có mức 20 V, ≥ 2 A (khuyên 45 W).** Lúc vừa sạc pin vừa chạy tải, nguồn kéo khoảng 22 W (sạc) + 12,5 W (5 V/2 A) ≈ 35 W.
3. **USB-C J4 luôn có điện trên VBUS.** Chỉ cắm sang thiết bị nhận nguồn (board cảm biến).
4. **NTC RT1/RT2 đang đặt trên board**, nên đo nhiệt độ board chứ không phải pin. Muốn đo pin thật thì đưa NTC ra khối pin bằng dây.
5. **C13/C14 10 µF / 25 V cỡ 0603** chỉ còn khoảng 3–4 µF mỗi tụ ở 12,6 V. Vẫn chạy được, nhưng dùng 1206 sẽ ổn định hơn.
6. **F1 phải chịu ≥ 24 V.** BOM chưa có MPN cho F1.

## Cần kiểm tra thêm
- ✅ CH224Q đã đối chiếu với datasheet WCH V2.0 (`PCB/CH224_datasheet_V2.0_CN.pdf`): CFG1/2/3 = 0/1/1 → 20 V; CFG1 chịu tối đa 3,8 V (dùng +3V3 ✅); I2C chỉ hoạt động ở chế độ cấu hình bằng một điện trở. ❓ Hành vi khi adapter không có 20 V chưa được datasheet nêu.
- ❓ Datasheet BM3451 ghi tụ cell/CVCC "chịu > 50 V". Bản thiết kế dùng 50 V (pin chỉ 12,6 V). Nếu cần đúng chữ thì dùng tụ 100 V.
