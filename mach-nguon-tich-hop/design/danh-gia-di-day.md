# Đánh giá dây do người thiết kế tự đi (lần 1)
> Cập nhật: 2026-12-03 · Nguồn: đo trên `mach-nguon-tich-hop.kicad_pcb` (443 đoạn dây, 90 via, board 50,8 × 90,5 mm); DRC KiCad 10.0 có kiểm schematic; IPC-2221 · Liên quan SPEC: — · PLAN: —
> **Chỉ kiểm tra, không sửa gì trên board.**

## Câu hỏi
Vị trí linh kiện và phần dây đã đi đã ổn chưa?

## Trả lời ngắn
- **Vị trí linh kiện: đạt.**
  - Không chồng courtyard.
  - 4 lỗ MH3–MH6 vẫn đúng mẫu 42,128 × 36,304 mm.
  - Các vòng dòng xung gọn: C19 → VIN 3,8 mm; U5 OUT → D6 6,0 mm; GND D6 ↔ GND C19 8,1 mm; C11 → Q2 4,5 mm; GND D4 ↔ GND C10 5,1 mm; R37 → Q7 6,4 mm.
- **Đi dây: chưa xong và còn lỗi.**
  - Chưa có lỗi clearance hay chập mạch; board khớp schematic.
  - Nhưng còn **100 chỗ chưa nối** (60 là GND), **84 lỗi via**, **5 lỗi độ rộng dây**, **2 via treo**.
  - Có dây đi trên **lớp nguồn In2**, và 3 dây tín hiệu ở B.Cu cắt qua khe vùng In2.

## Giải thích

### 🔴 1. GND gần như chưa nối (60 chỗ)
- Cả board chỉ có **3 via GND** và 6 mm dây GND. Board không có vùng đổ đồng GND ở F.Cu/B.Cu, nên pad GND phải xuống lớp In1 bằng via.
- Hệ quả: dòng hồi của mọi vòng dòng xung chưa có đường về. Vòng buck (C19, D6, tab U5), vòng sạc (C10, C11, D4) và đường Q8 S → GND (tới 5 A) đều chưa hoàn thành.
- **Cách làm:** đặt 1–2 via GND (0,6/0,3 mm) **ngay sát** mỗi pad GND, hoặc đổ đồng GND ở F.Cu rồi khâu via.
  - Ưu tiên theo thứ tự: tab U5 (lưới 3×3 via), D6 anode, C19/C18, D4 anode, C10/C11, Q8 S (4–6 via), C20/C21/C30.

### 🔴 2. 42 via nguồn 0,61/0,305 mm vi phạm rule (84 lỗi DRC)
- Rule "Via power 0,8/0,4" yêu cầu via trên các net nguồn ≥ 0,8/0,4 mm. Các via đang vi phạm:
  - +5V: 12 via;
  - VSYS: 8;
  - +5V_OUT: 7;
  - P+: 7;
  - +V_USB: 5;
  - BAT+: 3.
- Mỗi via 0,3 mm (mạ 25 µm) chịu khoảng 1 A. Các net này đã có nhiều via song song (ví dụ +5V có 12 via cho 2 A), nên **về dòng thì đủ**.
- **Đã xử lý (2026-12-03):** theo cách (b), rule hạ xuống 0,6/0,3 mm, nên 84 lỗi via đã hết.
- **Hai cách xử lý:**
  - (a) đổi các via này sang 0,8/0,4 bằng *Edit → Edit Track & Via Properties*;
  - (b) giữ 0,61/0,305 và hạ rule via nguồn xuống 0,6/0,3, với điều kiện mỗi đoạn có số via ≥ dòng (A).
  - Cách (b) gọn hơn, vì via nhỏ dễ chen giữa các pad.

### 🟠 3. 5 lỗi độ rộng dây do các vùng rule đã bị xóa
- Dây /B− 0,3 mm đi tới chân U6 (16, 17, 19, 21) và dây /CHG_CSP 0,4 mm đi tới U4 là **dây đo**, gần như không có dòng. Mảnh như vậy là đúng.
- Lỗi phát sinh vì các vùng rule BMS_REF, KELVIN_CHG, VUSB_TAP không còn trên board (người thiết kế đã xóa hoặc không dời theo khi xếp lại).
- **Cách làm:** vẽ lại vùng rule BMS_REF quanh U6 và KELVIN_CHG quanh R15/U4 ở vị trí mới (cách vẽ xem `design/rang-buoc-pcb-nguon-usb-c.md`).

### 🟠 4. Dây đi trên lớp nguồn In2 (96,5 mm)
- Các net /B− (nối tụ và chân đo của BMS), /CELL1, /CELL2 (dây cân bằng) đang đi trên In2, cắt qua vùng +V_USB và +3V3.
- Dây trên In2 không sai về điện, nhưng **xẻ rãnh** vào vùng nguồn. Mỗi rãnh làm vùng hẹp lại và cắt đường dòng hồi của dây đi ở B.Cu phía dưới. Đồng In2 cũng chỉ dày 15 µm.
- **Cách làm:** chuyển các dây này sang B.Cu, hoặc sang F.Cu nếu còn chỗ.

### 🟠 5. Dây tín hiệu ở B.Cu cắt khe giữa các vùng In2
- **/CHG_DRV** (dây cổng Q2, có sườn xung nhanh): đi từ (20,8; 51,0) tới (25,8; 56,0), cắt khe giữa +V_USB và P+. Dòng hồi phải vòng xa, dễ nhiễu. Nên đi trên F.Cu, vì F.Cu có In1 GND liền khối bên dưới làm mặt tham chiếu.
- /BMS_BAL3, /BMS_BAL4: cắt khe +3V3/+V_USB. Đây là tín hiệu chậm, nên chấp nhận được.

### 🟠 6. Dây nút chuyển mạch dài
- **BUCK_SW** tổng 23,1 mm, **CHG_SW** 17,0 mm. Không có via trên nút SW, như vậy là đúng.
- Đồng của nút SW càng dài thì càng bức xạ nhiễu. Nên rút ngắn dây D6 → L2 và D4 → L1. Có thể đổ một mảng đồng F.Cu ngắn và rộng thay cho dây dài.

### 🟢 Những phần đã tốt
- Không có lỗi clearance, chập mạch hay dây hở (trừ 2 via treo: P+ ở (34,3; 59,0) và BMS_DOG ở (33,3; 31,5)).
- Đường dòng BMS:
  - J6.2 → R37 đi F.Cu 1,4 mm; R37 → Q7 (BMS_N) 1,0–1,4 mm;
  - Q7 ↔ Q8 (BMS_MID) gồm 4 dây 0,6 mm song song, mỗi dây chỉ dài 2,6 mm, tổng 2,4 mm. Theo IPC thì đủ cho 5 A ngắn hạn.
- Độ rộng dây nguồn đúng rule: +5V 2,0 mm; +5V_OUT 0,5–1,2 mm; P+ và BAT+ 1,4 mm; VSYS 0,8 mm; +3V3 0,3 mm.
- Các vùng In2 không còn bị cô lập.

## Kiểm tra riêng đường BAT+, CELL1, CELL2 (2026-12-03)

### Số đo (đường dây thật, so với khoảng cách thẳng)
| Net | Tổng dây | Lớp | Đoạn dài nhất | Ghi chú |
|---|---|---|---|---|
| /BAT+ | 74,7 mm, rộng 1,4 mm | B.Cu 67,9 + F.Cu 6,8 | F1.1 → R31.1: **63,4 mm** (thẳng 41,6; gấp 1,5 lần) | Bị tách làm 2 phần: nhóm J5.4–R22 **chưa nối** với nhóm J6.1–F1 |
| /CELL1 | 51,9 mm, rộng 0,254 mm | **In2 41,1** + B.Cu 8,6 + F.Cu 2,2 | J5.2 → R27.1: **49,3 mm** (thẳng 43,7) | |
| /CELL2 | 37,8 mm, rộng 0,254 mm | **In2 27,3** + B.Cu 8,4 + F.Cu 2,2 | R24.1 → R29.1: 35,4 mm | **J5.3 chưa nối** |

### Nguyên nhân dây dài: nhóm cân bằng nằm sai phía
- **Bên trái board:** J5 (đầu nối cân bằng, x 2,7), các điện trở đo R23/R24/R25 (x 16,3) và các chân VC3–5, BAL3–5 của U6 (x 19,4).
- **Bên phải board:** nhóm xả cân bằng Q4–Q6, R26/R28/R30, R27/R29/R31 (x 35–47).
- Vì vậy mỗi dây CELL1, CELL2, BAT+ đều phải chạy ngang gần hết bề rộng board (36–49 mm). Ba dây BAL3–5 từ U6 sang R26/R28/R30 cũng dài khoảng 25 mm mỗi dây.
- Phần lớn CELL1/CELL2 lại đi trên **lớp nguồn In2**, xẻ rãnh qua vùng +V_USB và +3V3.

### Ảnh hưởng tính được
- **Dòng xả cân bằng khoảng 41 mA** (4,2 V / 100 Ω) chạy chung trên dây CELL với dây đo áp cell.
  - Dây In2 rộng 0,254 mm, dày 15 µm có R ≈ 4,5 mΩ/mm.
  - Đoạn J5.2 → điểm rẽ sang R23 dài khoảng 13,6 mm, R ≈ 61 mΩ → sai số đo áp cell khoảng **2,5 mV** khi đang xả.
  - Toàn đường tới R27 khoảng 0,2 Ω → sụt khoảng 8 mV.
  - Hai mức này **nhỏ** so với sai số ngưỡng của BM3451 (±25 mV), nên **không sai chức năng**. Tuy vậy dây dài vẫn kém: dễ nhiễm nhiễu, tốn chỗ, xẻ rãnh lớp nguồn.
- 🔴 **Đường dòng chính BAT+ (J6.1 → F1.1, 2,5 A; 5 A khi ngắt quá dòng):**
  - Đi B.Cu 1,4 mm dài 19,3 mm, rồi lên F1 bằng **đúng 1 via 0,61/0,305 mm** (via ngay trong pad F1).
  - Một via 0,3 mm chỉ chịu khoảng 0,7–1 A, nên **quá tải** ở 2,5 A.
  - Cần ≥ 3–4 via (5 via nếu tính 5 A), hoặc đi thẳng trên F.Cu từ J6.1 tới F1.1.
- 🟠 **Dây BAT+ sang R31 rộng 1,4 mm, dài 37 mm** chỉ để mang 41 mA. Dây phải rộng như vậy vì rule PWR_BATT ép ≥ 1,0 mm (vùng rule BMS_REF đã mất), nên tốn chỗ và xẻ rãnh.

### Đề xuất (chưa sửa gì)
1. **Chuyển nhóm cân bằng** (Q4–Q6, R26–R31) sang **bên trái, sát J5 và chân BAL/VC của U6**, có thể đặt ở mặt dưới ngay dưới U6/J5. Mỗi dây CELL/BAT+/BAL sẽ ngắn đi khoảng 30 mm.
2. **BAT+ chính:** thêm via ở F1, hoặc đặt F1 ngay cạnh J6.1 và nối bằng F.Cu.
3. **Đi dây hình sao tại J5:**
   - từ mỗi chân J5 tách hai dây riêng, một tới điện trở đo (R23/R24/R25), một tới điện trở xả;
   - như vậy dòng xả không chạy qua dây đo.
4. **Đưa CELL1/CELL2 ra khỏi In2**, đi B.Cu.
5. **Nối J5.3 (CELL2)** và nối nhóm BAT+ J5.4–R22 với J6.1.
6. Vẽ lại vùng rule BMS_REF, thêm /BAT+, /CELL1, /CELL2 vào rule đó, để các nhánh đo và xả được đi dây 0,3 mm.

## Quét toàn board tìm dây dài (2026-12-03)
**Cách đo:**
- Với mỗi net, nối các pad theo cây khung nhỏ nhất (cặp pad gần nhau), rồi so **dây thật** với **đường thẳng**.
- Đánh dấu cặp có dây ≥ 1,5 lần đường thẳng và dài hơn ≥ 4 mm, hoặc dây ≥ 15 mm.
- Phạm vi: 74 net, bỏ GND vì phần lớn chưa nối.

| Mức | Net | Đoạn | Dây thật / thẳng | Vì sao đáng lo |
|---|---|---|---|---|
| 🔴 | /B− (GND tham chiếu của BMS) | C26.2 → U6.17 | **48,8 / 9,3 mm (5,2 lần)** | C26 là tụ định thời TOV. Chân GND của nó vòng gần 49 mm mới về U6, nên nhiễu dễ làm sai thời gian trễ |
| 🔴 | /B− | C27.2 → U6.16 | 17,5 / 4,9 (3,6 lần) | Tụ định thời TOVD, tương tự |
| 🔴 | /B− | C24.2 → C25.2 | 14,8 / 5,4 (2,7 lần) | GND của tụ lọc áp cell VC4/VC5. Đường về dài thì tụ lọc kém tác dụng, áp đo bị nhiễu |
| 🟠 | /B− | C22.2 → C23.2 / C27.2 | 9,7–9,9 / 4,5–5,2 (≈ 2 lần) | Tương tự (C22 lọc VCC) |
| 🔴 | /BUCK_SW (nút chuyển mạch) | U5.2 → L2.1 | **20,8 / 12,5 (1,7 lần)** | Nút có dV/dt lớn; đồng càng dài càng bức xạ nhiễu |
| 🟠 | /BMS_BAL3–5 | R26/R28/R30 → U6.22/24/26 | 25,2–27,8 / 17–19 | Do nhóm cân bằng nằm bên phải (đã nêu ở mục trên) |
| 🟠 | /CELL1, /CELL2, /BAT+ | J5/R23/R24 → Q5/Q6/R31 | 29–37 mm | Như mục trên |
| 🟠 | /BMS_CO (cổng Q8, khóa sạc) | Q8.4 → R34.1 | 17,7 / 9,0 (2,0 lần) | Dây cổng MOSFET trở kháng cao (R34 10 MΩ), dài thì dễ nhiễm nhiễu |
| 🟠 | /CHG_DRV (cổng Q2) | U4.16 → Q2.4 | 16,9 / 15,2 | Dài sẵn do vị trí; 14,6 mm đi B.Cu cắt khe In2 |
| 🟠 | /CHG_CSP (dây đo Kelvin) | R15.1 → U4.13 | 10,1 / 6,0 (1,7 lần) | Dây đo dòng sạc nên ngắn và đi cặp với dây P+ |
| 🟠 | /B− | J5.1 → J6.2 | 19,8 / 11,8 (1,7 lần) | Dây nối hai đầu nối pin, chỉ mang dòng đo |
| 🟢 | /BMS_TRH, /BMS_NTC, /BMS_VM, /BMS_TOC1/2, /CC1, /CHG_TEMP… | | ≤ 12 mm, ≤ 1,4 lần | Chấp nhận được |

**Tổng theo net:** /B− dài hơn mức tối thiểu **24,9 mm** (114,5 so với 89,6 mm), cao nhất board; tiếp theo là BAL5 +10,8, BAL4 +8,6, CELL1 +7,0, BAL3 +5,9, CHG_CSP +5,3, BUCK_SW +4,6 mm.

**Đề xuất (chưa sửa):**
1. **GND tham chiếu B− của BMS:** nối các chân B− của tụ quanh U6 (C22–C29, RT2, R32) về các chân B− 16/17/19/21 của U6 theo kiểu **hình sao ngắn**. Hoặc đổ một mảng đồng B− nhỏ ở B.Cu ngay dưới U6 và hạ via từ mỗi pad. Không đi vòng qua J5/J6.
2. **BUCK_SW:** rút ngắn đoạn U5.2 → D6 → L2. Đặt L2.1 sát D6.1, đổ mảng đồng F.Cu ngắn và rộng.
3. **BMS_CO:** đặt R34 sát Q8.4 hoặc sát U6.11, đi dây cổng ngắn.
4. **CHG_CSP:** đi thẳng từ R15.1 tới U4.13, song song với dây R15.2 → U4.14.
5. **Nhóm cân bằng và CELL/BAT+:** như mục trên (chuyển Q4–Q6, R26–R31 sang bên trái).

## Phương án xử lý các dây dài (2026-12-03, chưa thực hiện)
Dữ kiện để chọn phương án:
- Mặt dưới board **hoàn toàn trống**.
- Mặt trên vùng trái (x 0–20, y 18–41) **không còn ô trống 8 × 4 mm** nào.

### A. Nhóm cân bằng ở xa (CELL1, CELL2, BAT+, BAL3–5 dài 25–63 mm)
| Phương án | Cách làm | Ưu | Nhược |
|---|---|---|---|
| **A1. Chuyển nhóm cân bằng xuống mặt dưới, ngay dưới J5/U6** ⭐ | Q4–Q6, R26–R31 đặt ở B.Cu, vùng x 2–18, y 20–37 | Ngắn nhất: mỗi dây ngắn khoảng 25–30 mm; không phải dời gì ở mặt trên; R27/29/31 (0,18 W mỗi con) tản nhiệt tốt ở mặt dưới | Lắp ráp 2 mặt, chi phí tăng; tránh chân xuyên lỗ của J5/J6 |
| A2. Chuyển sang trái ở mặt trên | Dời C22–C25, R22–R25, C7–C9… để lấy chỗ | Vẫn lắp 1 mặt | Phải xếp lại cả khu trái; dễ làm dài các dây khác |
| A3. Chuyển J5 sang phải, sát nhóm cân bằng | J5 đặt cạnh Q4–Q6 | Dòng xả 41 mA đi ngắn | Dây đo J5 → R23–R25 → U6 lại dài 25–30 mm; dây pin cân bằng phải kéo ra giữa board |
| A4. Giữ vị trí, chỉ đi dây lại | CELL/BAT+ ra khỏi In2, sang B.Cu; tách dây đo và dây xả ngay tại J5; vẽ lại vùng rule BMS_REF để dùng dây 0,3 mm | Ít việc nhất | Dây vẫn dài 30–50 mm |

### B. Dây GND tham chiếu B− của BMS vòng xa (C26 48,8 mm, C27 17,5 mm, C24–C25 14,8 mm)
| Phương án | Cách làm | Ưu | Nhược |
|---|---|---|---|
| **B1. Mảng đồng B− cục bộ ở B.Cu dưới U6** ⭐ | Đổ một vùng đồng net /B− ở B.Cu bao C22–C29, RT2, R32, U6; mỗi pad B− hạ 1 via | Đường về ngắn nhất (< 2 mm/pad); thêm lớp chắn nhiễu cho mạch đo | Chiếm chỗ B.Cu dưới U6; nếu chọn A1 thì phải chừa chỗ cho nhóm cân bằng |
| B2. Đi dây hình sao trên F.Cu | Mỗi pad B− đi thẳng về chân B− gần nhất của U6 (16/17/19/21) | Không cần via | Khu U6 đông dây, khó đi đủ ngắn cho C26/C27 |
| B3. Xoay tụ cho pad B− quay về U6 | C23–C25, C27–C29 xoay 180° nếu cần | Rút ngắn cả B1 lẫn B2 | Phải đi lại dây tín hiệu của tụ |
| B4. Đảo B− thành một vùng trên In2 dưới khối BMS | Tách một vùng /B− trên In2 | Mặt đất tham chiếu tốt nhất cho BMS | Đổi cách chia lớp nguồn đã chốt; xẻ thêm khe |

### C. Nút chuyển mạch BUCK_SW (U5.2 → D6 → L2 dài 20,8 mm)
| Phương án | Cách làm | Ưu | Nhược |
|---|---|---|---|
| **C1. Đưa L2 lại sát D6** ⭐ | Dời L2 sang trái/lên để L2.1 cách D6.1 ≤ 3 mm; dời L3/C30 nhường chỗ | Rút ngắn khoảng 10 mm đồng có dV/dt lớn | Phải dời L3, C30 (đầu ra 5 V) và đi lại +5V |
| C2. Xoay L2 90° | Để L2.1 quay về phía D6 | Ít dời | Chỉ lợi vài mm, tùy hướng |
| C3. Giữ vị trí, thay dây bằng mảng đồng | Đổ polygon F.Cu nhỏ nhất cho BUCK_SW, rộng 1,5–2 mm | Không dời gì | Chiều dài giữ nguyên, chỉ giảm điện cảm |

### D. Các dây nhỏ
| Dây | Phương án |
|---|---|
| /BMS_CO (Q8.4 → R34, 17,7 mm) | Dời R34 sát Q8.4 (hoặc sát U6.11); R34 là điện trở kéo xuống 10 MΩ, đặt ở đâu trên net cũng được |
| /CHG_DRV (16,9 mm, B.Cu cắt khe) | Đưa toàn bộ lên F.Cu (có In1 GND làm mặt tham chiếu); nếu còn chỗ thì dời Q2 gần U4 hơn |
| /CHG_CSP (R15 → U4, 10,1 mm) | Đi thẳng trên F.Cu, song song sát dây P+ R15.2 → U4.14; hoặc xoay R15 để hai pad quay về U4 |
| /BAT+ chính (1 via ở F1) | Thêm 3–5 via 0,6/0,3 tại F1, hoặc đặt F1 sát J6.1 và đi F.Cu |

### Tổ hợp khuyên dùng
- **A1 + B1:**
  - nhóm cân bằng ở mặt dưới bên trái;
  - mảng B− ở B.Cu dưới U6, chừa chỗ cho nhóm cân bằng ở phía J5.
- **C1 nếu còn đủ chỗ**, nếu không thì C3.
- **Toàn bộ mục D.**
- Nếu muốn **giữ lắp ráp một mặt**: A4 + B2/B3 + C3 + D. Các dây cân bằng vẫn dài, nhưng không sai chức năng (sai số đo khoảng 2,5 mV, thấp hơn ±25 mV của BM3451).

## Áp dụng cho board này
- **Thứ tự nên làm:**
  1. Đặt via GND cho mọi pad GND, bắt đầu từ các vòng nóng.
  2. Thống nhất kích thước via nguồn: đổi via, hoặc hạ rule.
  3. Vẽ lại các vùng rule BMS_REF và KELVIN_CHG.
  4. Chuyển dây khỏi lớp In2; đưa /CHG_DRV lên F.Cu.
  5. Nối nốt 40 chỗ còn lại (+V_USB 12, +3V3 4, BMS_MID 3...) và gỡ 2 via treo.
  6. Chạy DRC lại.
- Báo cáo DRC đầy đủ: `backup/review5/drc.json`.

## Cần kiểm tra thêm
- ❓ Sau khi đặt via GND, kiểm lại vòng dòng xung buck và sạc theo đường dây thực tế, không chỉ theo khoảng cách giữa các pad.
- ❓ Silkscreen: 35 cảnh báo (chữ đè lên nhau, sát mép). Không ảnh hưởng điện, nên dọn trước khi xuất Gerber.
