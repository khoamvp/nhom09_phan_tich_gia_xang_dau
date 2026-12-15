# PHÂN CÔNG ĐỒ ÁN — NHÓM 09

**Đề tài:** Phân tích biến động giá dầu thô và giá xăng dầu thành phẩm (2018–2026)  
**Thời gian:** 2 tuần triển khai kỹ thuật  
**Phạm vi nghiên cứu:** 22/08/2018–10/12/2026 (bao gồm hai đầu mốc).  
**Thành viên:** Khoa (`dev-Khoa`), Danh (`dev-Danh`), Đạt (`dev-Dat`).

Cả ba cùng tham gia từng giai đoạn. Mỗi đầu việc có một người triển khai chính. Giữ nguyên sáu hàm public bắt buộc; đường dẫn, mapping, ngưỡng, phạm vi và cửa sổ sự kiện lấy từ `cau_hinh.yaml`.

**Cập nhật phạm vi:** giữ nguyên bốn cửa sổ COVID-19, Nga – Ukraine, Israel – Hamas và Israel – Iran; mở rộng `iran_hormuz_2026` từ 28/02/2026 đến 10/12/2026. Ngày kết thúc là mốc chốt quan sát, không phải ngày khẳng định sự kiện chấm dứt. Nhóm đối chứng gồm các ngày trong phạm vi nghiên cứu ngoài năm cửa sổ. Không thêm mã sự kiện hoặc thay đổi trách nhiệm thành viên.

**Cập nhật câu hỏi (15/12/2026):** nhóm chốt lại câu hỏi chính ba vế và năm câu hỏi nhỏ (bảng đầy đủ ở README, mục Câu hỏi phân tích). Tóm tắt thay đổi so với kế hoạch cũ:

| Câu | Thay đổi | Người làm |
|---|---|---|
| Q1 | Giữ phương pháp; thêm bảng GPR, VIX, Stringency trung bình theo sự kiện (cột thêm của b2) | Khoa |
| Q2 | Thêm VIX bên cạnh GPR; báo thêm r khi bỏ tháng 03–04/2020 | Khoa |
| Q3 | Giữ nguyên (OxCGRT quốc tế, 2020–2022) | Khoa |
| Q4 | Giữ tỷ số VN/Mỹ làm số chính; thêm `gap_pp`, trạng thái `mau_so_qua_nho`, cột `la_huong_chinh` (hướng chính của Brent) | Danh (đã làm) |
| Q5 | Trung bình tháng PVOIL theo số ngày hiệu lực; thêm tương quan trễ 1 tháng; thêm phần so mức phản ứng của VN và Mỹ với GPR, VIX, Stringency của chính nước đó (bảng mới b6) | Đạt |

Không làm: thước đo khoảng cách D = \|%VN − %US\|, chênh lệch có dấu G, PolicyGap (đã kiểm tra: D chủ yếu phản ánh biến động giá Mỹ, r = 0,71 với \|%US\| nhưng 0,11 với \|%VN\|). Không đổi tên bảng b1–b5 và hình H1–H5; chỉ thêm `b6_bien_dong_bat_on.csv`. Phần nạp, làm sạch, ghép không đổi: bảng sạch đã có `gpr`, `vix`, `stringency` theo từng thị trường.

- **Tuần 1:** Thu thập → Nạp → Làm sạch → Hợp nhất → Xuất dữ liệu sạch.
- **Tuần 2:** Phân tích Q1–Q5 → Biểu đồ → Tích hợp chương trình → Hoàn thiện đầu ra.

> **Tài liệu nội bộ** · Kế hoạch triển khai, checklist phân công và quy ước Git. Bản `PHAN_CONG.md` nộp giảng viên được quản lý riêng.

## Mục lục

- [01. Tuần 1 — Xử lý dữ liệu](#tuan-1)
  - [Giai đoạn 1 — Thu thập và nạp dữ liệu (nửa đầu tuần)](#tuan-1-01)
  - [Giai đoạn 2 — Làm sạch và hợp nhất (nửa cuối tuần)](#tuan-1-02)
  - [Đầu ra tuần 1](#tuan-1-03)
- [02. Tuần 2 — Phân tích và tích hợp](#tuan-2)
  - [1. Khoa — Q1–Q3, biểu đồ H2–H3 và CLI](#tuan-2-01)
  - [2. Danh — Q4, giá Việt Nam và H4](#tuan-2-02)
  - [3. Đạt — Q5, thống kê, tổng hợp và H1–H5](#tuan-2-03)
  - [4. Đầu ra tuần 2](#tuan-2-04)
- [03. Bảng phân công chính thức](#bang-phan-cong)
- [04. Quy ước Commit và Pull Request – Nhóm 09](#quy-uoc-git)
  - [1. Nguyên tắc chung](#quy-uoc-git-01)
  - [2. Quy tắc đặt tên Commit](#quy-uoc-git-02)
  - [3. Quy tắc đặt tên Pull Request](#quy-uoc-git-03)
    - [Giai đoạn 01 — Thu thập và nạp dữ liệu](#quy-uoc-git-03-01)
    - [Giai đoạn 02 — Làm sạch và hợp nhất](#quy-uoc-git-03-02)
    - [Giai đoạn 03 — Phân tích dữ liệu](#quy-uoc-git-03-03)
    - [Giai đoạn 04 — Trực quan hóa](#quy-uoc-git-03-04)
    - [Giai đoạn 05 — Tích hợp chương trình](#quy-uoc-git-03-05)
    - [Giai đoạn 06 — Hoàn thiện đồ án](#quy-uoc-git-03-06)
  - [4. Nguyên tắc tạo Pull Request](#quy-uoc-git-04)
  - [5. Quy trình làm việc](#quy-uoc-git-05)
  - [6. Kiểm tra trước khi Commit](#quy-uoc-git-06)
  - [7. Minh chứng đóng góp và lịch sử làm việc](#quy-uoc-git-07)

---

<a name="tuan-1"></a>

## 01. Tuần 1 — Xử lý dữ liệu

<a name="tuan-1-01"></a>

### Giai đoạn 1 — Thu thập và nạp dữ liệu (nửa đầu tuần)

<a name="tuan-1-01-01"></a>

#### Khoa — EIA, cấu hình và bộ nạp chung

- [ ] Notebook: gọi EIA API phân trang cho Brent, xăng và diesel New York từ 01/08/2018 đến 10/12/2026; lưu JSON gốc, giữ dữ liệu đệm, kiểm tra ngày quan sát cuối của mỗi chuỗi, không lưu API key vào repo.
- [ ] `NapEIA`: `_doc_trang()`, `doc()` — đọc từng JSON, nối các trang, đưa về schema thô.
- [ ] `CauHinh.kiem_tra()` — kiểm tra cấu hình, đồng bộ phạm vi nghiên cứu và cửa sổ Hormuz đến 10/12/2026, kiểm tra cửa sổ không chồng lấn; hoàn thiện `tu_tep()`, `__getitem__()` và `seed` nếu cần.
- [ ] `lop_co_so.py`: hoàn thiện ba class ngoại lệ và `NguonDuLieu` (`doc()`, `kiem_tra_cot()`, `__repr__()`).
- [ ] `BoNapDuLieu`: `tu_cau_hinh()`, `doc_tat_ca()` — tạo sáu bộ nạp, gọi `doc()` và concat.
- [ ] Public `nap_du_lieu()`; CLI `_luu_csv()`, `chay_nap()` — lưu bảng thô vào interim, không ghi raw/external.
- [ ] Test: `test_nap_du_lieu_hop_le()`; chuẩn bị fixture JSON EIA.

<a name="tuan-1-01-02"></a>

#### Danh — Giá Việt Nam

- [ ] Notebook: thu thập bảng giá lịch sử PVOIL bằng Playwright theo phương pháp README, lưu snapshot CSV; xác định cột giá, định dạng ngày/số, NA, vùng giá và độ phủ đến mốc chốt 10/12/2026; ghi nhận ngày công bố giá thực tế cuối cùng.
- [ ] `NapGiaVietNam`: `_chuyen_long()`, `doc()` — melt E5 RON92 và diesel, giữ nguồn/vùng, trả schema thô.
- [ ] YAML: bổ sung mapping và định dạng thực tế của PVOIL; không tự đoán vùng giá.
- [ ] Fixture CSV nhỏ; test `test_nap_du_lieu_thieu_cot()`.

<a name="tuan-1-01-03"></a>

#### Đạt — Bốn bảng tra cứu

- [ ] Notebook: tải và khảo sát USD/VND CSV, GPR XLS, OxCGRT CSV và FRED VIX CSV; xác định khóa, ngày, sheet và cột cần đọc; kiểm tra độ phủ thực tế đến 10/12/2026, riêng OxCGRT giữ phạm vi 2020–2022.
- [ ] `NapTyGia.doc()` — đọc CSV USD/VND theo cấu hình, giữ ngày và tỷ giá gốc.
- [ ] `NapGPR.doc()` — đọc ngày và GPRD từ Excel.
- [ ] `NapOxCGRT.doc()` — lọc `NAT_TOTAL`, giữ ngày, quốc gia và Stringency; chưa tổng hợp theo ngày.
- [ ] `NapFRED.doc()` — đọc VIXCLS và ngày quan sát, giữ marker thiếu gốc.
- [ ] YAML và fixture CSV/XLS nhỏ cho bốn nguồn; test `test_nap_du_lieu_thieu_tep()`.

**Đầu ra giai đoạn 1:** `data/interim/bang_tho.csv` gồm 7 cột `nguon, tep, ngay, chuoi, gia_tri, don_vi, khu_vuc`.

<a name="tuan-1-02"></a>

### Giai đoạn 2 — Làm sạch và hợp nhất (nửa cuối tuần)

<a name="tuan-1-02-01"></a>

#### Khoa — Điều phối làm sạch và thống kê lỗi

- [ ] `LamSachDuLieu.tach_nguon()` — chia bảng thô thành sáu nguồn.
- [ ] `LamSachDuLieu.lam_sach_tung_nguon()` — gọi các thao tác clean do Danh viết, chuẩn bị bảng trung gian đúng grain.
- [ ] `LamSachDuLieu._chay_co_thong_ke()` — clean, gọi bộ ghép, gom bảng sạch và audit.
- [ ] `LamSachDuLieu`: `bao_cao_lam_sach()`, `lam_sach()`, `thong_ke_lam_sach()` — dùng chung logic, không sửa input, thống kê đúng bốn khóa.
- [ ] Public `lam_sach()`, `thong_ke_lam_sach()`; CLI `chay_lam_sach()` — đọc interim, lưu ba bảng sạch và audit bằng `BangGia`.
- [ ] Tests:
  - `test_lam_sach_hop_le()`, `test_lam_sach_bang_rong()`, `test_lam_sach_thieu_cot()`.
  - `test_lam_sach_khong_sua_input()`, `test_lam_sach_tai_lap()`, `test_thong_ke_lam_sach_tinh_tay()`.

<a name="tuan-1-02-02"></a>

#### Danh — Các thao tác làm sạch và bảng giá

- [ ] Notebook: thử parse ngày/số, xử lý NA, duplicate và mapping trên từng nguồn.
- [ ] `LamSachDuLieu.chuyen_kieu()` — chuyển kiểu theo định dạng nguồn, đếm lỗi kiểu.
- [ ] `LamSachDuLieu.xu_ly_thieu()` — xử lý thiếu ở cột áp dụng, giữ marker phiên EIA lỗi; không loại vì thiếu chỉ số ngoài phạm vi.
- [ ] `LamSachDuLieu.chuan_hoa()` — chuẩn hóa mã chuỗi, đơn vị, cột theo YAML; giữ nguồn, vùng, quốc gia.
- [ ] `LamSachDuLieu.bo_trung()` — loại bản sao, phát hiện khóa mâu thuẫn, không tự lấy trung bình.
- [ ] Các thao tác clean trả `(DataFrame, số lỗi)`; phân biệt thiếu gốc với lỗi parse, tránh đếm trùng.
- [ ] `BangGia`: `kiem_tra()`, `__len__()`, `lay_tat_ca()`, `lay_gia_dau_tho()`, `lay_gia_thanh_pham()`, `lay_gia_viet_nam()`, `lay_gia_the_gioi()`, `lay_trong_pham_vi()` — kiểm tra và lọc bảng, giữ dữ liệu đệm cho tính toán.
- [ ] Tests: `test_lam_sach_cot_toan_thieu()`, `test_thong_ke_lam_sach_khong_co_loi()`, `test_tach_bang_gia()`.

<a name="tuan-1-02-03"></a>

#### Đạt — Hợp nhất, quy đổi và phân loại

- [ ] Notebook: thử concat, merge tỷ giá, merge chỉ số và quy đổi đơn vị.
- [ ] `GhepDuLieu.noi_bang_gia()` — concat hai bảng giá EIA và PVOIL; khóa `(ngay, ma_chuoi, nguon, khu_vuc)`.
- [ ] `GhepDuLieu.tong_hop_oxcgrt()` — tổng hợp Stringency theo ngày và thị trường (quốc tế, USA, VNM), đếm `so_quoc_gia`.
- [ ] `GhepDuLieu.ghep_ty_gia()` — `merge_asof` backward theo ngày hiệu lực, giới hạn tuổi tỷ giá từ YAML.
- [ ] `GhepDuLieu.ghep_boi_canh()` — left merge GPR và VIX theo ngày, OxCGRT theo ngày + thị trường; `many_to_one`, giữ số dòng và ghi nhận khóa không khớp; giữ NaN ngoài độ phủ chỉ số.
- [ ] `GhepDuLieu.quy_doi()` — USD/thùng, USD/gallon sang VND/lít; giữ giá gốc khi thiếu tỷ giá.
- [ ] `GhepDuLieu.phan_loai()`, `gan_su_kien()` — thêm loại sản phẩm, nhóm nhiên liệu, thị trường, sự kiện, năm/tháng; ngày đệm và ngày ngoài phạm vi là `ngoai_pham_vi`. Đọc mốc từ YAML, kiểm tra 27/02/2026 là đối chứng, 28/02/2026 và 10/12/2026 thuộc Hormuz, 11/12/2026 ngoài phạm vi (nếu có dữ liệu).
- [ ] `GhepDuLieu.ghep_tat_ca()` — chạy toàn bộ các bước, trả đúng schema sạch.
- [ ] Tests: `test_lam_sach_merge_khong_nhan_dong()`, `test_lam_sach_khong_dung_ty_gia_tuong_lai()`, `test_lam_sach_vix_thieu_giu_nan()`, `test_lam_sach_oxcgrt_thieu_thi_truong()`.

<a name="tuan-1-03"></a>

### Đầu ra tuần 1

```text
data/interim/bang_tho.csv
data/processed/
├── gia_xang_dau.csv
├── gia_dau_tho.csv
└── gia_thanh_pham.csv
ket_qua/bang/a1_cac_buoc_lam_sach.csv
```

Hoàn thành 3 test nạp, các test làm sạch/ghép và test tách bảng theo danh sách 24 test đề xuất trong README. Hai bảng chuyên biệt được sinh từ bảng sạch chung.

---

<a name="tuan-2"></a>

## 02. Tuần 2 — Phân tích và tích hợp

<a name="tuan-2-01"></a>

### 1. Khoa — Q1–Q3, biểu đồ H2–H3 và CLI

#### `phan_tich.py` — `PhanTichGia`

- [ ] Notebook: thử log return, volatility Brent và Pearson với ba chỉ số bối cảnh (GPR, VIX, OxCGRT).
- [ ] `tinh_loi_suat_log()` — tính lợi suất trên giá Brent USD trước khi chia sự kiện; không nối qua phiên lỗi xác định.
- [ ] `tinh_do_bien_dong()`, `bien_dong_theo_su_kien()` — độ lệch chuẩn mẫu × căn số phiên năm × 100; tỷ số đối chứng (Q1, b2), tính lại theo cửa sổ Hormuz và đối chứng mới; ghi số lợi suất hợp lệ.
- [ ] **Mới:** thêm vào b2 ba cột `gpr_tb`, `vix_tb`, `stringency_tb` = trung bình chỉ số trên các ngày Brent của từng sự kiện và của đối chứng (`groupby("su_kien")[["gpr", "vix", "stringency"]].mean()`). Mục đích: chứng minh năm cửa sổ là thời kỳ bất ổn và phân loại cú sốc (COVID: VIX cao; bốn sự kiện còn lại: GPR cao).
- [ ] `do_bien_dong_theo_thang()`, `tuong_quan_boi_canh()` — Pearson volatility tháng với **GPR, VIX** (Q2) và OxCGRT quốc tế (Q3), số cặp hợp lệ (b5); loại tháng biên không trọn phạm vi (08/2018, 12/2026), không ngoại suy OxCGRT.
- [ ] **Mới:** b5 có thêm cột `pearson_bo_covid` = Pearson khi bỏ tháng 03/2020 và 04/2020 (kiểm tra độ vững; số tính thử: GPR 0,12 → 0,50, OxCGRT 0,28 → −0,01). Không thêm p-value hay khoảng tin cậy (ngoài phạm vi đề).

#### Biểu đồ và tích hợp

- [ ] `VeBieuDo.ve_bien_dong_brent()`, `ve_tuong_quan_boi_canh()` — H2, H3 (H3 có thêm cột VIX).
- [ ] `chay.py`: `_tao_phan_tich()`, `chay_phan_tich()` — phục hồi kiểu bảng sạch, tạo đối tượng phân tích và xuất b1–b6.
- [ ] `chay.py`: `_chay_giai_doan()`, `chay_tat_ca()`, `main()` — argparse, logging, exit code, `[xong]`, dùng chung YAML, xuất JSON đúng 13 khóa từ lần chạy hiện tại.
- [ ] Tests (khối code soạn sẵn trong tệp `Khoa_test_phan_tich.py` Danh gửi; thay mục "3. KHOA" trong `tests/test_phan_tich.py`): `test_tinh_do_bien_dong_tinh_tay()`, `test_bien_dong_theo_su_kien_ty_so()`, `test_tuong_quan_boi_canh_bo_covid()`.
- [ ] Hoàn thiện `requirements.txt` theo môi trường thực tế và cập nhật lệnh chạy README nếu cần.

<a name="tuan-2-02"></a>

### 2. Danh — Q4, giá Việt Nam và H4

#### `phan_tich.py` — `PhanTichGia`

- [x] Notebook: thử rolling giá Mỹ, mốc giá trước sự kiện, cực trị tăng/giảm và tỷ số.
- [x] `tinh_phan_tram()` — static method tính phần trăm cho Series, xử lý giá mốc không hợp lệ.
- [x] `trung_binh_truot()` — rolling riêng hai chuỗi Mỹ theo VND/lít, đủ số phiên từ YAML; giữ dữ liệu đệm, không rolling VN.
- [x] `tinh_cuc_tri()` — tìm mốc trước sự kiện, cực trị tăng/giảm, ngày mốc, ngày cực trị và số quan sát; dùng cửa sổ Hormuz mới đến 10/12/2026, không tự tạo giá thiếu. Giá VN chỉ cần 1 quan sát trong sự kiện (`min_quan_sat_vn_cuc_tri`), giá Mỹ cần 2.
- [x] `tinh_ty_so_bien_dong()` — ghép sự kiện + nhóm nhiên liệu + chiều biến động; chia VN/Mỹ, xử lý mẫu số 0/thiếu (Q4, b3). Mỹ dưới `min_muc_my_pct` (2%) thì không chia, ghi `mau_so_qua_nho`.
- [x] **Mới:** cột phụ `gap_pp` = mức VN − mức Mỹ (điểm %), dùng cho dòng không có tỷ số.
- [x] **Mới:** `xac_dinh_huong_chinh()` và cột `la_huong_chinh` — hướng chính của Brent trong từng sự kiện; 10 dòng `la_huong_chinh == True` là số trả lời chính của Q4 (Đạt dùng cho `tom_tat.json`).

#### Biểu đồ và tài liệu dữ liệu

- [x] `VeBieuDo.ve_ty_so_bien_dong()` — H4, grouped bar tăng/giảm Mỹ–VN; ★ đánh dấu hướng chính, ghi chênh lệch điểm % khi không có tỷ số.
- [x] Viết lại `tests/test_phan_tich.py`, `tests/test_bieu_do.py` theo mục từng thành viên; hàm phụ dùng chung `tao_dong_gia()`, `lay_dong()`.
- [x] Tests BangGia/Q4/H4: `test_tach_bang_gia()`, `test_tinh_phan_tram()`, `test_tinh_cuc_tri_tinh_tay()` (gồm ca VN 1 quan sát), `test_tinh_ty_so_bien_dong_mau_so_bang_0()`, `test_tinh_ty_so_bien_dong_mau_so_qua_nho()`, `test_tinh_ty_so_bien_dong_gap_va_huong_chinh()`, `test_ve_ty_so_bien_dong_tao_png()`, `test_ve_ty_so_bien_dong_bang_rong()`.
- Bỏ `test_tra_loi_cau_hoi_mau_so_bang_0()`: trường hợp mẫu số 0 đã kiểm ngay trong hàm Q4.
- [x] `tai_lieu/tu_dien_du_lieu.md` — thêm mục bảng kết quả b3. [ ] Bổ sung b2, b4–b6 khi các bảng đó có.

<a name="tuan-2-03"></a>

### 3. Đạt — Q5, thống kê, tổng hợp và H1–H5

#### `phan_tich.py` — `PhanTichGia`

- [ ] Notebook: thử trung bình tháng, lịch tháng đầy đủ, phần trăm thay đổi và Pearson Mỹ–VN.
- [ ] `thong_ke_mo_ta()` — groupby theo yêu cầu, count/mean/median/min/max/std (b1).
- [ ] `gia_trung_binh_thang()`, `thay_doi_gia_theo_thang()` — chọn PVOIL làm chuỗi VN chính, reindex lịch tháng, `pct_change(fill_method=None)`, loại tháng biên không trọn (08/2018, 12/2026). **Mới:** giá PVOIL là giá có hiệu lực đến lần điều chỉnh sau, nên kéo ra theo ngày (`resample("D").ffill()`) rồi mới lấy trung bình tháng.
- [ ] `tuong_quan_gia()` — Pearson hai cặp sản phẩm, số cặp hợp lệ, xử lý thiếu mẫu/chuỗi hằng (Q5, b4). **Mới:** thêm Pearson trễ 1 tháng (Mỹ đi trước: `shift(1)` chuỗi Mỹ).
- [ ] **Mới:** phương thức `tuong_quan_bat_on()` (Q5, b6) — Pearson của \|%US\| và \|%VN\| theo tháng với GPR, VIX (cả giai đoạn, trung bình tháng lấy từ dòng giá Mỹ, dùng chung hai nước) và Stringency của chính nước đó (USA cho Mỹ, VNM cho VN; chỉ 2020–2022). Thêm dòng trung bình \|%VN\| / \|%US\| (mốc lúc bình thường) và r khi bỏ 03–04/2020. Dùng lại bảng tháng của `thay_doi_gia_theo_thang()`; thêm 1–2 test.
- [ ] `tra_loi_cau_hoi()` — gom kết quả Q1–Q5 thành dict giá trị vô hướng, kết quả không xác định dùng chuỗi trạng thái phù hợp theo README; CSV giữ NA. Q4 lấy các dòng `la_huong_chinh == True` của b3; Q5 lấy cả b4 và b6.
- [ ] Public `tong_hop()`, `tra_loi_cau_hoi()`.

#### Biểu đồ và tích hợp

- [ ] `VeBieuDo.ve_dien_bien_gia()`, `ve_tuong_quan_gia()` — H1, H5; lấy giới hạn trục thời gian và cửa sổ sự kiện từ YAML. **Mới:** H5 là heatmap từ b6 — dòng là chỉ số (GPR, VIX, Stringency), cột là xăng Mỹ, xăng VN, diesel Mỹ, diesel VN; hai cột Mỹ và VN đứng cạnh nhau để thấy khác biệt.
- [ ] `VeBieuDo.ve_tat_ca()`; public `ve_bieu_do()` — gọi đủ năm hình, PNG ≥150 dpi, đóng figure, trả list Path.
- [ ] CLI `chay_bieu_do()` — đọc bảng sạch, dùng YAML và xuất năm hình.
- [ ] Tests (khối code soạn sẵn trong tệp `Dat_test_phan_tich.py`, `Dat_test_bieu_do.py` Danh gửi; thay mục "4. ĐẠT" trong `tests/test_phan_tich.py` và mục "ĐẠT" trong `tests/test_bieu_do.py`): `test_tong_hop()`, `test_gia_trung_binh_thang_theo_ngay_hieu_luc()`, `test_thay_doi_gia_theo_thang_bi_khuyet()`, `test_tuong_quan_gia()`, `test_tuong_quan_bat_on()`, `test_tra_loi_cau_hoi()` (chuyển từ Khoa sang vì `tra_loi_cau_hoi()` là hàm của Đạt), `test_ve_tuong_quan_gia_tao_png()`, `test_ve_bieu_do_du_lieu_rong()`.

<a name="tuan-2-04"></a>

### 4. Đầu ra tuần 2

```text
ket_qua/
├── bang/       # b1–b6 + audit a1
├── hinh/       # H1–H5
├── tom_tat.json
└── nhat_ky.log
```

Hoàn thành danh sách 24 test đề xuất của cả project theo README, chạy offline; `python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml` sinh đủ đầu ra trong 5 phút. README, báo cáo và slide dùng số liệu thực tế; công việc viết báo cáo và slide sẽ phân bổ riêng sau khi có kết quả.

---

<a name="bang-phan-cong"></a>

## 03. Bảng phân công chính thức

| MSSV | Họ tên | Mô-đun và lớp phụ trách | Số commit |
|---|---|---|---:|
| 24280078 | Phạm Minh Khoa | T1: `CauHinh`, `NguonDuLieu`, ngoại lệ, `NapEIA`, `BoNapDuLieu`, điều phối `LamSachDuLieu`, CLI nạp/clean. T2: Q1–Q3 (GPR, VIX, OxCGRT), H2/H3, CLI tổng hợp, tests. | — |
| | Danh | T1: `NapGiaVietNam`, thao tác `LamSachDuLieu`, `BangGia`. T2: Q4 (tỷ số, `gap_pp`, hướng chính), H4, từ điển dữ liệu, tests. | — |
| | Đạt | T1: `NapTyGia`, `NapGPR`, `NapOxCGRT`, `NapFRED`, `GhepDuLieu`. T2: Q5 (cùng chiều, trễ 1 tháng, mức phản ứng với bất ổn — b6), thống kê/tổng hợp, H1/H5, CLI biểu đồ, tests. | — |

> Hai tuần trên là kế hoạch hoàn thành code, không thay thế quy định tối thiểu 10 commit/người rải đều bốn tuần của đề bài (mục 5.8). Khi nộp, cập nhật MSSV, họ tên, số commit thực tế; giữ bảng bốn cột theo yêu cầu và chuyển checklist sang tài liệu kế hoạch riêng nếu cần bản `PHAN_CONG.md` chỉ chứa bảng.

---

<a name="quy-uoc-git"></a>

## 04. Quy ước Commit và Pull Request – Nhóm 09

> Quy ước làm việc nội bộ theo kế hoạch trên. Khi nộp chính thức, `PHAN_CONG.md` chỉ giữ một bảng bốn cột theo mục 5.8 của đề bài.

<a name="quy-uoc-git-01"></a>

### 1. Nguyên tắc chung

- Mỗi thành viên có tối thiểu 10 commit, phân bố đều trong bốn tuần. Hai tuần triển khai kỹ thuật không thay thế yêu cầu này.
- Commit phản ánh công việc thực tế; không tạo commit hình thức, dồn commit vào cuối kỳ hoặc sửa thời gian commit để đủ số lượng.
- Khoa làm việc trên `dev-Khoa`, Danh trên `dev-Danh`, Đạt trên `dev-Dat`. Không push trực tiếp vào `main`; hợp nhất thông qua Pull Request sau khi kiểm tra.
- Kho GitHub ở chế độ Private, chia sẻ quyền đọc cho giảng viên hướng dẫn; không thay đổi kho sau hạn nộp.

<a name="quy-uoc-git-02"></a>

### 2. Quy tắc đặt tên Commit

Cú pháp: `type(scope): Nội dung công việc đã thực hiện`.

| Type | Ý nghĩa |
|---|---|
| `feat` | Thêm chức năng |
| `fix` | Sửa lỗi |
| `refactor` | Cải thiện cấu trúc mã nguồn |
| `analysis` | Khảo sát và phân tích dữ liệu |
| `data` | Xử lý và chuẩn hóa dữ liệu |
| `test` | Bổ sung kiểm thử |
| `docs` | Cập nhật tài liệu |
| `chore` | Cập nhật cấu hình và môi trường |

Mỗi commit tập trung vào một thay đổi có ý nghĩa, mô tả cụ thể công việc đã thực hiện. Không đặt tên chung chung như `update`, `fix`, `done`, `test`, `commit lan 3`. Thống nhất tiếng Việt cho phần mô tả. Các ví dụ sau không phải danh sách commit bắt buộc hoặc bằng chứng đã hoàn thành.

#### Ví dụ commit của Khoa

- `analysis(eia): Khảo sát cấu trúc API và phân trang`
- `feat(nap): Xây dựng lớp NapEIA`
- `feat(config): Xây dựng lớp CauHinh`
- `feat(nap): Xây dựng lớp BoNapDuLieu`
- `feat(clean): Điều phối làm sạch sáu nguồn dữ liệu`
- `analysis(q1): Tính độ biến động Brent theo sự kiện`
- `analysis(q2-q3): Tính tương quan với GPR và OxCGRT`
- `feat(chart): Xây dựng biểu đồ H2 và H3`
- `feat(cli): Tích hợp quy trình chạy toàn bộ`
- `test(analysis): Kiểm chứng công thức volatility`

#### Ví dụ commit của Danh

- `analysis(csv): Khảo sát dữ liệu PVOIL`
- `feat(nap): Xây dựng lớp NapGiaVietNam`
- `feat(clean): Xử lý giá trị thiếu`
- `feat(clean): Chuẩn hóa kiểu dữ liệu và danh mục`
- `feat(clean): Xử lý bản ghi trùng`
- `feat(bang-gia): Xây dựng lớp BangGia`
- `analysis(q4): Tính trung bình trượt giá thành phẩm Mỹ`
- `analysis(q4): Tính tỷ số biến động giá Việt Nam so với Mỹ`
- `feat(chart): Xây dựng biểu đồ H4`
- `docs(data): Hoàn thiện từ điển dữ liệu`

#### Ví dụ commit của Đạt

- `analysis(external): Khảo sát USD/VND, GPR, OxCGRT và VIX`
- `feat(nap): Xây dựng lớp NapTyGia`
- `feat(nap): Xây dựng lớp NapGPR`
- `feat(nap): Xây dựng lớp NapOxCGRT`
- `feat(merge): Hợp nhất các bảng giá và tỷ giá`
- `feat(merge): Ghép các chỉ số bối cảnh`
- `feat(merge): Quy đổi đơn vị và gắn mã sự kiện`
- `analysis(q5): Tính tương quan giá Mỹ và Việt Nam`
- `feat(chart): Xây dựng biểu đồ H1 và H5`
- `feat(chart): Tích hợp chức năng xuất năm biểu đồ`

<a name="quy-uoc-git-03"></a>

### 3. Quy tắc đặt tên Pull Request

Cú pháp: `[GIAI ĐOẠN][MODULE] Nội dung nhiệm vụ`.

Cả ba thành viên dùng chung tiền tố giai đoạn, nhưng ghi nội dung riêng theo phần được phân công. Không cần ghi tên thành viên vì GitHub đã hiển thị người tạo PR.

| Tiền tố | Nội dung | Kế hoạch |
|---|---|---|
| `[01-LOAD]` | Thu thập và nạp dữ liệu | Tuần 1, giai đoạn 1 |
| `[02-CLEAN-MERGE]` | Làm sạch và hợp nhất | Tuần 1, giai đoạn 2 |
| `[03-ANALYSIS]` | Phân tích Q1–Q5 | Tuần 2 |
| `[04-VISUALIZATION]` | Trực quan hóa H1–H5 | Tuần 2 |
| `[05-INTEGRATION]` | Tích hợp chương trình | Tuần 2 |
| `[06-FINAL]` | Hoàn thiện tài liệu và đầu ra | Sau khi có kết quả, trước hạn nộp |

Các nhóm PR từ 03 đến 06 là cách phân loại công việc Git, không thay đổi kế hoạch hay phân công gốc. Kiểm thử thực hiện trong từng giai đoạn, không chờ đến cuối.

<a name="quy-uoc-git-03-01"></a>

#### Giai đoạn 01 — Thu thập và nạp dữ liệu

| Thành viên | Tiêu đề Pull Request mẫu |
|---|---|
| Khoa | `[01-LOAD][EIA] Thu thập và xây dựng bộ nạp dữ liệu EIA` |
| Khoa | `[01-LOAD][CORE] Xây dựng cấu hình và bộ nạp chung` |
| Danh | `[01-LOAD][VN] Khảo sát và nạp dữ liệu PVOIL` |
| Đạt | `[01-LOAD][EXTERNAL] Khảo sát và nạp USD/VND, GPR, OxCGRT, VIX` |

<a name="quy-uoc-git-03-02"></a>

#### Giai đoạn 02 — Làm sạch và hợp nhất

| Thành viên | Tiêu đề Pull Request mẫu |
|---|---|
| Khoa | `[02-CLEAN-MERGE][PIPELINE] Điều phối làm sạch và thống kê lỗi` |
| Danh | `[02-CLEAN-MERGE][CLEAN] Xây dựng các thao tác làm sạch và BangGia` |
| Đạt | `[02-CLEAN-MERGE][MERGE] Hợp nhất, quy đổi và phân loại dữ liệu` |

<a name="quy-uoc-git-03-03"></a>

#### Giai đoạn 03 — Phân tích dữ liệu

| Thành viên | Tiêu đề Pull Request mẫu |
|---|---|
| Khoa | `[03-ANALYSIS][Q1-Q3] Phân tích biến động Brent và chỉ số bối cảnh` |
| Danh | `[03-ANALYSIS][Q4] Phân tích tỷ số biến động giá Việt Nam so với Mỹ` |
| Đạt | `[03-ANALYSIS][Q5] Phân tích tương quan giá và thống kê mô tả` |

<a name="quy-uoc-git-03-04"></a>

#### Giai đoạn 04 — Trực quan hóa

| Thành viên | Tiêu đề Pull Request mẫu |
|---|---|
| Khoa | `[04-VISUALIZATION][H2-H3] Biểu đồ biến động Brent và tương quan bối cảnh` |
| Danh | `[04-VISUALIZATION][H4] Biểu đồ tỷ số biến động giá Việt Nam so với Mỹ` |
| Đạt | `[04-VISUALIZATION][H1-H5] Biểu đồ H1, H5 và tích hợp bộ vẽ chung` |

<a name="quy-uoc-git-03-05"></a>

#### Giai đoạn 05 — Tích hợp chương trình

| Thành viên | Tiêu đề Pull Request mẫu |
|---|---|
| Khoa | `[05-INTEGRATION][CLI] Tích hợp pipeline và xuất kết quả tổng hợp` |
| Danh | `[05-INTEGRATION][QUALITY] Kiểm thử các phần làm sạch, BangGia và Q4` |
| Đạt | `[05-INTEGRATION][OUTPUT] Tích hợp hàm tổng hợp và xuất biểu đồ` |

<a name="quy-uoc-git-03-06"></a>

#### Giai đoạn 06 — Hoàn thiện đồ án

- `[06-FINAL][README] Hoàn thiện hướng dẫn chạy và kết quả phân tích`
- `[06-FINAL][DATA-DOCS] Hoàn thiện từ điển dữ liệu`
- `[06-FINAL][REPORT] Hoàn thiện báo cáo đồ án`
- `[06-FINAL][SLIDE] Hoàn thiện slide bảo vệ`
- `[06-FINAL][TEST] Kiểm tra tính tái lập của chương trình`
- `[06-FINAL][CONTRIBUTION] Cập nhật bảng phân công và số commit`

Nhiệm vụ viết báo cáo và slide được phân công riêng sau khi có kết quả thực tế, như kế hoạch gốc. Tên PR là ví dụ, chỉ sử dụng khi thực hiện nhiệm vụ tương ứng.

<a name="quy-uoc-git-04"></a>

### 4. Nguyên tắc tạo Pull Request

- Một PR tương ứng với một nhiệm vụ độc lập hoặc nhóm thay đổi có liên quan; có thể chứa nhiều commit và nhiều lần push.
- Commit mới push lên nhánh nguồn của PR đang mở sẽ tự động xuất hiện trong PR đó. Không cần tạo PR mới sau mỗi lần push.
- Không gom các nhiệm vụ không liên quan vào một PR. Nếu dùng cùng nhánh cá nhân, hoàn thành và merge PR hiện tại trước khi chuyển sang nhiệm vụ khác.
- GitHub tự ghi nhận người tạo PR, tác giả commit và thời gian thực hiện; không cần ghi tên thành viên trong tiêu đề.

**Mẫu mô tả Pull Request:**

```markdown
## Mục tiêu
Mô tả ngắn gọn nhiệm vụ.

## Công việc đã thực hiện
Liệt kê chức năng, phương thức hoặc lớp đã xây dựng.

## File thay đổi
Liệt kê các file liên quan.

## Kết quả và kiểm thử
Ghi kết quả chạy thực tế và các ca kiểm thử đã thực hiện.

## Vấn đề còn tồn tại
Ghi nội dung chưa hoàn thành hoặc cần hỗ trợ (nếu có).
```

<a name="quy-uoc-git-05"></a>

### 5. Quy trình làm việc

Cập nhật từ `main` → Làm việc trên nhánh cá nhân → Kiểm tra code → Commit → Push → Pull Request → Review → Approve → Merge vào `main`.

- Sử dụng **Create a merge commit** để bảo toàn lịch sử commit gốc và tác giả. Không sử dụng Squash and merge hoặc tự ý viết lại lịch sử đã chia sẻ.
- Sau khi merge, cập nhật nhánh cá nhân từ `main` trước khi bắt đầu nhiệm vụ tiếp theo.
- Cả ba thành viên cùng chỉnh sửa một số file như `nap.py`, `lam_sach.py`, `phan_tich.py`, `bieu_do.py` và notebook. Chỉ chỉnh sửa phần được phân công; trao đổi trước khi sửa phần dùng chung và tránh ghi đè công việc của người khác.

<a name="quy-uoc-git-06"></a>

### 6. Kiểm tra trước khi Commit

- Kiểm tra `git status`, `git diff` và `git diff --staged`.
- Chỉ đưa vào commit những thay đổi liên quan đến nhiệm vụ.
- Không commit API Key, `.env` hoặc đường dẫn tuyệt đối trên máy cá nhân.
- Không commit `data/`, `ket_qua/`, `.venv/`, `__pycache__/`; đảm bảo `.gitignore` loại các thư mục/tệp này.
- Đối với Jupyter Notebook, xóa output không cần thiết để lịch sử thay đổi dễ đọc; giữ nguyên mã nguồn và nội dung khảo sát cần thiết.
- Kiểm tra code, chạy các ca kiểm thử liên quan và ghi nhận kết quả thực tế.
- Cấu hình tên và email Git đúng với danh tính và email liên kết tài khoản GitHub của mỗi thành viên.
- Đảm bảo dung lượng kho GitHub dưới 50 MB.

<a name="quy-uoc-git-07"></a>

### 7. Minh chứng đóng góp và lịch sử làm việc

Sử dụng lịch sử GitHub chung của cả nhóm:

- **Pull Requests:** Lịch sử nhiệm vụ và xét duyệt; dùng bộ lọc `is:pr is:merged` để xem PR đã merge.
- **Commits trên main:** Lịch sử phát triển chung và tác giả từng commit.
- **Contributors:** Thống kê đóng góp bổ trợ, nếu tính năng khả dụng.

Đối chiếu số commit thực tế trước khi cập nhật bảng phân công. Có thể kiểm tra số commit không phải merge commit trên nhánh chính bằng `git shortlog -sne --no-merges origin/main` sau khi `git fetch origin`; đây là cách kiểm tra commit công việc, không thay thế việc đối chiếu tác giả và yêu cầu thống kê của giảng viên. Không dùng merge commit để bù cho số commit công việc còn thiếu.

Bản `PHAN_CONG.md` nộp chính thức chứa đúng một bảng bốn cột: MSSV, họ tên, các mô-đun và lớp phụ trách, số commit. Số liệu phải khớp lịch sử Git. Mỗi thành viên chịu trách nhiệm giải thích toàn bộ mã nguồn mình đứng tên.

**Phân biệt yêu cầu và quy ước:** Mục 5.8 quy định số commit, tiến độ bốn tuần, thông điệp rõ nghĩa, làm việc trên nhánh, kho riêng tư và bảng phân công. Cú pháp commit, tiền tố PR, cách review, phương thức merge và các ví dụ trong phần này là quy ước nội bộ nhằm đáp ứng các yêu cầu đó.
