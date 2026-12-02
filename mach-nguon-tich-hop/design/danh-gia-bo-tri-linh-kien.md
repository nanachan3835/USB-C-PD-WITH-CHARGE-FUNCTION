# Đánh giá vị trí sắp xếp linh kiện trên board (bản do người thiết kế tự xếp)
> Cập nhật: 2026-12-02 · Nguồn: đo trên `mach-nguon-tich-hop.kicad_pcb` hiện tại (board 50,8 × 97,5 mm); [DS:LM2596] mục 9.4 Layout; [DS:CN3703] hướng dẫn layout; [DS:BM3451] Rsense; [DS:TPS709] tụ ra; DRC KiCad 10.0 · Liên quan SPEC: — · PLAN: —
> **Chỉ đánh giá, không sửa gì trên board.**

## Câu hỏi
Vị trí sắp xếp linh kiện hiện tại đã ổn chưa? Lý do?

## Trả lời ngắn
**Chưa ổn.** Phần cơ khí và kiểm tra tự động đạt yêu cầu: không chồng courtyard, đầu nối ở mép board, pad nguồn nằm đúng vùng đồng. Nhưng có **4 lỗi nặng** phải sửa trước khi đi dây:

| # | Lỗi | Số đo | Mức |
|---|---|---|---|
| 1 | 4 lỗ vít MH1–MH4 **không còn trùng** mẫu lỗ board cảm biến (42,128 × 36,304 mm) | MH1–MH2 = 42,5; MH1–MH3 = 34,0; MH4 lệch MH3 5,5 mm theo trục y | 🔴 Không lắp chồng được |
| 2 | LM2596 (U5) xoay 180°: **tụ vào C18/C19 và diode D6 nằm xa chân VIN/OUT** | C18/C19 → VIN 19–20 mm; D6 → OUT 10,9 mm; GND của D6 ↔ GND của C18 24,6 mm | 🔴 Vòng nóng rất lớn |
| 3 | CN3703: **tụ vào C10/C11 cách Q2 22–25 mm** | C10.1 → Q2 S 22,4 mm; GND D4 ↔ GND C10 21,2 mm | 🔴 Vòng nóng rất lớn |
| 4 | BMS: **điện trở shunt R37 nằm xa Q7** | R37.2 → Q7 S 22 mm; dây đo R37 → U6.14 24,5 mm | 🔴 Đường 5 A dài, đo dòng sai |

Ngoài ra còn 7 điểm cần cải thiện (mức 🟠) và một số điểm đã tốt (🟢). Chi tiết ở dưới.

## Giải thích

### Tiêu chí dùng để chấm
- **Vòng dòng xung** (tụ vào → khóa → diode → GND của tụ): càng nhỏ càng tốt, mỗi đoạn nên ≤ 3–5 mm. Gai áp V = L·di/dt; mỗi 1 mm dây khoảng 1 nH. Ví dụ 20 nH × 2 A / 20 ns = 2 V gai. Diện tích vòng lớn thì EMI lớn.
- **Tụ lọc nguồn IC:** ≤ 2–3 mm tới chân.
- **Dây đo Kelvin** (shunt → IC): ngắn, đi cặp. Dây dài thì dễ nhiễm nhiễu, làm sai ngưỡng dòng.
- **Đường dòng lớn:** càng ngắn càng tốt, vì sụt áp và tỏa nhiệt tỉ lệ với chiều dài.
- **Cơ khí:** lỗ vít đúng mẫu; đầu nối ở mép board, cách mép đúng rule.

### 🔴 1. Lỗ vít (MH1–MH4)
- Vị trí đúng (tính từ góc board): (4,336; 4,336), (46,464; 4,336), (4,336; 40,640), (46,464; 40,640). Đây là mẫu lỗ của board cảm biến.
- Hiện tại:
  - MH1 (4,26; 4,00), MH2 (46,76; 4,00);
  - MH3 (3,76; **38,00**), MH4 (47,26; **32,50**).
- Hai board sẽ không bắt vít chồng lên nhau được. Nếu khoan theo bản này, board phải làm lại.

### 🔴 2. Khối buck LM2596
- U5 đang xoay 180°, nên hàng chân (VIN, OUT, GND, FB, ON/OFF) quay sang **phải** (x 31,25). Tab tản nhiệt GND quay sang trái.
- Nhưng C18 (470 µF), C19 và D6 lại nằm **bên trái**, phía sau tab:

| Đoạn | Hiện tại | Nên có |
|---|---|---|
| C19.1 → U5 VIN | 19,1 mm | ≤ 3 mm |
| C18.1 → U5 VIN | 19,6 mm | ≤ 5 mm |
| U5 OUT → D6 cathode | 10,9 mm | ≤ 3 mm |
| D6 anode (GND) ↔ C18 GND | 24,6 mm | ≤ 5 mm |
| D6 → L2.1 | 8,9 mm | ≤ 5 mm |
| L2.2 → C20.1 | 11,5 mm | ≤ 5 mm |

- **Lý do quan trọng:** [DS:LM2596] mục 9.4 yêu cầu tụ vào và diode bắt (catch diode) đặt sát IC, dây ngắn và rộng. Vòng C_in → khóa trong IC → D6 → GND có dòng nhảy 0 ↔ 2–3 A mỗi chu kỳ 150 kHz. Vòng dài khoảng 50 mm (≈ 50 nH) sẽ sinh gai áp vài volt trên chân VIN/OUT, làm IC chạy sai và phát nhiễu mạnh.
- **Hướng sửa:** xoay U5 về 0° (chân quay sang trái, về phía C18/C19), như bố trí trước. Hoặc giữ 180° nhưng dời C19, C18 và D6 sang phải, sát hàng chân. FB đang nằm gần C20/L2, có thể giữ.

### 🔴 3. Khối sạc CN3703
| Đoạn | Hiện tại | Nên có |
|---|---|---|
| C10.1 / C11.1 → Q2 S | 22,4 / 25,2 mm | ≤ 3–5 mm |
| D4 anode (GND) ↔ C10 GND | 21,2 mm | ≤ 5 mm |
| Q2 D → D3 → D4 → L1 | 3,6 / 3,5 / 5,0 mm | 🟢 tốt |
| L1.2 → R15.1 (CSP) | 12,2 mm | ≤ 5 mm |
| R15 → U4 chân 13/14 (Kelvin) | 6,7 / 7,2 mm | ≤ 4 mm, đi cặp |
| U4 DRV (16) → Q2 G (4) | 14,1 mm | ≤ 8 mm |

- **Lý do:** C10/C11 cấp dòng xung cho Q2 khi khóa đóng. Hiện chúng nằm ở y 31–34, gần khu USB-PD, trong khi Q2 ở y 51,6. Vòng nóng vì vậy kéo dài hơn 20 mm. Đoạn Q2 → D3 → D4 → L1 thì gọn, tốt.
- **Hướng sửa:** đưa C10/C11 về sát chân S của Q2 (pad + quay về Q2). Kéo R15 lại gần L1.2 và U4, giữ hai dây CSP/BAT đi song song.

### 🔴 4. Khối BMS: shunt R37
- Đường dòng xả/sạc (tới 5 A khi ngắt quá dòng): J6.2 (B−) → R37 → Q7 → Q8.
  - J6.2 → R37.1: 8,2 mm 🟢;
  - **R37.2 → Q7 S: 22 mm** 🔴, vì R37 nằm ở y 63–69, phía dưới J6, còn Q7 ở y 47.
- Dây đo R37.2 (BMS_N) → U6 chân 14: 24,5 mm.
- **Lý do:** [DS:BM3451] đo dòng qua áp trên Rsense 20 mΩ. Đường 5 A dài thêm 22 mm thì nóng và sụt áp. Dây đo dài thì dễ nhiễm nhiễu, làm sai ngưỡng quá dòng (OC1 = 100 mV, tức 5 A × 20 mΩ).
- **Hướng sửa:** đặt R37 giữa J6.2 và Q7, theo thứ tự J6 → R37 → Q7 → Q8 trên một đường thẳng. Đặt U6 chân 14 gần R37.2.

### 🟠 Các điểm cần cải thiện
1. **J1 (USB-C vào) sát mép quá:** pad vỏ SH ở x 0,35. DRC báo 2 lỗi `copper_edge_clearance`. J1 cần dịch phải khoảng 0,7 mm (trước đây ở x 2,14).
2. **Tụ ra LDO U2 (C7–C9) cách chân OUT 8,4–9,7 mm.** [DS:TPS709] khuyên tụ ra sát chân OUT. Nên kéo ít nhất 1 con về ≤ 3 mm.
3. **Tụ lọc đầu ra C30 (100 µF) cách L3.2 khoảng 46 mm** (L3 ở mép phải, C30 ở mép trái). Mạch lọc LC chỉ có tác dụng ở tần số cao khi tụ đặt ngay sau cuộn L3. Dòng hiện đi qua lớp In2 +5V_OUT, nên vẫn chạy được, nhưng độ suy giảm nhiễu kém hơn tính toán (−47 dB).
4. **C26 (tụ trễ TOV) và R33 (220 kΩ ở chân VM) cách U6 16 / 13 mm.** Đây là nút trở kháng cao, nên kéo lại gần U6.
5. **Tụ bù CN3703 (C15, C17, R17) cách chân COM 8–10,6 mm.** Nút bù trở kháng cao, dây dài thì dễ dính nhiễu từ nút SW.
6. **F1.2 (P+) cách vùng P+ khoảng 10 mm**, và cách R15.2 33 mm. Phải đi cầu P+ ở lớp ngoài, đã biết từ trước.
7. **Vùng GND In1 vẽ vượt mép trên board** (y −6,45). Phần thừa bị cắt khi đổ đồng nên vô hại, nhưng nên sửa cho gọn.

### 🟢 Những điểm đã tốt
- DRC: **0 chồng courtyard**, 0 lỗi lệch schematic. Các lỗi còn lại là via 0,61 mm trên net nguồn, via và dây chưa nối, và cảnh báo in lụa.
- Pad nguồn nằm đúng vùng In2: chỉ còn F1.2 và U4.15 nằm ngoài vùng cùng net, đều là nhánh đã biết.
- Đầu nối ở mép: J1 trái, J2 phải, J5/J6 trái, J4 mép dưới; MH5/MH6 cách mép dưới đúng 4,336 mm.
- Vòng SW của CN3703 (Q2 → D3 → D4 → L1) gọn, 3,5–5 mm mỗi đoạn.
- Cột lọc RC của BMS (R22–R25, C22–C25, R34–R39, C27–C29) cách chân U6 5–9 mm, chấp nhận được.
- L3 đặt sát L2.2 (4,8 mm).
- Board ngắn lại còn 97,5 mm.

## Lần kiểm tra 2 (2026-12-02, sau khi người thiết kế sửa)
| Mục | Lần 1 | Lần 2 | Kết quả |
|---|---|---|---|
| Tụ vào CN3703 (C10/C11 → Q2 S) | 22–25 mm | **1,5–3,7 mm** (C10/C11 chuyển xuống mặt dưới, ngay dưới Q2) | 🟢 Đạt |
| GND D4 ↔ GND C10 | 21,2 mm | 7,0 mm | 🟢 Chấp nhận được (dòng hồi qua via xuống In1) |
| Shunt R37 → Q7 | 22 mm | **5,9 mm**; R37 → U6.14: 9,9 mm | 🟢 Đạt |
| J1 cách mép | Vi phạm (x 0,35) | Pad vỏ ở x 2,71; DRC không còn lỗi | 🟢 Đạt |
| U5 (LM2596) | xoay 180°, C_in cách 19–20 mm | xoay 0°: C19 → VIN 3,9 mm; C18 → VIN 7,3 mm | 🟢 Đạt |
| **D6 → U5 OUT** | 10,9 mm | **15,8 mm** | 🔴 **Chưa đạt** |
| L1.2 → R15 | 12,2 mm | 5,8 mm | 🟢 Đạt |
| Lỗ vít MH1–MH4 | sai mẫu | MH1 (3,76; 4,0), MH2 (47,26; 4,0), MH3 (3,76; 64,5), MH4 (47,26; 64,5), tức mẫu 43,5 × 60,5 mm | ❓ Chưa đối chiếu được với board cảm biến (file của board cảm biến nằm ngoài project này) |

**Còn 1 lỗi nặng: D6 xoay ngược.**
- D6 đặt ngay dưới U5 (đúng chỗ), nhưng góc 90° làm cathode (BUCK_SW) quay **xuống** (y 91,4), còn anode GND quay lên phía U5.
- Dòng SW phải chạy từ U5.2 (y 75,7) vòng qua D6 xuống dưới, tức 15,8 mm.
- Xoay D6 sang −90° thì cathode quay lên: U5.2 → D6.1 còn khoảng 9 mm, gần mức nhỏ nhất với vỏ TO-263 khi D6 nằm dưới U5. Anode GND khi đó quay xuống, cần via GND xuống In1 ngay tại pad.

**Các điểm 🟠 còn lại (chưa sửa):**
- C30 cách L3.2 khoảng 46 mm.
- C7–C9 cách chân OUT của U2 8,3–8,7 mm.
- C26/R33 cách U6 14,6 / 10,5 mm.
- Tụ bù CN3703 (C15/C17/R17) cách chân COM 8–10,6 mm.
- C20/C21 cách FB của U5 17 mm. FB chỉ là dây đo, nhưng nên đi xa L2/D6.
- Có linh kiện ở **mặt dưới** (C10, C11, Q4–Q6, R26–R31), nên phải lắp ráp hai mặt và chi phí tăng.

## Lần kiểm tra 3 (2026-12-02, sau khi người thiết kế xếp lại lần 2)
**Đã đạt thêm:**
- Tụ bù CN3703 (C15, C17, R17) cách chân COM 2,2–2,4 mm.
- C26/R33 cách U6 2,7 / 3,3 mm.
- Tụ ra LDO (C7–C9) cách chân OUT 2,0–3,1 mm; C6 cách VIN 2,0 mm.
- C3 cách VDD của U1 1,6 mm; D1/D2 cách J1 2,5 mm.
- Shunt R37 → Q7: 5,9 mm.

**Chưa đạt:**
| Mục | Số đo | Nên có | Mức |
|---|---|---|---|
| DRC: courtyard D2 chồng C1 | 1 lỗi | 0 | 🔴 |
| U5 OUT → D6 cathode | 11,4 mm | ≤ 9 mm (giới hạn hình học TO-263) | 🟠 |
| GND của D6 ↔ GND của C19 (vòng nóng buck) | 17,9 mm | ≤ 5–8 mm | 🔴 |
| D6 → L2.1 | 11,5 mm | ≤ 5 mm | 🟠 |
| L2.2 → L3.1 (+5V) | 20,3 mm | ≤ 5 mm (trước đó đã có 4,8 mm) | 🟠 |
| L3.2 → C30 / C31 | 24,7 / 13,6 mm | tụ sau L3 sát L3.2 | 🟠 |
| GND của D4 ↔ GND của C10 (vòng nóng sạc) | 16,2 mm | ≤ 5–8 mm | 🔴 |
| C10/C11 → Q2 S | 8,2 / 5,3 mm | ≤ 5 mm | 🟠 |
| U2.1 (+V_USB) không nằm trên vùng In2 nào | — | phải nằm trên +V_USB | 🟠 Vùng đồng chưa cập nhật theo vị trí mới của vùng 1 |

**Lỗ vít (4 lỗ dưới khớp board cảm biến, mẫu 42,128 × 36,304 mm, bám mép dưới board 97,5 mm):**
| Lỗ | Hiện tại | Vị trí cần | Va chạm ở vị trí cần |
|---|---|---|---|
| MH5 | (4,336; 93,164) | (4,336; 93,164) | Đã đúng |
| MH6 | (46,464; 93,164) | (46,464; 93,164) | Đã đúng |
| MH3 | (3,762; 64,500) | **(4,336; 56,860)** | 🔴 Đụng J6 (courtyard x −1,5…9,3, y 46,9…58,1) |
| MH4 | (47,262; 64,500) | **(46,464; 56,860)** | 🔴 Đụng L1 (courtyard x 36,7…49,9, y 46,6…60,4) |

→ Muốn MH3/MH4 về đúng mẫu thì phải dời J6 và L1 trước (đây là thay đổi vị trí linh kiện, ngoài phạm vi "chỉ dời lỗ vít"). Lỗ vít **chưa được dời**.

## Lần kiểm tra 4 (2026-12-02) và đặt lỗ vít
**Bố trí: đạt (không còn mục 🔴).** Board 50,8 × 90,5 mm.
- Vòng buck: C19 → VIN 4,3 mm; U5 OUT → D6 6,0 mm; GND D6 ↔ GND C19 8,3 mm; L3 → C30 6,5 mm.
- Vòng sạc: C11 → Q2 4,5 mm; GND D4 ↔ GND C10 5,1 mm.
- R37 → Q7 6,4 mm. DRC: 0 chồng courtyard, 0 clearance; khớp schematic. Pad nguồn nằm đúng vùng (trừ F1.2, U4.15 đã biết).
- 🟠 Còn lại:
  - dây nút SW D6 → L2 13,3 mm, D4 → L1 13,4 mm (nên đổ đồng F.Cu ngắn, rộng);
  - +5V từ L2 sang L3 dài 10 mm.

**Lỗ vít (chỉ dời MH3–MH6; MH1/MH2 giữ nguyên):**
- Quét mọi vị trí y của mẫu 42,128 × 36,304 (x cố định 4,336 / 46,464):
  - Bám đúng mép dưới thì MH4 chồng courtyard L1 0,1 mm.
  - Dịch xuống 0,2 mm thì hết va chạm.
- Kết quả:
  - MH3 (4,336; 50,060), MH4 (46,464; 50,060), MH5 (4,336; 86,364), MH6 (46,464; 86,364).
  - Đo lại: 42,128 × 36,304 mm đúng mẫu.
  - DRC trước và sau giống hệt; không linh kiện nào khác bị dời.

## Áp dụng cho board này
- **Thứ tự sửa nên làm:**
  1. Lỗ vít MH1–MH4.
  2. Khối LM2596: C18/C19/D6 sát chân U5.
  3. C10/C11 sát Q2.
  4. R37 nằm giữa J6 và Q7.
  5. J1 cách mép.
  6. Các điểm 🟠 còn lại.
- **Số liệu đo:** tâm pad tới tâm pad, lấy từ file board lúc 2026-12-02. Bảng đầy đủ ở `backup/review/metrics.txt`.

## Cần kiểm tra thêm
- ❓ Sau khi xếp lại khối buck, nên chạy lại bước đo này, kiểm tra vòng C_in → U5 → D6 ≤ 5 mm mỗi đoạn.
- ❓ Chưa đánh giá phân bố nhiệt (U5, D6, Q7/Q8, R15). Nên xem lại sau khi đặt via tản nhiệt.
