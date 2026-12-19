# Từ điển dữ liệu

Số liệu trong tài liệu này lấy từ lần chạy `python chay.py --giai-doan tat-ca` trên dữ liệu
trong `data/raw` và `data/external` (giá tới ngày 10/12/2026).

## Nguồn dữ liệu

| Mã nguồn | Tệp | Nội dung | Đơn vị gốc |
|---|---|---|---|
| `eia` | `data/raw/eia/page_*.json` | Giá giao ngay Brent, xăng và diesel New York Harbor (EIA API v2) | `$/BBL`, `$/GAL` |
| `pvoil` | `data/raw/raw_pvoil_oilprice.csv` | Giá bán lẻ xăng E5 RON 92 và dầu diesel 0,05S tại Việt Nam | `VND/lit` |
| `treasury` | `data/raw/usd_vnd.csv` | Tỷ giá USD/VND theo ngày (Investing.com), cột `Ngày` dd/mm/yyyy, cột `Lần cuối` có dấu phẩy hàng nghìn | VND/USD |
| `gpr` | `data/external/gpr_daily_recent.xls` | Chỉ số rủi ro địa chính trị theo ngày (Caldara & Iacoviello) | index |
| `oxcgrt` | `data/external/OxCGRT_compact_national_v1.csv` | Chỉ số nghiêm ngặt chính sách COVID-19 theo quốc gia, cấp `NAT_TOTAL` | index 0–100 |
| `vix` | `data/external/vix.csv` | Chỉ số biến động thị trường CBOE VIX (FRED, mã `VIXCLS`) | index |

Mã nguồn `treasury` là tên khoá cũ trong `cau_hinh.yaml`, hiện dùng cho tệp tỷ giá `usd_vnd.csv`.

## Bảng thô (`data/interim/bang_tho.csv`)

Mọi cột đọc dạng chuỗi (`dtype=str`) để giữ nguyên giá trị gốc cho khâu làm sạch đếm lỗi.

| Cột | Ý nghĩa |
|---|---|
| `nguon` | Mã nguồn (bảng trên) |
| `tep` | Tên tệp nguồn của dòng |
| `ngay` | Ngày dạng chuỗi gốc (vd `2020-04-01`, `20200401`, `11/12/2026`) |
| `chuoi` | Mã chuỗi gốc (vd `RBRTE`, `xang_e5_ron_92_ii`, `GPRD`) |
| `gia_tri` | Giá hoặc chỉ số dạng chuỗi gốc; ô trống hoặc `.` là thiếu |
| `don_vi` | Đơn vị gốc |
| `khu_vuc` | Vùng giá hoặc mã quốc gia (OxCGRT), nếu có |

## Bảng sạch (`data/processed/gia_xang_dau.csv`)

6.940 dòng, mỗi dòng là một mức giá của một chuỗi trong một ngày.
Khóa nghiệp vụ: `(ngay, ma_chuoi, nguon, khu_vuc)`, không trùng.

| Cột | Kiểu | Ý nghĩa / đơn vị | Miền giá trị, ô thiếu |
|---|---|---|---|
| `ngay` | datetime (YYYY-MM-DD) | Ngày quan sát giá | 2018-08-01 → 2026-12-10 |
| `ma_chuoi` | string | Mã chuỗi giá đã chuẩn hoá | `brent`, `gasoline_us`, `diesel_us`, `e5_ron92`, `diesel_vn` |
| `nguon` | string | Nguồn giá | `eia` (6.302 dòng), `pvoil` (638 dòng) |
| `khu_vuc` | string | Vùng giá | `europe` (Brent), `new_york_harbor` (giá Mỹ), `viet_nam` (PVOIL); `khong_ro` nếu nguồn không ghi vùng |
| `loai_san_pham` | string | Loại sản phẩm | `dau_tho`, `thanh_pham` |
| `nhom_nhien_lieu` | string | Nhóm nhiên liệu | `dau_tho`, `xang`, `diesel` |
| `thi_truong` | string | Thị trường | `quoc_te`, `my`, `viet_nam` |
| `gia_goc` | float | Giá theo `don_vi` | Brent 9,12–138,21 USD/thùng; VN 9.850–44.780 VND/lít |
| `don_vi` | string | Đơn vị chuẩn hoá | `usd_thung`, `usd_gallon`, `vnd_lit` |
| `ngay_ty_gia` | datetime | Ngày của mức tỷ giá được dùng (gần nhất, không sau `ngay`) | Không thiếu |
| `ty_gia` | float | VND cho 1 USD (cột `Lần cuối` trong `usd_vnd.csv`, đã bỏ dấu phẩy) | 22.625–26.432,5 |
| `gia_vnd_lit` | float | Giá quy về VND/lít (1 thùng = 158,987 lít; 1 gallon = 3,785 lít) | Không thiếu |
| `gpr` | float | Chỉ số rủi ro địa chính trị cùng ngày | Thiếu 19 dòng (ngày GPR chưa có) |
| `stringency` | float | Chỉ số nghiêm ngặt chống dịch cùng ngày, theo thị trường: Brent lấy trung bình các quốc gia, giá Mỹ lấy chỉ số USA, giá VN lấy chỉ số VNM | 0–100; chỉ có 2020–2022, thiếu 4.518 dòng |
| `so_quoc_gia` | integer | Số quốc gia góp vào `stringency` | 185 (Brent), 1 (giá Mỹ, giá VN); thiếu cùng dòng với `stringency` |
| `vix` | float | Chỉ số VIX cùng ngày | Thiếu 92 dòng (ngày sàn Mỹ nghỉ) |
| `su_kien` | string | Mã sự kiện nếu `ngay` nằm trong khoảng của `cau_hinh.yaml` | `covid_2020`, `nga_ukraine_2022`, `israel_hamas_2023`, `israel_iran_2025`, `iran_hormuz_2026`; trống = ngoài sự kiện |
| `nam` | integer | Năm của `ngay` | 2018–2026 |
| `thang` | integer | Tháng của `ngay` | 1–12 |
| `gpr_thang` | float | Trung bình GPR cả tháng, tính trên mọi ngày của nguồn GPR (kể cả cuối tuần); mọi dòng cùng tháng mang cùng giá trị | 57,0–325,3; không thiếu |
| `vix_thang` | float | Trung bình VIX cả tháng, tính trên mọi ngày giao dịch của VIX | 12,5–57,7; không thiếu |
| `stringency_thang` | float | Trung bình Stringency cả tháng theo thị trường (Brent: trung bình quốc tế, Mỹ: USA, VN: VNM), tính trên mọi ngày của OxCGRT | 0–88,8; chỉ 01/2020–12/2022, thiếu 4.518 dòng |

## Hai bảng chuyên biệt

Cùng cột với bảng sạch, chỉ lọc theo `loai_san_pham`:

| Tệp | Điều kiện lọc | Số dòng |
|---|---|---:|
| `data/processed/gia_dau_tho.csv` | `loai_san_pham == "dau_tho"` (Brent) | 2.116 |
| `data/processed/gia_thanh_pham.csv` | `loai_san_pham == "thanh_pham"` (xăng, diesel Mỹ và VN) | 4.824 |

## Bảng kết quả Q4 (`ket_qua/bang/b3_ty_so_tang_giam_vn_us.csv`)

Mỗi dòng là một sự kiện + một nhóm nhiên liệu + một hướng: 5 sự kiện × 2 nhiên liệu × 2 hướng = 20 dòng. Khóa: (`su_kien`, `nhom_nhien_lieu`, `huong`), duy nhất. Hậu tố `_my` là giá giao ngay New York Harbor (trung bình trượt 7 phiên, VND/lít), `_vn` là giá bán lẻ PVOIL (VND/lít).

| Cột | Kiểu | Ý nghĩa | Miền giá trị |
|---|---|---|---|
| `su_kien` | string | Mã sự kiện theo `cau_hinh.yaml` | `covid_2020`, `nga_ukraine_2022`, `israel_hamas_2023`, `israel_iran_2025`, `iran_hormuz_2026` |
| `nhom_nhien_lieu` | string | Nhóm nhiên liệu | `xang` (gasoline Mỹ – E5 RON92), `diesel` (diesel Mỹ – diesel 0.05S) |
| `huong` | string | Hướng biến động | `tang`, `giam` |
| `ngay_moc_my`, `ngay_moc_vn` | date | Ngày của giá mốc: phiên hợp lệ gần nhất trước ngày bắt đầu sự kiện | Mỹ cách ngày bắt đầu ≤ 7 ngày, VN ≤ 30 ngày |
| `gia_moc_my`, `gia_moc_vn` | float | Giá mốc (VND/lít) | > 0 |
| `ngay_cuc_tri_my`, `ngay_cuc_tri_vn` | date | Ngày đạt mức tăng/giảm lớn nhất trong sự kiện | Trống nếu không có biến động theo hướng đó |
| `muc_my_pct`, `muc_vn_pct` | float | Mức tăng (hoặc giảm) lớn nhất so với giá mốc, %, ghi số dương | ≥ 0; trống nếu không đủ dữ liệu |
| `so_quan_sat_my`, `so_quan_sat_vn` | integer | Số quan sát trong sự kiện | Mỹ cần ≥ 2, VN cần ≥ 1 (`min_quan_sat_cuc_tri`, `min_quan_sat_vn_cuc_tri`) |
| `ty_so` | float | `muc_vn_pct / muc_my_pct` — VN biến động bằng bao nhiêu phần Mỹ (số chính) | ≥ 0; trống khi `trang_thai` khác `ok` |
| `gap_pp` | float | `muc_vn_pct − muc_my_pct`, điểm % (cột phụ, không có mẫu số) | Âm: VN biến động ít hơn Mỹ; dương: nhiều hơn |
| `trang_thai` | string | Lý do có hay không có tỷ số | `ok`; `mau_so_bang_0` (Mỹ = 0); `mau_so_qua_nho` (Mỹ < `min_muc_my_pct` = 2%); `khong_du_du_lieu` (thiếu mốc hoặc thiếu quan sát) |
| `la_huong_chinh` | boolean | Dòng cùng hướng chính của Brent trong sự kiện (hướng có mức lớn hơn so với giá Brent trước sự kiện) | `True` ở 10 dòng: số trả lời chính của Q4 |

Hướng chính của Brent trên dữ liệu hiện tại: COVID giảm, Nga – Ukraine tăng, Israel – Hamas giảm, Israel – Iran tăng, Iran – Hormuz tăng.

## Các bảng kết quả khác (`ket_qua/bang/`)

Cột `trang_thai` của các bảng dưới đây dùng chung mã: `ok` (tính được); `khong_du_du_lieu`
(dưới ngưỡng mẫu trong `cau_hinh.yaml`: < 5 lợi suất mỗi sự kiện, < 10 lợi suất mỗi tháng,
< 12 cặp tháng); `chuoi_hang` (một biến không đổi nên Pearson không xác định). Ô không tính được
để trống, không ghi 0.

### `a1_bao_cao_lam_sach.csv` — nhật ký làm sạch (34 dòng)

| Cột | Kiểu | Ý nghĩa |
|---|---|---|
| `nguon` | string | Mã nguồn |
| `buoc` | string | `xu_ly_thieu`, `chuyen_kieu`, `chuan_hoa`, `bo_trung` (mỗi nguồn 4 bước); `tong_hop_lam_sach` (tổng mỗi nguồn); `ghep_tra_cuu` (4 bảng tra cứu khi ghép) |
| `so_dong_vao`, `so_dong_ra`, `so_dong_loai` | integer | Số dòng trước, sau bước và số dòng bị loại |
| `so_o_xu_ly` | integer | Số ô khuyết tật bước đó xử lý (0 với bước `bo_trung`, `ghep_tra_cuu`) |
| `ly_do` | string | Mô tả bước; dòng `ghep_tra_cuu` ghi số dòng giá không khớp khóa ngày |

### `b1_thong_ke_mo_ta_gia.csv` — thống kê mô tả (5 dòng)

Một dòng mỗi `(ma_chuoi, nguon)`, tính trên `gia_vnd_lit` trong phạm vi 22/08/2018–10/12/2026.

| Cột | Kiểu | Ý nghĩa |
|---|---|---|
| `ma_chuoi`, `nguon` | string | Cột nhóm (`phan_tich.nhom_mo_ta` trong YAML) |
| `count` | integer | Số quan sát |
| `mean`, `median`, `min`, `max`, `std` | float | Trung bình, trung vị, nhỏ nhất, lớn nhất, độ lệch chuẩn mẫu (VND/lít) |

### `b2_bien_dong_brent_theo_su_kien.csv` — Q1 (6 dòng)

Một dòng cho nhóm đối chứng và một dòng cho mỗi sự kiện.

| Cột | Kiểu | Ý nghĩa |
|---|---|---|
| `su_kien` | string | `doi_chung` hoặc mã sự kiện |
| `so_loi_suat` | integer | Số lợi suất log Brent hợp lệ trong nhóm |
| `volatility_pct` | float | Độ biến động quy năm = độ lệch chuẩn lợi suất × √252 × 100 (%) |
| `so_lan` | float | `volatility_pct` / `volatility_pct` của đối chứng (đối chứng = 1) |
| `gpr_tb`, `vix_tb`, `stringency_tb` | float | Trung bình GPR, VIX, Stringency quốc tế trên các ngày Brent của nhóm; Stringency trống ngoài 2020–2022 |
| `trang_thai` | string | Xem mã chung ở trên |

### `b4_tuong_quan_gia_vn_us.csv` — Q5 phần 1 (2 dòng)

| Cột | Kiểu | Ý nghĩa |
|---|---|---|
| `chuoi_my`, `chuoi_vn` | string | Cặp so sánh: `gasoline_us`–`e5_ron92`, `diesel_us`–`diesel_vn` |
| `pearson_r` | float | Pearson của % thay đổi giá tháng Mỹ và VN cùng tháng |
| `pearson_tre_1_thang` | float | Pearson của % Mỹ tháng trước với % VN tháng này |
| `so_cap_thang` | integer | Số cặp tháng có đủ hai giá trị |
| `trang_thai` | string | Xem mã chung ở trên |

### `b5_tuong_quan_boi_canh_brent.csv` — Q2, Q3 (3 dòng)

| Cột | Kiểu | Ý nghĩa |
|---|---|---|
| `chi_so` | string | `gpr`, `vix`, `stringency` (trung bình quốc tế) |
| `pearson_r` | float | Pearson giữa độ biến động Brent tháng và trung bình chỉ số tháng |
| `pearson_bo_covid` | float | Như trên sau khi bỏ các tháng trong `phan_tich.thang_kiem_tra_do_vung` (03/2020, 04/2020) |
| `so_cap_thang`, `so_cap_thang_bo_covid` | integer | Số cặp tháng của hai hệ số |
| `thang_dau`, `thang_cuoi` | string (YYYY-MM) | Tháng đầu, tháng cuối có đủ dữ liệu |
| `trang_thai`, `trang_thai_bo_covid` | string | Xem mã chung ở trên |

### `b6_tuong_quan_boi_canh_vn_us.csv` — Q5 phần 2 (12 dòng)

Một dòng mỗi `(chi_so, nhom_nhien_lieu, thi_truong)`: 3 chỉ số × 2 nhiên liệu × 2 thị trường.
Chỉ số tháng lấy từ các cột `gpr_thang`, `vix_thang`, `stringency_thang` (trung bình trên mọi ngày
của nguồn, không chỉ ngày có giá). GPR, VIX dùng chung cho hai thị trường; Stringency dùng chỉ số
của chính nước đó (USA cho Mỹ, VNM cho Việt Nam).

| Cột | Kiểu | Ý nghĩa |
|---|---|---|
| `chi_so` | string | `gpr`, `vix`, `stringency` |
| `nhom_nhien_lieu`, `thi_truong` | string | `xang`/`diesel`, `my`/`viet_nam` |
| `pearson_r` | float | Pearson giữa độ lớn % thay đổi giá tháng (\|%\|) và chỉ số tháng |
| `pearson_bo_covid` | float | Như trên sau khi bỏ 03/2020, 04/2020 |
| `bien_dong_tb_pct` | float | Trung bình \|%\| thay đổi giá tháng trên các cặp tháng dùng để tính (%) |
| `so_cap_thang` | integer | Số cặp tháng có đủ hai giá trị (Stringency chỉ 2020–2022) |
| `thang_dau`, `thang_cuoi` | string (YYYY-MM) | Tháng đầu, tháng cuối có đủ dữ liệu |
| `trang_thai` | string | Xem mã chung ở trên |

### `b7_bat_on_cao_binh_thuong_vn_us.csv` — Q5 phần 3 (12 dòng)

Một dòng mỗi `(chi_so, nhom_nhien_lieu, nhom_thang)`: 3 chỉ số × 2 nhiên liệu × 2 nhóm tháng.
Tháng bất ổn cao là tháng có chỉ số lớn hơn phân vị `phan_tich.phan_vi_bat_on` (0,75) của chính
thị trường đó; các tháng còn lại là tháng bình thường. Chỉ dùng tháng có biến động của cả Mỹ và
Việt Nam (98 tháng; Stringency 36 tháng).

| Cột | Kiểu | Ý nghĩa |
|---|---|---|
| `chi_so` | string | `gpr`, `vix`, `stringency` |
| `nhom_nhien_lieu` | string | `xang`, `diesel` |
| `nhom_thang` | string | `cao` (trên ngưỡng) hoặc `binh_thuong` |
| `nguong_my`, `nguong_vn` | float | Giá trị chỉ số tại phân vị ngưỡng của từng thị trường (GPR, VIX hai bên bằng nhau) |
| `so_thang_my`, `so_thang_vn` | integer | Số tháng trong nhóm của từng thị trường |
| `bien_dong_my_pct`, `bien_dong_vn_pct` | float | Trung bình \|%\| thay đổi giá tháng của nhóm (%); NaN khi không đủ dữ liệu |
| `ty_so_vn_my` | float | `bien_dong_vn_pct / bien_dong_my_pct`; NaN khi hai thị trường khác tập tháng |
| `trang_thai` | string | `ok`; `khong_du_du_lieu` (nhóm < `min_thang_nhom` = 6 tháng); `thang_cao_khac_nhau` (Stringency: tháng cao của Mỹ khác Việt Nam nên không chia) |

## Thống kê làm sạch

| Khuyết tật | Số lượng | Định nghĩa |
|---|---:|---|
| `gia_tri_thieu` | 302 | Ô giá/chỉ số trống hoặc `.` trong dữ liệu gốc |
| `ban_ghi_trung` | 0 | Dòng trùng khóa nghiệp vụ và trùng giá trị |
| `kieu_sai` | 2.338 | Ô có giá trị nhưng không ép trực tiếp được sang ngày/số: ô không đổi được, hoặc ô giá lưu dạng chữ có dấu phẩy hàng nghìn (2.338 ô tỷ giá, vd `"26,087.5"`). Ngày đúng định dạng YAML của nguồn không tính; 0 dòng bị loại |
| `danh_muc_chuan_hoa` | 13.880 | Ô mã chuỗi và đơn vị được đổi về mã chuẩn (EIA 12.604 + PVOIL 1.276) |
