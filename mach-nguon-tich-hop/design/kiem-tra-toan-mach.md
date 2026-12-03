# Kiểm tra độ chính xác và mức hoàn thiện của toàn mạch (sau khi người thiết kế đi dây)
> Cập nhật: 2026-12-03 · Nguồn: board hiện tại (555 đoạn dây, 262 via, 8 vùng đồng; linh kiện ở cả hai mặt); ERC và DRC KiCad 10.0 có đổ vùng và kiểm schematic; đo đường dây thật bằng script · Liên quan SPEC: — · PLAN: —
> **Chỉ kiểm tra, không sửa gì trên board.**

## Câu hỏi
Mạch đã chính xác và hoàn thiện chưa? Đường dây và các vòng dòng có bị xa không? GND đã đúng chưa?

## Trả lời ngắn
- **Độ chính xác (schematic ↔ board): đạt.** ERC 0 lỗi; DRC báo 0 lỗi lệch giữa board và schematic.
- **Mức hoàn thiện: chưa xong. Board chưa chạy được**, vì **GND chưa nối ở 35 pad**, trong đó có chân GND của mọi IC nguồn và mọi tụ lọc vào. DRC còn 37 chỗ chưa nối, tất cả là GND.
- **Các lỗi DRC khác:**
  - 1 lỗi clearance;
  - 13 lỗi độ rộng dây;
  - 5 lỗi lỗ khoan đặt quá sát, trong đó có 2 via chồng đúng một chỗ;
  - 4 dây hoặc via bị hở đầu;
  - 45 via GND không nối vào pad nào.
- **Dây dài:** còn 4 chỗ nặng.
  - Dây đo dòng BMS_N: 44,8 mm.
  - Tụ VCC của BMS: dây dài 38,6 mm.
  - Nút chuyển mạch D6 → L2: 12,3 mm.
  - R37 → Q7: 13,4 mm, do Q7 đã chuyển xuống mặt dưới.

## Giải thích

### 1. GND: lỗi nặng nhất
- Board có **104 via GND**, nhưng **45 via không nối vào pad hay dây nào**. Chúng chỉ chạm lớp In1, đặt gần pad (cách 1–5 mm) nhưng chưa có dây vào pad. DRC báo các via này là `via_dangling`.
- **35 pad GND chưa có đường xuống In1**, gồm cả những pad sau (mỗi mục kèm hậu quả):

| Nhóm | Pad chưa nối GND | Hậu quả |
|---|---|---|
| Buck LM2596 | **U5.3, U5.5** (GND, ON/OFF), **C19.2** (tụ vào), C21.2, C30.2, C31.2, C32.2 (tụ ra) | U5 không có GND, mạch buck không chạy. Tụ vào và tụ ra không có tác dụng. |
| Sạc CN3703 | **U4.2, U4.3, U4.7, U4.10** (GND của IC), **C10.2, C11.2** (tụ vào), C15.2 (tụ bù), R16.2, RT1.2 (NTC) | CN3703 không có GND. Vòng nóng của mạch sạc bị hở. |
| USB-C vào | **J1.A1, J1.A12** (GND cổng vào), U1.11 (GND của CH224Q), C1.2, C2.2, C4.2, C5.2, D1.1, D2.1, Q1.2, SW1.4–6 | CH224Q không thương lượng PD được. ESD trên D+/D− không có đường xả. |
| USB-C ra | **J4.A12, J4.B12**, D7.2 (TVS) | Cổng 5 V ra không có GND, nên không cấp điện được. |
| Power path / BMS | R21.2 (cổng Q3), R34.2 (kéo xuống cổng CO), R36.1 | Q3 không tắt được; cổng Q8 bị thả nổi. |

- **Cách làm:**
  - nối mỗi pad GND bằng một dây ngắn (≤ 1 mm, rộng ≥ 0,5 mm) tới via GND gần nhất, hoặc đặt via ngay trong pad;
  - tab U5: lưới 3×3 via;
  - Q8 (nay ở mặt dưới): 4–6 via ở chân S, vì tới 5 A;
  - nên đổ thêm vùng GND ở F.Cu và B.Cu vào chỗ trống: phần lớn pad sẽ tự nối, các via đang treo sẽ thành via khâu.

### 2. Lỗi DRC khác
| Loại | Vị trí | Nguyên nhân / cách sửa |
|---|---|---|
| **Via chồng / quá sát** (`holes_co_located`, `hole_to_hole`) | BAT+ (9,8; 53,5) có 2 via chồng đúng một chỗ, cộng 1 via cách 0,5 mm; +5V (28,3; 72,0/72,5); +5V_OUT (12,8 / 13,3 / 13,8; 79,0) | Via 0,61 mm đặt cách nhau 0,5 mm thì hai lỗ chỉ cách 0,2 mm, dưới mức tối thiểu 0,25 mm. **Fab sẽ từ chối.** Xóa via trùng; giãn bước via ≥ 1,0 mm. |
| Clearance | Dây /CHG_CSP (36,3; 57,6) sát pad C17 (/CHG_COM3) | Rule giữ nút SW cách dây đo ≥ 0,5 mm. Dời dây CSP ra xa tụ bù. |
| Độ rộng (13 lỗi) | +V_USB 0,2 mm ở B.Cu quanh U1 (8 lỗi); +V_USB 0,4 mm (2); /B− 0,3 mm tới U6 (2); /CHG_CSP 0,4 mm (1) | U1 (CH224Q, vỏ DFN) đã chuyển xuống mặt dưới, chân 0,2 mm. Nên thêm rule cho phép 0,2 mm trong courtyard U1. Dây /B− và CSP là dây đo, cần vẽ lại vùng rule BMS_REF và KELVIN_CHG. |
| Dây/via hở | /BAT+ dây (6,3; 25,0) và via (10,7; 30,0); /PG dây (14,8; 10,0); via Net-(U3-X4) (25,4; 21,0) | Nối nốt hoặc xóa. |

### 3. Đường dây dài (đo theo dây thật)
| Mức | Net | Đoạn | Dây / thẳng | Vì sao |
|---|---|---|---|---|
| 🔴 | /BMS_N (dây đo dòng qua shunt) | Q7.1 → U6.14 | **44,8 / 11,4 mm** | BM3451 so áp 100 mV trên shunt để ngắt quá dòng. Dây đo dài 45 mm dễ nhiễm nhiễu, ngắt sai |
| 🔴 | /BMS_VCC (tụ lọc nguồn U6) | C22.1 → U6.28 | **38,6 / 11,5 mm** | Tụ lọc phải sát chân. Dây 38 mm làm tụ gần như vô tác dụng |
| 🔴 | /BUCK_SW | D6.1 → L2.1 | 12,3 mm | Nút chuyển mạch dài thì phát nhiễu |
| 🟠 | /BMS_N (đường dòng) | R37.2 → Q7 | 13,4 mm | Q7 đã xuống mặt dưới; đường 5 A dài thêm và phải qua via |
| 🟠 | /BMS_DOG (cổng Q7) | Q7.4 → R35.2 | 18,6 mm | Dây điều khiển cổng dài |
| 🟠 | /CHG_DRV (cổng Q2) | U4.16 → Q2.4 | 16,9 mm | Như lần trước |
| 🟠 | /CFG1, /PG, /CFG2/3 | U1 ↔ U3/R2/SW1 | 12–29 mm | U1 đã xuống mặt dưới; đây là tín hiệu cấu hình chậm, chấp nhận được |
| 🟠 | /P+ | C14.1 → R15.2 | 10,4 / 5,0 mm | Tụ ra của mạch sạc nên sát R15 |
| 🟢 | /CELL1, /CELL2 | | 17 / 23 mm (trước 49 / 35) | Nhóm cân bằng đã xuống mặt dưới, ngắn hơn nhiều |

### 4. Vòng dòng xung (khoảng cách tâm pad)
- Buck: C19 → VIN 3,8 mm ✅; U5 OUT → D6 6,0 mm ✅; GND D6 ↔ GND C19 8,1 mm ✅. **Nhưng C19.2 chưa nối GND, nên vòng chưa khép.**
- Sạc: C11 → Q2 4,5 mm ✅; GND D4 ↔ GND C10 5,1 mm ✅. **Nhưng C10.2 và C11.2 chưa nối GND.**

### 5. Độ rộng dây và vùng đồng
- Đúng rule: +5V 2,0 mm; VSYS 0,8 mm; CHG_SW 1,2–2,0 mm; BMS_MID 1,4 mm; BAT+ và P+ 1,4 mm.
- BUCK_SW 1,0 mm: đạt rule (≥ 0,8). Nên rộng hơn (1,5–2 mm) và ngắn hơn.
- Vùng In2: người thiết kế đã thêm vùng **/B−** dưới khối BMS và vùng **+5V** cho khối buck. Không có vùng nào bị cô lập.

## Cập nhật 2026-12-03 (lần 2)
- **Độ rộng dây:** đã đổi rule (thắt dây tại pad 0,2 mm, vẽ lại các vùng KELVIN_CHG, VUSB_TAP_A, BMS_REF, thêm U1_FAN). 14 lỗi → 0.
- **Chiều dài dây (bản hiện tại):**

| Mức | Net | Đoạn | Dây / thẳng |
|---|---|---|---|
| 🔴 | /BMS_VCC (lọc nguồn U6) | U6.28 → R22.2 | **43,6 / 14,5 mm (3,0 lần)** |
| 🔴 | /BMS_N (dây đo shunt) | Q7.1 → R36.2 | **34,1 / 12,6 mm (2,7 lần)** |
| 🔴 | /BMS_N (đường 5 A) | Q7.3 → R37.2 | **18,4 / 7,1 mm (2,6 lần)** |
| 🟠 | /CFG1 | U1.9 → U3.9 | 28,7 / 16,6 mm |
| 🟠 | /BAT+ (đường dòng chính) | F1.1 → J6.1 | 18,8 / 17,9 mm, B.Cu 1,4 mm |
| 🟠 | /CELL1 | Q5.2 → R23.1 | 17,2 / 6,0 mm |
| 🟠 | /CHG_DRV, /BMS_DOG | | 16,9 / 15,1 mm |
| 🟠 | /CFG3_SDA, /CFG2_SCL, /PG | | 12–15 mm |
| 🟠 | /P+ (tụ ra mạch sạc) | C14.1 → R15.2 | 10,4 / 5,0 mm |
| 🟠 | /USB_P | D1.2 → U1.4 | 9,6 / 5,3 mm |
| 🟠 | /BUCK_SW | D6.1 → L2.1 | 12,3 mm (như lần trước) |

- **GND:** 40 chỗ chưa nối. Hướng dẫn đổ đồng: `design/do-dong-gnd-mat-f-b.md`.

## Áp dụng cho board này
**Thứ tự sửa:**
1. **GND:** nối 35 pad GND (hoặc đổ GND ở F/B rồi khâu via). Ưu tiên U5, U4, U1, C10/C11/C19, J1, J4, Q8.
2. Xóa via chồng, giãn via ở BAT+, +5V, +5V_OUT.
3. Rút ngắn dây đo BMS_N (Q7/R37 → U6.14) và dây tụ C22 → U6.28 (đặt C22 sát chân 28).
4. Rút ngắn BUCK_SW (D6 → L2).
5. Sửa clearance CSP – C17; thêm rule 0,2 mm cho U1; vẽ lại vùng BMS_REF và KELVIN_CHG.
6. Nối hoặc xóa các dây/via hở; chạy DRC lại.

**Lưu ý:** linh kiện ở mặt dưới (Q4–Q8, R26–R31, SW1, U1) nghĩa là phải **lắp ráp hai mặt**.

## Cần kiểm tra thêm
- ❓ Sau khi nối GND, đo lại vòng nóng theo đường dây thật, kể cả đoạn qua via xuống In1.
- ❓ Q7/Q8 ở mặt dưới: kiểm tra tản nhiệt khi xả 2,5 A (P ≈ I² × R_DS(on)).
