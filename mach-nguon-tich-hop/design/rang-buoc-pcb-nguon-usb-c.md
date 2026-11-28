# Ràng buộc PCB (clearance, độ rộng dây, via) cho board nguồn USB-C PD
> Cập nhật: 2026-11-28 · Nguồn: PCB/Autorouter_PCB_2026-11-28.dsn, fab_profile (giới hạn nhà sản xuất), session chat · Liên quan SPEC: — · PLAN: —

## Câu hỏi
Đặt constraint nào cho board 4 lớp 45,72 × 33,02 mm, VBUS tới 5 A / 28 V?

## Trả lời ngắn
Giữ rule gốc của DSN cho tín hiệu (dây 0,254 mm, clearance 0,1524 mm, via 0,61/0,305 mm), thêm net class riêng cho nguồn (VBUS 1,0 mm, clearance 0,2 mm, via 0,8/0,4 mm; GND 0,4 mm; +3V3 0,3 mm), mép board 0,3 mm (USB-C 0,2 mm).

## Giải thích
- DSN gốc: mọi class `width 10 mil`, `clearance 6 mil`, via `via0` 24 mil; lớp In1/In2 khai `power`, `use_net GND`.
- Nhà sản xuất (4 lớp, 1 oz): dây/khe tối thiểu 0,09 mm, lỗ via 0,2 mm, via 0,45 mm, mép board 0,2 mm (khuyến nghị 0,3 mm), lỗ PTH tới đồng 0,28 mm → rule gốc đều nằm trên giới hạn, không tốn thêm tiền.
- Dòng VBUS: 5 A trên lớp ngoài 1 oz cần cỡ 2,5–3 mm nếu chỉ dùng dây (IPC-2221, ΔT ≈ 10 °C). Thiết kế gốc dùng mảng đồng (pour) +V_USB từ J1 sang J2 trên lớp TOP; net class 1,0 mm là mức tối thiểu cho dây nối nhánh, đoạn chính nên là vùng đồng.
- Lỗ bắt vít pad 7,5 mm đặt ở 4,064 mm từ mép → còn 0,314 mm, nên mép board đặt 0,3 mm (đạt khuyến nghị). Vỏ USB-C nằm sát mép (connector gắn cạnh) → ngoại lệ 0,2 mm = mức tối thiểu của nhà sản xuất.
- CH224Q DFN-10 bước 0,4 mm: khe pad 0,2 mm ≥ clearance 0,15 mm.

## Áp dụng cho board này
- Net class trong `mach-nguon-tich-hop.kicad_pro`: Default, PWR_VBUS (+V_USB), PWR_GND (GND), PWR_3V3 (+3V3).
- Rule riêng ở cuối `mach-nguon-tich-hop.kicad_dru` (sau khối rule của fab profile).
- Stackup JLC04161H-7628 (1,6 mm): F.Cu / prepreg 0,2104 / In1 GND / core 1,065 / In2 GND / prepreg 0,2104 / B.Cu.

## Cần kiểm tra thêm
- ❓ Lỗ via gốc không ghi trong DSN (chỉ có đường kính 24 mil); chọn 12 mil (0,305 mm) theo mặc định EasyEDA.
- ❓ Khi đi dây: làm vùng đồng +V_USB rộng trên TOP như bản gốc, khâu via GND quanh J1/J2.
