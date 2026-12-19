# PHÂN CÔNG ĐỒ ÁN — NHÓM 09

**Đề tài:** Phân tích biến động giá dầu thô và giá xăng dầu thành phẩm (2018–2026)  
**Thời gian:** 2 tuần triển khai kỹ thuật (01/12/2026–16/12/2026)  
**Phạm vi nghiên cứu:** 22/08/2018–10/12/2026 (bao gồm hai đầu mốc).  
**Thành viên:** Khoa (`dev-Khoa`), Danh (`dev-Danh`), Đạt (`dev-Dat`).  
**Trạng thái:** **Phiên bản cuối đã thống nhất** — khi cả ba đẩy đủ phần mình: pipeline chạy hết (`[xong] tat-ca`, khoảng 9 giây), `pytest -q` qua hết, README đúng 8 mục.

Cả ba cùng tham gia từng giai đoạn; mỗi đầu việc có một người triển khai chính và **người đó chịu trách nhiệm giải thích phần mã mình đứng tên khi vấn đáp**. Sáu hàm công khai giữ đúng chữ ký của đề; đường dẫn, mapping, ngưỡng, phạm vi và cửa sổ sự kiện lấy từ `cau_hinh.yaml`.

**Câu hỏi đã chốt:** câu hỏi chính ba vế và năm câu hỏi nhỏ Q1–Q5 (bảng đầy đủ ở README, mục *Cau hoi phan tich*).

| Câu | Nội dung cuối cùng | Bảng / hình | Người làm |
|---|---|---|---|
| Q1 | Độ biến động Brent theo sự kiện / đối chứng; kèm GPR, VIX, Stringency trung bình theo sự kiện | b2, H2 | Khoa |
| Q2 | Pearson độ biến động tháng với GPR, VIX; tính lại khi bỏ 03–04/2020 | b5, H3 | Khoa |
| Q3 | Như Q2 với OxCGRT quốc tế (2020–2022) | b5, H3 | Khoa |
| Q4 | Tỷ số tăng/giảm VN / Mỹ theo sự kiện, `gap_pp`, hướng chính của Brent | b3, H4 | Danh |
| Q5 | Pearson %VN – %Mỹ cùng tháng và trễ 1 tháng; mức phản ứng của VN và Mỹ với GPR, VIX, Stringency | b4, b6, H5 | Đạt |

- **Tuần 1:** Thu thập → Nạp → Làm sạch → Hợp nhất → Xuất dữ liệu sạch.
- **Tuần 2:** Phân tích Q1–Q5 → Biểu đồ → Tích hợp chương trình → Hoàn thiện đầu ra.

> **Tài liệu nội bộ** · Ghi nhận phân công, checklist đã hoàn thành và quy ước Git. Bản `PHAN_CONG.md` nộp giảng viên chỉ chứa một bảng bốn cột.

## Mục lục

- [01. Tuần 1 — Xử lý dữ liệu](#tuan-1)
  - [Giai đoạn 1 — Thu thập và nạp dữ liệu](#tuan-1-01)
  - [Giai đoạn 2 — Làm sạch và hợp nhất](#tuan-1-02)
  - [Đầu ra tuần 1](#tuan-1-03)
- [02. Tuần 2 — Phân tích và tích hợp](#tuan-2)
  - [1. Khoa — Q1–Q3, biểu đồ H2–H3 và CLI](#tuan-2-01)
  - [2. Danh — Q4, giá Việt Nam và H4](#tuan-2-02)
  - [3. Đạt — Q5, thống kê, tổng hợp, H1 và H5](#tuan-2-03)
  - [4. Hoàn thiện cuối và đầu ra tuần 2](#tuan-2-04)
- [03. Bảng phân công chính thức](#bang-phan-cong)
- [04. Chuẩn bị vấn đáp](#van-dap)
- [05. Quy ước Commit và Pull Request – Nhóm 09](#quy-uoc-git)
  - [1. Nguyên tắc chung](#quy-uoc-git-01)
  - [2. Quy tắc đặt tên Commit](#quy-uoc-git-02)
  - [3. Quy tắc đặt tên Pull Request](#quy-uoc-git-03)
  - [4. Nguyên tắc tạo Pull Request](#quy-uoc-git-04)
  - [5. Quy trình làm việc](#quy-uoc-git-05)
  - [6. Kiểm tra trước khi Commit](#quy-uoc-git-06)
  - [7. Minh chứng đóng góp và lịch sử làm việc](#quy-uoc-git-07)

---

<a name="tuan-1"></a>

## 01. Tuần 1 — Xử lý dữ liệu

<a name="tuan-1-01"></a>

### Giai đoạn 1 — Thu thập và nạp dữ liệu

<a name="tuan-1-01-01"></a>

#### Khoa — EIA, cấu hình và bộ nạp chung

- [x] Notebook `1.0-khao-sat-ban-dau`: gọi EIA API phân trang (7 trang, 6.302 dòng) cho Brent, xăng và diesel New York từ 01/08/2018; lưu JSON gốc vào `data/raw/eia/`, không lưu API key vào repo.
- [x] `NapEIA`: `_doc_trang()`, `doc()` — đọc từng JSON, đổi tên cột theo YAML, nối các trang.
- [x] `CauHinh`: `tu_tep()`, `kiem_tra()`, `__getitem__()`, `seed` — kiểm tra khóa, kiểu, ngưỡng, đường dẫn tương đối, hệ số quy đổi, tuổi tỷ giá, cửa sổ sự kiện không chồng lấn.
- [x] `lop_co_so.py`: ba lớp ngoại lệ và `NguonDuLieu` (`doc()`, `kiem_tra_file()`, `kiem_tra_cot()`, `__repr__()`).
- [x] `BoNapDuLieu`: `tu_cau_hinh()`, `doc_tat_ca()` — tạo sáu bộ nạp, gọi `doc()` đa hình, chặn nguồn rỗng, nối bảng thô.
- [x] Hàm công khai `nap_du_lieu()`; CLI `_luu_csv()`, `chay_nap()` — lưu bảng thô vào interim, không ghi raw/external.
- [x] Test: `test_nap_du_lieu_hop_le()`; fixture JSON EIA.

<a name="tuan-1-01-02"></a>

#### Danh — Giá Việt Nam

- [x] Notebook: thu thập bảng giá lịch sử PVOIL (319 ngày) bằng Playwright, lưu `data/raw/raw_pvoil_oilprice.csv`; khảo sát cột giá, định dạng ngày, NA và tần suất điều chỉnh.
- [x] `NapGiaVietNam`: `doc()`, `_chuyen_dang_doc()` — chọn ngày + 2 cột giá (E5 RON92, diesel 0.05S), `melt` thành bảng dọc 638 dòng.
- [x] YAML: mapping, định dạng và `khu_vuc = viet_nam` của PVOIL.
- [x] Fixture CSV nhỏ; test `test_nap_du_lieu_thieu_cot()`.

<a name="tuan-1-01-03"></a>

#### Đạt — Bốn bảng tra cứu

- [x] Notebook: tải và khảo sát USD/VND CSV, GPR XLS, OxCGRT CSV và FRED VIX CSV; xác định khóa, ngày, sheet và cột cần đọc.
- [x] `NapTyGia.doc()` — đọc CSV USD/VND theo dấu phân cách trong YAML, giữ số dạng chuỗi gốc (`"26,087.5"`).
- [x] `NapGPR.doc()` — đọc `DAY`, `GPRD` từ Excel bằng `python-calamine`.
- [x] `NapOxCGRT.doc()` — lọc `NAT_TOTAL`, giữ ngày, mã quốc gia và Stringency.
- [x] `NapFRED.doc()` — đọc VIXCLS (VIX), giữ token thiếu `.` gốc; test `test_nap_du_lieu_vix_giu_token_thieu()`.
- [x] YAML và fixture CSV/XLS nhỏ; test `test_nap_du_lieu_thieu_tep()`.

**Đầu ra giai đoạn 1:** `data/interim/bang_tho.csv` — 236.985 dòng, 7 cột `nguon, tep, ngay, chuoi, gia_tri, don_vi, khu_vuc`.

<a name="tuan-1-02"></a>

### Giai đoạn 2 — Làm sạch và hợp nhất

<a name="tuan-1-02-01"></a>

#### Khoa — Điều phối làm sạch và thống kê lỗi

- [x] `LamSachDuLieu.tach_nguon()` — kiểm tra bảng thô (rỗng, thiếu cột, mã nguồn lạ) và chia thành sáu nguồn.
- [x] `LamSachDuLieu.lam_sach_tung_nguon()` — chạy 4 bước làm sạch cho một nguồn, ghi audit từng bước.
- [x] `LamSachDuLieu.bao_cao_lam_sach()` — làm sạch 6 nguồn, gọi bộ ghép, trả bảng sạch + 4 số đếm + audit.
- [x] `LamSachDuLieu.lam_sach()`, `thong_ke_lam_sach()` — dùng chung logic, không sửa input, đúng bốn khóa.
- [x] Hàm công khai `lam_sach()`, `thong_ke_lam_sach()`; CLI `chay_lam_sach()` — lưu ba bảng sạch và audit `a1`.
- [x] Tests: `test_lam_sach_hop_le()`, `test_lam_sach_bang_rong()`, `test_lam_sach_thieu_cot()`, `test_thong_ke_lam_sach_tinh_tay()` (kiểm thử bất biến).

<a name="tuan-1-02-02"></a>

#### Danh — Các thao tác làm sạch và bảng giá

- [x] `LamSachDuLieu.xu_ly_thieu()` — đếm ô thiếu gốc theo token YAML (302 ô VIX), loại dòng thiếu, giữ marker EIA, chặn cột toàn thiếu.
- [x] `LamSachDuLieu.chuyen_kieu()` — ép ngày theo định dạng nguồn, bỏ dấu phân cách rồi ép số `float64` (2.338 ô tỷ giá).
- [x] `LamSachDuLieu.chuan_hoa()` — đổi mã chuỗi, đơn vị, vùng về mã chuẩn (13.880 ô), ghi log "N nhãn gốc → M mã chuẩn".
- [x] `LamSachDuLieu.bo_trung()` — loại bản sao theo khóa nghiệp vụ, báo lỗi khóa mâu thuẫn (0 dòng trùng).
- [x] `BangGia`: `kiem_tra()`, `__len__()`, `lay_tat_ca()`, `lay_gia_dau_tho()`, `lay_gia_thanh_pham()`, `lay_gia_my()`, `lay_gia_viet_nam()`, `lay_trong_pham_vi()`.
- [x] Test: `test_lam_sach_cot_toan_thieu()` (ca biên 3).

<a name="tuan-1-02-03"></a>

#### Đạt — Hợp nhất, quy đổi và phân loại

- [x] `GhepDuLieu.noi_bang_gia()` — `concat` EIA và PVOIL (6.940 dòng).
- [x] `GhepDuLieu.tong_hop_oxcgrt()` — bảng tra cứu 3.288 dòng, khóa `(ngay, thi_truong)`: trung bình quốc tế cho Brent, USA cho Mỹ, VNM cho VN.
- [x] `GhepDuLieu.ghep_ty_gia()` — `merge_asof` backward, giới hạn tuổi tỷ giá 120 ngày từ YAML.
- [x] `GhepDuLieu.ghep_boi_canh()` — `merge` trái GPR, OxCGRT, VIX với `validate="many_to_one"`, giữ nguyên số dòng.
- [x] `GhepDuLieu.quy_doi()`, `phan_loai()`, `gan_su_kien()`, `ghep_tat_ca()` — VND/lít, thị trường, sự kiện, đúng 22 cột `schema.sach`.
- [x] `GhepDuLieu.ghep_boi_canh()` thêm `gpr_thang`, `vix_thang`, `stringency_thang`: trung bình cả tháng trên mọi ngày của nguồn, dùng cho Q5 (giá VN chỉ có 2–3 ngày mỗi tháng).
- [x] Tests: `test_lam_sach_merge_khong_nhan_dong()`, `test_lam_sach_khong_dung_ty_gia_tuong_lai()`, `test_thong_ke_lam_sach_vix_thieu_giu_nan()`.

<a name="tuan-1-03"></a>

### Đầu ra tuần 1

```text
data/interim/bang_tho.csv              236.985 dòng
data/processed/
├── gia_xang_dau.csv                   6.940 dòng
├── gia_dau_tho.csv                    2.116 dòng
└── gia_thanh_pham.csv                 4.824 dòng
ket_qua/bang/a1_cac_buoc_lam_sach.csv
```

Thống kê làm sạch: thiếu 302, trùng 0, sai kiểu 2.338, chuẩn hóa danh mục 13.880. Số dòng không khớp khi ghép (để NaN, không tính vào khuyết tật gốc): GPR 19, VIX 92, OxCGRT 4.518, tỷ giá 0.

---

<a name="tuan-2"></a>

## 02. Tuần 2 — Phân tích và tích hợp

<a name="tuan-2-01"></a>

### 1. Khoa — Q1–Q3, biểu đồ H2–H3 và CLI

#### `phan_tich.py` — `PhanTichGia`

- [x] `tinh_loi_suat_log()` — lợi suất log Brent trên chuỗi đầy đủ trước khi chia sự kiện; giá không hợp lệ không nối qua.
- [x] `tinh_do_bien_dong()`, `bien_dong_theo_su_kien()` — độ lệch chuẩn mẫu × √252 × 100, tỷ số với đối chứng, GPR/VIX/Stringency trung bình theo sự kiện (b2).
- [x] `do_bien_dong_theo_thang()`, `tuong_quan_boi_canh()` — Pearson với GPR, VIX, OxCGRT; tính lại khi bỏ các tháng trong `thang_kiem_tra_do_vung` (03–04/2020) của YAML (b5).
- [x] `_pearson()` — hàm Pearson dùng chung cho Q2, Q3, Q5 (đủ mẫu / chuỗi hằng / ok).

#### Biểu đồ và tích hợp

- [x] `VeBieuDo.ve_bien_dong_brent()` (H2), `ve_tuong_quan_boi_canh()` (H3).
- [x] `chay.py`: `_tao_phan_tich()`, `chay_phan_tich()` — đọc bảng sạch, xuất b1–b6.
- [x] `chay.py`: `_chay_giai_doan()`, `chay_tat_ca()`, `main()` — argparse, logging vào tệp, `[xong]`, mã thoát, `[loi]` một dòng, `tom_tat.json` 13 khóa.
- [x] `requirements.txt` ghim theo `pip freeze` của `.venv`.
- [x] Tests: `test_bien_dong_theo_su_kien_ty_so()`, `test_tuong_quan_boi_canh_bo_covid()`.

<a name="tuan-2-02"></a>

### 2. Danh — Q4, giá Việt Nam và H4

#### `phan_tich.py` — `PhanTichGia`

- [x] `tinh_phan_tram()` (staticmethod) — % so với mốc, báo lỗi khi mốc ≤ 0 hoặc NaN.
- [x] `trung_binh_truot()` — trung bình 7 phiên riêng từng chuỗi Mỹ; giá VN giữ nguyên.
- [x] `tinh_cuc_tri()`, `_cuc_tri_mot_chuoi()` — mốc trước sự kiện (Mỹ ≤ 7 ngày, VN ≤ 30 ngày), mức tăng/giảm lớn nhất, ngày cực trị, số quan sát.
- [x] `xac_dinh_huong_chinh()` — hướng chính của Brent trong từng sự kiện.
- [x] `tinh_ty_so_bien_dong()` — lấy giá Mỹ và VN qua `lay_gia_my()`, `lay_gia_viet_nam()`; ghép theo `(su_kien, nhom_nhien_lieu, huong)`, tỷ số VN/Mỹ, ngưỡng 2%, `gap_pp`, `la_huong_chinh` (b3).

#### Biểu đồ và tài liệu dữ liệu

- [x] `VeBieuDo.ve_ty_so_bien_dong()` — H4, lưới 2 × 2, ★ hướng chính, ghi tỷ số hoặc chênh lệch.
- [x] `tai_lieu/tu_dien_du_lieu.md` — từ điển cột bảng thô, bảng sạch, bảng kết quả.
- [x] Tests: `test_tinh_cuc_tri_tinh_tay()`, `test_tinh_ty_so_bien_dong_mau_so_bang_0()`, `test_ve_ty_so_bien_dong_tao_png()`.

<a name="tuan-2-03"></a>

### 3. Đạt — Q5, thống kê, tổng hợp, H1 và H5

#### `phan_tich.py` — `PhanTichGia`

- [x] `thong_ke_mo_ta(theo)` — count, mean, median, min, max, std của giá VND/lít theo cột nhóm (b1).
- [x] `gia_trung_binh_thang()` — giá Mỹ trung bình phiên; giá VN kéo ra theo ngày rồi lấy trung bình tháng; bỏ tháng biên không trọn.
- [x] `thay_doi_gia_theo_thang()` — `pct_change(fill_method=None) × 100`, không nối qua tháng khuyết.
- [x] `tuong_quan_gia()` — Pearson cùng tháng và trễ 1 tháng (b4).
- [x] `tuong_quan_bat_on()` — Pearson của \|%Mỹ\|, \|%VN\| với GPR, VIX, Stringency của chính nước đó; biến động trung bình (b6).
- [x] `tra_loi_cau_hoi()` — gom 36 chỉ tiêu Q1–Q5 thành dict số/chuỗi/None; Q4 chỉ lấy dòng hướng chính.
- [x] Hàm công khai `tong_hop()`, `tra_loi_cau_hoi()`.

#### Biểu đồ và tích hợp

- [x] `VeBieuDo.ve_dien_bien_gia()` (H1), `ve_tuong_quan_gia()` (H5 heatmap từ b6, kèm r của b4).
- [x] `VeBieuDo.ve_tat_ca()`; hàm công khai `ve_bieu_do()`; CLI `chay_bieu_do()`.
- [x] Tests: `test_tong_hop_hop_le()`, `test_tong_hop_thieu_cot()`, `test_tuong_quan_gia_tinh_tay()`, `test_tra_loi_cau_hoi_hop_le()`, `test_tra_loi_cau_hoi_bang_rong()`, `test_ve_bieu_do_tao_png()`, `test_ve_bieu_do_du_lieu_rong()`.

<a name="tuan-2-04"></a>

### 4. Hoàn thiện cuối và đầu ra tuần 2

Sau khi rà soát (16/12/2026), nhóm thống nhất bốn nhóm chỉnh sửa dưới đây; mỗi thành viên tự commit phần mình đứng tên lên `main`:

| Nhóm | Nội dung | Ghi chú |
|---|---|---|
| P1 — Sửa lỗi tích hợp | Sửa các lỗi làm `tat-ca` dừng giữa chừng: chữ ký `thong_ke_mo_ta(theo)`, tên `thay_doi_gia_theo_thang`, wrapper truyền cấu hình cho `BangGia`, `tra_loi_cau_hoi` dùng `so_lan`; vẽ lại H1, thêm H2, H3, `chay_bieu_do`; `nguon_du_lieu` đúng dạng; log khuyết tật; README bảng khuyết tật | Pipeline từ lỗi → `[xong] tat-ca` |
| A — Bỏ kiểm tra không bao giờ xảy ra | Kiểm tra số dòng sau `concat`, chọn lại cột, ép kiểu lặp lại | Output giống từng byte |
| B — Gộp kiểm tra trùng | Kiểm tra rỗng chỉ ở `doc_tat_ca`; kiểm tra cấu hình chuyển về `CauHinh.kiem_tra`; H4, H5 dùng chung `_luu_hinh` | Output giống từng byte |
| C — Rút gọn logic | `_pearson` dùng chung, `tuong_quan_bat_on` gọn còn một `groupby`, `NapEIA` đọc tên cột từ YAML | Output giống từng byte |

Kèm theo: rút gọn bộ test trọng tâm (`tests/bang_gia_mau.py` dùng chung); viết lại các notebook khảo sát (nháp từng bước + nhận xét ngắn cho mỗi output); viết lại README theo kết quả thật. **Mỗi thành viên rà lại phần mã mình đứng tên** (xem mục 04).

```text
ket_qua/
├── bang/       # a1, b1–b6
├── hinh/       # h1–h5 (150 dpi)
├── tom_tat.json  # 13 khóa, 36 chỉ tiêu
└── nhat_ky.log
```

**Còn lại trước khi nộp:** điền MSSV, họ tên đầy đủ của Danh và Đạt vào `PHAN_CONG.md` và `thanh_vien` trong `cau_hinh.yaml`; cập nhật số commit cuối; hoàn thiện `tai_lieu/BAO_CAO.pdf` và `tai_lieu/SLIDE.pdf` (phân công riêng) với cùng số liệu như `tom_tat.json`.

---

<a name="bang-phan-cong"></a>

## 03. Bảng phân công chính thức

| MSSV | Họ tên | Mô-đun và lớp phụ trách | Số commit |
|---|---|---|---:|
| 24280078 | Phạm Minh Khoa | `cau_hinh.py`: `CauHinh`; `lop_co_so.py`: `NguonDuLieu` và ba lớp ngoại lệ; `nap.py`: `NapEIA`, `BoNapDuLieu`, `nap_du_lieu`; `lam_sach.py`: điều phối `LamSachDuLieu` (`tach_nguon`, `lam_sach_tung_nguon`, `bao_cao_lam_sach`, `lam_sach`, `thong_ke_lam_sach`); `phan_tich.py`: Q1–Q3, `_pearson`; `bieu_do.py`: H2, H3; `chay.py`; `requirements.txt`; test các phần phụ trách. | 34 |
| | Danh | `nap.py`: `NapGiaVietNam`; `lam_sach.py`: `xu_ly_thieu`, `chuyen_kieu`, `chuan_hoa`, `bo_trung`; `phan_tich.py`: `BangGia`, Q4; `bieu_do.py`: H4; `tai_lieu/tu_dien_du_lieu.md`; test các phần phụ trách; `README.md`. | 39 |
| | Đạt | `nap.py`: `NapTyGia`, `NapGPR`, `NapOxCGRT`, `NapFRED` (VIX); `lam_sach.py`: `GhepDuLieu`; `phan_tich.py`: `thong_ke_mo_ta`, Q5, `tra_loi_cau_hoi`, `tong_hop`; `bieu_do.py`: H1, H5, `ve_tat_ca`, `ve_bieu_do`; CLI `chay_bieu_do`; test các phần phụ trách. | 14 |

> Số commit đếm bằng `git shortlog -sne --no-merges origin/main` ngày 16/12/2026, chưa gồm các commit hoàn thiện cuối. Tài khoản `TADAAA` dùng cùng email với `khoamvp` nên được tính cho Khoa (29 + 5); nếu `TADAAA` thực ra là máy của thành viên khác thì cả nhóm thống nhất lại và thêm tệp `.mailmap`. Trước khi nộp: `git fetch origin`, đếm lại, chép số cuối sang `PHAN_CONG.md`.

---

<a name="van-dap"></a>

## 04. Chuẩn bị vấn đáp

Đề bài: không giải thích được phần mã mình đứng tên thì phần đó không được tính. Mỗi người tự trả lời được các câu sau, chỉ vào đúng dòng mã:

| Thành viên | Câu hỏi cần trả lời được | Chỗ xem |
|---|---|---|
| Khoa | Vì sao `NguonDuLieu` là lớp trừu tượng và `BoNapDuLieu` không cần `if isinstance`? `CauHinh.kiem_tra()` chặn những gì? Vì sao tính lợi suất trước khi chia sự kiện? Vì sao r của GPR tăng từ 0,12 lên 0,51 khi bỏ 03–04/2020? `chay.py` xử lý lỗi thế nào để không lộ traceback? | `lop_co_so.py`, `cau_hinh.py`, `PhanTichGia.bien_dong_theo_su_kien`, `tuong_quan_boi_canh`, `chay.main` |
| Danh | `melt` đổi 319 dòng thành 638 dòng thế nào? Thế nào là "sai kiểu" (2.338 ô) và vì sao không đếm trùng với ô thiếu? 13.880 ô danh mục gồm những gì? Vì sao giá Mỹ làm mượt 7 phiên còn giá VN thì không? Vì sao Mỹ < 2% thì không chia? | `NapGiaVietNam`, `LamSachDuLieu.chuyen_kieu`, `chuan_hoa`, `PhanTichGia.tinh_ty_so_bien_dong` |
| Đạt | Khóa ghép của từng phép `merge` là gì, sau ghép bao nhiêu dòng, vì sao không đổi? Vì sao tỷ giá dùng `merge_asof` backward? Vì sao phải tổng hợp OxCGRT trước khi ghép? Vì sao giá VN phải kéo ra theo ngày trước khi lấy trung bình tháng? Vì sao `NapFRED` giữ nguyên ô `.` của VIX khi nạp? | `NapFRED`, `GhepDuLieu.ghep_ty_gia`, `ghep_boi_canh`, `tong_hop_oxcgrt`, `PhanTichGia.gia_trung_binh_thang` |

Mỗi người chạy được tại chỗ: `python chay.py --giai-doan tat-ca` và `pytest -q`, và sửa được một ngưỡng trong `cau_hinh.yaml` (vd `min_muc_my_pct`, `thang_kiem_tra_do_vung`) rồi chạy lại để thấy kết quả đổi.

---

<a name="quy-uoc-git"></a>

## 05. Quy ước Commit và Pull Request – Nhóm 09

<a name="quy-uoc-git-01"></a>

### 1. Nguyên tắc chung

- Mỗi thành viên có tối thiểu 10 commit, phân bố đều trong thời gian làm đồ án.
- Commit phản ánh công việc thực tế; không tạo commit hình thức, không sửa thời gian commit để đủ số lượng.
- Khoa làm việc trên `dev-Khoa`, Danh trên `dev-Danh`, Đạt trên `dev-Dat`. Không push trực tiếp vào `main`; hợp nhất qua Pull Request sau khi kiểm tra.
- Kho GitHub ở chế độ Private, chia sẻ quyền đọc cho giảng viên; không thay đổi kho sau hạn nộp.

<a name="quy-uoc-git-02"></a>

### 2. Quy tắc đặt tên Commit

Cú pháp: `type(scope): Nội dung công việc đã thực hiện`.

| Type | Ý nghĩa |
|---|---|
| `feat` | Thêm chức năng |
| `fix` | Sửa lỗi |
| `refactor` | Cải thiện cấu trúc mã nguồn, không đổi kết quả |
| `analysis` | Khảo sát và phân tích dữ liệu |
| `data` | Xử lý và chuẩn hóa dữ liệu |
| `test` | Bổ sung kiểm thử |
| `docs` | Cập nhật tài liệu |
| `chore` | Cập nhật cấu hình và môi trường |

Mỗi commit tập trung vào một thay đổi có ý nghĩa, mô tả cụ thể việc đã làm. Không đặt tên chung chung như `update`, `fix`, `done`, `commit lan 3`. Thống nhất tiếng Việt cho phần mô tả. Ví dụ đúng quy ước trong lịch sử của nhóm:

- `feat(q4): Hoàn thiện Q4, biểu đồ H4 và cập nhật câu hỏi phân tích`
- `test(analysis): Kiểm chứng công thức volatility và tương quan Pearson`
- `analysis(notebook): Hoàn thiện khảo sát thu thập và nạp dữ liệu`
- `test(merge): them kiem thu ghep khong nhan dong va ghep ty gia khong dung tuong lai`

<a name="quy-uoc-git-03"></a>

### 3. Quy tắc đặt tên Pull Request

Cú pháp: `[GIAI ĐOẠN][MODULE] Nội dung nhiệm vụ`.

| Tiền tố | Nội dung | Ví dụ |
|---|---|---|
| `[01-LOAD]` | Thu thập và nạp dữ liệu | `[01-LOAD][VN] Khảo sát và nạp dữ liệu PVOIL` |
| `[02-CLEAN-MERGE]` | Làm sạch và hợp nhất | `[02-CLEAN-MERGE][MERGE] Hợp nhất, quy đổi và phân loại dữ liệu` |
| `[03-ANALYSIS]` | Phân tích Q1–Q5 | `[03-ANALYSIS][Q1-Q3] Phân tích biến động Brent và chỉ số bối cảnh` |
| `[04-VISUALIZATION]` | Trực quan hóa H1–H5 | `[04-VISUALIZATION][H1-H5] Biểu đồ H1, H5 và tích hợp bộ vẽ chung` |
| `[05-INTEGRATION]` | Tích hợp chương trình | `[05-INTEGRATION][CLI] Tích hợp pipeline và xuất kết quả tổng hợp` |
| `[06-FINAL]` | Hoàn thiện tài liệu và đầu ra | `[06-FINAL][README] Hoàn thiện hướng dẫn chạy và kết quả phân tích` |

<a name="quy-uoc-git-04"></a>

### 4. Nguyên tắc tạo Pull Request

- Một PR tương ứng với một nhiệm vụ hoặc nhóm thay đổi liên quan; có thể chứa nhiều commit.
- Commit mới push lên nhánh nguồn của PR đang mở sẽ tự xuất hiện trong PR đó; không cần tạo PR mới sau mỗi lần push.
- Không gom các nhiệm vụ không liên quan vào một PR.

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

Cập nhật từ `main` → Làm việc trên nhánh cá nhân → Kiểm tra code → Commit → Push → Pull Request → Review → Merge vào `main`.

- Dùng **Create a merge commit** để giữ lịch sử commit gốc và tác giả; không Squash and merge, không viết lại lịch sử đã chia sẻ, không force push.
- Sau khi merge, cập nhật nhánh cá nhân từ `main` trước khi làm nhiệm vụ tiếp theo.
- Nhiều người cùng sửa `nap.py`, `lam_sach.py`, `phan_tich.py`, `bieu_do.py`: chỉ sửa phần được phân công, trao đổi trước khi sửa phần dùng chung.

<a name="quy-uoc-git-06"></a>

### 6. Kiểm tra trước khi Commit

- Kiểm tra `git status`, `git diff` và `git diff --staged`; chỉ đưa vào commit thay đổi liên quan đến nhiệm vụ.
- Chạy `pytest -q` (phải qua hết) và `python chay.py --giai-doan tat-ca` (phải `[xong] tat-ca`).
- Không commit API key, `.env` hoặc đường dẫn tuyệt đối trên máy cá nhân.
- Không commit `data/`, `ket_qua/`, `.venv/`, `__pycache__/` (đã có trong `.gitignore`).
- Cấu hình tên và email Git đúng với tài khoản GitHub của mỗi thành viên.
- Đảm bảo dung lượng kho GitHub dưới 50 MB.

<a name="quy-uoc-git-07"></a>

### 7. Minh chứng đóng góp và lịch sử làm việc

- **Pull Requests:** dùng bộ lọc `is:pr is:merged` để xem PR đã merge.
- **Commits trên `main`:** lịch sử phát triển chung và tác giả từng commit.
- **Đếm commit công việc:** `git fetch origin` rồi `git shortlog -sne --no-merges origin/main`. Không dùng merge commit để bù số commit còn thiếu.

Bản `PHAN_CONG.md` nộp chính thức chứa đúng một bảng bốn cột: MSSV, họ tên, các mô-đun và lớp phụ trách, số commit; số liệu khớp lịch sử Git. Mỗi thành viên chịu trách nhiệm giải thích toàn bộ mã nguồn mình đứng tên.
