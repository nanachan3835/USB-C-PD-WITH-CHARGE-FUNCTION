---
paths:
  - "**/*.kicad_sch"
  - "**/*.kicad_pcb"
  - "**/*.kicad_pro"
  - "**/*.kicad_sym"
  - "**/*.kicad_mod"
---

# Quy trình khi làm việc với file KiCad

## Thứ tự một lần sửa mạch
1. Chọn đúng một việc `Px.y` trong PLAN.md. Việc không có trong PLAN thì thêm vào PLAN trước, có hỏi người dùng.
2. Sửa schematic trước, PCB sau (Update PCB from Schematic). Không đổi net trực tiếp trên PCB.
3. Chạy `.\scripts\check-all.ps1` (hoặc giao cho agent `kiem-tra-tu-dong`). Chỉ đọc `scripts/out/summary.md`, chỉ mở `erc.json`/`drc.json` khi cần chi tiết một mục.
4. Cập nhật SPEC.md: giá trị/công thức đã đổi, trạng thái mã lỗi liên quan, dòng mới ở mục 6.
5. Đánh dấu `[x]` trong PLAN.md, ghi vào bảng Nhật ký.
6. Commit gồm file mạch + MAP.md + SPEC.md + PLAN.md.

## Cách sửa file mạch
- Ưu tiên để người dùng sửa trong KiCad GUI; Claude đưa hướng dẫn cụ thể (ref, giá trị, MPN, vị trí).
- Sửa bằng văn bản (Edit) chỉ cho thay đổi thuộc tính đơn giản (Value, MPN, DNP, layer của một đối tượng), và chỉ khi KiCad **đã đóng** file đó (`check-env.ps1` báo KiCad đang mở). Không thêm/xóa linh kiện, dây, via bằng văn bản.
- MCP `kicad` chạy `readonly`. Chỉ đổi `KICAD_MCP_OPERATING_MODE` sang `write` khi người dùng yêu cầu rõ, và đổi lại `readonly` khi xong.
- Không chạy `kicad-cli pcb drc --save-board`.

## Khi đánh giá thiết kế
- Mọi con số phải có công thức và nguồn (datasheet, netlist, đo). Không đoán giá trị linh kiện: đọc từ `scripts/out/netlist.xml` hoặc MAP.md phần B.
- Lỗi/cảnh báo mới nhận mã kế tiếp (E.., W.., N..) trong SPEC.md mục 5.
- Baseline (`scripts/baseline/*.txt`) chỉ cập nhật bằng `-UpdateBaseline` sau khi người dùng đồng ý mục đó là "đã biết, chấp nhận".
