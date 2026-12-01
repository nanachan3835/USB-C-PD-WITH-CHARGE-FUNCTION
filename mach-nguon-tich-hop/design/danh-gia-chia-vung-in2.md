# Đánh giá lại cách chia vùng đồng lớp nguồn In2
> Cập nhật: 2026-12-01 · Nguồn: session chat (đo trên board sau Giai đoạn 3) · Liên quan SPEC: — · PLAN: —

## Câu hỏi
Vì sao lớp In2 bị chia thành 7 vùng đồng? Cách chia đó có hợp lý không?

## Trả lời ngắn
- **Cách đã làm:** mỗi mức điện áp một vùng, cắt theo **dải y** của từng khối mạch (USB/PD → BMS → sạc → buck). Đây là kiểu "lớp nguồn chia vùng theo mức áp" thường gặp.
- **Chỗ chưa đúng:** ranh vùng được vẽ theo khối, **không theo đường dòng và số pad mà vùng thật sự phục vụ**. Đo lại thì:
  - 2 vùng gần như vô dụng: PWR_P+_BMS phục vụ 1 pad, PWR_5V_BUCK phục vụ 3 pad nằm sát nhau.
  - 2 đường dòng dài nhất lại không có vùng nào đỡ: P+ từ R15 tới F1 (khoảng 45 mm, 2,5 A) và +5V từ L2 tới L3 (khoảng 32 mm, 2 A).
  - Không có đồng GND trên In2. 6 khe chia cắt đường dòng hồi của dây đi trên B.Cu.

## Giải thích
- **Lớp In2 chỉ dày 15 µm,** bằng 0,43 lần lớp ngoài 35 µm. Một vùng In2 chỉ có ích khi:
  1. nó dẫn dòng đi **xa** (vài chục mm), thay một dây ngoài dài; hoặc
  2. nó phát nguồn cho **nhiều pad rải rác**, đỡ phải đi nhiều dây.
  - Vùng nằm dưới vài pad đã sát nhau trên F.Cu thì không có tác dụng gì. Nó chỉ thêm khe chia và thêm đảo đồng phải khâu via.
- **Mặt tham chiếu của B.Cu là In2.** Mỗi khe chia buộc dòng hồi của dây B.Cu phải vòng qua tụ hoặc via. Càng nhiều vùng thì càng nhiều khe, B.Cu càng khó dùng cho tín hiệu.
- **Đồng In2 không phải nguồn thì nên là GND.** Khi đó B.Cu có mặt tham chiếu liền, và via GND của vòng nóng (D6, tab U5, Q8 S) nối được xuống hai mặt GND.
- Ví dụ điện trở (ρ đồng = 1,72·10⁻⁸ Ω·m): +V_USB đi 45 mm.
  - Qua In2 rộng 14 mm, dày 15 µm: 1,72·10⁻⁸ × 0,045 / (0,014 × 15·10⁻⁶) ≈ 3,7 mΩ.
  - Qua dây F.Cu rộng 1,4 mm, dày 35 µm: 1,72·10⁻⁸ × 0,045 / (1,4·10⁻³ × 35·10⁻⁶) ≈ 15,8 mΩ.
  - Vùng +V_USB vì vậy có tác dụng thật.

## Áp dụng cho board này

| Vùng | Diện tích | Pad cùng net nằm trong vùng | Đường dòng | Đánh giá |
|---|---|---|---|---|
| PWR_VUSB_20V | 2062 mm² | 21/26 | J1/J2 → Q2, C10/C11: 45 mm, 1,8 A | ✅ Có tác dụng |
| PWR_3V3 | 421 mm² | 12/12 | 150 mA, rải trong khu USB dày đặc | ✅ Chấp nhận được |
| PWR_P+_BMS | 769 mm² | **1/9** (chỉ F1.2) | Không nối với vùng P+ phía sạc | ❌ Vô dụng (do đổi ở Giai đoạn 2) |
| PWR_P+_12V6 | 396 mm² | 8/9 | R15 → Q3, C13/C14: khoảng 23 mm | ✅ Có tác dụng, nhưng chưa tới F1 |
| PWR_VSYS | 640 mm² | 7/7 | D5, Q3 → C18, U5: khoảng 12 mm, 1,7 A | ✅ Có tác dụng |
| PWR_5V_BUCK | 614 mm² | **3/5** (L2.2, C20, C21 sát nhau) | Không tới L3.1 (khoảng 32 mm) | ❌ Gần như vô dụng |
| PWR_5V_OUT | 765 mm² | 9/9 | L3 → J4: khoảng 20 mm, 2 A | ✅ Có tác dụng |

**Đề xuất (chờ duyệt):**
- Giữ 5 vùng có tác dụng.
- Đổi PWR_P+_BMS và PWR_5V_BUCK thành **GND**.
- Lấp phần In2 còn trống bằng GND (vùng ưu tiên thấp).
- Hai đường dòng dài đi lớp ngoài, rộng theo net class:
  - P+ (R15 → F1): cầu B.Cu 2,0 mm.
  - +5V (L2 → L3): B.Cu 1,4 mm, hoặc dời L3 lại gần L2.

## Cần kiểm tra thêm
- ❓ Có nên dời L3/C30–C32 sang gần L2 để +5V không phải đi 32 mm không? Việc này đổi bố trí vùng 3.
