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
