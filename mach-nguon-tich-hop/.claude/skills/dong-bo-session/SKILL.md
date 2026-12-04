---
name: dong-bo-session
description: Liên kết với session chat dùng để kiểm tra mạch (claude.ai hoặc session Claude Code khác) qua thư mục prompt/. "xuat" tạo prompt/context.md để dán vào session đó; "nhap" đọc kết quả session đó lưu trong prompt/*.md, xác minh với mạch hiện tại rồi đưa vào SPEC.md/PLAN.md. Dùng khi người dùng nhắc tới session chat, kết quả review, prompt/, hoặc muốn lấy/gửi thông tin mạch.
argument-hint: "xuat | nhap [tên file trong prompt/]"
---

# Đồng bộ với session chat kiểm tra mạch

`prompt/` là hộp trao đổi (không commit):
- **Gửi đi:** `prompt/context.md`, do `scripts/export-context.ps1` sinh ra, gồm trạng thái mạch, lỗi mở, việc mở, kết quả kiểm tra gần nhất và mẫu trả lời.
- **Nhận về:** người dùng lưu câu trả lời của session chat thành `prompt/<chủ-đề>.md` (ví dụ `timloi.md`, `huongdan.md`).

## xuat
1. Nếu MAP.md cũ hoặc chưa chạy kiểm tra hôm nay: giao `kiem-tra-tu-dong` chạy `check-all.ps1`.
2. Chạy `.\scripts\export-context.ps1`.
3. Báo người dùng: dán nội dung `prompt/context.md` vào session chat, rồi lưu câu trả lời vào `prompt/<chủ-đề>.md` và gọi `/dong-bo-session nhap <chủ-đề>.md`.
   Nếu session kiểm tra là một session Claude Code: mở nó bằng `claude --resume`, rồi bảo nó đọc `prompt/context.md` trực tiếp.

## nhap
1. File: `$ARGUMENTS` sau chữ `nhap`, trống thì lấy file `.md` mới nhất trong `prompt/` (trừ `context.md`).
2. Tách từng phát hiện (mức, ref, mô tả, số liệu, đề xuất).
3. Xác minh từng phát hiện với mạch **hiện tại** (MAP.md phần B, `scripts/out/netlist.xml`). Kết quả review có thể đã cũ: phân loại thành *còn đúng*, *đã sửa*, *sai/không áp dụng*. Phát hiện cần tính lại thì giao `phan-tich-mach`.
4. So với SPEC.md mục 5: trùng mã cũ thì bổ sung nguồn, phát hiện mới thì đề xuất mã mới. Việc sửa thì đề xuất mã `Px.y` trong PLAN.md.
5. Trình bày bảng | Phát hiện | Xác minh | Mã SPEC | Việc PLAN |, hỏi người dùng rồi giao `cap-nhat-tai-lieu` ghi. Nguồn trong SPEC ghi `[prompt/<file>]`.
