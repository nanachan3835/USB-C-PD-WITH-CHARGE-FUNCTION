# Project Instructions

## Language & Communication

- Luôn phản hồi, giải thích và giao tiếp hoàn toàn bằng tiếng Việt (Vietnamese).
- Khi tạo các thông điệp commit (git commit messages), hãy viết bằng tiếng Việt ngắn gọn, súc tích.

## Project Scope

- Chỉ được phép đọc, sửa đổi và làm việc với các tệp tin nằm trong thư mục project hiện tại này.
- Không tự ý truy cập hoặc thực thi lệnh tác động đến các thư mục cha hoặc thư mục hệ thống khác ngoài project.
- Ngoại lệ: được chạy `kicad-cli` của KiCad 10 (qua `scripts/`) và MCP server `kicad` (`uvx kicad-mcp-pro`), vì chúng chỉ đọc/ghi file trong project.

## Dự án

Review và thiết kế cập nhật board cảm biến không khí `air_quality_sensor` (KiCad 10, 4 lớp), chuyển từ ESP32-C3 sang ESP32-S3.

- **Nhánh:** `main` giữ nguyên, không bao giờ sửa. Làm việc trên `esp32s3`. Chi tiết trong `.claude/rules/git-nhanh.md`.
- **Đọc trước khi làm:** `MAP.md` (cấu trúc + trạng thái mạch), `SPEC.md` (tính toán, lỗi/cảnh báo có mã), `PLAN.md` (việc theo mã `Px.y`).
- **Kiểm tra:** `.\scripts\check-all.ps1`, chỉ đọc tóm tắt `scripts/out/summary.md`.
- **Sau mỗi lần sửa mạch:** cập nhật MAP.md (`scripts/update-map.ps1`), SPEC.md, PLAN.md trong cùng commit.
- **Kiến thức thiết kế:** mọi câu trả lời về kiến thức thiết kế đều được ghi vào `design/<chu-de>.md`, tên file theo nội dung, có mục lục ở `design/README.md`. Chi tiết trong `.claude/rules/kien-thuc-thiet-ke.md`.

## Phân việc cho agent (tiết kiệm token)

| Việc | Giao cho |
|---|---|
| Chạy script kiểm tra, tóm tắt kết quả | `kiem-tra-tu-dong` (Haiku) |
| Cập nhật checkbox, trạng thái, bảng trong MAP/SPEC/PLAN | `cap-nhat-tai-lieu` (Haiku) |
| So linh kiện với datasheet | `doi-chieu-datasheet` (Sonnet) |
| Tính toán, đánh giá thiết kế, lập phương án sửa | `phan-tich-mach` (Opus) |

Session chính điều phối, trình bày cho người dùng và hỏi trước khi ghi. Quy trình có sẵn: `/kiem-tra-mach`, `/sua-mach`, `/doi-chieu-datasheet`, `/dong-bo-session`.
