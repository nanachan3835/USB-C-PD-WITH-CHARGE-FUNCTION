---
paths:
  - "MAP.md"
  - "SPEC.md"
  - "PLAN.md"
  - "prompt/**"
---

# Quy tắc cho MAP.md, SPEC.md, PLAN.md

| File | Chứa | Không chứa |
|---|---|---|
| MAP.md | Phần A: cấu trúc thư mục, script, harness (viết tay). Phần B: trạng thái mạch (tự sinh) | Tính toán, kế hoạch |
| SPEC.md | Thông số, công thức, giá trị R/C/L, IC, ngân sách dòng, lỗi/cảnh báo có mã, lịch sử kiểm tra | Các bước làm |
| PLAN.md | Việc cần làm theo giai đoạn, checkbox, mã `Px.y`, nhật ký | Lý giải dài (để trong SPEC hoặc design/) |
| design/*.md | Kiến thức thiết kế theo chủ đề: vì sao, công thức, quy tắc, áp dụng cho board (xem `kien-thuc-thiet-ke.md`) | Trạng thái lỗi, checkbox |

- Không sửa tay giữa `<!-- AUTO:BEGIN -->` và `<!-- AUTO:END -->` trong MAP.md, chạy `scripts/update-map.ps1`.
- Phần A của MAP.md cập nhật khi thêm/xóa thư mục, script, skill, agent.
- SPEC: mỗi dòng tính toán có công thức, giá trị, nguồn (`[N]`, `[T]`, `[DS:<ic>]`, `[R1]`...) và trạng thái (✅ ⚠️ ❗ ✔️ ❓). Đơn vị SI, dấu phẩy thập phân.
- Lỗi đã sửa: đổi trạng thái thành `✔️ <commit>`, không xóa dòng, để giữ lịch sử.
- Mã lỗi SPEC và mã việc PLAN phải trỏ nhau qua cột `PLAN` và ghi chú `(E02)` trong PLAN.
- `prompt/` là hộp trao đổi với session chat kiểm tra mạch: chỉ đọc file kết quả; chỉ ghi `prompt/context.md` (qua `scripts/export-context.ps1`).
