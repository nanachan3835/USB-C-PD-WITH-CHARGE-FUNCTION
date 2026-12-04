---
name: sua-mach
description: Thực hiện một việc trong PLAN.md (mã Px.y) từ đầu đến commit - kiểm tra nhánh, phân tích, hướng dẫn sửa trong KiCad, kiểm tra lại, cập nhật MAP/SPEC/PLAN, commit. Dùng khi người dùng muốn sửa/cải tiến mạch, "làm P1.2", "làm việc tiếp theo".
argument-hint: "<mã việc, ví dụ P1.2> | tiep"
---

# Sửa mạch theo PLAN

Việc: `$ARGUMENTS` (`tiep` hoặc trống = việc `- [ ]` đầu tiên trong PLAN.md).

## 1. Chuẩn bị
- Chạy `.\scripts\check-env.ps1`. Không ở nhánh `esp32s3` thì dừng và báo người dùng.
- Đọc việc trong PLAN.md và các mã lỗi SPEC liên quan. Đọc MAP.md phần B cho giá trị hiện tại.
- Working tree có thay đổi chưa commit không thuộc việc này: hỏi người dùng commit trước hay gộp.

## 2. Phương án
- Việc chỉ đổi thuộc tính (Value, MPN, DNP, layer): tự lập phương án.
- Việc cần tính toán hoặc đổi cấu trúc mạch: giao agent `phan-tich-mach`. Linh kiện mới hoặc đổi IC: giao thêm `doi-chieu-datasheet`.
- Trình bày phương án: ref, giá trị/MPN cũ → mới, công thức kiểm chứng, ảnh hưởng tới SPEC. **Chờ người dùng đồng ý.**

## 3. Thực hiện
- Mặc định: hướng dẫn người dùng làm trong KiCad từng bước (sheet, ref, trường cần sửa; Update PCB from Schematic; vị trí đặt).
- Sửa bằng văn bản chỉ khi đúng điều kiện trong `.claude/rules/quy-trinh-mach.md` và người dùng đồng ý.
- Người dùng báo đã lưu xong thì sang bước 4.

## 4. Kiểm tra
- Giao `kiem-tra-tu-dong` chạy `check-all.ps1`. Có vi phạm mới do thay đổi này thì quay lại bước 2.

## 5. Ghi nhận và commit
- Giao `cap-nhat-tai-lieu`: PLAN `[x]` + nhật ký, SPEC (giá trị, trạng thái mã lỗi → ✔️, mục 6), update-map.
- Cho người dùng xem `git status` và `git diff --stat`, đề xuất message `Px.y: <mô tả ngắn tiếng Việt>`. Commit khi người dùng đồng ý. Push chỉ khi được yêu cầu: `git push origin esp32s3`.
