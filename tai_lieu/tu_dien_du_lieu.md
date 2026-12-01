# Từ điển dữ liệu — bản thiết kế

> TODO: Xác nhận kiểu, đơn vị và miền giá trị với dữ liệu thật, bổ sung toàn bộ schema kết quả từ README.

## Bảng thô

| Cột | Ý nghĩa |
|---|---|
| `nguon` | Mã dataset |
| `tep` | Tệp nguồn |
| `ngay` | Ngày dạng token gốc |
| `chuoi` | Mã chuỗi gốc |
| `gia_tri` | Giá/chỉ số dạng token gốc |
| `don_vi` | Đơn vị gốc |
| `khu_vuc` | Quốc gia hoặc vùng giá, nếu áp dụng |

## Bảng sạch

| Cột | Kiểu dự kiến | Ý nghĩa / đơn vị |
|---|---|---|
| `ngay` | datetime | Ngày quan sát |
| `ma_chuoi` | string | 5 mã giá trong YAML |
| `nguon` | string | eia, pvoil, petrolimex |
| `khu_vuc` | string | Vùng giá, hoặc khong_ro |
| `loai_san_pham` | string | dau_tho, thanh_pham |
| `nhom_nhien_lieu` | string | dau_tho, xang, diesel |
| `thi_truong` | string | quoc_te, my, viet_nam |
| `gia_goc` | float | Giá theo don_vi; có thể thiếu ở marker EIA |
| `don_vi` | string | usd_thung, usd_gallon, vnd_lit |
| `ngay_ty_gia` | datetime | Mốc hiệu lực tỷ giá; có thể thiếu |
| `ty_gia` | float | VND/USD; có thể thiếu |
| `gia_vnd_lit` | float | Giá VND/lít; có thể thiếu |
| `gpr` | float | Chỉ số rủi ro địa chính trị |
| `stringency` | float | Chỉ số nghiêm ngặt trung bình quốc gia |
| `so_quoc_gia` | integer nullable | Số quốc gia có dữ liệu hợp lệ |
| `su_kien` | string | Mã sự kiện hoặc đối chứng/ngoài phạm vi |
| `nam` | integer | Năm |
| `thang` | string/Period[M] | YYYY-MM |

Khóa nghiệp vụ: `(ngay, ma_chuoi, nguon, khu_vuc)`. Hai bảng chuyên biệt giữ nguyên schema.

## TODO sau khảo sát

- Bổ sung schema sáu nguồn và các bảng tra cứu đã clean.
- Xác nhận đơn vị, quy tắc NA, giá trị bất thường và khóa.
- Bổ sung schema b1–b6 và audit a1 theo README.
