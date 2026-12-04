# Đi dây vòng dòng xung của mạch buck (CN3703, LM2596) và đường dòng lớn của BMS
> Cập nhật: 2026-12-01 · Nguồn: [DS:CN3703], [DS:LM2596] mục 9.4, session chat · Liên quan SPEC: — · PLAN: —

## Câu hỏi
Đi dây các vòng có dòng xung (nút chuyển mạch) trước tiên như thế nào cho đúng?

## Trả lời ngắn
- Đi các vòng dòng xung **trước mọi dây khác**, chỉ trên lớp ngoài sát mặt GND (F.Cu, ngay trên In1). **Không đặt via trên nút SW.**
- Vòng cần ngắn nhất là vòng **tụ vào → khóa → diode → GND của tụ vào**. Dòng trong vòng này đổi chiều đột ngột mỗi chu kỳ (di/dt lớn).
- Dây rộng, ngắn, ít góc. Với chân nhiều pin (SO-8), dùng nhiều dây song song phủ kín cả hàng chân.

## Giải thích
- **Vòng nóng của mạch buck:** khi khóa đóng, dòng chạy qua tụ vào → khóa → cuộn cảm; khi khóa ngắt, dòng chạy qua diode → cuộn cảm. Đoạn chung là cuộn cảm, dòng trong đó liên tục. Đoạn **tụ vào – khóa – diode** có dòng nhảy từ 0 lên I mỗi chu kỳ.
  - Điện cảm ký sinh của vòng này sinh gai áp V = L·di/dt. Ví dụ 10 nH × 2 A / 20 ns = 1 V.
  - Diện tích vòng càng lớn thì bức xạ EMI càng mạnh.
- **Dòng hồi qua mặt GND:** dây trên F.Cu cách In1 GND 0,21 mm. Dòng hồi tần số cao chạy ngay dưới dây, nên diện tích vòng ≈ chiều dài dây × 0,21 mm. Vì vậy chỉ cần dây ngắn; GND của tụ và diode xuống In1 bằng via (đặt ở giai đoạn sau).
- **Không đặt via trên nút SW:** via thêm khoảng 0,5–1 nH, và đưa nút dV/dt lớn sang lớp khác, ghép nhiễu vào lớp nguồn.
- **Đi dây dưới thân IC (TO-263):** giữa đầu các chân và tab có khe khoảng 2,15 mm. Dây 1,2 mm vừa khe, còn cách mỗi bên 0,47 mm.
  - Ưu điểm: ngắn hơn đường vòng ngoài, và hai bên là đồng GND (chân 3, chân 5, tab), nên dòng hồi chạy sát dây.
  - Nhược điểm: dây đi sát chân FB. Với LM2596 bản cố định 5 V, FB nối thẳng ra đầu ra (trở kháng thấp), nên ảnh hưởng nhỏ. Với bản chỉnh áp (FB nối cầu phân áp trở kháng cao) thì **không** nên đi dây như vậy.
- **Tụ vào xoay pad nguồn về phía khóa:** pad nối nguồn của tụ phải quay vào chân S của MOSFET. Nếu không, dây nguồn phải vòng qua pad GND của chính tụ, làm vòng dài thêm.
- **Hàng chân SO-8 (MOSFET):** 3–4 chân cùng net. Dùng 2–3 dây song song, mỗi dây 1,2–2,1 mm, phủ kín cả hàng chân để chia dòng đều. Giữ cách chân cổng (gate) ≥ 0,6 mm.

## Áp dụng cho board này
- **Đường dòng BMS** (tới 5 A ngắn hạn), toàn bộ trên F.Cu:
  - J6.2 → R37.1: dây 2,5 mm, dài 6,6 mm.
  - R37.2 → Q7 S: hai dây 2,1 mm + 1,2 mm.
  - Q7 D ↔ Q8 D (/BMS_MID): ba dây 1,6 mm, dài 3,6 mm.
- **CN3703**:
  - C10/C11 xoay 180°, pad +V_USB quay về Q2.
  - Q2 S: dây 2,6 mm. Q2 D → D3: dây 1,8 mm. D3 → D4 → L1 (CHG_SW): dây 1,8 mm.
  - L1 → R15 (CSP): dây 1,5 mm.
- **LM2596**:
  - C18 → U5.1: dây 1,5 mm chéo 45°, nối cả C19.
  - U5.2 → D6 → L2 (BUCK_SW): dây 1,2–1,5 mm đi dưới thân U5.
- **Chưa làm** (giai đoạn sau): via GND của C10/C11, D4, D6, C18/C19, Q8 S và tab U5; nối các vùng In2.

## Cần kiểm tra thêm
- ❓ Nếu có máy hiện sóng: đo gai áp trên BUCK_SW và CHG_SW. Nếu gai lớn, thêm mạch snubber RC song song diode.
