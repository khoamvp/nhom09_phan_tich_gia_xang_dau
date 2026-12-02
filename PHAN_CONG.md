# PHÂN CÔNG ĐỒ ÁN — NHÓM 09

**Đề tài:** Phân tích biến động giá dầu thô và giá xăng dầu thành phẩm (2018–2026)  
**Thời gian:** 2 tuần triển khai kỹ thuật  
**Thành viên:** Khoa (`dev-Khoa`), Danh (`dev-Danh`), Đạt (`dev-Dat`).

Cả ba cùng tham gia từng giai đoạn. Mỗi đầu việc có một người triển khai chính. Giữ nguyên sáu hàm public bắt buộc; đường dẫn, mapping và ngưỡng lấy từ `cau_hinh.yaml`.

- **Tuần 1:** Thu thập → Nạp → Làm sạch → Hợp nhất → Xuất dữ liệu sạch.
- **Tuần 2:** Phân tích Q1–Q5 → Biểu đồ → Tích hợp chương trình → Hoàn thiện đầu ra.

---

## TUẦN 1 — XỬ LÝ DỮ LIỆU

### Giai đoạn 1 — Thu thập và nạp dữ liệu (nửa đầu tuần)

#### Khoa — EIA, cấu hình và bộ nạp chung

- [ ] Notebook: gọi EIA API phân trang cho Brent, xăng và diesel New York; lưu JSON gốc, giữ dữ liệu đệm, không lưu API key vào repo.
- [ ] `NapEIA`: `_doc_trang()`, `doc()` — đọc từng JSON, nối các trang, đưa về schema thô.
- [ ] `CauHinh.kiem_tra()` — kiểm tra cấu hình; hoàn thiện `tu_tep()`, `__getitem__()` và `seed` nếu cần.
- [ ] `lop_co_so.py`: hoàn thiện ba class ngoại lệ và `NguonDuLieu` (`doc()`, `kiem_tra_cot()`, `__repr__()`).
- [ ] `BoNapDuLieu`: `tu_cau_hinh()`, `doc_tat_ca()` — tạo sáu bộ nạp, gọi `doc()` và concat.
- [ ] Public `nap_du_lieu()`; CLI `_luu_csv()`, `chay_nap()` — lưu bảng thô vào interim, không ghi raw/external.
- [ ] Test: `test_nap_du_lieu_hop_le()`; chuẩn bị fixture JSON EIA.

#### Danh — Giá Việt Nam

- [ ] Notebook: tải và khảo sát CSV PVOIL, Petrolimex; xác định cột giá, định dạng ngày/số, NA, vùng giá và độ phủ.
- [ ] `NapGiaVietNam`: `_chuyen_dang_doc()`, `doc()` — melt E5 RON92 và diesel, giữ nguồn/vùng, trả schema thô.
- [ ] YAML: bổ sung mapping và định dạng thực tế của hai nguồn; không tự đoán vùng giá.
- [ ] Fixture CSV nhỏ; test `test_nap_du_lieu_thieu_cot()`.

#### Đạt — Ba bảng tra cứu

- [ ] Notebook: tải và khảo sát Treasury CSV, GPR XLS, OxCGRT CSV; xác định khóa, ngày, sheet và cột cần đọc.
- [ ] `NapTyGia.doc()` — lọc Vietnam-Dong, giữ ngày hiệu lực và tỷ giá gốc.
- [ ] `NapGPR.doc()` — đọc ngày và GPRD từ Excel.
- [ ] `NapOxCGRT.doc()` — lọc `NAT_TOTAL`, giữ ngày, quốc gia và Stringency; chưa tổng hợp theo ngày.
- [ ] YAML và fixture CSV/XLS nhỏ cho ba nguồn; test `test_nap_du_lieu_thieu_tep()`.

**Đầu ra giai đoạn 1:** `data/interim/bang_tho.csv` gồm 7 cột `nguon, tep, ngay, chuoi, gia_tri, don_vi, khu_vuc`.

### Giai đoạn 2 — Làm sạch và hợp nhất (nửa cuối tuần)

#### Khoa — Điều phối làm sạch và thống kê lỗi

- [ ] `LamSachDuLieu.tach_nguon()` — chia bảng thô thành sáu nguồn.
- [ ] `LamSachDuLieu.lam_sach_tung_nguon()` — gọi các thao tác clean do Danh viết, chuẩn bị bảng trung gian đúng grain.
- [ ] `LamSachDuLieu._chay_co_thong_ke()` — clean, gọi bộ ghép, gom bảng sạch và audit.
- [ ] `LamSachDuLieu`: `bao_cao_lam_sach()`, `lam_sach()`, `thong_ke_lam_sach()` — dùng chung logic, không sửa input, thống kê đúng bốn khóa.
- [ ] Public `lam_sach()`, `thong_ke_lam_sach()`; CLI `chay_lam_sach()` — đọc interim, lưu ba bảng sạch và audit bằng `BangGia`.
- [ ] Tests:
  - `test_lam_sach_hop_le()`, `test_lam_sach_bang_rong()`, `test_lam_sach_thieu_cot()`.
  - `test_lam_sach_khong_sua_input()`, `test_lam_sach_tai_lap()`, `test_thong_ke_lam_sach_tinh_tay()`.

#### Danh — Các thao tác làm sạch và bảng giá

- [ ] Notebook: thử parse ngày/số, xử lý NA, duplicate và mapping trên từng nguồn.
- [ ] `LamSachDuLieu.chuyen_kieu()` — chuyển kiểu theo định dạng nguồn, đếm lỗi kiểu.
- [ ] `LamSachDuLieu.xu_ly_thieu()` — xử lý thiếu ở cột áp dụng, giữ marker phiên EIA lỗi; không loại vì thiếu chỉ số ngoài phạm vi.
- [ ] `LamSachDuLieu.chuan_hoa()` — chuẩn hóa mã chuỗi, đơn vị, cột theo YAML; giữ nguồn, vùng, quốc gia.
- [ ] `LamSachDuLieu.bo_trung()` — loại bản sao, phát hiện khóa mâu thuẫn, không tự lấy trung bình.
- [ ] Các thao tác clean trả `(DataFrame, số lỗi)`; phân biệt thiếu gốc với lỗi parse, tránh đếm trùng.
- [ ] `BangGia`: `kiem_tra()`, `__len__()`, `lay_tat_ca()`, `lay_gia_dau_tho()`, `lay_gia_thanh_pham()`, `lay_gia_viet_nam()`, `lay_gia_the_gioi()`, `lay_trong_pham_vi()` — kiểm tra và lọc bảng, giữ dữ liệu đệm cho tính toán.
- [ ] Tests: `test_lam_sach_cot_toan_thieu()`, `test_thong_ke_lam_sach_khong_co_loi()`, `test_tach_bang_gia()`.

#### Đạt — Hợp nhất, quy đổi và phân loại

- [ ] Notebook: thử concat, merge tỷ giá, merge chỉ số và quy đổi đơn vị.
- [ ] `GhepDuLieu.noi_bang_gia()` — concat ba nguồn giá; khóa `(ngay, ma_chuoi, nguon, khu_vuc)`.
- [ ] `GhepDuLieu.tong_hop_oxcgrt()` — tổng hợp Stringency theo ngày, đếm `so_quoc_gia`.
- [ ] `GhepDuLieu.ghep_ty_gia()` — `merge_asof` backward theo ngày hiệu lực, giới hạn tuổi tỷ giá từ YAML.
- [ ] `GhepDuLieu.ghep_boi_canh()` — left merge GPR và OxCGRT, `many_to_one`, giữ số dòng và ghi nhận khóa không khớp.
- [ ] `GhepDuLieu.quy_doi()` — USD/thùng, USD/gallon sang VND/lít; giữ giá gốc khi thiếu tỷ giá.
- [ ] `GhepDuLieu.phan_loai()`, `gan_su_kien()` — thêm loại sản phẩm, nhóm nhiên liệu, thị trường, sự kiện, năm/tháng; ngày đệm là `ngoai_pham_vi`.
- [ ] `GhepDuLieu.ghep_tat_ca()` — chạy toàn bộ các bước, trả đúng schema sạch.
- [ ] Tests: `test_lam_sach_merge_khong_nhan_dong()`, `test_ghep_ty_gia_khong_dung_tuong_lai()`.

### Đầu ra tuần 1

```text
data/interim/bang_tho.csv
data/processed/
├── gia_xang_dau.csv
├── gia_dau_tho.csv
└── gia_thanh_pham.csv
ket_qua/bang/a1_cac_buoc_lam_sach.csv
```

Hoàn thành 3 test nạp, 10 test làm sạch/ghép và 1 test tách bảng. Hai bảng chuyên biệt được sinh từ bảng sạch chung.

---

## TUẦN 2 — PHÂN TÍCH VÀ TÍCH HỢP

### Khoa — Q1–Q3, biểu đồ H2–H3 và CLI

**`phan_tich.py` — `PhanTichGia`**

- [ ] Notebook: thử log return, volatility Brent và Pearson với hai chỉ số bối cảnh.
- [ ] `tinh_loi_suat_log()` — tính lợi suất trên giá Brent USD trước khi chia sự kiện; không nối qua phiên lỗi xác định.
- [ ] `tinh_do_bien_dong()`, `bien_dong_theo_su_kien()` — độ lệch chuẩn mẫu × căn số phiên năm × 100; tỷ số đối chứng (Q1, b2).
- [ ] `do_bien_dong_theo_thang()`, `tuong_quan_boi_canh()` — Pearson volatility tháng với GPR/OxCGRT, số cặp hợp lệ (Q2–Q3, b5).

**Biểu đồ và tích hợp**

- [ ] `VeBieuDo.ve_bien_dong_brent()`, `ve_tuong_quan_boi_canh()` — H2, H3.
- [ ] `chay.py`: `_tao_phan_tich()`, `chay_phan_tich()` — phục hồi kiểu bảng sạch, tạo đối tượng phân tích và xuất b1–b6.
- [ ] `chay.py`: `_chay_giai_doan()`, `chay_tat_ca()`, `main()` — argparse, logging, exit code, `[xong]`, dùng chung YAML, xuất JSON đúng 13 khóa từ lần chạy hiện tại.
- [ ] Tests: `test_tinh_do_bien_dong_tinh_tay()`, `test_tra_loi_cau_hoi_hop_le()`; fixture phân tích.
- [ ] Hoàn thiện `requirements.txt` theo môi trường thực tế và cập nhật lệnh chạy README nếu cần.

### Danh — Q4, đối chiếu giá Việt Nam và H4

**`phan_tich.py` — `PhanTichGia`**

- [ ] Notebook: thử rolling giá Mỹ, mốc giá trước sự kiện, cực trị tăng/giảm và tỷ số.
- [ ] `tinh_phan_tram()` — static method tính phần trăm cho Series, xử lý giá mốc không hợp lệ.
- [ ] `trung_binh_truot()` — rolling riêng hai chuỗi Mỹ theo VND/lít, đủ số phiên từ YAML; giữ dữ liệu đệm, không rolling VN.
- [ ] `tinh_cuc_tri()` — tìm mốc trước sự kiện, cực trị tăng/giảm, ngày mốc, ngày cực trị và số quan sát.
- [ ] `tinh_ty_so_bien_dong()` — ghép sự kiện + nhóm nhiên liệu + chiều biến động; chia VN/Mỹ, xử lý mẫu số 0/thiếu (Q4, b3).
- [ ] `doi_chieu_nguon_viet_nam()` — đối chiếu PVOIL/Petrolimex theo ngày, sản phẩm, vùng tương đương; báo trạng thái nếu vùng chưa xác định (b6).

**Biểu đồ và tài liệu dữ liệu**

- [ ] `VeBieuDo.ve_ty_so_bien_dong()` — H4, grouped bar tăng/giảm Mỹ–VN.
- [ ] Test `test_tra_loi_cau_hoi_mau_so_bang_0()`; bổ sung ca thiếu mốc hoặc không có biến động cùng hướng nếu cần.
- [ ] `tai_lieu/tu_dien_du_lieu.md` — cột, đơn vị, miền giá trị, khóa của raw/clean và bảng kết quả.

### Đạt — Q5, thống kê, tổng hợp và H1–H5

**`phan_tich.py` — `PhanTichGia`**

- [ ] Notebook: thử trung bình tháng, lịch tháng đầy đủ, phần trăm thay đổi và Pearson Mỹ–VN.
- [ ] `thong_ke_mo_ta()` — groupby theo yêu cầu, count/mean/median/min/max/std (b1).
- [ ] `gia_trung_binh_thang()`, `thay_doi_gia_theo_thang()` — chọn PVOIL làm chuỗi VN chính, reindex lịch tháng, `pct_change(fill_method=None)`, loại tháng biên không trọn.
- [ ] `tuong_quan_gia()` — Pearson hai cặp sản phẩm, số cặp hợp lệ, xử lý thiếu mẫu/chuỗi hằng (Q5, b4).
- [ ] `tra_loi_cau_hoi()` — gom kết quả Q1–Q5 thành dict giá trị vô hướng, kết quả không xác định là `None`.
- [ ] Public `tong_hop()`, `tra_loi_cau_hoi()`.

**Biểu đồ và tích hợp**

- [ ] `VeBieuDo.ve_dien_bien_gia()`, `ve_tuong_quan_gia()` — H1, H5.
- [ ] `VeBieuDo.ve_tat_ca()`; public `ve_bieu_do()` — gọi đủ năm hình, PNG ≥150 dpi, đóng figure, trả list Path.
- [ ] CLI `chay_bieu_do()` — đọc bảng sạch, dùng YAML và xuất năm hình.
- [ ] Tests: `test_tong_hop_hop_le()`, `test_tong_hop_thieu_cot()`, `test_tuong_quan_gia_thang_bi_khuyet()`, `test_ve_bieu_do_tao_png()`, `test_ve_bieu_do_du_lieu_rong()`.

### Đầu ra tuần 2

```text
ket_qua/
├── bang/       # b1–b6 + audit a1
├── hinh/       # H1–H5
├── tom_tat.json
└── nhat_ky.log
```

Hoàn thành 22 test của cả project, chạy offline; `python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml` sinh đủ đầu ra trong 5 phút. README, báo cáo và slide dùng số liệu thực tế; công việc viết báo cáo và slide sẽ phân bổ riêng sau khi có kết quả.

---

## Bảng phân công chính thức

| MSSV | Họ tên | Mô-đun và lớp phụ trách | Số commit |
|---|---|---|---:|
| 24280078 | Phạm Minh Khoa | T1: `CauHinh`, `NguonDuLieu`, ngoại lệ, `NapEIA`, `BoNapDuLieu`, điều phối `LamSachDuLieu`, CLI nạp/clean. T2: Q1–Q3, H2/H3, CLI tổng hợp, tests. | — |
| | Danh | T1: `NapGiaVietNam`, thao tác `LamSachDuLieu`, `BangGia`. T2: Q4, đối chiếu VN, H4, từ điển dữ liệu, tests. | — |
| | Đạt | T1: `NapTyGia`, `NapGPR`, `NapOxCGRT`, `GhepDuLieu`. T2: Q5, thống kê/tổng hợp, H1/H5, CLI biểu đồ, tests. | — |

> Hai tuần trên là kế hoạch hoàn thành code, không thay thế quy định tối thiểu 10 commit/người rải đều bốn tuần của đề bài (mục 5.8). Khi nộp, cập nhật MSSV, họ tên, số commit thực tế; giữ bảng bốn cột theo yêu cầu và chuyển checklist sang tài liệu kế hoạch riêng nếu cần bản `PHAN_CONG.md` chỉ chứa bảng.
