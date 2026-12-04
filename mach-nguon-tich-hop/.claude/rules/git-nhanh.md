# Quy tắc nhánh và commit

- `main` là bản ESP32-C3 làm mốc: **không commit, merge, rebase, reset, push, checkout hay xóa** nhánh này. Hook `scripts/hooks/guard-git.ps1` chặn các lệnh đó; bị chặn thì làm theo gợi ý trong thông báo, không tìm cách lách.
- Mọi thay đổi làm trên `esp32s3`. Đầu phiên, nếu không ở `esp32s3`, báo cho người dùng trước khi sửa gì.
- Muốn xem bản gốc: `git show main:<file>`, `git diff main..esp32s3 -- <file>`.
- Một việc trong PLAN.md (`Px.y`) là một commit. Commit message tiếng Việt, ngắn, mở đầu bằng mã việc, ví dụ: `P1.2: đổi MPN FB1/FB3 sang điện trở 0 Ω`.
- Commit có file `.kicad_sch`/`.kicad_pcb` thì phải kèm MAP.md mới (`scripts/update-map.ps1`). Hook sẽ chặn nếu thiếu.
- Chỉ push khi người dùng yêu cầu, và chỉ `git push origin esp32s3`. Không `--force`.
- Không commit `.claude/`, `prompt/`, `dat-hang-mach/`, `.history/`, `scripts/out/` (đã có trong .gitignore).
