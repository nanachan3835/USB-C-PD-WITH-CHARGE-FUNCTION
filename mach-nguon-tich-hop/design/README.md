# Mục lục kiến thức thiết kế

| File | Chủ đề | SPEC/PLAN |
|---|---|---|
| [nguon-usb-c-pd-ch224q.md](nguon-usb-c-pd-ch224q.md) | Phân tích schematic nguồn USB-C PD CH224Q 5–28 V | — |
| [rang-buoc-pcb-nguon-usb-c.md](rang-buoc-pcb-nguon-usb-c.md) | Net class, độ rộng dây IPC-2221, via, Kelvin, clearance SW; cách thử rule DRC | — |
| [../ke-hoach.md](../ke-hoach.md) | Kế hoạch tích hợp sạc 3S: CH224Q 20 V → CN3703 → BM3451 → LM2596 5 V | — |
| [kiem-tra-schematic-sac-pin.md](kiem-tra-schematic-sac-pin.md) | Rà soát thông số schematic so với datasheet (CN3703, BM3451, LM2596, TPS709, USB-C) | — |
| [../DESIGN.md](../DESIGN.md) | Tài liệu thiết kế tổng hợp: nguyên lý, cách nối, tính toán, PCB, thử nghiệm | — |
| [linh-kien-giap-ranh-vung-dong.md](linh-kien-giap-ranh-vung-dong.md) | Linh kiện nằm giáp ranh vùng đồng In2: khi nào vô hại, khi nào phải đổi ranh | — |
| [di-day-vong-dong-xung.md](di-day-vong-dong-xung.md) | Đi dây vòng dòng xung buck (CN3703, LM2596) và đường dòng lớn BMS: thứ tự, độ rộng, đi dưới thân TO-263 | — |
| [danh-gia-chia-vung-in2.md](danh-gia-chia-vung-in2.md) | Đánh giá lại cách chia 7 vùng In2: vùng nào có tác dụng, vùng nào thừa, đề xuất đổi sang GND | — |
| [tvs-esd-usb-0402-sang-0603.md](tvs-esd-usb-0402-sang-0603.md) | Đổi TVS D1/D2 (USB D+/D−) từ 0402 sang 0603: chọn BTR06D3-TP, so thông số, rủi ro, vị trí mới | — |
| [chinh-vung-dong-lop-nguon-kicad.md](chinh-vung-dong-lop-nguon-kicad.md) | Hướng dẫn tự chỉnh vùng đồng In2 trong KiCad 10: kéo góc, priority, quy tắc khe/độ rộng, chỗ cần cẩn thận | — |
| [thu-nho-day-nguon-kicad.md](thu-nho-day-nguon-kicad.md) | Thu nhỏ dây nguồn trong KiCad 10: sửa rule min/opt, net class, đổi dây hàng loạt; bảng độ rộng IPC 10/20 °C cho từng net | — |
| [doi-0603-sang-0805.md](doi-0603-sang-0805.md) | Đổi R/C 0603 → 0805: ảnh hưởng điện (công suất, DC bias, ESL), bố trí đã giãn, D1/D2 giữ 0603, MPN mới | — |
| [danh-gia-bo-tri-linh-kien.md](danh-gia-bo-tri-linh-kien.md) | Đánh giá bố trí linh kiện hiện tại (chỉ kiểm tra): 4 lỗi nặng (lỗ vít, vòng buck LM2596, tụ vào CN3703, shunt R37), điểm cần cải thiện, điểm tốt | — |
| [danh-gia-di-day.md](danh-gia-di-day.md) | Đánh giá dây người thiết kế tự đi (lần 1): GND chưa nối, via nguồn sai rule, vùng rule bị mất, dây trên In2, dây B.Cu cắt khe | — |
| [kiem-tra-toan-mach.md](kiem-tra-toan-mach.md) | Kiểm tra độ chính xác và hoàn thiện toàn mạch sau đi dây: GND chưa nối 35 pad, via chồng, dây đo BMS_N/VCC dài, lỗi DRC | — |
| [do-dong-gnd-mat-f-b.md](do-dong-gnd-mat-f-b.md) | Hướng dẫn đổ đồng GND F.Cu/B.Cu trong KiCad 10: thiết lập vùng, khu BMS dùng B−, pad công suất solid, khâu via | — |
| [ke-hoach-sua-mach.md](ke-hoach-sua-mach.md) | Kế hoạch sửa mạch sau đổ đồng/đi dây: giai đoạn A (bắt buộc), B (dòng lớn, vòng nóng), C (dây đo, in lụa) | — |
| [bao-cao-kiem-tra-day-sut-ap-gnd-fb.md](bao-cao-kiem-tra-day-sut-ap-gnd-fb.md) | Báo cáo lệnh + kết quả + đánh giá: DRC có/không đổ vùng, mảnh GND_FB tách tại Q8 (âm pin hở), độ dài dây, KiPI sụt áp/via | — |
| [kiem-tra-dong-via-bang-plugin.md](kiem-tra-dong-via-bang-plugin.md) | Kiểm tra dây/via/đường dòng bằng DRC, pcb-heatmap, KiCadRoutingTools, KiPI (DC IR drop): sụt áp, via đơn quá tải, điểm nóng D6/U5, mặt tham chiếu | — |
| [danh-gia-vong-nong-kipi.md](danh-gia-vong-nong-kipi.md) | Vòng nóng LM2596/CN3703 bằng KiPI (2,2/2,0 nH), nhiễu lên net nhạy, đường hồi, mức đạt chuẩn PCB | — |
| [tu-loc-chan-do-ntc-vm.md](tu-loc-chan-do-ntc-vm.md) | Tụ lọc chân TEMP (CN3703) và VM (BM3451): vì sao không đổi RT1/R33, tính mức giảm nhiễu trên phổ KiPI, giá trị và vị trí tụ | — |
