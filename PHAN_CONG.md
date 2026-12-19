# Phân công đồ án nhóm 09

**MTH10605 – Python cho Khoa học Dữ liệu** · [Phân tích biến động giá dầu thô và giá xăng dầu thành phẩm (2018–2026)](README.md)

| MSSV | Họ tên | Mô-đun và nhiệm vụ chính | Số commit |
|---|---|---|---:|
| 24280078 | Phạm Minh Khoa | **Dữ liệu** · Xây dựng `CauHinh`, `NguonDuLieu`, `NapEIA` và `BoNapDuLieu`. Điều phối `LamSachDuLieu` và thống kê lỗi trong A1.<br>**Q1–Q3** · Đo độ biến động Brent theo sự kiện và tương quan với GPR, VIX, OxCGRT. Xuất B2, B5 và vẽ H2–H3.<br>**Tích hợp** · Điều phối `chay.py`, quản lý thư viện, hướng dẫn chạy và tích hợp các biểu đồ. | 37 |
| 24280054 | Lưu Thành Danh | **Dữ liệu** · Thu thập giá PVOIL, xây dựng `NapGiaVietNam` và `BangGia`. Xử lý giá trị thiếu, chuyển kiểu, chuẩn hóa và loại trùng.<br>**Q4** · Xác định hướng biến động chính của Brent, so sánh mức tăng và giảm giá Việt Nam–Mỹ trong B3 và H4.<br>**Cập nhật Q5** · Bổ sung B7, cập nhật H5 và viết các kiểm thử tương ứng. Cập nhật notebook, README và [từ điển dữ liệu](tai_lieu/tu_dien_du_lieu.md). | 52 |
| 24280057 | Lê Viết Khánh Đạt | **Dữ liệu** · Xây dựng `NapTyGia`, `NapGPR`, `NapOxCGRT`, `NapFRED` và `GhepDuLieu` để ghép dữ liệu, quy đổi và phân loại giá.<br>**Q5** · Phụ trách thống kê B1, diễn biến giá H1, tương quan cùng tháng và trễ một tháng B4, tương quan với các chỉ số bất ổn B6 và phần trực quan hóa H5.<br>**Tích hợp** · Tổng hợp kết quả Q1–Q5 và điều phối lệnh `bieu-do`. | 16 |

Cả nhóm xây dựng [24 kiểm thử](README.md#kiểm-thử) và đối chiếu kết quả với ba [notebook](README.md#chạy-notebook). Bản cập nhật B7 và H5 của Danh nằm trong commit `d41c7b8`.

**Thống kê Git** · 105 commit tại `af08f5f` ngày 19/12/2026, đếm bằng `git shortlog -sne --no-merges af08f5f`. Hai tài khoản `khoamvp` (32) và `TADAAA` (5) dùng chung email nên được tính cho Khoa. Thống kê loại trừ các commit hợp nhất và thay đổi chưa commit.
