# Đổi TVS chống ESD trên USB D+/D− từ vỏ 0402 sang 0603: chọn linh kiện và rủi ro
> Cập nhật: 2026-12-02 · Nguồn: [DS:BTR06D3-TP] TECH PUBLIC (datasheet trên trang của kho linh kiện), thông số GG0402052R542P theo kho của fab, session chat · Liên quan SPEC: — · PLAN: —

## Câu hỏi
Đổi mọi linh kiện footprint 0402 sang 0603. Footprint mới có gây lỗi gì không?

## Trả lời ngắn
- Cả board chỉ có **2 linh kiện 0402: D1 và D2**, là TVS chống ESD trên USB_P/USB_N (D+/D− của J1, nối về GND). Mạch không đổi.
- Con cũ GG0402052R542P (Kyocera AVX) không có bản vỏ 0603. Linh kiện mới là **BTR06D3-TP** (TECH PUBLIC, 0603, mã kho của fab C42436998).
- **Rủi ro về điện: thấp.** Áp kẹp tốt hơn (9 V so với 15,5 V). Điện dung tăng từ 2,5 lên 5 pF, vẫn nằm trong giới hạn cho phép của đường D+/D−.
- **Rủi ro về bố trí: đã xử lý.** Ở vị trí cũ, footprint 0603 đụng 5 chỗ. D1/D2 được đặt lại nằm ngang, xếp chồng giữa C1 và C2. DRC không thêm lỗi; ERC 0 lỗi; board khớp schematic.

## Giải thích

### So sánh thông số
| Thông số | GG0402052R542P (cũ) | BTR06D3-TP (mới) | Đánh giá |
|---|---|---|---|
| Công nghệ | Varistor nhiều lớp | Silicon avalanche, hai chiều | Hai chiều như con cũ, nên không có chiều lắp |
| Áp làm việc | 5 V | 5,5 V | Tín hiệu D+/D− tối đa 3,6 V, nên còn dư |
| Áp bắt đầu dẫn | Vbr 5,5 V | Vv 12 V ±30 % (8,4–15,6 V) | Không dẫn khi làm việc bình thường |
| Áp kẹp | 15,5 V | 9 V (xung ESD 8 kV tiếp xúc, 30 A, đo sau 30 ns) | Tốt hơn. Hai con đo theo điều kiện khác nhau, nên chỉ so được gần đúng |
| Dòng xung | 3 A (8/20 µs) | 5 A (8/20 µs, IEC 61000-4-5) | Tốt hơn |
| ESD | IEC 61000-4-2 | IEC 61000-4-2: ±15 kV không khí, ±8 kV tiếp xúc | Tương đương |
| Điện dung | 2,5 pF | 5 pF ±30 % (tối đa 6,5 pF, đo ở 1 MHz) | Cao hơn, xem mục dưới |
| Dòng rò | 100 nA | < 1 nA | Tốt hơn |
| Nhiệt độ | −55…+125 °C | −55…+125 °C | Như nhau |
| Kích thước | 1,0 × 0,5 mm | 1,6 × 0,8 mm (± 0,2 mm) | Footprint chuẩn `D_0603_1608Metric` |

### Điện dung tăng có gây lỗi không
- D+/D− của CH224Q chỉ dùng cho các giao thức sạc nhanh cũ (BC1.2, QC). Các giao thức này chỉ đặt mức áp tĩnh 0,6–3,3 V, không truyền dữ liệu tốc độ cao.
- Ngay cả với USB 2.0 full speed, chuẩn cho phép điện dung vào của thiết bị tới 20 pF trên mỗi đường. 6,5 pF (xấu nhất) cộng điện dung chân IC và dây vẫn dưới giới hạn đó.
- **Kết luận:** không ảnh hưởng chức năng.

### Các rủi ro còn lại
1. **Áp vọt lúc bắt đầu dẫn:** loại silicon trigger có thể vọt lên tới Vv (tối đa 15,6 V) trong vài ns trước khi kẹp về 9 V. Mức này không cao hơn áp kẹp 15,5 V của con cũ, nên không phát sinh rủi ro mới.
2. **Chập VBUS sang D+/D− do cáp hỏng:** với adapter 20 V, TVS sẽ dẫn rồi cháy. Con cũ cũng vậy (Vbr còn thấp hơn), nên đây không phải rủi ro mới.
3. **Tồn kho:** con mới có khoảng 2000 cái (kiểm tra trực tiếp ngày 2026-12-02), đủ cho số lượng nhỏ. Con thay thế cùng thông số: BTR06A5-TP (TECH PUBLIC), ESDA05 (Leiditech, 5 pF, áp kẹp 25 V).
4. **Datasheet của hãng ít chi tiết:** không có land pattern và đường cong áp kẹp theo dòng. Vỏ là 0603 chuẩn, nên dùng footprint chuẩn của KiCad.
5. **Loại đã loại bỏ:**
   - Bourns CG0603MLC-05E: điện dung 0,2 pF, có thể là loại triệt ESD kích hoạt ở áp cao ❓.
   - Nexperia PTVS5V0Z1USKYL: điện dung 1,2 nF, quá lớn cho đường tín hiệu.

## Áp dụng cho board này
- **Vị trí mới (tọa độ tính từ góc trên-trái):**
  - D2 (USB_N) ở (9,6; 15,6), D1 (USB_P) ở (9,6; 17,4), cả hai góc 180°.
  - Pad USB (chân 2) quay về J1 (x 8,8); pad GND (chân 1) quay sang phải (x 10,4).
- **Khoảng cách courtyard:**
  - D2 cách C1 0,49 mm; D1 cách C2 0,49 mm; D1 cách D2 0,34 mm; cách J1 0,71 mm.
  - Phía phải còn khoảng 2,6 mm tới R3, đủ chỗ đặt via GND.
- **Đi dây:** TVS vẫn nằm giữa J1 và U1, cách chân J1 khoảng 2,6 mm. Chân 2 của D2 thẳng hàng với J1 B7 (y 15,76); chân 2 của D1 thẳng hàng với J1 B6 (y 17,26).
- **Đã cập nhật:**
  - Schematic: 12 trường của D1/D2 (Footprint, Value, MPN, Manufacturer, LCSC, Datasheet).
  - Board.
  - Hai file BOM trong `mfg/bom/`. BOM được sinh lại, nên dòng J3 cũng cập nhật theo footprint chân cắm đã đổi trước đó.

## Cần kiểm tra thêm
- ✅ Đã tra datasheet CH224 V2.0, mục 8.1.1: chân DP, DM, CFG1 của CH224Q chịu tối đa **−0,5…3,8 V**.
  - Cả con cũ (kẹp 15,5 V) lẫn con mới (kẹp 9 V) đều kẹp cao hơn 3,8 V. Đây là điều bình thường với mọi TVS trên đường tín hiệu: TVS gánh phần lớn năng lượng xung ESD, phần còn lại do diode ESD bên trong chip chịu.
  - Áp kẹp càng thấp thì phần năng lượng dồn vào chip càng nhỏ. Vì vậy con mới **giảm** rủi ro so với con cũ.
  - Khi làm việc bình thường, D+/D− ≤ 3,3 V, thấp hơn áp làm việc 5,5 V của TVS, nên TVS không dẫn và không rò.
- **Kết luận sau khi kiểm rủi ro: không cần thay đổi gì thêm.**
  - Muốn bảo vệ tốt hơn nữa thì có thể thêm điện trở nối tiếp 22–33 Ω giữa TVS và chân DP/DM. Việc này đổi mạch, nên chưa làm (không thuộc yêu cầu).
