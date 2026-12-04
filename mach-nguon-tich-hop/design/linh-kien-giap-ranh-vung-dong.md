# Linh kiện nằm giáp ranh hai vùng đồng của lớp nguồn
> Cập nhật: 2026-12-01 · Nguồn: session chat (quét pad trên board v3) · Liên quan SPEC: — · PLAN: —

## Câu hỏi
Board có nhiều linh kiện (J1, U5, D6, SW1...) nằm vắt qua ranh giới hai vùng đồng In2. Như vậy có sai gì không?

## Trả lời ngắn
- **Về điện: không sai.**
  - Pad SMD chỉ nằm trên F.Cu, không chạm In2, nên không chập và DRC không báo lỗi.
  - Lớp In1 GND liền khối nằm giữa F.Cu và In2, chắn nhiễu từ nút chuyển mạch xuống lớp nguồn.
- **Hậu quả thật có 3 điểm:**
  1. Pad nguồn nằm trên vùng In2 **khác net** thì không đặt via thẳng xuống được, phải kéo dây sang vùng đúng net.
  2. Via tản nhiệt của pad nằm trên ranh giới sẽ đục lỗ cả hai vùng.
  3. Dây trên B.Cu lấy In2 làm mặt phẳng tham chiếu. Tín hiệu nhanh đi trên B.Cu cắt qua khe giữa hai vùng sẽ bị đứt đường dòng hồi.

## Giải thích
- **Thứ tự lớp:** F.Cu → prepreg 0,21 mm → In1 (GND) → core 1,065 mm → In2 (nguồn) → prepreg 0,21 mm → B.Cu.
  - Dây trên F.Cu có dòng hồi chạy trên In1, cách 0,21 mm. Khe chia vùng ở In2 không ảnh hưởng tới dây này.
  - Dây trên B.Cu có dòng hồi chạy trên In2. Khi dây cắt qua khe, dòng hồi phải vòng tới chỗ nối giữa hai vùng (qua tụ hoặc via), làm vòng dòng lớn ra, tăng điện cảm và bức xạ.
- **Pad SMD:** chỉ có ở F.Cu. Vùng đồng In2 bên dưới thuộc net nào cũng không nối điện với pad.
- **Pad xuyên lỗ (THT):** đi qua mọi lớp.
  - Cùng net với vùng In2 thì nối vào vùng qua chân thermal.
  - Khác net thì vùng tự khoét chừa khoảng cách.
  - Không chập, nhưng lỗ khoét làm hẹp vùng nếu pad nằm sát ranh.
- **Khe giữa hai vùng 0,3 mm:** điện áp lớn nhất 20 V. IPC-2221 (lớp trong, 16–30 V) chỉ cần 0,05 mm, nên đủ.
- **Cách đặt ranh đúng:** vẽ ranh theo **vị trí chân nguồn của linh kiện**, không chia theo dải y đều nhau. Mỗi pad nguồn cần đặt via phải nằm trên vùng cùng net, hoặc cách vùng đó ≤ 1–2 mm.

## Áp dụng cho board này
Quét board v3 thấy 20 pad nguồn nằm trên vùng In2 khác net, và 15 pad vắt qua ranh giới. Không chỗ nào chập; xử lý từng nhóm như sau:

| Nhóm | Pad | Cách xử lý |
|---|---|---|
| J1 và khu LDO | J1 A9/B4, C2, C6, U2.1 (+V_USB) nằm trên vùng 3V3; C3 nằm trên khe | ✅ Đã làm (Giai đoạn 2): vùng +V_USB thêm khấc xuống y 25 (x 0,5–15,2) và y 18,6 (x 15,2–24). Không pad 3V3 nào nằm trong khấc. |
| Power path | Q3 S, D5.1 (VSYS) trên vùng P+ | ✅ Đã làm: lưỡi VSYS x 0,5–20 × y 68,3–81,8 |
| Cầu chì | F1.2 (P+) trên vùng BAT+ | ✅ Đã làm: vùng BAT+ đổi thành P+ (PWR_P+_BMS) |
| Nhánh nhỏ +V_USB | D5.2, R18, R19, R20, U4.15 | Kéo dây trên F.Cu (vùng rule VUSB_TAP) |
| +5V | L3.1, U5.4 (FB) | Dây trên B.Cu |
| /BAT+ đo | R31, J5.4 | Dây mảnh |
| U5 tab (GND) | Nằm trên ranh VSYS / +5V_BUCK | Via tản nhiệt đục lỗ cả hai vùng. Chấp nhận được, nhưng giữ lưới via gọn trong tab. |
| D6, SW1, J3, D1, J1 chân tín hiệu | Pad tín hiệu hoặc SW vắt qua ranh | Không ảnh hưởng (pad SMD, có In1 che chắn) |

Quy tắc đi dây thêm: tín hiệu (USB_P/N, CC, CFG, FB) không đi trên B.Cu cắt qua khe của In2.

Sau Giai đoạn 2, quét lại board: còn 7 pad nguồn nằm trên vùng khác net, cả 7 đều là nhánh dòng nhỏ đi bằng dây.

## Cần kiểm tra thêm
- ❓ Sau khi đặt via tản nhiệt dưới U5, cần xem lại bề rộng còn lại của vùng VSYS và +5V_BUCK quanh x 27.
