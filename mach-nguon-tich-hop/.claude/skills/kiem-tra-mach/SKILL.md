---
name: kiem-tra-mach
description: Kiểm tra toàn bộ mạch air_quality_sensor (môi trường, ERC, DRC, MAP.md) và ghi kết quả vào SPEC.md. Dùng khi người dùng muốn "kiểm tra mạch", "chạy ERC/DRC", "xem mạch còn lỗi gì", hoặc sau khi sửa mạch.
argument-hint: "[erc|drc|all]"
---

# Kiểm tra mạch

Phạm vi: `$ARGUMENTS` (bỏ trống = all).

1. Giao cho agent `kiem-tra-tu-dong` chạy script tương ứng (`check-all.ps1` cho all). Không tự đọc JSON đầy đủ trong session chính.
2. Với mỗi vi phạm **mới** mà agent báo:
   - Đã có mã trong SPEC.md mục 5: ghi nhận, không tạo mã mới.
   - Chưa có mã và nguyên nhân rõ (ví dụ đối tượng đặt sai lớp): đề xuất mã mới E../W../N.. và việc PLAN tương ứng.
   - Chưa rõ nguyên nhân: giao agent `phan-tich-mach` với đúng vi phạm đó (ref, loại, vị trí từ `scripts/out/drc.json`).
3. Với mục **đã hết** so với baseline: đề xuất đổi trạng thái mã tương ứng thành ✔️.
4. Trình bày cho người dùng: bảng ngắn (mã | mức | mô tả | đề xuất), hỏi trước khi ghi.
5. Khi người dùng đồng ý: giao agent `cap-nhat-tai-lieu` ghi SPEC.md mục 5 và 6, PLAN.md nếu có việc mới.
6. Chỉ chạy `-UpdateBaseline` khi người dùng xác nhận các mục còn lại là "đã biết, chấp nhận".
