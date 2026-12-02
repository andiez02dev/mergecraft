# Mergecraft

Lệnh ngắn `mergecraft` (cài ở `~/.local/bin/mergecraft`), dùng cho mọi repo đã thêm vào Orca. Repo lấy từ `-r <tên|đường dẫn>` hoặc thư mục đang đứng:

```sh
mergecraft new FNX-60-ten-task [-b base] [-r repo]   # tạo worktree; Lead trái, Builder phải, tracker dưới Lead
mergecraft open [worktree]                           # mở Mergecraft; worktree = tên trong `mergecraft ls` hoặc đường dẫn, mặc định thư mục hiện tại
mergecraft manual [worktree]                         # bố cục 4 pane
mergecraft track [worktree]                          # tracker ngay trong terminal này
mergecraft review <worktree> <round|request.md>      # mở Reviewer, chỉ sau khi bạn đồng ý
mergecraft ls [-r repo]                              # liệt kê worktree
mergecraft status                                    # kiểm tra link cài đặt
```

Các script gốc bên dưới vẫn dùng được trực tiếp.

Mở Mergecraft cho một worktree bất kỳ đã có trong Orca:

```sh
~/.orca/mergecraft/layout.sh /đường/dẫn/worktree
~/.orca/mergecraft/layout.sh /đường/dẫn/worktree "Tên riêng"
```

Mặc định mở **một tab: Lead bên trái, Builder Codex bên phải, tracker dưới Lead**, tên `Mergecraft · <tên thư mục>`. Lead dùng **Claude Opus 5.5 · high**; hướng dẫn điều phối (`coordinator.md`) được nạp sẵn vào system prompt nên không có tin nhắn mở đầu. Hai CLI khởi động sẵn, chưa có task thì chờ bạn giao việc. Mở Mergecraft không tự chuyển focus; các terminal cũ không bị đóng hoặc đổi cấu hình.

Bạn giao việc → Lead lập plan → giao việc vào pane Builder có sẵn trong cùng tab → nhận kết quả/kiểm tra → **hỏi bạn trước khi tạo Reviewer**. Lead kiểm tra đúng tab và Codex đang rảnh trước khi giao việc; không mở tab Builder riêng. Mỗi vòng review lại cũng phải được bạn đồng ý. Reviewer là Claude mới, không sửa source. Builder giữ phiên trong cả task; chỉ gọi Builder thứ hai khi chia được trách nhiệm độc lập. Không push/merge nếu bạn chưa giao.

Tài khoản Codex và Claude do bạn tự chọn/chuyển trong Orca; Mergecraft không chọn tài khoản. Chạy script cần zsh, python3, Orca, Claude và Codex đã được thiết lập/đăng nhập.

Sửa nhỏ, ít rủi ro (câu chữ, tài liệu, kiểu hiển thị hoặc điều kiện hiển thị đơn giản có kiểm tra phù hợp) cho phép Lead tự review, không hỏi mở Reviewer. Lead xét toàn bộ diff chưa được review, kiểm tra code/test và bằng chứng, chạy kiểm tra phù hợp rồi ghi rõ loại review là Lead, SHA, kết quả và giới hạn; không gọi đây là review độc lập. Logic nghiệp vụ/dữ liệu, API, DB, quyền/bảo mật, dependencies/config hoặc phạm vi chưa rõ vẫn cần Reviewer riêng và hỏi bạn trước mỗi lần mở. Quy tắc riêng của repo/bạn được ưu tiên; thay đổi SHA phải review lại theo mức rủi ro, không dùng lại PASS cũ.

Lead đọc `~/.agents/mergecraft-lessons.md` (file riêng, ngoài mọi repo, tối đa 30 dòng) trước khi lập plan. Sau mỗi lần review ra CHANGES hoặc khi bạn sửa plan, Lead chỉ ghi thêm một dòng nếu lỗi có thể lặp lại ở task khác. Câu hỏi chặn plan được hỏi từng câu một, kèm câu trả lời Lead đề xuất; câu nào code/test/tài liệu/ticket tự trả lời được thì Lead không hỏi. `.flow/pr.md` có thêm mục `How to review` xếp file theo thứ tự nên đọc: thay đổi chính → ảnh hưởng → test → config/code nối.

Builder chạy đầy đủ Verify trên HEAD cuối. Reviewer đối chiếu SHA, lệnh, log, exit code, phạm vi test và môi trường rồi dùng lại kết quả hợp lệ; tự chạy thêm test trọng yếu. Vòng cuối hoặc thay đổi DB không tự buộc chạy lại toàn bộ nếu Builder đã có bằng chứng đầy đủ trên đúng HEAD. Chạy lại phần thiếu/không hợp lệ; chạy toàn bộ nếu không xác định được phạm vi ảnh hưởng hoặc quy tắc repo/bạn yêu cầu một lần chạy độc lập. Báo cáo phân biệt kết quả dùng lại với test Reviewer tự chạy.

Quy tắc commit: mỗi phần việc có ý nghĩa độc lập có thể có commit riêng, không ép một ticket chỉ có một commit. Sửa sau review của cùng phần việc mặc định amend/fixup vào commit đang làm, gom xong trước khi bàn giao; không thêm commit chỉ vì sang vòng review mới. Phải xác minh mọi commit bị viết lại chưa push/chia sẻ và ghi bằng chứng trong plan; chưa có PR hoặc upstream chưa đủ để kết luận an toàn. Nếu chưa xác minh được thì giữ lịch sử, tạo commit mới và nêu lý do. Trước khi viết lại, giữ SHA đã review bằng local ref và giữ báo cáo; review tiếp so sánh hai cây cũ/mới, không dùng merge-base. Giữ lịch sử đã push, `main` và các bug độc lập; không force-push. Quy tắc riêng của repo vẫn được ưu tiên. Quy tắc đầy đủ nằm trong `~/.agents/AGENTS.md`, mục Commit policy.

Bố cục thủ công 4 pane cũ:

```sh
~/.orca/mergecraft/manual-layout.sh /đường/dẫn/worktree
```

Sau khi đồng ý review, có thể mở Reviewer thủ công bằng round hoặc file request chính xác:

```sh
~/.orca/mergecraft/review.sh /đường/dẫn/worktree 1
~/.orca/mergecraft/review.sh /đường/dẫn/worktree .flow/task/review-request-r2.md
```

Không còn tự chọn request mới nhất khi thiếu đối số. Helper thủ công không tự báo kết quả về Lead; cách điều phối trong `coordinator.md` dùng cơ chế nhận kết quả của Orca. Hướng dẫn agent yêu cầu hỏi trước, nhưng helper không tự xác minh đối thoại hoặc cưỡng chế consent bằng chương trình.

Trong worktree triển khai, chạy `python3 verify_mergecraft.py` và `zsh -n layout.sh manual-layout.sh review.sh track.sh`. Lệnh `zsh -n` cần chạy riêng từng file để kiểm tra đủ cả bốn script. Kiểm tra dùng executable stub ở ranh giới Orca, không gọi AI hoặc mở UI thật. Kiểm tra không chứng minh callback, tài khoản đăng nhập, model thực tế hay toàn bộ vòng build/review hoạt động. Chưa có số đo tiết kiệm token.

## Khôi phục

Bản gốc và manifest nằm trong `.flow/live-backup` của worktree triển khai; đường dẫn chính xác được ghi trong `.flow/build-result.md`. Trước khôi phục, so manifest với file đang cài để tránh ghi đè chỉnh sửa mới của bạn. Khôi phục `layout.sh` và `review.sh` từ backup, giữ quyền executable. Các file mới chỉ xóa khi bạn muốn; `track.sh` và `codex2` không bị thay đổi. Không ghi đè terminal đang chạy: thay đổi có hiệu lực khi mở Mergecraft mới.
