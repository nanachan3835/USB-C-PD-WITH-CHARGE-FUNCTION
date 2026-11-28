# Quy tắc ghi kiến thức thiết kế vào `design/`

Luôn áp dụng. Mọi câu trả lời có **kiến thức thiết kế** đều được ghi vào `design/`, không cần hỏi trước.

## Thế nào là kiến thức thiết kế

Có: giải thích vì sao/thế nào về mạch điện, chọn và tính linh kiện (R/C/L, IC, TVS, cầu chì...), nguồn, tín hiệu (USB, I2C, UART, ADC), MCU (strapping, gán chân), layout (đặt linh kiện, chia lớp, via, đi dây, nhiệt, anten), quy tắc DRC/ERC và ý nghĩa của một lỗi, tiêu chuẩn (USB, IPC), đo kiểm và lên nguồn board.

Không: thao tác git, harness, script, cấu hình Claude/MCP, trạng thái ERC/DRC thuần số liệu (thuộc SPEC.md).

## Cách ghi

1. **Tên file** theo nội dung, kebab-case, tiếng Việt không dấu, `.md`. Ví dụ `thermal-relief-spoke.md`, `tu-vbus-xung-dong-usb.md`.
2. **Trước khi tạo file mới**, xem `design/README.md`. Có file cùng chủ đề thì bổ sung vào file đó (thêm mục, sửa chỗ sai), không tạo bản trùng.
3. **Mỗi file** có cấu trúc:
   ```
   # <Chủ đề>
   > Cập nhật: <ngày> · Nguồn: [R1]/[R2]/[DS:<ic>]/[N]/session chat · Liên quan SPEC: <mã> · PLAN: <mã>

   ## Câu hỏi
   ## Trả lời ngắn
   ## Giải thích        (công thức, số liệu, đơn vị SI, dấu phẩy thập phân)
   ## Áp dụng cho board này
   ## Cần kiểm tra thêm  (nếu có điều chưa chắc, đánh dấu ❓)
   ```
4. **Cập nhật `design/README.md`**: một dòng mỗi file, `| [file](file.md) | chủ đề | mã SPEC/PLAN |`.
5. Kiến thức chung ghi ở `design/`. Con số, trạng thái riêng của board ghi ở SPEC.md, và file design chỉ trỏ tới mã SPEC. Không chép trùng hai nơi.
6. Câu trả lời trong chat vẫn ngắn gọn như bình thường. Cuối câu trả lời ghi một dòng: `Đã ghi vào design/<file>.md`.
7. `design/` nằm trong git. Commit cùng việc PLAN đang làm, hoặc gom riêng khi người dùng yêu cầu.
