# EduExam · Streamlit và HTML

## Mở trên Windows bằng VS Code

1. Cài Python 3.12 bản 64 bit và chọn Add Python to PATH nếu máy chưa có Python. Giải nén toàn bộ ZIP vào thư mục riêng.
2. Trong VS Code chọn File → Open Folder, mở EduExam (thư mục có app.py). Mở Terminal → New Terminal và nhập `.\Chay_EduExam.bat`. Có thể nhấp đúp tệp này trong Explorer.
3. Lần đầu cần Internet để cài thư viện. Khi trình duyệt mở, đăng nhập bằng tài khoản mẫu. Nếu chưa tự mở, dùng Local URL trong Terminal, thường là http://localhost:8501. Để cửa sổ Terminal chạy khi dùng. Dừng bằng Ctrl+C.

Nếu cần chạy từng lệnh trong PowerShell, dùng

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address localhost
```

Sau khi cài, có thể chọn Python: Select Interpreter trong VS Code, chọn .venv và nhấn F5 với tiện ích Python và Python Debugger. Để chạy lại khi không có mạng, dùng riêng lệnh cuối.

## Thử nghiệm với hai cửa sổ trình duyệt

Dùng một cửa sổ thường cho giáo viên và cửa sổ ẩn danh cho học sinh. Hãy dùng dữ liệu giả khi thử.

| Vai trò | Tài khoản | Mật khẩu |
|---|---|---|
| Quản trị viên | admin | Admin@2026! |
| Giáo viên | giaovien | Gv@2026! |
| Lớp 10A1 | hs01 | Hs@2026! |
| Lớp 12A1 | hs02 | Hs@2026! |
| Lớp 10A2 | hs03 | Hs@2026! |

- hs01 → Phòng thi → Nước, khí và lũy thừa. Chọn Đ, S, Đ, S rồi B và C. Kết quả mong đợi 3/3, quy đổi 10/10. Sai một ý ở câu đầu còn 2,75/3, quy đổi 9,17. Mỗi ý đúng nhận 1/4 điểm tối đa của câu. Đặt câu 1 điểm để mỗi ý là 0,25.
- hs01 hoặc hs02 → Synonyms & Antonyms. Chọn A, C để đạt 10. Sai một câu còn 5.
- hs02 → thử đề Toán hoặc Tin. hs01 → thử đề nghe. Tiếng Anh 10, Tiếng Anh 12, Listening, Toán và Tin là năm bộ có trong mã cũ, không phải đề đã thẩm định chuyên môn. Câu tự luận chỉ được chấm sơ bộ theo từ khóa. Giáo viên có thể sửa điểm trong Bảng điểm.
- hs02 ban đầu không thấy đề Nước, khí và lũy thừa. Giáo viên → Danh sách lớp → chọn hs02 → Giao thêm đề riêng → Lưu tài khoản. Học sinh bấm Cập nhật đề. Quyền riêng cộng thêm vào quyền lớp.
- Để thử lưu nháp, chọn câu trả lời, đợi Đã lưu, tải lại trang và đăng nhập lại. Bấm Tiếp tục làm bài. Khi hết giờ, trình duyệt gửi bài. Nếu đóng trang, máy chủ chốt các câu đã nhận khi học sinh hoặc giáo viên truy cập lại. Số lần rời trang chỉ là tín hiệu trình duyệt, không đủ để kết luận vi phạm.
- Giáo viên → Bảng điểm → Cập nhật kết quả để xem bài đang làm, nhắc học sinh, xem bài nộp, nhận xét và xuất Excel. Các lần thi lại được giữ trong lịch sử. Quản trị viên có thể tắt thi lại và xem đáp án ở Cài đặt.

## Nhập danh sách và đề

Trong Danh sách lớp, bấm Tải mẫu danh sách lớp. Thay hai dòng ví dụ, giữ tiêu đề và định dạng văn bản của cột mã, tài khoản và mật khẩu. Chọn tệp, xem trước, bấm Xác nhận nhập. Lớp mới được tạo theo cột Lop. Tệp trùng mã hoặc tên đăng nhập bị từ chối. Cất riêng tệp Excel chứa mật khẩu. Có thể tạo mã mời theo lớp nếu cần cho học sinh tự đăng ký.

Trong Ngân hàng đề, tải mẫu Tiếng Anh, KHTN hoặc câu chùm. Chọn tạo mới, điền tên, môn, thời gian, lớp và đánh dấu Mở đề. Tải tệp lên rồi bấm Thêm các câu vào bản soạn, kiểm tra từng câu và bấm Lưu đề. Muốn giao riêng thì để trống lớp. Có thể chọn đề đã lưu để sửa từng câu. Lưu trước khi đổi đề.

- Excel dùng trang đầu. CSV dùng UTF-8, dấu phẩy. MaChum giống nhau cho một nhóm, NguLieu ghi ở dòng đầu. Dùng tf_group với bốn cột PhuongAnA đến PhuongAnD và DapAnDung như Đ,S,Đ,S. Các loại khác là mcq, short_answer, essay, listening_tf và listening_fill. Đáp án ngắn cách nhau bằng |. Phần nghe cần AudioScript, dùng giọng tiếng Anh có sẵn của trình duyệt. Tự luận dùng TuKhoaTuLuan và BaiGiaiMau.
- Dùng `<b><u>glad</u></b>` cho chữ đậm gạch chân. Gõ H2O, 2^4 hoặc `SO_{4}^{2-}`. Xem trước công thức. Word .docx cần theo mẫu Mau_Chum.txt, đánh số bằng chữ, mỗi phương án một đoạn và có dòng Đáp án. Đọc chữ đậm, nghiêng, gạch chân, chỉ số định dạng trực tiếp trong đoạn. Ảnh, bảng Word, Equation và kiểu chữ bên trong ô Excel không chuyển đầy đủ.

## Dữ liệu và triển khai

Chạy thử dùng edu_demo.sqlite tự tạo tại máy. Khi cần làm lại từ đầu, dừng ứng dụng và đổi tên tệp này để giữ bản sao. Để bắt đầu dùng thật cục bộ, sao chép .streamlit/secrets.example.toml thành .streamlit/secrets.toml, thay ADMIN_PASSWORD bằng mật khẩu riêng rồi khởi động lại. Cơ sở dữ liệu mới edu.sqlite chỉ có admin. Mật khẩu khởi tạo chỉ áp dụng khi chưa có admin. Đổi mật khẩu sau đó ở Tài khoản. Sao lưu tệp khi ứng dụng đã dừng. Dữ liệu trên Google Sheets và bài nộp cũ chưa được chuyển tự động.

Đưa mã trong EduExam lên repo GitHub riêng. Giữ các thư mục room, mau, .streamlit và .gitignore. Không đưa dữ liệu học sinh, .venv, tệp SQLite hay secrets.toml lên GitHub. Trên Streamlit Community Cloud chọn repo, nhánh và app.py. Chọn Python 3.12. Đặt ADMIN_PASSWORD và DATABASE_URL trong Secrets trước lần triển khai đầu tiên. Dùng cơ sở dữ liệu PostgreSQL riêng, có SSL, tài khoản được tạo bảng, chuỗi kết nối theo mẫu .streamlit/secrets.example.toml. Nếu thiếu cả hai giá trị thì ứng dụng vào chế độ thử và hiển thị tài khoản mẫu. Không dựa vào tệp SQLite cục bộ trên cloud để lưu kết quả lâu dài.

## Chỉnh mã và kiểm tra

- app.py quản lý màn hình và thao tác Streamlit. style.css điều chỉnh giao diện.
- room/index.html chứa HTML, CSS, JavaScript phòng thi. Streamlit truyền nội dung câu hỏi vào phòng thi, nhận lựa chọn và lưu bên máy chủ.
- exam.py đọc đề, hiển thị định dạng, tính điểm. store.py quản lý tài khoản, phân quyền, thời gian và dữ liệu.
- Chạy `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` để kiểm tra với SQLite tạm.
- Đã chạy trên Python 3.12, Streamlit 1.68.0 và Chromium trong môi trường Linux. Đã thử đăng nhập, tải và nhập lại mẫu lớp, làm bài KHTN và xem bảng điểm. Chưa chạy trực tiếp trên Windows, PostgreSQL, Cloud hoặc thử tải cả lớp cùng lúc.
