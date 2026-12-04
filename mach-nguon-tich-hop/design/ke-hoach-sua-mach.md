# Kế hoạch sửa mạch (sau khi đổ đồng GND và đi dây)
> Cập nhật: 2026-12-03 · Nguồn: board hiện tại (578 đoạn dây, 269 via, 50,8 × 90,5 mm); ERC; DRC KiCad 10.0 có đổ vùng và kiểm schematic; đo đường dây thật · Liên quan SPEC: — · PLAN: —
> Tọa độ ghi theo dạng (x; y), tính từ góc trên-trái board. Trong KiCad cộng thêm gốc (194,7375; 65,5).

## Câu hỏi
Mạch hiện tại còn phải sửa gì, và sửa theo thứ tự nào cho hợp lý?

## Trả lời ngắn
- **Đã tốt:**
  - ERC 0; board khớp schematic; không lỗi clearance hay chập mạch.
  - GND chỉ còn 2 pad bị tách.
  - Các vòng dòng xung chính gọn: C19 → VIN 3,8 mm; U5 → D6 6,0 mm; D6 → L2 6,9 mm; C11 → Q2 4,5 mm; GND D4 ↔ GND C10 5,1 mm.
- **Còn 3 nhóm việc**, nên làm theo thứ tự:
  1. **Giai đoạn A – bắt buộc** (board sai hoặc fab từ chối): 9 việc, đều nhỏ.
  2. **Giai đoạn B – đường dòng lớn và vòng nóng:** 5 việc.
  3. **Giai đoạn C – rút ngắn dây đo, dây tín hiệu, dọn in lụa:** làm sau cùng.
- Sau mỗi giai đoạn chạy DRC. Không dời linh kiện ở giai đoạn A, nên dây đã đi không bị ảnh hưởng.

## Giải thích

### Giai đoạn A – bắt buộc (sửa xong mới xuất Gerber được)
| # | Việc | Vị trí | Vì sao | Cách sửa |
|---|---|---|---|---|
| A1 | **U1.11 (pad GND chính của CH224Q, mặt dưới) bị tách khỏi GND** | (13,6; 14,2) mặt dưới | Mảnh đồng GND bao quanh U1 bị dây cắt rời; CH224Q không có GND | Thêm 1–2 via GND sát pad, hoặc via ngay trong pad |
| A2 | R34.2 (GND) bị tách | (26,3; 41,4) mặt trên | Mảnh đồng 15 mm² không có via; cổng CO (Q8) thả nổi | Thêm 1 via GND sát pad |
| A3 | **2 via BAT+ chồng đúng một chỗ** + 1 via cách 0,5 mm | (9,8; 53,5) ×2 và (9,8; 53,0) | `holes_co_located`, `hole_to_hole`: fab từ chối | Xóa via trùng. Giữ 3–4 via BAT+ quanh F1.1, cách nhau ≥ 1,0 mm |
| A4 | 2 via +5V cách 0,5 mm | (36,8; 71,0) / (36,8; 71,5) | Khoảng cách lỗ 0,2 mm < 0,25 mm | Xóa 1 via hoặc dời cách ≥ 1,0 mm |
| A5 | 3 via +5V_OUT cách nhau 0,5 mm | (12,8 / 13,3 / 13,8; 79,0) | Như trên | Giữ 2 via cách nhau ≥ 1,0 mm |
| A6 | Dây BAT+ hở đầu, dài 0,35 mm | (6,3; 25,0) | Dây thừa | Xóa |
| A7 | Via BAT+ treo | (10,7; 30,0) | Via thừa | Xóa, hoặc nối nếu đang định đi dây |
| A8 | Dây /PG hở đầu + via Net-(U3-X4) treo | (14,8; 10,0); (25,4; 21,0) | Đoạn dây hoặc via sót lại | Xóa hoặc nối nốt |
| A9 | **MH6 lệch mẫu lỗ 0,136 mm** | MH6 ở y 86,500; MH5 ở y 86,364 | Mẫu lỗ board cảm biến phải đúng 42,128 × 36,304 mm | Đặt MH6 về (46,464; 86,364) |

### Giai đoạn B – đường dòng lớn và vòng nóng
| # | Việc | Số đo | Vì sao | Cách sửa |
|---|---|---|---|---|
| B1 | **Đường /BMS_N (R37 mặt trên → Q7 mặt dưới) chỉ qua 1 via 0,3 mm** | 1 via ở (22,8; 46,0) | Dòng xả 2,5 A, tới 5 A khi ngắt quá dòng; 1 via chịu khoảng 1 A nên sẽ quá nhiệt | Thêm ≥ 5 via 0,6/0,3 (cách nhau ≥ 1 mm) ngay cạnh R37.2 và Q7 S. Hoặc chuyển R37 xuống mặt dưới cạnh Q7 để khỏi phải đổi mặt |
| B2 | **GND của tụ vào C19 (buck) và C10 (sạc) không có via sát** | Không có via GND nào trong bán kính 3 mm | Dòng hồi của vòng nóng phải đi qua lớp GND In1; đường về xa thì vòng nóng to ra | Đặt 2 via GND sát C19.2 và 2 via sát C10.2 (≤ 1 mm từ pad) |
| B3 | Q8 S (GND, 5 A) không có via GND trong bán kính 4 mm | Q8 ở mặt dưới; dòng đi qua vùng đồng B.Cu | Dòng 5 A, cần đường về điện trở thấp và tản nhiệt | Thêm 4–6 via GND sát chân S (1–3) của Q8 |
| B4 | BAT+ chính J6.1 → F1.1 dài 17,9 mm; B− chính J6.2 → R37.1 dài 14,8 mm | Đường dòng 2,5 A (5 A ngắn hạn) | Dài thì sụt áp và nóng | Ngắn hạn: giữ, chỉ cần đủ via (A3). Dài hạn: đặt F1 và R37 sát J6 |
| B5 | Chuỗi đầu ra 5 V: L2.2 → L3.1 16,9 mm; L2.2 → C20.1 11,9 mm; L3.2 → C30.1 9,8 mm | | Tụ ra (C20) nên sát L2; tụ lọc sau L3 (C30) nên sát L3 để mạch lọc LC có tác dụng | Kéo C20 và C30 lại gần L2/L3; hoặc nối bằng mảng đồng rộng |

### Giai đoạn C – rút ngắn dây đo và tín hiệu, dọn in lụa
| # | Net | Dây / thẳng | Cách sửa |
|---|---|---|---|
| C1 | **/BMS_VCC** (U6.28 → R22) | 43,2 / 14,5 mm | Đặt R22 sát U6 chân 28 (C22 đã ở mặt dưới, sát chân) |
| C2 | **/BMS_N dây đo** (Q7.1 → R36.2) | 34,1 / 12,6 mm | Đi dây đo riêng từ pad R37.2 thẳng về U6.14 (kiểu Kelvin); đặt R36 sát U6 |
| C3 | /BMS_N đường dòng (Q7.3 → R37.2) | 18,4 / 7,1 mm | Gộp vào B1 |
| C4 | /CHG_SW (D4 → L1) 13,8 mm; /CHG_CSP (L1 → R15) 13,4 mm | | Đổ mảng đồng ngắn, rộng; nếu được thì kéo L1 lại gần D4 và R15 |
| C5 | /CFG1, /CFG2/3, /PG (U1 mặt dưới ↔ U3/SW1) | 12–29 mm | Tín hiệu cấu hình chậm, chấp nhận được |
| C6 | /CELL1 (17,2 mm), /BMS_DOG (15,1), /CHG_DRV (16,8), /P+ C14 → R15 (10,4), /USB_P (9,6) | | Rút ngắn khi còn chỗ |
| C7 | In lụa: 35 cảnh báo (sát mép, chữ đè nhau, chữ đè pad) | | Dời hoặc thu nhỏ chữ trước khi xuất Gerber |

### Thứ tự và cách làm
1. **Giai đoạn A** (khoảng 15 phút): chỉ thêm, xóa via và dây, cộng 1 lỗ vít. Không đụng linh kiện, nên dây đã đi giữ nguyên. Chạy DRC: mục tiêu 0 lỗi (trừ in lụa), 0 chỗ chưa nối.
2. **Giai đoạn B:** B1–B3 chỉ là thêm via, làm ngay. B4–B5 phải dời linh kiện, nên đi lại một ít dây. Chạy DRC.
3. **Giai đoạn C:** dời R22, R36; đi lại dây đo; dọn in lụa. Chạy DRC, rồi xuất Gerber và kiểm tra (skill kicad-export / kicad-gerbers).

## Kiểm tra via và dây nguồn (2026-12-04)
**Rule U1:**
- "U1 fan-out" nay bám theo **courtyard của U1** (vùng U1_FAN đã bị xóa khỏi board), áp cho mọi dây, kể cả +V_USB: tối thiểu **và mặc định 0,2 mm**.
- Khi kéo dây từ chân U1, bộ đi dây tự lấy 0,2 mm, không lấy 1,4 mm của nhóm VBUS.
- Đã thử: dây 0,2 mm nối U1.1 (+V_USB) với via ở (14,8; 12,0). Sau khi đổ vùng, không còn lỗi độ rộng hay clearance, và không còn chỗ chưa nối.

**Dây nguồn:** không có đoạn nào nằm ngoài courtyard/vùng rule mà mảnh hơn mức IPC-2221 cần cho dòng thật (tính tăng 20 °C).
- VSYS, +5V, +5V_OUT đi hoàn toàn trên F.Cu.
- /BMS_N (22 mm) và /BAT+ (15 mm) có đoạn đi trên In2. Đây là dây đo, không phải đường dòng chính, nhưng xẻ rãnh vào vùng In2. Nên chuyển sang B.Cu.

**Via:**
- 282 via: 274 via 0,61/0,305 và 8 via 0,8/0,4 mm, đều đạt rule ≥ 0,6/0,3.
- Mỗi via 0,3 mm tính khoảng 0,8 A.

| Điểm phải chuyển lớp | Dòng | Cần | Có (≤ 3 mm) | Kết luận |
|---|---|---|---|---|
| /BMS_N: R37.2 (mặt trên) → Q7 S (mặt dưới) | 2,5 A (5 A ngắn hạn) | ≥ 4 | 3 | 🔴 Thêm 1–3 via |
| /BAT+ tại F1.1 (J6 → B.Cu → F1) | 2,5 A | ≥ 4 | 3 cái khác vị trí, cộng **1 cái chồng trùng**, và 2 cái cách nhau 0,5 mm | 🔴 Xóa via trùng, giãn ≥ 1 mm, thêm 1 via |
| /P+ tại R15.2 (dòng sạc đi qua In2 tới F1/Q3) | 1,6 A | ≥ 2 | 1 | 🟠 Thêm 1–2 via |
| +V_USB tại J1 VBUS (xuống In2) | 1,8 A | ≥ 3 | 1 | 🟠 Thêm 2 via |
| GND tại Q8 S (mặt dưới) | 2,5 A | ≥ 4 | 0 (dòng đi qua vùng B.Cu tới via xa hơn) | 🟠 Thêm 4 via sát chân S |
| GND tại C10.2 (tụ vào mạch sạc) | xung | ≥ 2 | 0 | 🟠 Thêm 2 via |
| GND tại J1, J4 (cổng USB) | 2 A | ≥ 3 | 0 (qua vùng F.Cu) | 🟠 Thêm 2–3 via mỗi cổng |
| Đã đủ | | | | Tab U5 (6), D6 (6), D4 (6), C19 (2), C18 (6), L2/L3 (4–6), C10.1 (3), Q3 S (3) |

**Lỗi via DRC còn lại:**
- `holes_co_located`: 2 via BAT+ trùng ở (9,8; 53,5);
- `hole_to_hole` (lỗ cách < 0,25 mm): BAT+ (9,8; 53,0/53,5), +5V (36,8; 71,0/71,5), +5V_OUT (12,8 / 13,3 / 13,8; 79,0);
- via treo: BAT+ (10,7; 30,0), Net-(U3-X4) (25,4; 21,0).

## Áp dụng cho board này
- **Lắp ráp hai mặt:** mặt dưới có C22, Q4–Q8, R26–R31, SW1, U1 (CH224Q vỏ DFN). Khi đặt hàng phải chọn lắp hai mặt.
- **Phần tôi làm được ngay mà không đụng dây đã đi:** A1–A9 và B1–B3 (thêm, xóa via; dời MH6). B4–B5 và C1–C2 cần dời linh kiện; anh/chị quyết định trước.

## Cần kiểm tra thêm
- ❓ Sau B1, đo nhiệt Q7/Q8 ở mặt dưới khi xả 2,5 A (P ≈ I²·R_DS(on) ≈ 2,5² × 0,011 Ω ≈ 0,07 W mỗi con với AO4406A, nên nhỏ). Vẫn nên có vùng đồng quanh chân D.
