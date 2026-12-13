# EduExam Pro • THPT Tân Trụ

Giao diện lấy từ Index(1).html của bản Apps Script. Xem ảnh chạy thử trong Xem_truoc. Streamlit chạy Python và hiển thị HTML toàn màn hình. Không cần deploy Apps Script.

## Chạy thử trên Windows

1. Cài Python 3.12 và giải nén ZIP vào thư mục mới. Dừng bản đang chạy bằng Ctrl+C trong terminal cũ.
2. Trong VS Code chọn File → Open Folder, chọn EduExam_Classic chứa app.py. Mở Terminal → New Terminal.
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

## Kịch bản kiểm tra

- Thử chuyển LOGIN và SIGN UP, xem đèn rọi, quả cầu chuyển động và nền trang chủ. Mở hai cửa sổ riêng để thử giáo viên và học sinh.
- Giáo viên vào Danh sách lớp, mở phần nhập Excel, tải Mau_Danh_sach_lop.xlsx, giữ hàng tiêu đề rồi nhập thử. Mẫu cũng có trong mau/. Đổi tên đăng nhập nếu đã nhập trước đó.
- Trong ngân hàng đề có 7 đề mẫu. Hai tệp Excel trong mau/ dùng để thử nhập đề. Mở đề và chọn lớp được phép làm. Đăng nhập lại để nhận phân quyền mới.
- hs01 có cả hai đề ngắn. hs02 có Synonyms & Antonyms và không có Nước, khí và lũy thừa. Kiểm tra từ in đậm gạch chân, chỉ số dưới, số mũ và nhóm đúng sai. Với đề Nước, khí và lũy thừa chọn Đúng, Sai, Đúng, Sai rồi B và C để đạt 10/10.
- Nộp bài, mở Bảng điểm trên tài khoản giáo viên rồi bấm Cập nhật. Điểm tự luận tự động dựa trên từ khóa, giáo viên cần duyệt. Cảnh báo chuyển tab phụ thuộc trình duyệt.
- Chạy kiểm thử sau khi cài thư viện bằng `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`.

## Dữ liệu và triển khai

Bản thử tạo edu_demo.sqlite lần đầu. Sao lưu khi đã dừng ứng dụng. Để tạo lại dữ liệu thử, đổi tên tệp này khi ứng dụng đã tắt. Không tự đồng bộ Google Sheets, không kèm dữ liệu thật của bản cũ.

Trước khi cho học sinh dùng, sao chép .streamlit/secrets.example.toml thành .streamlit/secrets.toml và đặt ADMIN_PASSWORD riêng, sau đó khởi động lại. Với SQLite, ứng dụng tạo kho riêng edu.sqlite. Đăng nhập admin, tạo lớp, cấp tài khoản và nhập đề. ADMIN_PASSWORD chỉ khởi tạo mật khẩu khi tạo kho mới. Tài khoản học sinh tự đăng ký ở chế độ này cần được mở quyền.

Khi triển khai từ GitHub, chọn app.py, đặt ADMIN_PASSWORD và DATABASE_URL PostgreSQL trong Secrets của ứng dụng trước lần chạy đầu để lưu lâu dài. Dùng cơ sở dữ liệu riêng, sao lưu thường xuyên. Không đưa secrets.toml, mật khẩu thật, danh sách lớp thật hay tệp SQLite lên GitHub. Kiểm thử với số lượng người dùng dự kiến trước kỳ thi chính thức.

## Chỉnh sửa

- web/index.html chứa giao diện, hiệu ứng và thao tác cũ. web/bridge.js trao đổi dữ liệu với Streamlit. web/roster.js chứa bản tải mẫu lớp. CSS, phông Inter, Mammoth và SheetJS nằm trong web/.
- app.py khởi động Streamlit. backend.py xử lý quyền và yêu cầu giao diện. store.py lưu dữ liệu. exam.py đọc đề và chấm điểm. defaults.json chứa thiết lập ban đầu.
