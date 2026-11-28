---
name: doi-chieu-datasheet
description: So linh kiện trong schematic với datasheet (pinout, footprint, linh kiện ngoại vi khuyến nghị, giới hạn điện). Dùng khi người dùng muốn "đối chiếu datasheet", "kiểm tra pinout", "xác minh IC U7", hoặc trước khi đặt mạch.
argument-hint: "<ref, ví dụ U7 U9> | ic | tat-ca"
---

# Đối chiếu datasheet

Linh kiện: `$ARGUMENTS`. `ic` = mọi U*, `tat-ca` = U*, J*, D*, F*, L*, FB*. Trống thì hỏi người dùng.

1. Đảm bảo `scripts/out/netlist.xml` mới: chạy `.\scripts\update-map.ps1` nếu MAP.md báo cũ.
2. Chia linh kiện thành nhóm 2–4 ref có liên quan (ví dụ U7 + R11 + C14 + C17), mỗi nhóm giao một agent `doi-chieu-datasheet`. Các nhóm độc lập thì chạy song song.
3. Gộp kết quả thành một bảng | Ref | Mục | Datasheet | Trong mạch | Kết quả |. Bỏ các dòng ✅ khỏi phần trình bày, chỉ đếm số lượng.
4. Mỗi ⚠️/❗ mới: đề xuất mã SPEC và việc PLAN. Hỏi người dùng trước khi giao `cap-nhat-tai-lieu` ghi vào SPEC.md (nguồn `[DS:<MPN> tr.<trang>]`).
5. Mục ❓ trong SPEC đã được xác minh: đề xuất đổi trạng thái.
