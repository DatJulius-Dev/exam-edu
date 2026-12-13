# EduExam Pro • THPT Tân Trụ

Giao diện lấy từ Index(1).html của bản Apps Script. Streamlit chạy Python và hiển thị HTML toàn màn hình. Không cần deploy Apps Script.

## Chạy thử trên Windows

1. Cài Python 3.12 và giải nén ZIP vào thư mục mới. Dừng bản đang chạy bằng Ctrl+C trong terminal cũ.
2. Trong VS Code chọn File → Open Folder, chọn EduExam_11A8 chứa app.py. Mở Terminal → New Terminal.
3. Chạy `.\Chay_EduExam.bat` hoặc nhấp đúp tệp này. Lần đầu cần Internet để cài thư viện. Giữ cửa sổ chạy, mở địa chỉ Local URL hiện trong terminal. Dùng Ctrl+C để dừng.
4. Nếu muốn dùng F5, cài Python và Python Debugger trong VS Code rồi chọn trình thông dịch .venv sau lần chạy đầu.

Chạy thủ công trong PowerShell nếu cần

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address localhost
```

## Tài khoản demo

| Vai trò | Tên đăng nhập | Mật khẩu |
|---|---|---|
| Quản trị | admin | Admin@2026! |
| Giáo viên | giaovien | Gv@2026! |
| Học sinh 10A1 | hs01 | Hs@2026! |
| Học sinh 12A1 | hs02 | Hs@2026! |
| Học sinh 10A2 | hs03 | Hs@2026! |
| Học sinh 11A8 | hs11a8 | Hs@2026! |

## Đề 11A8 và câu hỏi chùm

Đăng nhập hs11a8. Trong Phòng thi có mã 108 (Earth Hour Campaign), 109 (ASEAN Youth Leadership Forum) và CHUM01 (liên môn). Hai đề 11A8 được tách từ 11a8.docx, giữ 25 câu mỗi mã, ngữ liệu chung cho câu 20–25. Thời gian đặt thử 30 phút, mỗi câu 0,4 điểm. CHUM01 có 4 câu, 10 phút, gồm đọc hiểu, đúng/sai 4 ý và lũy thừa. hs01 cũng có CHUM01.

**Giáo viên cần duyệt đáp án trước khi dùng thật.** Phiếu tô trong Word để trống. Khóa tham khảo dưới đây theo thứ tự gốc trước khi trộn, chia nhóm 5 câu.

- 108 — ABBAC ACBAB BCCAA AAAAB ACCAA
- 109 — ABBBA CCBAD BCCAA AAAAB BACCC

Nên rà riêng câu 22 mã 108 (which và that đều có thể dùng trong mệnh đề này), câu 10 và 18 mã 109 (thì động từ và thứ tự thư). Ứng dụng chấm một đáp án cho mỗi câu trắc nghiệm. Có thể sửa phương án để loại trừ cách hiểu thứ hai. Hai tệp mau/11A8_108.xlsx và mau/11A8_109.xlsx có thể sửa và nhập lại từng mã trong Ngân hàng Đề & Import. Không cần nhập lại Word hai mã.

**Trộn lựa chọn** — Admin hoặc giáo viên sở hữu đề vào Ngân hàng Đề & Import → Sửa Đề đang chọn → Trộn đáp án A–D theo lượt thi. Mặc định bật cho 3 đề mới, các đề cũ giữ nguyên cho đến khi bật. Chỉ trộn trắc nghiệm 4 lựa chọn. Máy chủ lưu thứ tự, khóa và điểm theo lượt. Thay đổi cài đặt không làm đổi bản đang làm. Nút Trộn lại A–D khi xem thử chỉ áp dụng cho lần xem đó.

## Tài khoản và lớp

Giáo viên có quyền quản lý học sinh hoặc admin vào Quản lý Lớp & Tài khoản → Tải mẫu danh sách lớp (.xlsx) → thay hai dòng mẫu → Import Danh sách Lớp → kiểm tra bản xem trước → xác nhận. Dùng mã và tên đăng nhập duy nhất. Điền MatKhau riêng cho tài khoản mới. Khi cập nhật giữ nguyên MaHS và TaiKhoan, để trống MatKhau nếu muốn giữ mật khẩu. Không chia sẻ bảng có mật khẩu với cả lớp.

Tài khoản do giáo viên nhập Excel được mở sẵn. Học sinh tự đăng ký bằng SIGN UP phải chờ duyệt kể cả khi demo. Giáo viên bấm Cập nhật danh sách, xác minh danh tính, lớp và mở quyền ở dòng học sinh. Chỉ mở quyền cả lớp sau khi kiểm tra mọi tài khoản bị khóa. Học sinh nhận đề đang mở theo lớp hoặc đề được cấp riêng. Đăng nhập lại sau khi phân quyền.

## Đặt lại hệ thống

Chỉ tài khoản admin gốc có quyền đặt lại trong Tùy chỉnh Hệ thống. Dừng mọi ca thi, sao lưu cơ sở dữ liệu trước khi thực hiện. Nhập mật khẩu admin và cụm XOA TAT CA để xác nhận. Xóa toàn bộ dữ liệu nghiệp vụ, các tài khoản khác và khôi phục cấu hình mặc định. Đăng nhập lại bằng mật khẩu admin cũ. Các lớp, tài khoản mẫu và đề sẽ không tự xuất hiện lại. Tệp mẫu đi kèm trên đĩa vẫn còn.

## Kịch bản kiểm tra

- Thử chuyển LOGIN và SIGN UP, xem đèn rọi, quả cầu chuyển động và nền trang chủ. Mở hai cửa sổ riêng để thử giáo viên và học sinh.
- Giáo viên vào Danh sách lớp, mở phần nhập Excel, tải Mau_Danh_sach_lop.xlsx, giữ hàng tiêu đề rồi nhập thử. Mẫu cũng có trong mau/. Nhập lại cùng tài khoản để cập nhật.
- Trong ngân hàng đề có 10 đề mẫu. Các tệp Excel trong mau/ dùng để thử nhập đề. Mở đề và chọn lớp được phép làm. Đăng nhập lại để nhận phân quyền mới.
- hs01 có cả hai đề ngắn. hs02 có Synonyms & Antonyms và không có Nước, khí và lũy thừa. Kiểm tra từ in đậm gạch chân, chỉ số dưới, số mũ và nhóm đúng sai. Với đề Nước, khí và lũy thừa chọn Đúng, Sai, Đúng, Sai rồi B và C để đạt 10/10.
- Nộp bài, mở Bảng điểm trên tài khoản giáo viên rồi bấm Cập nhật. Điểm tự luận tự động dựa trên từ khóa, giáo viên cần duyệt. Cảnh báo chuyển tab phụ thuộc trình duyệt.
- Chạy kiểm thử sau khi cài thư viện bằng `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`.

## Dữ liệu và triển khai

Bản thử tạo edu_demo.sqlite lần đầu. Nếu muốn chuyển dữ liệu demo cũ, dừng cả hai ứng dụng, sao lưu và sao chép edu_demo.sqlite cũ vào thư mục mới trước lần chạy đầu. Ba đề mới được thêm một lần nếu chưa trùng mã. Không ghi đè dữ liệu đang dùng. Sao lưu khi đã dừng ứng dụng. Để tạo lại dữ liệu thử, đổi tên tệp này khi ứng dụng đã tắt. Không tự đồng bộ Google Sheets, không kèm dữ liệu thật của bản cũ.

Trước khi cho học sinh dùng, sao chép .streamlit/secrets.example.toml thành .streamlit/secrets.toml và đặt ADMIN_PASSWORD riêng, sau đó khởi động lại. Với SQLite, ứng dụng tạo kho riêng edu.sqlite. Đăng nhập admin, tạo lớp, cấp tài khoản và nhập đề. ADMIN_PASSWORD chỉ khởi tạo mật khẩu khi tạo kho mới. Tài khoản học sinh tự đăng ký ở chế độ này cần được mở quyền.

Khi triển khai từ GitHub, chọn app.py, đặt ADMIN_PASSWORD và DATABASE_URL PostgreSQL trong Secrets của ứng dụng trước lần chạy đầu để lưu lâu dài. Dùng cơ sở dữ liệu riêng, sao lưu thường xuyên. Không đưa secrets.toml, mật khẩu thật, danh sách lớp thật hay tệp SQLite lên GitHub. Kiểm thử với số lượng người dùng dự kiến trước kỳ thi chính thức.

## Chỉnh sửa

- web/index.html chứa giao diện, hiệu ứng và thao tác cũ. web/bridge.js trao đổi dữ liệu với Streamlit. web/roster.js chứa bản tải mẫu lớp. CSS, phông Inter, Mammoth và SheetJS nằm trong web/.
- app.py khởi động Streamlit. backend.py xử lý quyền và yêu cầu giao diện. store.py lưu dữ liệu. exam.py đọc đề và chấm điểm. defaults.json chứa thiết lập ban đầu.
