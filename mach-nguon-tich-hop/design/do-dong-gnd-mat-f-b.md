# Đổ đồng GND ở F.Cu và B.Cu trong KiCad 10 để nối hết GND
> Cập nhật: 2026-12-03 · Nguồn: thiết lập rule của board, DRC hiện tại (40 chỗ chưa nối GND, 45 via GND treo), session chat · Liên quan SPEC: — · PLAN: —

## Câu hỏi
Đổ đồng GND ở mặt trên và mặt dưới thế nào để hết lỗi GND chưa nối?

## Trả lời ngắn
- Tạo **một vùng GND trên cả F.Cu và B.Cu**, bao toàn bộ board, ưu tiên thấp nhất. Nhấn **B** để đổ. Vùng tự bám vào mọi pad GND, và 45 via GND đang treo sẽ thành via khâu.
- Sau đó kiểm tra những pad GND **bị vây kín** bởi dây khác (vùng không len vào được), rồi nối tay hoặc thêm via.
- **Khối BMS dùng B− làm GND tham chiếu, không phải GND**, nên cần một vùng cấm đổ GND (hoặc một vùng B− ưu tiên cao hơn) quanh U6 và các tụ lọc.

## Giải thích

### Các bước trong KiCad 10
1. **Vẽ vùng:**
   - Cách nhanh: chọn đường viền board (lớp Edge.Cuts; chọn cả 8 đoạn bằng cách kéo khung) → chuột phải → *Create from Selection…* → chọn **Zone**.
   - Hoặc: *Place → Add Filled Zone* (**Ctrl+Shift+Z**), rồi bấm lần lượt 4 góc ngoài mép board (vùng tự cách mép theo rule 0,3 mm).
2. **Thiết lập vùng** (cửa sổ hiện ra khi tạo, hoặc nhấn **E** khi đã chọn vùng):

   | Mục | Giá trị | Lý do |
   |---|---|---|
   | Layers | **F.Cu và B.Cu** (tick cả hai) | Một vùng cho cả hai mặt, dễ sửa |
   | Net | **GND** | |
   | Zone name | GND_FB | |
   | Priority | **0** (thấp nhất) | Vùng khác (nếu có) ở cùng lớp sẽ thắng |
   | Clearance | **0,3 mm** | Đủ cho 20 V. Rule nút SW (0,5 mm) không áp cho GND |
   | Minimum width | 0,25 mm | Bỏ những sợi đồng quá mảnh |
   | Pad connections | **Thermal reliefs**, khe 0,3, nhánh 0,5 mm | Hàn dễ. Via vẫn nối liền (solid) theo rule "Vias solid to planes" |
   | Remove islands | **Always** (hoặc "Below area limit" 5 mm²) | Không để mảnh đồng thả nổi |
3. **Đổ đồng:** nhấn **B** (*Edit → Fill All Zones*).
4. **Kiểm tra:**
   - *Inspect → Design Rules Checker*, tab Unconnected: số chỗ GND chưa nối phải giảm từ 40 về gần 0.
   - Bật hiển thị từng lớp F.Cu, B.Cu để xem pad GND nào **không có nhánh thermal** (nghĩa là bị vây).
5. **Nối các pad bị vây:**
   - kéo một dây ngắn ≥ 0,5 mm từ pad ra vùng đồng gần nhất; hoặc
   - đặt via 0,6/0,3 mm sát pad (≤ 1 mm) xuống In1.

### Chỗ cần đặc biệt chú ý
| Khu vực | Làm gì | Vì sao |
|---|---|---|
| **Khối BMS (U6, C22–C29, RT2, R32, R36)** | Vẽ *Rule Area* (cấm đổ đồng: tick "Keep out copper fills") quanh khu đo của BMS trên F.Cu/B.Cu. Hoặc vẽ thêm một vùng **/B−** priority 1 ở đó | Tham chiếu của BM3451 là B−. GND (sau Q8) và B− khác nhau một shunt và hai MOSFET; khi xả 2,5 A, hai net lệch nhau vài chục mV. Pha lẫn hai net làm sai phép đo |
| **Nút SW (BUCK_SW, CHG_SW)** | Để vùng GND bao quanh (tốt, làm chắn nhiễu). Không để sợi GND mảnh nằm giữa nút SW và dây đo | |
| **Tab U5, D6, C18/C19, C10/C11, D4, Q8** | Cho các pad này nối liền vào vùng (Solid) bằng rule riêng, và đặt nhiều via (U5: lưới 3×3; Q8 S: 4–6) | Vòng dòng xung và dòng tới 5 A cần đường về điện trở thấp, đồng thời giúp tản nhiệt |
| **J1, J4 (USB-C)** | Pad vỏ và chân GND (A1/A12/B1/B12) phải được vùng đồng bám vào. Thêm 2–3 via ngay cạnh | Dòng hồi của cổng USB |
| **Mép board** | Khâu via GND dọc mép, cách nhau khoảng 5 mm, giữa vùng F, vùng B và In1 | Giảm bức xạ ra mép, nối các vùng đồng với nhau |
| **Dây D+/D−, CC** | Vùng GND hai bên dây (đồng phẳng) là tốt. Giữ khe ≥ 0,3 mm | |

### Rule nối liền (solid) cho pad công suất (tùy chọn)
Thêm vào Custom Rules:
```
(rule "Power GND pads solid"
	(condition "A.Type == 'Pad' && A.NetName == 'GND' && (A.memberOfFootprint('U5') || A.memberOfFootprint('D6') || A.memberOfFootprint('C18') || A.memberOfFootprint('C19') || A.memberOfFootprint('C10') || A.memberOfFootprint('C11') || A.memberOfFootprint('D4') || A.memberOfFootprint('Q8'))")
	(constraint zone_connection solid))
```

## Áp dụng cho board này
- **Hiện tại:** 40 chỗ chưa nối (đều GND); 45 via GND treo. Các via treo này đặt sẵn gần pad, nên sau khi đổ vùng phần lớn sẽ tự nối.
- **Board có linh kiện ở cả hai mặt** (Q4–Q8, R26–R31, SW1, U1 ở mặt dưới), vì vậy vùng GND phải có ở **cả F.Cu và B.Cu**.
- **Lỗi via chồng và via quá sát vẫn phải sửa tay:** BAT+ (9,8; 53,5), +5V (28,3; 72,0/72,5), +5V_OUT (12,8–13,8; 79,0). Đổ vùng không sửa được các lỗi này.

### Đã làm (2026-12-03)
- **Vùng GND_FB:** net GND, F.Cu + B.Cu, phủ cả board.
  - Priority 0; clearance 0,3 mm; độ rộng tối thiểu 0,25 mm; thermal khe 0,3 / nhánh 0,5 mm; luôn xóa đảo đồng.
  - **Không** đặt vùng cấm đổ đồng ở khối BMS: trong khối có pad GND (R33.2, R34.2, R36.1) cần vùng bám vào, và lớp In2 ngay dưới khối BMS đã là vùng B−.
- **Kết quả DRC:**
  - chỗ chưa nối: 40 → **5**;
  - via treo: 48 → 2;
  - không có clearance hay chập mạch mới; dây, via, linh kiện giữ nguyên.
- **Còn lại:**
  - **3 mảnh GND chưa có via**, mỗi mảnh cần 1 via 0,6/0,3 sát pad:
    - **U1.11** (pad GND chính của CH224Q, mặt dưới), KiCad (208,50; 79,50);
    - R34.2, KiCad (221,00; 106,91);
    - C5.2, KiCad (211,50; 79,05), pad này chỉ có 1 nhánh thermal.
  - **2 chỗ chưa nối có từ trước, không phải GND:**
    - C21.1 (+5V) chưa nối tới via ở (231,5; 145,5);
    - C18.1 (VSYS) chưa nối tới dây VSYS.
  - R16.2 cũng chỉ có 1 nhánh thermal.

## Cần kiểm tra thêm
- ❓ Sau khi đổ, xem lại khu BMS: đường B− và GND có bị vùng GND len vào giữa các dây đo không.
