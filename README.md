# EduExam Pro • THPT Tân Trụ

Giao diện lấy từ Index(1).html của bản Apps Script. Streamlit chạy Python và hiển thị HTML toàn màn hình. Không cần deploy Apps Script.

## Nhập đề Word có nhiều mã đề

1. Mở **Ngân hàng Đề & Import → Import Đề từ Word / Excel**. Chọn tạo đề mới. Giữ Ctrl để chọn nhiều tệp .docx cùng lúc trên Windows.
2. Xem danh sách **Đề trong tệp Word**. Chuyển từng đề để kiểm tra câu hỏi, đoạn đọc, tên đề và số đáp án còn thiếu. Nếu thiếu số câu hoặc phương án, sửa lại chỗ được báo trong Word và nhập lại.
3. Bấm **Lưu đề đang chọn vào nháp** khi thiếu đáp án, hoặc **Lưu … đề nháp** để lưu toàn bộ. Các đề trong cùng lần lưu hàng loạt dùng chung lớp, thời lượng, môn và tùy chọn trộn. Có thể sửa lại từng đề trong ngân hàng. Chế độ bổ sung vào đề đang có chỉ dành cho đề đã đủ đáp án.
4. Khi có đề trùng trong cùng lượt nhập, tùy chọn **Gộp các đề trùng nội dung** giữ bản đầu và bổ sung đáp án đã biết từ các bản còn lại. Kiểm tra dựa vào câu hỏi, lựa chọn và ngữ liệu, bỏ qua khác biệt về khoảng trắng và định dạng. Nếu đáp án mâu thuẫn, lưu riêng để đối chiếu. Hệ thống không tự xóa đề cũ trong ngân hàng.
5. Chọn đề có nhãn **[NHÁP] → Duyệt đáp án và mở đề**. Chọn từng ô hoặc dán chuỗi A–D đúng số câu theo thứ tự đề gốc, rồi bấm **Điền đáp án**. Chọn **Lưu nháp** nếu cần làm tiếp sau. **Lưu và mở đề** chỉ bật khi đã điền đủ. Kiểm tra lớp và thời gian trước khi giao bài. Bài nháp chưa xuất hiện trong phòng thi học sinh.

### Kết quả kiểm tra trên sáu tệp ngày 15/12/2026

| Tệp | Nội dung tách được | Số câu |
|---|---|---:|
| 12a7.docx | TEST 3, 5, 6, 7 | 4 × 25 |
| 25 CAU.docx | Trùng TEST 3 | 25 |
| 35 CÂU.docx | Mã 1201 | 35 |
| 40 CÂU.docx | Trùng đề số 10 | 40 |
| ĐỀ DỰ ĐOÁN ĐẶC BIỆT 10.docx | Đề số 10 và 11, bỏ hai phần bảng từ vựng và cấu trúc | 2 × 40 |
| ĐỀ THAM KHẢO CK1_THPT TÂN TRỤ.docx | Trùng đề 35 câu, có thêm đáp án 1A, 2B | 35 |

Tổng cộng 10 đề, 315 câu. Khi gộp còn 7 đề, 215 câu. Tệp Word gốc không được đóng gói vào mã nguồn. Phần đáp án chưa có trong tài liệu cần giáo viên bổ sung, không suy ra từ chữ in đậm hoặc gạch chân.

Bộ đọc mới dành cho câu hỏi trắc nghiệm có nhãn Câu hoặc Question và bốn lựa chọn A–D dạng văn bản. Có thể xuống dòng bằng Enter hoặc Shift+Enter, dùng tab, tách phương án thành nhiều dòng hoặc ô bảng. Giữ dòng hướng dẫn và đoạn đọc liền trước nhóm câu. Dùng tiêu đề TEST, Mã đề hoặc Đề số để ngăn các đề. Với tài liệu nghe, tự luận, đúng/sai theo mẫu cũ, nhập từng tệp riêng. Ảnh quét, sơ đồ, đối tượng công thức Word và số thứ tự chỉ có trong định dạng danh sách tự động cần được chuyển thành văn bản hoặc kiểm tra thủ công.

## Chọn một trong hai cách vào thi

Vào **Tùy chỉnh Hệ thống → Học sinh vào thi bằng cách nào?** bằng tài khoản admin. Chọn chế độ rồi bấm **Áp dụng chế độ**. Thay đổi áp dụng toàn trường. Giáo viên đang đăng nhập bấm Cập nhật danh sách hoặc đăng nhập lại. Mỗi lần chuyển chế độ, link cũ mất hiệu lực. Không chuyển trong giờ thi vì học sinh bị gián đoạn sẽ khó vào lại. Bài đã nộp vẫn còn.

1. **Tài khoản và mật khẩu** là mặc định. Nhập danh sách lớp, tải Excel tài khoản, phát riêng từng em. Giáo viên chọn lớp khi giao đề. Học sinh mở trang chính, đăng nhập rồi chọn Phòng thi Trực tuyến. Nên dùng cho bài lấy điểm. Khi dùng lại dữ liệu cũ, kiểm tra và tắt tùy chọn làm lại bài cùng tùy chọn xem đáp án nếu chưa muốn công bố.
2. **Link hoặc mã QR** yêu cầu có danh sách học sinh đã mở quyền. Giáo viên chia sẻ link của đề. Học sinh mở link trực tiếp. Cổng đăng nhập học sinh bằng mật khẩu tạm đóng. Giáo viên và admin vẫn đăng nhập bình thường.

## Giao đề bằng link hoặc mã QR

**Chạy trên máy giáo viên** — Mở Chay_EduExam.bat để thử trên một máy. Đường dẫn localhost chỉ dùng được trên máy đó.

**Trong lớp** — Dừng bản cũ bằng Ctrl+C, chạy Chay_Lop_Hoc.bat trên máy giáo viên. Nếu có nhiều địa chỉ, dùng ipconfig để tìm IPv4 của Wi-Fi hoặc Ethernet rồi chọn số tương ứng. Mở địa chỉ in trong cửa sổ lệnh. Giữ máy thức và ứng dụng đang chạy. Học sinh kết nối cùng mạng. Thử quét QR từ một điện thoại trước giờ học. Nếu không vào được, kiểm tra mạng có chặn kết nối giữa các thiết bị và quyền truy cập mạng riêng của Python trong tường lửa. Khi IP máy giáo viên đổi, khởi động lại và sao chép lại đường dẫn.

Chỉ chạy chế độ lớp học trên mạng riêng tin cậy. Kết nối nội bộ dùng HTTP. Trước khi dùng dữ liệu thật, thiết lập ADMIN_PASSWORD riêng theo mục lưu dữ liệu bên dưới. Bản demo có mật khẩu công khai, chỉ dùng với dữ liệu giả lập.

**Khác mạng** — Cần triển khai ứng dụng lên máy chủ có HTTPS. Sau khi triển khai, mở ứng dụng bằng địa chỉ công khai rồi tạo link. Nếu chạy sau proxy, đặt PUBLIC_URL trong Secrets bằng URL gốc của ứng dụng, gồm cả đường dẫn con nếu có. Thiết lập này không tự đưa ứng dụng lên Internet.

### Quy trình cho giáo viên

1. Đăng nhập giáo viên, mở **Ngân hàng Đề & Import**. Chọn **Import Đề từ Word / Excel**, chọn tạo đề mới rồi tải tệp lên. Có thể thử với mau/11A8_108.xlsx hoặc chọn sẵn CHUM01 để thử nhanh.
2. Rà lại tên đề, thời lượng, các đáp án và tùy chọn trộn trước khi xác nhận nhập. Chọn đúng đề đang mở và có câu hỏi.
3. Bấm **Chia sẻ đề**. Chọn lớp để học sinh chọn từ danh sách hoặc chọn **Tất cả lớp trong danh sách trường** để học sinh tự nhập lớp đã có trong hệ thống. Quyền vào bằng link độc lập với việc giao đề cho tài khoản.
4. Bấm **Tạo link và mã QR** rồi **Sao chép link** để gửi vào nhóm lớp, hoặc tải mã QR để chiếu. Admin và giáo viên sở hữu đề có quyền chia sẻ theo phân quyền của hệ thống.
5. Mở **Bảng điểm & Phổ điểm** sau khi nộp. Tìm nhãn **Qua link** và đối chiếu mã bài nếu trùng tên. Để đổi lớp hoặc ngừng nhận lượt mới, mở lại **Chia sẻ đề** và thu hồi link. Học sinh đang làm vẫn có thể nộp trong phiên hiện tại nhưng không thể vào lại bằng link cũ. Bài đã nộp được giữ lại. Nên chờ lớp nộp xong trước khi thu hồi.

### Tin nhắn có thể gửi cho học sinh

> Các em mở đường dẫn thầy cô gửi hoặc quét mã QR. Kiểm tra tên đề, nhập đầy đủ họ tên và chọn hoặc điền lớp. Không cần mật khẩu. Chỉ bấm **Bắt đầu làm bài** khi đã sẵn sàng vì đồng hồ sẽ chạy ngay. Nếu mất kết nối, mở lại đúng link trên cùng trình duyệt và thiết bị, nhập lại đúng tên và lớp để tiếp tục từ lần lưu gần nhất. Thời gian vẫn được tính. Khi làm xong, chọn **Nộp bài & Chấm điểm** và chờ dòng **Đã nhận bài làm**. Ghi lại mã bài để đối chiếu.

**Cách đối chiếu** — Hệ thống so sánh đầy đủ họ tên, bỏ qua dấu tiếng Việt, chữ hoa và khoảng trắng thừa. Đạt và Dat khớp cùng hồ sơ. Nhập sai chữ cái, thiếu một phần họ tên hoặc lớp không có trong danh sách sẽ bị từ chối. Khi nhiều em trong lớp có tên giống nhau sau khi bỏ dấu, cần nhập thêm mã học sinh.

**Một hồ sơ, một lượt qua link** — Trình duyệt đầu tiên giữ lượt làm. Trình duyệt khác không được mở lượt thứ hai. Đổi link không làm mới lượt. Mở lại trên trình duyệt cũ để tiếp tục, không xóa dữ liệu trang và không dùng cửa sổ ẩn danh. Sau khi nộp, học sinh nhận mã bài. Giáo viên xem điểm trong bảng điểm. Nếu thiết bị hỏng, báo giáo viên để đối chiếu trước khi tổ chức thi bù bằng mã đề riêng.

**Giới hạn** — Người biết thông tin bạn cùng lớp vẫn có thể nhập tên bạn trước. Link không xác minh người đang cầm thiết bị. Không dùng IP làm định danh vì nhiều học sinh dùng chung Wi-Fi. Bản mới không tự ghép bài nộp ẩn danh của phiên bản cũ vào tài khoản. Hãy kết thúc ca thi cũ trước khi nâng cấp.

Thư mục Xem_truoc có ảnh minh họa. Link và mã QR trong ảnh chỉ thuộc phiên thử đã đóng.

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

Giáo viên có quyền quản lý học sinh hoặc admin vào Quản lý Lớp & Tài khoản → Tải mẫu danh sách lớp (.xlsx) → thay hai dòng mẫu → Import Danh sách Lớp → kiểm tra bản xem trước → xác nhận. Dùng MaHS duy nhất toàn trường và giữ nguyên qua các lần cập nhật. Có thể chỉ điền HoVaTen và Lop nếu không trùng tên. Khi thiếu mã, hệ thống tìm theo lớp và họ tên đã bỏ dấu. Đặt mã riêng cho các em trùng tên. Kiểm tra tên và lớp trong phần xem trước.

Bấm **Tải Excel tài khoản** ngay khi nhập thành công. Cả hai chế độ đều cấp tài khoản cho học sinh mới để có thể chuyển chế độ về sau. Cột TaiKhoan và MatKhau từ tệp cũ được bỏ qua. Mật khẩu ban đầu chỉ tải được trong hộp thoại kết quả. Mẫu Hs1@1234, Hs2@1234 dùng số ở cột STT hoặc Số thứ tự, bỏ số 0 ở đầu. Nếu STT trống hoặc không hợp lệ, hệ thống đếm từ 1 theo thứ tự từng lớp trong lần nhập này. Nhập lại đúng mã sẽ giữ nguyên mật khẩu, cột mật khẩu để trống. Nếu quên, dùng Sửa tại dòng học sinh để đặt mật khẩu mới. Chỉ phát riêng thông tin của từng em. Không đăng cả tệp lên nhóm.

Tài khoản do giáo viên nhập Excel được mở sẵn. Học sinh tự đăng ký bằng SIGN UP phải chờ duyệt kể cả khi demo. Giáo viên bấm Cập nhật danh sách, xác minh danh tính, lớp và mở quyền ở dòng học sinh. Chỉ mở quyền cả lớp sau khi kiểm tra mọi tài khoản bị khóa. Học sinh nhận đề đang mở theo lớp hoặc đề được cấp riêng. Đăng nhập lại sau khi phân quyền.

### Học sinh tự đổi mật khẩu

Đăng nhập bằng tài khoản đã cấp, bấm tên ở góc phải → **Thông tin cá nhân & Đổi mật khẩu** → nhập **Mật khẩu mới** → **Lưu & Cập nhật máy chủ**. Để trống nếu muốn giữ mật khẩu cũ. Mật khẩu theo STT dễ đoán, nên đổi trước khi thi lấy điểm.

## Đặt lại hệ thống

Chỉ tài khoản admin gốc có quyền đặt lại trong Tùy chỉnh Hệ thống. Dừng mọi ca thi, sao lưu cơ sở dữ liệu trước khi thực hiện. Nhập mật khẩu admin và cụm XOA TAT CA để xác nhận. Xóa toàn bộ dữ liệu nghiệp vụ, các tài khoản khác và khôi phục cấu hình mặc định. Đăng nhập lại bằng mật khẩu admin cũ. Các lớp, tài khoản mẫu và đề sẽ không tự xuất hiện lại. Tệp mẫu đi kèm trên đĩa vẫn còn.

## Kịch bản kiểm tra

- Thử chuyển LOGIN và SIGN UP, xem đèn rọi, quả cầu chuyển động và nền trang chủ. Mở hai cửa sổ riêng để thử giáo viên và học sinh.
- Giáo viên vào Danh sách lớp, mở phần nhập Excel, tải Mau_Danh_sach_lop.xlsx, giữ hàng tiêu đề rồi nhập thử. Mẫu cũng có trong mau/. Nhập lại cùng mã học sinh để cập nhật.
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
