# Mergecraft

Lệnh ngắn `mergecraft` (cài ở `~/.local/bin/mergecraft`), dùng cho mọi repo đã thêm vào Orca. Repo lấy từ `-r <tên|đường dẫn>` hoặc thư mục đang đứng:

```sh
mergecraft new FNX-60-ten-task [-b base] [-r repo]   # tạo worktree; Lead trái, Builder phải, tracker dưới Lead
mergecraft open [worktree]                           # mở Mergecraft; worktree = tên trong `mergecraft ls` hoặc đường dẫn, mặc định thư mục hiện tại
mergecraft manual [worktree]                         # bố cục 4 pane
mergecraft track [worktree]                          # tracker ngay trong terminal này
mergecraft start <role> <request.md> [worktree]      # mở worker mới cho một vai trò; Reviewer chỉ sau khi bạn đồng ý
mergecraft ls [-r repo]                              # liệt kê worktree
mergecraft set-status <status> [worktree]            # đổi dòng Status trong plan; từ chối bước chuyển không hợp lệ (không có status: in bảng)
mergecraft model <role> [--for cli|worker-start]     # in lệnh agent hoặc cờ worker-start của một vai trò, lấy từ models.conf
mergecraft status                                    # kiểm tra link cài đặt
```

Các script gốc bên dưới vẫn dùng được trực tiếp.

Mở Mergecraft cho một worktree bất kỳ đã có trong Orca:

```sh
~/.orca/mergecraft/layout.sh /đường/dẫn/worktree
~/.orca/mergecraft/layout.sh /đường/dẫn/worktree "Tên riêng"
```

Mặc định mở **một tab: Lead bên trái, Builder Codex bên phải, tracker dưới Lead**, tên `Mergecraft · <tên thư mục>`. Agent, model và effort của từng vai trò lấy từ `~/.orca/mergecraft/models.conf`; luật của Lead (`~/.agents/mergecraft/lead.md`) được nạp sẵn vào system prompt nên không có tin nhắn mở đầu. Hai CLI khởi động sẵn, chưa có task thì chờ bạn giao việc. Mở Mergecraft không tự chuyển focus; các terminal cũ không bị đóng hoặc đổi cấu hình.

Bạn giao việc → Lead lập plan → giao việc vào pane Builder có sẵn trong cùng tab → nhận kết quả/kiểm tra → **hỏi bạn trước khi tạo Reviewer** (hoặc Lead tự review nếu thay đổi nhỏ, ít rủi ro). Không push/merge nếu bạn chưa giao. Tài khoản Codex và Claude do bạn tự chọn/chuyển trong Orca; Mergecraft không chọn tài khoản. Chạy script cần zsh, python3, Orca, Claude và Codex đã được thiết lập/đăng nhập.

Quy tắc của từng vai trò chỉ nằm trong các file tiếng Anh, file này không chép lại:

- Lead: `~/.agents/mergecraft/lead.md` (cách chọn Lead review hay Reviewer riêng, file lessons, hồ sơ repo trong `~/.agents/mergecraft-repos/`, `.flow/pr.md`).
- Builder: `~/.agents/mergecraft/builder.md`.
- Reviewer: `~/.agents/mergecraft/reviewer.md` (dùng lại bằng chứng của Builder, khi nào chạy lại Verify).
- Quy tắc commit (amend/fixup, viết lại lịch sử): `~/.agents/mergecraft/commit-policy.md`.

Bố cục thủ công 4 pane cũ:

```sh
~/.orca/mergecraft/manual-layout.sh /đường/dẫn/worktree
```

Sau khi bạn đồng ý review, Lead mở Reviewer bằng `mergecraft start reviewer .flow/review-request-r2.md`. Dòng đầu của file request phải là `Read ~/.agents/mergecraft/reviewer.md before anything else.`, nếu không lệnh sẽ từ chối. Lệnh không tự hỏi hay kiểm tra sự đồng ý của bạn; việc hỏi trước là luật của Lead.

Trong worktree triển khai, chạy `python3 verify_mergecraft.py` và `zsh -n` cho từng file `layout.sh`, `manual-layout.sh`, `track.sh`, `../bin/mergecraft` (chạy riêng từng file mới kiểm tra đủ). Kiểm tra dùng executable stub ở ranh giới Orca, không gọi AI hoặc mở UI thật. Kiểm tra không chứng minh callback, tài khoản đăng nhập, model thực tế hay toàn bộ vòng build/review hoạt động. Chưa có số đo tiết kiệm token.

## Mở rộng

- Thêm skill: tạo thư mục `skills/<tên>/` có `SKILL.md` (frontmatter `name` trùng tên thư mục, có `description`) và `agents/openai.yaml` khai báo `allow_implicit_invocation` cho Codex.
- Thêm vai trò: tạo `agents/mergecraft/<role>.md` mở đầu bằng `# Mergecraft — <Role>`, thêm ba dòng `<ROLE>_AGENT/_MODEL/_EFFORT` vào `models.conf`, rồi viết vào `lead.md` khi nào Lead gọi nó bằng `mergecraft start <role> <request>`.
- Thêm CLI agent: thêm một nhánh trong `agent_flags` của `bin/mergecraft`.

`verify_mergecraft.py` báo lỗi nếu thiếu một trong các phần trên.

## Khôi phục

Bản gốc và manifest nằm trong `.flow/live-backup` của worktree triển khai; đường dẫn chính xác được ghi trong `.flow/build-result.md`. Trước khôi phục, so manifest với file đang cài để tránh ghi đè chỉnh sửa mới của bạn. Khôi phục `layout.sh` từ backup, giữ quyền executable. Các file mới chỉ xóa khi bạn muốn; `track.sh` và `codex2` không bị thay đổi. Không ghi đè terminal đang chạy: thay đổi có hiệu lực khi mở Mergecraft mới.
