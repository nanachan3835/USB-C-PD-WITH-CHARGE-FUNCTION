# Ràng buộc PCB (net class, độ rộng dây, via, clearance) cho board nguồn sạc 3S
> Cập nhật: 2026-12-01 · Nguồn: IPC-2221, fab_profile (giới hạn nhà sản xuất), [DS:CN3703], [DS:BM3451], [DS:LM2596], session chat · Liên quan SPEC: — · PLAN: —

## Câu hỏi
- Đặt net class và rule (độ rộng dây, via, clearance) thế nào cho các đường dòng lớn?
- Làm sao kiểm tra rule đã đúng chưa?

## Trả lời ngắn
- **Độ rộng dây:** mỗi mức dòng có một net class, độ rộng tính theo IPC-2221 (lớp ngoài 1 oz, tăng 10 °C).
  - Dây nhỏ hơn mức min thì DRC báo lỗi.
  - Có hai ngoại lệ có kiểm soát: thắt dây trong courtyard (0,25 mm) và dây đo Kelvin trong vùng rule (0,2 mm).
- **Via:** via nguồn tối thiểu 0,6/0,3 mm (hạ từ 0,8/0,4 ngày 2026-12-03). Via 0,3 mm mạ 25 µm chịu khoảng 0,7–1 A, nên đặt số via ≥ dòng (A).
- **Clearance:** nút chuyển mạch cách dây đo ≥ 0,5 mm.
- **Kiểm tra:** chèn dây/via cố ý đúng và sai vào bản sao board, rồi chạy DRC. Rule phải bắt đúng chỗ sai và không báo oan chỗ đúng.

## Giải thích
### Độ rộng dây theo IPC-2221
- Công thức: I = k · ΔT^0,44 · A^0,725, với k = 0,048 cho lớp ngoài và 0,024 cho lớp trong; A tính bằng mil².
- Bảng dưới cho 35 µm (1 oz), ΔT = 10 °C:

| Dòng | Lớp ngoài 35 µm | Lớp trong 15 µm |
|---|---|---|
| 1 A | 0,30 mm | ≈ 1,8 mm |
| 2 A | 0,78 mm | ≈ 4,6 mm |
| 2,5 A | 1,06 mm | — |
| 3 A | 1,37 mm | ≈ 8,2 mm |
| 5 A | 2,77 mm | — |

- Lớp trong của stackup 4 lớp tiêu chuẩn rất mỏng (15 µm) và tản nhiệt kém, nên dòng lớn phải đi lớp ngoài. Vùng đồng nguồn ở lớp trong chỉ để hỗ trợ và giảm trở kháng.
- Đặt "min" bằng dòng liên tục và "opt" rộng hơn để có biên. Dòng đỉnh ngắn hạn (5 A của OC1 BMS) chỉ kéo vài trăm ms, nên không cần tính theo nhiệt.

### Via
- Lỗ 0,3 mm chịu khoảng 0,7–0,9 A; lỗ 0,4 mm chịu khoảng 0,9–1,1 A (thành lỗ mạ 18–25 µm, ΔT 10 °C).
- Số via ≥ dòng (A) ÷ 0,7–1 A. Ví dụ đoạn 3 A cần ≥ 3–4 via 0,6/0,3 (hoặc ≥ 3 via 0,8/0,4).
- Nối via vào vùng đồng kiểu solid để không có chân thermal hẹp làm thắt dòng.

### Ngoại lệ có kiểm soát
- **Thắt dây tại pad:** pad SOP-8, 0603, DFN hẹp hơn dây nguồn. Đoạn dây nằm trong courtyard được hẹp tới 0,25 mm. Đoạn này ngắn (< 1–2 mm) nên ít ảnh hưởng tới nhiệt.
  - Điều kiện rule dùng `A.intersectsCourtyard('*')`, và đã thử là chạy trên KiCad 10.
- **Dây đo Kelvin:** dây đo tách từ chân điện trở shunt về chân đo của IC, hầu như không có dòng.
  - Nếu ép mọi dây cùng net theo độ rộng nguồn, dây đo bị báo lỗi oan.
  - Cách xử lý: vẽ một vùng rule (rule area, cho phép tất cả) quanh shunt và IC, rồi dùng `A.enclosedByArea('<tên>')` để hạ mức min của các net đó chỉ trong vùng này.

### Clearance nút chuyển mạch
- Nút SW có dV/dt lớn (0 → 20 V trong vài chục ns). Nó ghép điện dung vào dây đo trở kháng cao như mạch bù, NTC, chân đo cell của BMS và CC của USB-C.
- Khoảng cách ≥ 0,5 mm giảm điện dung ghép, nhưng chưa thay được việc đặt linh kiện hợp lý (vòng SW ngắn, dây đo đi xa).
- Rule chỉ áp cho dây và vùng đồng (`A.Type != 'Pad'`), vì khoảng cách giữa các pad trong một footprint do footprint quyết định.

### Cách kiểm tra rule
1. Chạy DRC trên board thật: rule viết sai cú pháp sẽ báo lỗi ngay.
2. Kiểm tra tên net trong điều kiện có tồn tại thật không. Sai tên thì rule im lặng, không áp vào đâu.
   - Board này đã bắt được một lỗi như vậy: `/CHG_COM2R` không tồn tại, net thật là `Net-(C16-Pad1)`.
3. Trên một bản sao board, chèn dây/via sai và đúng cho từng rule, chạy DRC, và xem rule nào được KiCad báo ("Rule: …").

### Xoay linh kiện trước khi đi dây
- Rule độ rộng chỉ bảo đảm dây đủ rộng. Dây ngắn hay dài là do hướng đặt linh kiện quyết định.
- Trước khi đi dây, xem từng đường dòng lớn đi theo thứ tự chân nào. Ví dụ R37 → Q7(S→D) → Q8(D→S).
- Xoay linh kiện sao cho hai chân nối với nhau quay vào nhau. Không để chân của net khác nằm chen giữa, vì khi đó dây phải vòng hoặc xuống lớp khác qua via, làm tăng điện cảm và điện trở.
- Hai MOSFET bảo vệ mắc ngược chiều nhau (D–D chung) nên đặt "đối đầu" nhau.
- Điện trở shunt có pad phía dòng vào quay về nguồn dòng (cuộn cảm), pad phía dòng ra quay về tải.

### Cập nhật 2026-12-03: ngoại lệ độ rộng tại chân IC
- **Rule "Neck-down at component pads":** hạ từ 0,25 xuống **0,2 mm**. Áp cho dây nguồn đi trong courtyard linh kiện, để vào được chân IC bước 0,5–0,65 mm (U1 DFN-10, U4/U6 TSSOP/SSOP, J1 USB-C) mà không chạm chân bên cạnh.
  - Dây 0,2 mm (đồng 35 µm) chịu khoảng 0,6–0,7 A liên tục. Các đoạn thắt này chỉ dài 1–2 mm, nên không nóng đáng kể.
- **Vẽ lại 3 vùng rule theo vị trí mới, thêm 1 vùng:**
  - KELVIN_CHG: x 32–37,2 × y 56,8–61,0 mm;
  - VUSB_TAP_A: x 33,3–35,0 × y 55,3–59,4 mm;
  - BMS_REF: x 16,5–21,5 × y 26,5–33,5 mm;
  - **U1_FAN** (mới): x 9,5–16,0 × y 9,0–15,5 mm, cùng rule "U1 fan-out" cho dây ≥ 0,2 mm.
  - Tọa độ tính từ góc board.
- Các vùng chỉ bao quanh chỗ dây đo/dây thoát chân. Đường dòng chính không nằm trọn trong vùng nào, nên vẫn bị kiểm theo net class.
- **Kết quả:** 14 lỗi độ rộng dây → 0; DRC không thêm lỗi khác.
- **2026-12-04:** rule "U1 fan-out" đổi điều kiện thành `A.intersectsCourtyard('U1') || A.enclosedByArea('U1_FAN')`, thêm `(opt 0.2mm)`. Lý do: vùng U1_FAN đã bị xóa, và độ rộng mặc định 1,4 mm của nhóm VBUS làm bộ đi dây không vào được pad 0,2 mm của CH224Q.

## Áp dụng cho board này
- Net class nằm trong `mach-nguon-tich-hop.kicad_pro`. Rule nằm cuối `mach-nguon-tich-hop.kicad_dru`.
- Vùng rule trên board:
  - `KELVIN_CHG`: dây đo của CN3703.
  - `BMS_REF`: /B−, /BMS_N và /BAT+ hẹp tới 0,3 mm trong khối BMS. /BAT+ được thêm ở Giai đoạn 2, khi bỏ vùng In2 BAT+. Dải dòng lớn J6 → R37 → Q7 → Q8 được khoét ra ngoài vùng.
  - `VUSB_TAP_A/B`: +V_USB 0,3 mm cho LED, cổng Q3 và VCC U4, chỉ trên F.Cu.

### Vẽ vùng rule hẹp dây sao cho không nới nhầm đường dòng lớn
- `enclosedByArea` chỉ đúng khi **cả đoạn dây** nằm trọn trong vùng. Một đoạn dây chạy từ trong ra ngoài vùng vẫn bị kiểm theo net class.
  - Vì vậy, khoét đường dòng lớn ra khỏi vùng là đủ. Chỉ cần chừa khe ngay tại pad cho dây đo đi ra.
- Vùng rule có thể chỉ đặt trên một lớp. Dây cùng net ở lớp kia vẫn bị kiểm theo net class.
- Đặt dây thử cách courtyard dưới khoảng 0,15 mm thì rule thắt dây (`intersectsCourtyard`) đã cho qua. Vì vậy, điểm thử cho rule vùng phải đặt xa courtyard.
  - Hai lần thử đầu bị sai vì lý do này: một dây nằm trong courtyard J6, một dây nằm sát courtyard R18/R19.
- Bảng giá trị và kết quả 13 trường hợp thử ghi ở `DESIGN.md` mục 10.4.
- Stackup 1,6 mm: F.Cu 35 µm / In1 GND 15 µm / In2 vùng nguồn 15 µm / B.Cu 35 µm.

## Cần kiểm tra thêm
- ❓ Mức dòng via lấy theo bảng gần đúng (IPC-2152 có hiệu chỉnh theo mặt phẳng lân cận). Nên thêm via dự phòng ở các điểm 3 A.
- ❓ Khi đi dây xong, xem lại các đoạn thắt dây dài > 2 mm. Rule courtyard không giới hạn chiều dài đoạn thắt.
