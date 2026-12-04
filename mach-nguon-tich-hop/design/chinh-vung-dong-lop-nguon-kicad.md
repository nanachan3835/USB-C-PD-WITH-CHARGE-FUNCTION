# Cách tự chỉnh vùng đồng lớp nguồn In2 trong KiCad 10
> Cập nhật: 2026-12-02 · Nguồn: session chat, thiết lập vùng thực tế trên board · Liên quan SPEC: — · PLAN: —

## Câu hỏi
Muốn tự chỉnh ranh giới các vùng đồng trên lớp nguồn In2 thì làm thế nào cho đúng?

## Trả lời ngắn
- Chỉ lớp **In2.Cu** có vùng nguồn. In1 là GND liền khối, **không** sửa.
- Có hai cách:
  1. **Kéo góc vùng**: giữ khe ≥ 0,3 mm giữa hai vùng. Đây là cách board đang dùng.
  2. **Cho các vùng chồng lên nhau và đặt mức ưu tiên (priority)**: KiCad tự chừa khe đúng bằng clearance. Không phải canh khe bằng tay, nên dễ sửa hơn.
- Sửa xong: nhấn **B** để đổ lại đồng, rồi chạy **DRC**.

## Giải thích

### Thiết lập hiện có của mỗi vùng (xem bằng phím **E** khi chọn vùng)
| Mục | Giá trị | Ý nghĩa |
|---|---|---|
| Net | +V_USB / +3V3 / /P+ / /VSYS / /+5V_OUT | Mỗi vùng một net |
| Layer | chỉ In2.Cu | |
| Clearance | 0,3 mm | Khoảng cách tới đồng khác net, cũng là khe giữa hai vùng |
| Minimum width | 0,25 mm | Phần đồng mảnh hơn mức này bị bỏ khi đổ |
| Pad connections | Thermal relief: khe 0,3 mm, nhánh 0,5 mm | Rule trong `.kicad_dru` ép via nối liền (solid), pad xuyên lỗ dùng thermal |
| Priority | 0 cho tất cả | Không có vùng nào đè lên vùng nào |

**Tọa độ:** từ 2026-12-02, người thiết kế đã dời board, nên gốc board (góc trên-trái Edge.Cuts) trong KiCad nằm ở **(194,825; 52,05)**. Một điểm ghi (20; 68) trong tài liệu này sẽ hiện trong KiCad là X = 214,825, Y = 120,05.

**Khi dời cả board:** phải chọn cả vùng đồng (In1 GND và các vùng In2) để chúng dời cùng. Nếu không, vùng nằm ra ngoài board. Lần dời ngày 2026-12-02 bị đúng lỗi này: 6 vùng In1/In2 lệch (−57,15; −2,55) mm so với board và đã được dời lại.

### Cách 1 – Kéo góc vùng (giữ khe 0,3 mm)
1. Ở bảng Appearance, chọn lớp **In2.Cu**. Có thể ẩn F.Cu/B.Cu để dễ nhìn.
2. Đặt lưới **0,1 mm** (hoặc 0,05 mm) để dễ canh khe đúng 0,3 mm.
3. Bấm vào **mép** vùng cần sửa (không bấm vào giữa vùng). Các góc hiện chấm vuông.
   - **Kéo một góc:** kéo chấm vuông.
   - **Kéo cả một cạnh:** kéo chấm ở giữa cạnh.
   - **Thêm góc:** chuột phải lên cạnh → *Create Corner*. Cần thêm góc khi muốn tạo khấc hoặc lưỡi.
   - **Xóa góc:** chuột phải lên góc → *Remove Corner*.
   - **Nhập tọa độ chính xác:** đưa chuột vào góc, nhấn **M** (Move) rồi **Enter** để gõ tọa độ.
4. Sửa vùng bên cạnh sao cho **khe giữa hai mép đúng 0,3 mm**. Ví dụ: vùng trên kết thúc ở y 68,0 thì vùng dưới bắt đầu ở y 68,3.
5. Nhấn **B** (Fill All Zones) để đổ lại, rồi chạy **Inspect → Design Rules Checker**.

### Cách 2 – Vùng chồng nhau + priority (khuyên dùng khi phải sửa nhiều)
1. Chọn vùng **nhỏ hơn hoặc quan trọng hơn**, nhấn **E**, đặt *Priority level* cao hơn. Ví dụ:
   - +3V3 = 3;
   - lưỡi VSYS và P+ = 2;
   - các vùng còn lại = 1;
   - vùng nền to nhất (+V_USB) = 0.
2. Kéo mép vùng ưu tiên cao **chồng hẳn lên** vùng ưu tiên thấp, không cần canh khe.
3. Nhấn **B**. KiCad đổ vùng ưu tiên cao trước, vùng thấp hơn tự khoét chừa đúng 0,3 mm quanh nó.
4. Muốn đổi ranh, chỉ cần kéo mép vùng ưu tiên cao. Vùng nền tự lấp kín phần còn lại.

### Tạo vùng mới hoặc cắt một phần vùng
- **Vùng mới:** nhấn **Ctrl+Shift+Z** (Add Filled Zone), bấm vào điểm đầu, chọn net, layer In2.Cu, clearance 0,3, min width 0,25, rồi vẽ đa giác. Nhấn đúp để đóng.
- **Khoét một lỗ trong vùng:** chọn vùng → chuột phải → *Zones → Add Cutout Area*.
- **Gộp hai vùng cùng net:** chọn cả hai → chuột phải → *Zones → Merge Zones*.

### Quy tắc khi chỉnh (để không làm hỏng chức năng)
1. **Pad nguồn nào cần via xuống In2 thì phải nằm trọn trên vùng cùng net**, cách mép vùng ≥ 0,5 mm để còn chỗ cho via.
2. **Khe giữa hai vùng ≥ 0,3 mm.** Theo IPC-2221, lớp trong ở 16–30 V chỉ cần 0,05 mm; giữ 0,3 mm để còn dư cho sai số chế tạo.
3. **Dải đồng hẹp nhất ≥ 2 mm** ở chỗ có dòng chạy qua. Lớp trong dày 15 µm, 1 A cần rộng khoảng 1,5–2 mm (IPC-2221, tăng 10 °C).
4. **Không cắt khe** ngay dưới đường tín hiệu đi ở **B.Cu**, vì B.Cu lấy In2 làm mặt tham chiếu. Dây ở F.Cu thì không ảnh hưởng (tham chiếu In1).
5. **Mỗi vùng phải có ít nhất một via hoặc pad xuyên lỗ cùng net.** Nếu không, DRC báo "isolated copper" và KiCad có thể xóa phần đồng đó khi đổ.
6. Không để vùng nào chạy ra sát mép board. KiCad tự chừa 0,3 mm theo rule "Board edge clearance".

## Áp dụng cho board này
- Ranh giới hiện tại xem bảng ở `DESIGN.md` mục 10.1b, hoặc `design/danh-gia-chia-vung-in2.md`.
- Các chỗ ranh nằm sát chân linh kiện, cần cẩn thận khi kéo:
  - **Khấc +V_USB quanh J1/U2** (y 18,6 và y 25): nằm sát R5, C5, U2.5 (+3V3).
  - **Lưỡi +V_USB tới U4.15** (x 40,4–43,2, y 68–73): chân 14 (P+) ngay cạnh, cách 0,65 mm.
  - **Lưỡi +V_USB tới R20.1** (x 12,7–14, y 68–75,5): sát D5.1 (VSYS).
  - **Ranh P+/VSYS ở x 20/20,3:** chân S và D của Q3 nằm hai bên.
- **Sau khi tự sửa vùng trên board, hãy báo lại.** Script tôi dùng để dựng board sẽ ghi đè thay đổi tay nếu chạy lại. Lần sau tôi sẽ đọc vùng từ board, không dựng lại từ script.

### Sau khi kéo góc: nắn thẳng cạnh
- Kéo góc bằng tay dễ để lại **gấp khúc nhỏ** (0,1–0,5 mm) hoặc cạnh hơi xiên (ví dụ x 153,002 → 152,972). Những chỗ này làm vùng đổ ra răng cưa và khó canh khe.
- Cách tránh:
  - bật lưới 0,1 mm và chế độ bắt điểm theo lưới;
  - kéo cả **cạnh** (chấm giữa cạnh), thay vì kéo từng góc;
  - xóa các góc thừa nằm trên một đường thẳng (*Remove Corner*).
- Kiểm tra: chọn vùng rồi nhấn **E**. Các tọa độ góc phải trùng nhau theo từng cặp X hoặc Y.

## Cần kiểm tra thêm
- ❓ Nếu chuyển sang cách 2 (priority), cần chạy lại DRC xem có vùng nào bị khoét quá mảnh (< 0,25 mm) không.
