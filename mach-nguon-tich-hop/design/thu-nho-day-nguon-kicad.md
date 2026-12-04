# Thu nhỏ độ rộng dây nguồn trong KiCad 10: làm ở đâu và nhỏ tới mức nào
> Cập nhật: 2026-12-02 · Nguồn: IPC-2221 (công thức dây lớp ngoài), thiết lập thực tế trong `mach-nguon-tich-hop.kicad_pro` và `.kicad_dru` · Liên quan SPEC: — · PLAN: —

## Câu hỏi
Muốn đi dây nguồn nhỏ hơn thì chỉnh ở đâu? Nhỏ tới mức nào thì vẫn an toàn?

## Trả lời ngắn
- Độ rộng dây nguồn do **hai chỗ** quyết định:
  1. **Custom Rules** (file `.kicad_dru`). Mỗi net class có `min` và `opt`:
     - `min` là mức DRC bắt lỗi;
     - `opt` là độ rộng mà bộ đi dây tự lấy khi đi dây mới.
  2. **Net Classes** (file `.kicad_pro`): độ rộng mặc định của từng lớp net. Nếu có Custom Rules thì rule thắng.
- Đi dây nhỏ hơn `min` thì DRC báo lỗi `track_width`. Muốn nhỏ hơn thì phải **hạ `min` trong Custom Rules**.
- **Dây đã đi:** chọn dây rồi nhấn **E**, hoặc dùng *Edit → Edit Track & Via Properties* để đổi hàng loạt.
- **Mức nhỏ nhất nên dùng:** theo cột "tăng 20 °C" ở bảng dưới. Không nên nhỏ hơn mức này.

## Giải thích

### Công thức IPC-2221 cho dây lớp ngoài (F.Cu/B.Cu, đồng 35 µm)
I = 0,048 · ΔT^0,44 · A^0,725, với I tính bằng A, ΔT bằng °C, A là tiết diện tính bằng mil².
- Độ rộng = A / 1,378 mil (đồng 35 µm dày 1,378 mil). 1 mil = 0,0254 mm.
- Ở 1 A: ΔT 10 °C cần 0,30 mm; ΔT 20 °C cần 0,20 mm.
- Độ rộng tăng theo I^1,38, không tăng tuyến tính theo dòng.
- Dây nhỏ hơn thì nóng hơn và sụt áp nhiều hơn. Ví dụ dây 0,5 mm, dài 30 mm, đồng 35 µm có R ≈ 1,72·10⁻⁸ × 0,03 / (0,5·10⁻³ × 35·10⁻⁶) ≈ 29 mΩ; ở 2 A sụt khoảng 59 mV.

### Bảng cho board này
| Net class | Net | Dòng thật | Đang đặt min / opt | IPC tăng 10 °C | **Nhỏ nhất nên dùng (tăng 20 °C)** |
|---|---|---|---|---|---|
| PWR_VBUS | +V_USB | khoảng 1,8 A (35 W ở 20 V) | 1,0 / 1,4 mm | 0,67 mm | **0,45 mm** |
| PWR_BATT | P+, BAT+, B− | 2,5 A (5 A ngắn hạn khi ngắt quá dòng) | 1,0 / 1,4 mm | 1,06 mm | **0,70 mm** |
| PWR_VSYS | VSYS | 1,7 A | 0,65 / 0,8 mm | 0,62 mm | **0,42 mm** |
| PWR_5V | +5V, +5V_OUT | 2 A (3 A đỉnh) | ~~0,8 / 1,4~~ → **0,5 / 0,6 mm** (đã áp dụng 2026-12-02) | 0,78 mm | **0,52 mm** |
| PWR_SW | CHG_SW, BUCK_SW… | khoảng 2 A hiệu dụng | 0,8 / 1,2 mm | 0,78 mm | **0,52 mm** (nhưng xem lưu ý) |
| PWR_3V3 | +3V3 | 0,15 A | 0,25 / 0,3 mm | 0,1 mm | **0,2 mm** (giới hạn chế tạo thông thường) |
| PWR_GND | GND (dây) | tùy chỗ | 0,3 / 0,5 mm | — | 0,3 mm; GND chủ yếu đi qua lớp In1 |

**Lưu ý:**
- **Nút chuyển mạch (PWR_SW) không nên thu nhỏ.** Dây rộng giúp giảm điện cảm, mà vòng này lại cần **ngắn và rộng**.
- **Đường B− / Q7 / Q8 có thể chịu 5 A** trong khoảng 0,2 s khi BMS ngắt quá dòng. Đoạn này nên giữ ≥ 1,0 mm, hoặc đổ đồng.
- **Đã có ngoại lệ:** đoạn dây nằm trong courtyard linh kiện được hẹp tới 0,25 mm (rule "Neck-down at component pads"), để chui vào được pad nhỏ.

### Các bước trong KiCad 10
**A. Hạ mức tối thiểu (để DRC cho phép dây nhỏ hơn)**
1. *File → Board Setup → Design Rules → Custom Rules*.
2. Tìm rule của lớp net cần sửa, ví dụ:
   ```
   (rule "W VBUS 20V (3 A)"
   	(condition "A.Type == 'Track' && A.NetClass == 'PWR_VBUS'")
   	(constraint track_width (min 1.0mm) (opt 1.4mm)))
   ```
3. Sửa `min` (mức DRC cho phép) và `opt` (độ rộng tự lấy khi đi dây). Ví dụ: `(min 0.45mm) (opt 0.7mm)`.
4. Bấm **Check Rule Syntax** để chắc không sai cú pháp, rồi bấm **OK**.

**B. Cho độ rộng mặc định của net class khớp với rule** (không bắt buộc, nhưng tránh nhầm)
- *Board Setup → Net Classes*: sửa cột *Track Width* của lớp net đó cho bằng `opt`.

**C. Thêm sẵn các độ rộng để đổi nhanh khi đi dây**
1. *Board Setup → Design Rules → Pre-defined Sizes*.
2. Ở bảng *Tracks*, thêm các giá trị hay dùng: 0,3; 0,45; 0,5; 0,7; 1,0 mm.
3. Khi đang đi dây (phím **X**), nhấn **W** để chuyển sang độ rộng lớn hơn, **Shift+W** để chuyển sang độ rộng nhỏ hơn. Hoặc chọn trong ô *Track* trên thanh công cụ.
   - Chọn "use net class width" thì bộ đi dây lấy `opt` của rule.

**D. Đổi độ rộng dây đã đi**
- **Một đường:** đưa chuột lên dây, nhấn **U** (chọn cả đường nối liền), rồi **E** và sửa *Track width*.
- **Hàng loạt:** *Edit → Edit Track & Via Properties…*
  1. *Scope*: chọn Tracks.
  2. *Filter*: chọn theo net class (ví dụ PWR_VBUS) hoặc theo net.
  3. *Action*: "Set to specified values" rồi nhập độ rộng; hoặc "Set to net class / custom rule values" để lấy theo `opt` mới.
  4. Bấm **OK**.

**E. Kiểm tra lại:** *Inspect → Design Rules Checker*. Không còn lỗi `track_width` là được.

## Áp dụng cho board này
- Các rule nằm cuối file `mach-nguon-tich-hop.kicad_dru`, trong nhóm "Do rong day theo net class".
- **Nên** thu nhỏ: VBUS, VSYS, 5V, 3V3, theo cột "nhỏ nhất nên dùng".
- **Nên giữ:** PWR_SW, và đoạn B− → Q7 → Q8.
- Các rule ngoại lệ đã có, không cần sửa: thắt dây 0,25 mm trong courtyard; Kelvin 0,2 mm; BMS_REF 0,3 mm; VUSB_TAP_A 0,3 mm.

### Đã áp dụng cho PWR_5V (2026-12-02)
- Rule "W 5V / 5V_OUT": `(min 0.5mm) (opt 0.6mm)`, trước là 0,8 / 1,4 mm. Net class PWR_5V: Track Width 0,6 mm.
- **Tính lại theo IPC-2221** (lớp ngoài 35 µm, 2 A liên tục): dây 0,5 mm nóng thêm khoảng 21 °C, dây 0,6 mm khoảng 16 °C. Đỉnh 3 A chỉ ngắn hạn.
- **Sụt áp:** dây 0,6 mm dài 20 mm có R ≈ 1,72·10⁻⁸ × 0,02 / (0,6·10⁻³ × 35·10⁻⁶) ≈ 16 mΩ, ở 2 A sụt khoảng 33 mV.
  - Đoạn từ L3 tới J4 nên ngắn, vì nó cộng thẳng vào sụt áp cáp USB.
  - Đường chính +5V_OUT vẫn đi qua vùng In2 rộng.
- **Thử rule:** dây +5V_OUT 0,45 mm bị DRC báo lỗi; dây 0,5 và 0,6 mm qua. Via nguồn vẫn ≥ 0,8/0,4 mm.

## Cần kiểm tra thêm
- ❓ Nếu đóng hộp kín, nhiệt độ quanh board cao, thì nên dùng cột "tăng 10 °C" thay cho cột "tăng 20 °C".
