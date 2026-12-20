# Phân tích biến động giá dầu thô và giá xăng dầu thành phẩm (2018–2026)

<a name="dau-trang"></a>

![Python](https://img.shields.io/badge/Python-3.14-3776AB) ![Pandas](https://img.shields.io/badge/Pandas-3.1-150458) ![Tests](https://img.shields.io/badge/pytest-24%20passed-16835D)

**Nhóm 09 · MTH10605 – Python cho Khoa học Dữ liệu**

| MSSV | Họ tên | Nhiệm vụ chính |
|:---:|---|---|
| 24280078 | Phạm Minh Khoa | Cấu hình, nạp EIA, điều phối làm sạch, Q1–Q3, H2–H3 và CLI |
| 24280054 | Lưu Thành Danh | Giá PVOIL, bốn bước làm sạch, `BangGia`, Q4 (B3) và H4 |
| 24280057 | Lê Viết Khánh Đạt | Bốn nguồn tra cứu, ghép dữ liệu, thống kê, Q5 (B1, B4, B6, B7), H1 và H5 |

Từ 22/08/2018 đến 10/12/2026, nhóm theo dõi giá dầu Brent, giá xăng và diesel giao ngay tại New York Harbor (Mỹ) và giá bán lẻ E5 RON92, diesel 0,05S tại Việt Nam.

| Nguồn dữ liệu | Dòng thô | Dòng giá sạch | Chuỗi giá | Sự kiện |
|:---:|:---:|:---:|:---:|:---:|
| 6 | 236.977 | 6.940 | 5 | 5 |

**Kết quả nổi bật**

- Độ biến động Brent trong 5 sự kiện cao gấp **1,22–5,44 lần** giai đoạn đối chứng. COVID-19 có mức cao nhất.
- Trên 98 tháng, mức thay đổi tuyệt đối trung bình của giá Việt Nam bằng **59% mức của Mỹ đối với xăng** và **71% đối với diesel**.
- Khi so các tháng bất ổn cao với các tháng bình thường, tỷ số Việt Nam/Mỹ tăng với GPR và giảm với VIX ở cả hai nhiên liệu. Xem [bảng B7 và cách đọc H5](#tháng-bất-ổn-cao-và-tháng-bình-thường).

[Chạy dự án](#cach-chay) · [Mở notebook](#chạy-notebook) · [Từ điển dữ liệu](tai_lieu/tu_dien_du_lieu.md) · [Phân công](PHAN_CONG.md)

**Mục lục**

1. [Câu hỏi phân tích](#cau-hoi-phan-tich) · [Phạm vi và sự kiện](#phạm-vi-và-sự-kiện)
2. [Nguồn dữ liệu](#nguon-du-lieu) · [Cấu trúc bảng thô](#cấu-trúc-bảng-thô)
3. [Cách chạy](#cach-chay) · [Từng giai đoạn](#chạy-từng-giai-đoạn) · [Notebook](#chạy-notebook)
4. [Cấu trúc thư mục](#cau-truc-thu-muc) · [Luồng đọc và ghi tệp](#luồng-đọc-và-ghi-tệp)
5. [Danh sách lớp](#danh-sach-lop) · [Ví dụ dùng Python](#ví-dụ-dùng-python)
6. [Quyết định làm sạch dữ liệu](#quyet-dinh-lam-sach-du-lieu) · [Quy đổi đơn vị](#quy-đổi-đơn-vị)
7. [Kết quả chính](#ket-qua-chinh) · [Q1](#q1) · [Q2–Q3](#q2) · [Q4](#q4) · [Q5](#q5) · [Giới hạn](#giới-hạn-của-phân-tích)
8. [Môi trường](#moi-truong) · [Kiểm thử](#kiểm-thử) · [Xử lý lỗi](#xử-lý-lỗi-thường-gặp)

**Tổng quan quy trình**

```mermaid
flowchart TD
    S["6 nguồn dữ liệu · JSON, CSV, Excel"] --> N["Nạp dữ liệu"]
    N --> L["Làm sạch và hợp nhất"]
    L --> P["Phân tích Q1–Q5"]
    L --> A["A1 · Báo cáo làm sạch"]
    P --> B["B1–B7 · 7 bảng phân tích"]
    P --> H["H1–H5 · 5 biểu đồ"]
    N -.- N1["Notebook 1.0 · Khảo sát"]
    classDef step fill:#e1f2ef,stroke:#168477,color:#103e39
    classDef book fill:#edf2ff,stroke:#6277bc,color:#23396b
    class N,L,P step
    class N1 book
```

## Cau hoi phan tich

**Khi thị trường biến động mạnh, giá Brent dao động gấp bao nhiêu lần bình thường và giá bán lẻ ở Việt Nam thay đổi bằng bao nhiêu phần so với giá giao ngay ở Mỹ?**

| Câu | Nội dung phân tích | Bảng và hình |
|---|---|---|
| Q1 | So sánh độ biến động Brent trong từng sự kiện với các ngày ngoài 5 sự kiện. | B2 · H2 |
| Q2 | Đo tương quan giữa độ biến động Brent theo tháng với rủi ro địa chính trị (GPR) và biến động thị trường tài chính (VIX). | B5 · H3 |
| Q3 | Kiểm tra mối liên hệ giữa độ biến động Brent và mức độ siết chặt chính sách phòng dịch (OxCGRT). | B5 · H3 |
| Q4 | So sánh mức tăng, giảm của xăng và diesel Việt Nam với Mỹ trong từng sự kiện. | B3 · H4 |
| Q5 | So sánh thay đổi giá hai thị trường cùng tháng, trễ một tháng, mối liên hệ với ba chỉ số bối cảnh và mức biến động ở tháng bất ổn cao so với tháng bình thường. | B4, B6, B7 · H5 |

Bảng B1 và hình H1 tóm tắt đặc điểm và diễn biến của cả 5 chuỗi giá.

### Phạm vi và sự kiện

Nhóm dùng **giá gốc USD/thùng** để đo độ biến động của Brent, tránh đưa biến động tỷ giá vào Q1–Q3. Khi so sánh giá thành phẩm giữa hai thị trường, nhóm quy đổi cả hai về **VND/lít**.

| Nhóm | Mã chuỗi | Giá quan sát | Tần suất |
|---|---|---|---|
| Dầu thô | `brent` | Brent, USD/thùng | Theo phiên |
| Xăng Mỹ | `gasoline_us` | Xăng giao ngay New York Harbor, USD/gallon Mỹ | Theo phiên |
| Xăng Việt Nam | `e5_ron92` | E5 RON92, VND/lít | Theo kỳ điều chỉnh |
| Diesel Mỹ | `diesel_us` | Diesel giao ngay New York Harbor, USD/gallon Mỹ | Theo phiên |
| Diesel Việt Nam | `diesel_vn` | Diesel 0,05S, VND/lít | Theo kỳ điều chỉnh |

Các khoảng thời gian dưới đây lấy từ [cau_hinh.yaml](cau_hinh.yaml), tính cả ngày đầu và ngày cuối. Nhóm dùng các ngày còn lại trong phạm vi nghiên cứu làm **đối chứng**.

| Sự kiện | Bắt đầu | Kết thúc | Mã trong dữ liệu |
|---|---|---|---|
| COVID-19 | 30/01/2020 | 30/06/2020 | `covid_2020` |
| Nga – Ukraine | 24/02/2022 | 31/08/2022 | `nga_ukraine_2022` |
| Israel – Hamas | 07/10/2023 | 31/12/2023 | `israel_hamas_2023` |
| Israel – Iran | 13/06/2025 | 24/06/2025 | `israel_iran_2025` |
| Iran – Hormuz | 28/02/2026 | 10/12/2026 | `iran_hormuz_2026` |

Ngày 10/12/2026 là mốc chốt dữ liệu của nhóm. Dữ liệu EIA bắt đầu từ 01/08/2018 để có các phiên trước ngày nghiên cứu đầu tiên khi tính lợi suất và trung bình trượt.

### Ba cách đo biến động

```mermaid
flowchart TD
    P["Giá theo thời gian"] --> B["Brent · USD/thùng"]
    P --> F["Xăng và diesel · VND/lít"]
    B --> L["Lợi suất log theo phiên"]
    L --> Q1["Q1 · So với đối chứng"]
    L --> Q2["Q2–Q3 · So với GPR, VIX, OxCGRT"]
    F --> E["Mức tăng và giảm từ giá mốc"]
    F --> T["Thay đổi giá trung bình tháng"]
    E --> Q4["Q4 · Tỷ số Việt Nam/Mỹ"]
    T --> Q5["Q5 · Cùng tháng và trễ một tháng"]
    T --> U["Q5 · So sánh theo mức bất ổn"]
```

Q1 đo **độ phân tán** của lợi suất. Q4 đo **mức tăng hoặc giảm lớn nhất** so với giá ngay trước sự kiện. Q5 đo **thay đổi giữa hai tháng liên tiếp**. Vì vậy, Brent biến động gấp 5,44 lần không đồng nghĩa giá Brent tăng 5,44 lần.

---

## Nguon du lieu

| Nguồn | Dữ liệu | Đường dẫn trong `data/` |
|---|---|---|
| [EIA](https://api.eia.gov/v2/petroleum/pri/spt/data/) | Giá Brent, xăng và diesel Mỹ | `raw/eia/page_*.json` |
| [PVOIL](https://www.pvoil.com.vn/bang-gia-xang-dau) | Giá xăng và diesel Việt Nam | `raw/raw_pvoil_oilprice.csv` |
| [Investing.com](https://vn.investing.com/currencies/usd-vnd-historical-data) | Tỷ giá USD/VND | `raw/usd_vnd.csv` |
| [GPR](https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls) | Rủi ro địa chính trị | `external/gpr_daily_recent.xls` |
| [FRED](https://fred.stlouisfed.org/series/VIXCLS) | Chỉ số VIX | `external/vix.csv` |
| [OxCGRT](https://github.com/OxCGRT/covid-policy-dataset) | Chính sách phòng dịch theo quốc gia | `external/OxCGRT_compact_national_v1.csv` |

> **Trước khi chạy phân tích**, kiểm tra các tệp trong bảng trên. Nếu thiếu, chép hai thư mục `raw/` và `external/` từ bộ dữ liệu của nhóm vào `data/`. Bạn có thể [chạy kiểm thử](#kiểm-thử) ngay với dữ liệu mẫu trong `tests/du_lieu_mau/`.

### Cấu trúc bảng thô

Sau khi nạp, mỗi dòng của `data/interim/bang_tho.csv` mô tả **một quan sát từ một nguồn**. Bảy cột chung gồm `nguon`, `tep`, `ngay`, `chuoi`, `gia_tri`, `don_vi` và `khu_vuc`. Thông tin tệp và nguồn giúp truy ngược một giá trị bất thường về dữ liệu gốc.

| Nguồn | Cách đọc và chuẩn bị | Số dòng sau khi nạp |
|---|---|---:|
| EIA | Nối trường `response.data` của 7 trang JSON, giữ ba mã giá. | 6.302 |
| PVOIL | Chuyển 319 kỳ × 2 cột giá thành 638 dòng bằng `melt`. | 638 |
| Investing.com | Đọc cột `Ngày` và `Lần cuối` dưới dạng văn bản để xử lý dấu phân cách sau. | 2.338 |
| GPR | Đọc `DAY` và `GPRD` từ `Sheet1` trong tệp Excel. | 15.302 |
| FRED | Đọc `observation_date` và `VIXCLS`, giữ dấu `.` để đếm giá trị thiếu. | 9.637 |
| OxCGRT | Chọn dữ liệu cấp quốc gia `NAT_TOTAL` và cột `StringencyIndex_Average`. | 202.760 |
| **Tổng** | **Bảng thô 7 cột** | **236.977** |

**Vì sao bảng sạch chỉ có 6.940 dòng?** EIA và PVOIL cung cấp 6.302 + 638 dòng giá. Bốn nguồn còn lại cung cấp tỷ giá và chỉ số để bổ sung **cột** cho từng dòng giá. Chênh lệch giữa tổng dòng thô và dòng giá sạch chủ yếu đến từ cách tổ chức bảng.

---

## Cach chay

### Chuẩn bị dữ liệu đầu vào

Dùng bộ dữ liệu đi kèm mã nguồn để tái tạo kết quả trong báo cáo. Mở thư mục gốc chứa [chay.py](chay.py) và [cau_hinh.yaml](cau_hinh.yaml). Nếu đã có đủ các tệp dưới đây, chuyển thẳng sang bước cài đặt.

| Nơi lấy dữ liệu | Tệp cần đặt trong dự án |
|---|---|
| [Thư mục dữ liệu thô của nhóm](data/raw/) | Chép cả thư mục `eia/` gồm `page_001.json` đến `page_007.json` vào `data/raw/`. Đặt `raw_pvoil_oilprice.csv` và `usd_vnd.csv` ngay trong `data/raw/`. |
| [Thư mục chỉ số của nhóm](data/external/) | Chép `gpr_daily_recent.xls`, `vix.csv` và `OxCGRT_compact_national_v1.csv` vào `data/external/`. |

Nếu chỉ có mã nguồn, lấy [dữ liệu thô](https://github.com/khoamvp/nhom09_phan_tich_gia_xang_dau/tree/main/data/raw) và [các chỉ số](https://github.com/khoamvp/nhom09_phan_tich_gia_xang_dau/tree/main/data/external) từ kho mã của nhóm hoặc tải từ các liên kết trong [Nguồn dữ liệu](#nguon-du-lieu). Giữ đúng tên tệp và định dạng. Dữ liệu mới từ nhà cung cấp có thể khác bản nhóm đã dùng. Lệnh `tat-ca` đọc các tệp có sẵn trên máy, không tự tải dữ liệu.

### Cài đặt và chạy toàn bộ dự án

Cài Python 3.14 và mở terminal tại thư mục gốc. Sao chép khối lệnh phù hợp với hệ điều hành. Mỗi khối tạo môi trường ảo, cài các phiên bản trong [requirements.txt](requirements.txt) và chạy toàn bộ dự án.

**Ubuntu, dùng Bash**

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

**Windows 11, dùng PowerShell**

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

Trên Windows, các lệnh trên gọi trực tiếp Python trong môi trường ảo. Với những lệnh bên dưới, thay `python` bằng `.\.venv\Scripts\python.exe` nếu chưa kích hoạt môi trường.

Khi thấy `[xong] tat-ca`, mở `ket_qua/tom_tat.json` để xem **44 chỉ tiêu**. Thư mục `ket_qua/bang/` chứa **8 tệp CSV** gồm A1 và B1–B7. Thư mục `ket_qua/hinh/` chứa **5 hình PNG**. Xem [bảng tra cứu tệp](#tra-cứu-tệp-kết-quả) để tìm đúng kết quả cho từng câu hỏi.

### Chạy từng giai đoạn

[`chay.py`](chay.py) mặc định chạy `tat-ca`. Khi cần kiểm tra từng bước hoặc vẽ lại hình từ bảng sạch đã có, chọn giai đoạn tương ứng.

```bash
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```

| Giai đoạn | Đầu vào cần có | Đầu ra |
|---|---|---|
| `nap` | 6 nguồn trong `data/raw/` và `data/external/` | `data/interim/bang_tho.csv` |
| `lam-sach` | `bang_tho.csv` | 3 bảng trong `data/processed/` và báo cáo A1 |
| `phan-tich` | `data/processed/gia_xang_dau.csv` | 7 bảng B1–B7 |
| `bieu-do` | `data/processed/gia_xang_dau.csv` | 5 hình H1–H5 |
| `tat-ca` | 6 nguồn đầu vào | Toàn bộ tệp trên và `ket_qua/tom_tat.json` |

**Lưu ý** · Chỉ `tat-ca` cập nhật `tom_tat.json`. Nếu đổi dữ liệu đầu vào hoặc mốc sự kiện, hãy chạy lại toàn bộ để các bảng, biểu đồ và bản tóm tắt cùng phản ánh một cấu hình.

Tham số `--cau-hinh` cho phép chọn tệp YAML, ví dụ `python chay.py --cau-hinh cau_hinh.yaml --giai-doan tat-ca`. Các đường dẫn dữ liệu trong YAML được tính từ thư mục chứa `chay.py`.

### Chạy notebook

Mở [notebook 1.0](notebooks/1.0-khao-sat-ban-dau.ipynb) trong JupyterLab hoặc VS Code có tiện ích Jupyter. Chọn môi trường Python của `.venv`, giữ `THU_THAP_LAI = False` rồi chọn **Run All**. Mục 2 giúp kiểm tra cấu trúc, kiểu dữ liệu và số giá trị thiếu của sáu nguồn.

Để đối chiếu các bước tiếp theo, chạy `tat-ca` rồi mở bảng A1 cho phần làm sạch và các bảng B1–B7 cho phần phân tích. Xem [danh sách tệp đầu ra](#tra-cứu-tệp-kết-quả).

<details>
<summary>Tùy chọn · Tải lại EIA và PVOIL trong notebook 1.0</summary>

Mặc định `THU_THAP_LAI = False` để đọc dữ liệu ngoại tuyến. Nếu muốn tải lại, hãy sao lưu `data/raw/` vì các tệp hiện có có thể bị ghi đè.

1. Thêm `EIA_API_KEY=<khóa của bạn>` vào `.env` tại thư mục gốc. Giữ tệp này ngoài Git.
2. Chạy `python -m playwright install chromium` trong môi trường đã kích hoạt.
3. Trên máy có mạng và giao diện đồ họa, đặt `THU_THAP_LAI = True` rồi chạy notebook 1.0. Đổi lại thành `False` sau khi tải xong.

Chuẩn bị riêng bốn nguồn còn lại theo [bảng nguồn dữ liệu](#nguon-du-lieu).

</details>

---

## Cau truc thu muc

```text
nhom09_phan_tich_gia_xang_dau/
├── README.md              # Hướng dẫn sử dụng dự án
├── PHAN_CONG.md           # Phân công thành viên
├── chay.py                # Điều phối bốn giai đoạn
├── cau_hinh.yaml          # Đường dẫn, đơn vị, mốc sự kiện
├── requirements.txt       # Phiên bản thư viện
├── data/
│   ├── raw/               # EIA, PVOIL, tỷ giá
│   ├── external/          # GPR, VIX, OxCGRT
│   ├── interim/           # bang_tho.csv
│   └── processed/         # Bảng chung, dầu thô và thành phẩm
├── notebooks/             # Notebook 1.0 khảo sát và nạp dữ liệu
├── src/gia_xang_dau/
│   ├── __init__.py        # Sáu hàm công khai
│   ├── cau_hinh.py        # Đọc và kiểm tra YAML
│   ├── lop_co_so.py       # Lớp nguồn trừu tượng và ngoại lệ
│   ├── nap.py             # Bộ nạp của từng nguồn
│   ├── lam_sach.py        # Làm sạch và hợp nhất
│   ├── phan_tich.py       # Bảng giá và phương pháp Q1–Q5
│   └── bieu_do.py         # Các biểu đồ H1–H5
├── tests/                 # Kiểm thử và dữ liệu mẫu
├── tai_lieu/              # BAO_CAO.pdf, SLIDE.pdf và từ điển dữ liệu
└── ket_qua/
    ├── bang/              # 8 CSV gồm A1 và B1–B7
    ├── hinh/              # Biểu đồ H1–H5 dạng PNG
    ├── tom_tat.json       # 44 chỉ tiêu Q1–Q5 và đường dẫn đầu ra
    └── nhat_ky.log        # Nhật ký thực thi
```

### Luồng đọc và ghi tệp

```mermaid
flowchart TD
    R["raw/ và external/"] -->|nap| I["interim/bang_tho.csv"]
    I -->|lam-sach| C["processed/gia_xang_dau.csv"]
    C --> D["gia_dau_tho.csv"]
    C --> F["gia_thanh_pham.csv"]
    C -->|phan-tich| T["bang/ · B1–B7"]
    C -->|bieu-do| H["hinh/ · H1–H5"]
    I -.-> A["bang/ · A1"]
    C -.-> A
    T --> J["tat-ca · tom_tat.json"]
    H --> J
    A --> J
```

Cả `phan-tich` và `bieu-do` đều đọc bảng giá chung. Vì vậy, khi chỉ sửa phần trình bày trong `bieu_do.py`, bạn có thể chạy lại `bieu-do` ngay nếu bảng sạch vẫn còn đúng với cấu hình.

---

## Danh sach lop

| Tên lớp | Tệp chứa lớp | Trách nhiệm |
|---|---|---|
| `CauHinh` | [src/gia_xang_dau/cau_hinh.py](src/gia_xang_dau/cau_hinh.py) | Đọc tệp YAML và kiểm tra đường dẫn, ngưỡng tính toán cùng thời gian của từng sự kiện. |
| `NguonDuLieu` | [src/gia_xang_dau/lop_co_so.py](src/gia_xang_dau/lop_co_so.py) | Quy định cách đọc chung cho các nguồn và kiểm tra tệp, cột bắt buộc. |
| `NapEIA` | [src/gia_xang_dau/nap.py](src/gia_xang_dau/nap.py) | Đọc các trang JSON của EIA để lấy giá Brent, xăng và diesel Mỹ. |
| `NapGiaVietNam` | [src/gia_xang_dau/nap.py](src/gia_xang_dau/nap.py) | Chuyển bảng giá PVOIL thành từng dòng theo kỳ điều chỉnh và loại nhiên liệu. |
| `NapTyGia` | [src/gia_xang_dau/nap.py](src/gia_xang_dau/nap.py) | Đọc ngày và tỷ giá USD/VND từ tệp CSV của Investing.com. |
| `NapGPR` | [src/gia_xang_dau/nap.py](src/gia_xang_dau/nap.py) | Đọc ngày và chỉ số rủi ro địa chính trị từ tệp Excel của GPR. |
| `NapFRED` | [src/gia_xang_dau/nap.py](src/gia_xang_dau/nap.py) | Đọc chỉ số VIX theo ngày và giữ ký hiệu thiếu để thống kê ở bước làm sạch. |
| `NapOxCGRT` | [src/gia_xang_dau/nap.py](src/gia_xang_dau/nap.py) | Chọn dữ liệu cấp quốc gia và đọc mức siết chặt phòng dịch theo ngày. |
| `BoNapDuLieu` | [src/gia_xang_dau/nap.py](src/gia_xang_dau/nap.py) | Tạo sáu bộ đọc theo cấu hình và nối dữ liệu thành bảng thô bảy cột. |
| `LamSachDuLieu` | [src/gia_xang_dau/lam_sach.py](src/gia_xang_dau/lam_sach.py) | Làm sạch từng nguồn, điều phối việc ghép bảng và ghi kết quả kiểm tra vào A1. |
| `GhepDuLieu` | [src/gia_xang_dau/lam_sach.py](src/gia_xang_dau/lam_sach.py) | Ghép các chỉ số với giá, quy đổi về VND/lít và gắn nhãn sự kiện. |
| `BangGia` | [src/gia_xang_dau/phan_tich.py](src/gia_xang_dau/phan_tich.py) | Kiểm tra bảng giá và lọc các dòng theo sản phẩm, thị trường và thời gian. |
| `PhanTichGia` | [src/gia_xang_dau/phan_tich.py](src/gia_xang_dau/phan_tich.py) | Tính các thống kê và tổng hợp 44 chỉ tiêu trả lời năm câu hỏi phân tích. |
| `VeBieuDo` | [src/gia_xang_dau/bieu_do.py](src/gia_xang_dau/bieu_do.py) | Vẽ và lưu năm biểu đồ theo tên tệp và độ phân giải trong cấu hình. |
| `DoAnError` | [src/gia_xang_dau/lop_co_so.py](src/gia_xang_dau/lop_co_so.py) | Làm lớp cha cho các ngoại lệ riêng của đồ án. |
| `ThieuCotError` | [src/gia_xang_dau/lop_co_so.py](src/gia_xang_dau/lop_co_so.py) | Báo lỗi khi bảng thiếu cột bắt buộc. |
| `DuLieuKhongHopLeError` | [src/gia_xang_dau/lop_co_so.py](src/gia_xang_dau/lop_co_so.py) | Báo lỗi khi dữ liệu không đáp ứng điều kiện xử lý. |

### Quan hệ giữa các lớp

[`CauHinh`](src/gia_xang_dau/cau_hinh.py) đọc [cau_hinh.yaml](cau_hinh.yaml) cho cả quy trình. [`BoNapDuLieu`](src/gia_xang_dau/nap.py) gọi cùng phương thức `doc()` trên 6 lớp kế thừa [`NguonDuLieu`](src/gia_xang_dau/lop_co_so.py).

```mermaid
classDiagram
    direction LR
    BoNapDuLieu o-- NguonDuLieu : cac_nguon
    NguonDuLieu <|-- NapEIA
    NguonDuLieu <|-- NapGiaVietNam
    NguonDuLieu <|-- NapTyGia
    NguonDuLieu <|-- NapGPR
    NguonDuLieu <|-- NapFRED
    NguonDuLieu <|-- NapOxCGRT
    LamSachDuLieu o-- GhepDuLieu : bo_ghep
    VeBieuDo o-- PhanTichGia : phan_tich
    PhanTichGia o-- BangGia : bang_gia
```

### Các hàm công khai

| Mô-đun | Vai trò | Hàm công khai |
|---|---|---|
| [nap.py](src/gia_xang_dau/nap.py) | Đọc 6 nguồn về cùng cấu trúc 7 cột. | `nap_du_lieu` |
| [lam_sach.py](src/gia_xang_dau/lam_sach.py) | Chuẩn hóa từng nguồn, ghép bảng và đếm lỗi. | `lam_sach`, `thong_ke_lam_sach` |
| [phan_tich.py](src/gia_xang_dau/phan_tich.py) | Kiểm tra bảng giá, thống kê và trả lời Q1–Q5. | `tong_hop`, `tra_loi_cau_hoi` |
| [bieu_do.py](src/gia_xang_dau/bieu_do.py) | Vẽ và lưu 5 biểu đồ. | `ve_bieu_do` |

<details>
<summary>Thiết kế hướng đối tượng và xử lý ngoại lệ</summary>

- **Kế thừa và đa hình** · `NguonDuLieu` khai báo phương thức trừu tượng `doc()`. Mỗi lớp con biết cách đọc định dạng riêng. `BoNapDuLieu` chỉ cần gọi `doc()` trên từng đối tượng.
- **Quan hệ giữa các lớp** · `LamSachDuLieu` nhận một `GhepDuLieu`. Tương tự, `PhanTichGia` nhận `BangGia` và `VeBieuDo` nhận `PhanTichGia`. Hình thoi rỗng trong sơ đồ thể hiện các quan hệ này.
- **Phương thức đặc biệt** · `__getitem__` cho phép đọc `cau_hinh["phan_tich"]`, `__len__` cho phép đếm dòng bằng `len(bang_gia)` và `__repr__` mô tả nguồn trong nhật ký.
- **Ngoại lệ** · `DoAnError` là lớp lỗi chung. `ThieuCotError` chỉ ra cột bắt buộc bị thiếu và `DuLieuKhongHopLeError` báo dữ liệu không đáp ứng điều kiện xử lý.

</details>

### Ví dụ dùng Python

Ngoài lệnh `chay.py`, bạn có thể gọi trực tiếp sáu hàm do [`__init__.py`](src/gia_xang_dau/__init__.py) công khai. Chạy đoạn sau từ thư mục gốc với dữ liệu đầy đủ.

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path("src").resolve()))
from gia_xang_dau import (
    nap_du_lieu, lam_sach, thong_ke_lam_sach,
    tong_hop, tra_loi_cau_hoi, ve_bieu_do,
)

tho = nap_du_lieu("data")
sach = lam_sach(tho)
print(tho.shape, sach.shape)
print(thong_ke_lam_sach(tho, sach))
print(tong_hop(sach, ["ma_chuoi", "nguon"]))

ket_qua = tra_loi_cau_hoi(sach)
print(round(ket_qua["q1_so_lan_covid_2020"], 2))
print(round(ket_qua["q5_vn_my_gpr_cao_xang"], 2))
hinh = ve_bieu_do(sach, Path("ket_qua/hinh"))
print(len(hinh))
```

Với bộ dữ liệu của nhóm, kích thước hai bảng là `(236977, 7)` và `(6940, 22)`. Ba lệnh `print` cuối trả về `5.44` (Brent trong giai đoạn COVID-19 so với đối chứng), `0.64` (tỷ số biến động xăng Việt Nam/Mỹ ở tháng GPR cao) và `5` (số hình). Hàm `ve_bieu_do` ghi tệp PNG vào thư mục được truyền vào.

---

## Quyet dinh lam sach du lieu

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách xử lý |
|---|---|---|
| FRED dùng dấu `.` cho 302 ô thiếu VIX. | Bỏ 302 dòng thiếu khỏi bảng VIX, còn 9.335 trên 9.637 dòng. | Điền số 0 sẽ làm mức bất ổn trung bình thấp hơn thực tế. |
| 2.338 ô tỷ giá có dấu phẩy ngăn cách hàng nghìn nên chương trình đọc thành chữ. | Bỏ dấu phẩy rồi chuyển sang số, ví dụ `26,087.5` thành `26087.5`. | Giữ đúng phần thập phân để quy đổi giá sang VND/lít. |
| 13.880 ô mã chuỗi và đơn vị cần chuẩn hóa. | Đổi mã và đơn vị theo cấu hình, ví dụ `RBRTE` thành `brent` và `$/BBL` thành `usd_thung`. | Tránh chia cùng một sản phẩm thành nhiều nhóm hoặc áp dụng sai hệ số quy đổi. |
| Bản ghi trùng (0 dòng trong bộ dữ liệu của nhóm). | Loại dòng giống hệt nhau và báo lỗi nếu các dòng cùng khóa có giá trị khác nhau. | Tránh đếm lặp một quan sát hoặc tự chọn một trong hai giá trị mâu thuẫn. |

`LamSachDuLieu` tách bảng thô theo `nguon` rồi lần lượt gọi `xu_ly_thieu()`, `chuyen_kieu()`, `chuan_hoa()` và `bo_trung()`. Mỗi bước ghi số dòng đầu vào, đầu ra và số ô đã xử lý vào bảng A1.

### Ghép bảng và kiểm tra số dòng

```mermaid
flowchart TD
    E["EIA · 6.302 dòng"] --> G["Nối hai bảng giá"]
    V["PVOIL · 638 dòng"] --> G
    G --> M["Ghép trái · Giữ 6.940 dòng giá"]
    T["USD/VND"] -->|Ngày gần nhất trước hoặc cùng ngày| M
    I["GPR và VIX"] -->|Cùng ngày| M
    O["OxCGRT"] -->|Cùng ngày và thị trường| M
    M --> S["Quy đổi VND/lít và gắn sự kiện"]
    S --> A["Dầu thô · 2.116 dòng"]
    S --> B["Thành phẩm · 4.824 dòng"]
    classDef total fill:#e1f2ef,stroke:#168477,color:#103e39
    class A,B total
```

Hai nguồn giá có cùng cấu trúc nên được nối dọc bằng `concat`. Sau đó, `GhepDuLieu` bổ sung bốn bảng tra cứu bằng phép ghép trái để giữ các ngày có giá ngay cả khi thiếu chỉ số.

| Bảng tra cứu | Khóa và quy tắc | Dòng giá không khớp |
|---|---|---:|
| USD/VND | `merge_asof` lấy tỷ giá gần nhất tại hoặc trước ngày giá. Khoảng cách lớn nhất quan sát được là 2 ngày. | 0 |
| GPR | Ghép theo `ngay`. | 37 |
| OxCGRT | Tổng hợp theo `ngay` và `thi_truong` trước khi ghép. | 4.518 |
| VIX | Ghép theo `ngay`. Ngày giao dịch có thể khác lịch công bố giá. | 92 |

**Vì sao phải tổng hợp OxCGRT?** Một ngày có nhiều dòng quốc gia. Nếu ghép trực tiếp bằng ngày, một dòng giá sẽ lặp lại theo số quốc gia. Nhóm tính trung bình quốc tế cho Brent và lấy riêng chỉ số Mỹ, Việt Nam cho giá thành phẩm. Cách này tạo một giá trị duy nhất cho mỗi cặp ngày và thị trường.

Các ô không khớp sau khi ghép giữ giá trị thiếu. Chúng được ghi riêng trong `ket_qua/bang/a1_bao_cao_lam_sach.csv`, tách khỏi 302 ô thiếu ban đầu của VIX.

### Quy đổi đơn vị

| Giá gốc | Công thức tính `gia_vnd_lit` |
|---|---|
| Brent, USD/thùng | Giá gốc × tỷ giá USD/VND ÷ 158,987294928 |
| Xăng và diesel Mỹ, USD/gallon Mỹ | Giá gốc × tỷ giá USD/VND ÷ 3,785411784 |
| Xăng và diesel Việt Nam, VND/lít | Giữ nguyên giá gốc |

**Ví dụ** · Ngày 01/08/2018, diesel Mỹ có giá 2,096 USD/gallon và tỷ giá là 23.290 VND/USD. Giá quy đổi bằng `2,096 × 23.290 ÷ 3,785411784 ≈ 12.896 VND/lít`. Bảng sạch giữ cả giá gốc, tỷ giá và ngày áp dụng để kiểm tra lại phép tính.

### Bảng giá sau khi hợp nhất

| Tệp trong `data/processed/` | Số dòng | Nội dung |
|---|---:|---|
| `gia_xang_dau.csv` | 6.940 | Toàn bộ 5 chuỗi giá |
| `gia_dau_tho.csv` | 2.116 | Giá dầu Brent |
| `gia_thanh_pham.csv` | 4.824 | 2.093 phiên cho mỗi chuỗi Mỹ và 319 kỳ cho mỗi chuỗi Việt Nam |

Bảng chung có **22 cột**. Hai bảng con được tách theo loại sản phẩm nên tổng số dòng bằng bảng chung.

<details>
<summary>Tra nhanh 22 cột theo nhóm</summary>

| Nhóm | Tên cột |
|---|---|
| Nhận diện | `ngay`, `ma_chuoi`, `nguon`, `khu_vuc` |
| Phân loại | `loai_san_pham`, `nhom_nhien_lieu`, `thi_truong` |
| Giá và quy đổi | `gia_goc`, `don_vi`, `ngay_ty_gia`, `ty_gia`, `gia_vnd_lit` |
| Chỉ số ngày | `gpr`, `vix`, `stringency`, `so_quoc_gia` |
| Sự kiện và thời gian | `su_kien`, `nam`, `thang` |
| Chỉ số tháng | `gpr_thang`, `vix_thang`, `stringency_thang` |

Xem [từ điển dữ liệu](tai_lieu/tu_dien_du_lieu.md) để tra ý nghĩa, kiểu và đơn vị từng cột.

</details>

---

## Ket qua chinh

**Trong năm sự kiện, giá Brent dao động mạnh gấp 1,22 đến 5,44 lần mức bình thường.** COVID-19 có mức dao động cao nhất. Khi xét 98 tháng, mức thay đổi tuyệt đối trung bình tại Việt Nam bằng **59% mức của Mỹ với xăng** và **71% với diesel**. Riêng trong sự kiện Iran – Hormuz, mức tăng lớn nhất của diesel Việt Nam gấp **1,45 lần** mức tăng ở Mỹ.

Các tỷ số và hệ số tương quan dưới đây làm tròn đến hai chữ số thập phân. Hai tỷ lệ 59% và 71% lấy từ `q5_ty_le_bien_dong_xang_vn_my` và `q5_ty_le_bien_dong_diesel_vn_my` trong mục `ket_qua` của `ket_qua/tom_tat.json`, làm tròn đến phần trăm nguyên. Các bảng B1–B7 cung cấp số liệu chi tiết cho từng phép so sánh.

### Thống kê mô tả

Bảng B1 thống kê giá quy đổi theo VND/lít, làm tròn đến đồng. Có **6.895 quan sát** trong phạm vi nghiên cứu. Chênh lệch 45 dòng so với bảng sạch là các phiên EIA trước 22/08/2018 dùng làm dữ liệu đệm.

| Chuỗi giá | Số quan sát | Trung bình | Trung vị | Thấp nhất | Cao nhất |
|---|---:|---:|---:|---:|---:|
| Brent | 2.101 | 11.503 | 11.455 | 1.346 | 22.893 |
| Xăng Mỹ | 2.078 | 14.255 | 14.045 | 2.703 | 27.619 |
| E5 RON92 Việt Nam | 319 | 20.843 | 20.490 | 10.940 | 31.300 |
| Diesel Mỹ | 2.078 | 16.199 | 15.149 | 3.730 | 36.847 |
| Diesel Việt Nam | 319 | 20.289 | 19.060 | 9.850 | 44.780 |

Mỗi kỳ điều chỉnh của Việt Nam đóng góp một quan sát vào B1. Riêng Q5 tính theo số ngày mà giá có hiệu lực, nên mức trung bình trong hai phép tính có thể khác nhau.

<a name="q1"></a>

### Q1 · Độ biến động Brent so với giai đoạn đối chứng

**Phương pháp** · `bien_dong_theo_su_kien()` sắp xếp giá theo ngày, tính lợi suất log giữa hai phiên liên tiếp rồi nhóm theo sự kiện. Nhóm tính lợi suất trước khi lọc thời gian để giữ được phiên liền trước ngày bắt đầu nghiên cứu.

```text
Lợi suất phiên t    = ln(giá Brent phiên t / giá Brent phiên trước)
Độ biến động quy năm = độ lệch chuẩn mẫu của lợi suất × √252 × 100%
Số lần so với mốc    = độ biến động sự kiện / độ biến động đối chứng
```

Mỗi nhóm cần ít nhất 5 lợi suất hợp lệ. Nếu giá không hợp lệ, chương trình giữ chỗ trống để tránh tính lợi suất xuyên qua phiên thiếu dữ liệu.

| Giai đoạn | Số lợi suất | Độ biến động quy năm | So với đối chứng |
|---|---:|---:|---:|
| Đối chứng | 1.603 | 31,92% | 1,00× |
| COVID-19 | 105 | 173,79% | **5,44×** |
| Nga – Ukraine | 130 | 56,49% | 1,77× |
| Israel – Hamas | 58 | 38,94% | 1,22× |
| Israel – Iran | 8 | 78,06% | 2,45× |
| Iran – Hormuz | 197 | 75,44% | 2,36× |

**Cách đọc** · Trong giai đoạn COVID-19, lấy 173,79% chia cho 31,92% được khoảng **5,44 lần**. Đây là mức cao nhất trong 5 giai đoạn. Israel – Iran đứng thứ hai nhưng chỉ có 8 lợi suất, nên ước lượng dễ bị ảnh hưởng bởi một phiên biến động mạnh.

<a name="q2"></a>

### Q2–Q3 · Brent và các chỉ số bối cảnh

`do_bien_dong_theo_thang()` tính độ biến động Brent cho từng tháng có ít nhất 10 lợi suất. Các chỉ số bối cảnh được lấy trung bình trên những ngày có giá Brent. `tuong_quan_boi_canh()` ghép theo tháng và tính hệ số tương quan Pearson trên các cặp có đủ hai giá trị.

Hệ số Pearson nằm trong khoảng **−1 đến 1**. Giá trị dương cho biết hai đại lượng có xu hướng tăng giảm cùng nhau. Giá trị gần 0 cho thấy liên hệ tuyến tính yếu.

| Chỉ số | Giai đoạn | Số tháng | Pearson | Bỏ tháng 3 và 4/2020 |
|---|---|---:|---:|---:|
| GPR · Rủi ro địa chính trị | 09/2018–11/2026 | 99 | 0,12 | **0,50** |
| VIX · Biến động tài chính | 09/2018–11/2026 | 99 | **0,60** | 0,39 |
| OxCGRT · Chính sách phòng dịch quốc tế | 01/2020–12/2022 | 36 | 0,28 | −0,01 |

**Q2** · Trong toàn mẫu, độ biến động Brent có tương quan với VIX cao hơn GPR. Khi loại hai tháng 3 và 4/2020, thứ tự đảo ngược. Kết luận về chỉ số nào liên hệ chặt hơn với Brent phụ thuộc vào việc có tính hai tháng này hay không.

**Q3** · Hệ số với chỉ số chính sách phòng dịch giảm từ 0,28 xuống gần 0 sau khi bỏ hai tháng trên. OxCGRT chỉ có 36 tháng dữ liệu nên cần chú ý khác biệt về thời gian khi so với GPR và VIX.

<a name="q4"></a>

### Q4 · So sánh mức tăng và giảm giá trong sự kiện

Nhóm so sánh xăng với xăng, diesel với diesel. Mỗi cặp có hai kết quả riêng cho chiều tăng và chiều giảm. Bảng B3 giữ cả hai chiều, còn bảng dưới đây chọn chiều mà Brent biến động mạnh hơn so với giá trước sự kiện.

```mermaid
flowchart TD
    M["Giá Mỹ · Trung bình trượt 7 phiên"] --> A["Lấy giá mốc riêng cho mỗi thị trường"]
    V["Giá Việt Nam · Theo kỳ điều chỉnh"] --> A
    A --> B["Tính phần trăm thay đổi từ mốc"]
    B --> C["Tìm mức tăng và giảm lớn nhất"]
    C --> D["Ghép theo sự kiện, nhiên liệu và chiều"]
    D --> E["Tính tỷ số Việt Nam/Mỹ và chênh lệch"]
    F["Chiều biến động lớn hơn của Brent"] --> G["Chọn 10 kết quả chính"]
    E --> G
```

**Quy tắc chọn mốc và cực trị**

1. Chọn giá hợp lệ gần nhất **trước** sự kiện. Tuổi mốc tối đa là 7 ngày với Mỹ và 30 ngày với Việt Nam.
2. Tính phần trăm thay đổi so với mốc. Tìm mức tăng lớn nhất và độ lớn của mức giảm lớn nhất trong từng thị trường. Cần ít nhất 2 quan sát Mỹ và 1 quan sát Việt Nam.
3. Chia mức biến động Việt Nam cho mức tương ứng ở Mỹ. Nếu mức Mỹ bằng 0 hoặc dưới 2%, bảng B3 ghi trạng thái và để trống tỷ số để tránh phép chia không ổn định.

| Sự kiện | Chiều chính | Xăng VN | Xăng Mỹ | VN/Mỹ | Diesel VN | Diesel Mỹ | VN/Mỹ |
|---|---|---:|---:|---:|---:|---:|---:|
| COVID-19 | Giảm | 44,86% | 67,04% | 0,67 | 40,45% | 59,80% | 0,68 |
| Nga – Ukraine | Tăng | 22,60% | 62,70% | 0,36 | 44,28% | 82,71% | 0,54 |
| Israel – Hamas | Giảm | 12,72% | 16,08% | 0,79 | 19,42% | 18,82% | **1,03** |
| Israel – Iran | Tăng | 6,01% | 14,73% | 0,41 | 8,19% | 14,18% | 0,58 |
| Iran – Hormuz | Tăng | 54,25% | 86,40% | 0,63 | 132,38% | 91,30% | **1,45** |

**Ví dụ với xăng trong giai đoạn COVID-19** · Giá E5 RON92 từ 19.840 đồng/lít ngày 15/01/2020 xuống 10.940 đồng/lít ngày 28/04/2020. Mức giảm là `(19.840 − 10.940) / 19.840 × 100% = 44,86%`. So với mức giảm 67,04% ở Mỹ, tỷ số là **0,67** và chênh lệch là **−22,18 điểm phần trăm**.

Trong **8/10** trường hợp, mức thay đổi ở Việt Nam nhỏ hơn Mỹ. Hai ngoại lệ đều là diesel. Đáng chú ý, trong giai đoạn Iran – Hormuz, giá diesel Việt Nam tăng mạnh hơn Mỹ trong khi mức tăng của xăng Việt Nam chỉ bằng 0,63 lần Mỹ.

<a name="q5"></a>

### Q5 · Tương quan giá theo tháng và các chỉ số bất ổn

| Cần tìm hiểu | Cách tính | Kết quả |
|---|---|---|
| Hai thị trường tăng, giảm cùng chiều đến đâu? | Tương quan của phần trăm thay đổi giá, cùng tháng và trễ một tháng | B4 |
| Giá biến động mạnh hơn khi chỉ số bất ổn cao hơn không? | Tương quan giữa độ lớn thay đổi giá và từng chỉ số | B6 |
| Mức biến động khác nhau thế nào giữa hai nhóm tháng? | So sánh trung bình của mức thay đổi tuyệt đối theo nhóm và tính tỷ số Việt Nam/Mỹ | B7 và H5 |

#### So sánh cùng tháng và trễ một tháng

`gia_trung_binh_thang()` lấy trung bình các phiên giao dịch Mỹ. Với Việt Nam, chương trình giữ giá công bố gần nhất cho từng ngày đến kỳ điều chỉnh kế tiếp rồi mới lấy trung bình. Ví dụ, một mức giá áp dụng 20 ngày có trọng số gấp đôi mức giá áp dụng 10 ngày.

Hai bảng được ghép theo tháng. Sau khi loại tháng biên không đầy đủ, `bang_thay_doi_gia_theo_thang()` tính `(giá tháng này / giá tháng trước − 1) × 100%`.

| Cặp so sánh | Khoảng tháng của Việt Nam | Số cặp | Xăng | Diesel |
|---|---|---:|---:|---:|
| Việt Nam tháng t và Mỹ tháng t | 10/2018–11/2026 | 98 | **0,68** | **0,77** |
| Việt Nam tháng t và Mỹ tháng t−1 | 11/2018–11/2026 | 97 | 0,50 | 0,51 |

Tương quan cùng tháng cao hơn ở cả hai nhiên liệu. So sánh này chưa xác định được giá Việt Nam thay đổi sau giá Mỹ bao nhiêu ngày.

#### So sánh độ lớn thay đổi với GPR, VIX và OxCGRT

`tuong_quan_bat_on()` lấy **giá trị tuyệt đối** của phần trăm thay đổi giá để đo độ lớn, bất kể tăng hay giảm. Chỉ số tháng được tính từ tất cả ngày có dữ liệu của từng nguồn. Với OxCGRT, mỗi thị trường dùng chỉ số chính sách của chính quốc gia đó.

| Chỉ tiêu | Xăng Mỹ | Xăng Việt Nam | Diesel Mỹ | Diesel Việt Nam |
|---|---:|---:|---:|---:|
| Thay đổi tuyệt đối trung bình mỗi tháng | 8,70% | 5,17% | 8,27% | 5,87% |
| Tương quan với GPR · 98 tháng | 0,16 | 0,21 | 0,34 | 0,44 |
| Tương quan với VIX · 98 tháng | 0,61 | 0,42 | 0,46 | 0,28 |
| Tương quan với OxCGRT · 36 tháng | 0,15 | 0,06 | −0,11 | 0,14 |

Xét trên 98 tháng, mức thay đổi tuyệt đối trung bình ở Việt Nam bằng **0,59 lần** Mỹ đối với xăng và **0,71 lần** đối với diesel. Với cả hai nhiên liệu, tương quan với GPR cao hơn ở Việt Nam, còn tương quan với VIX cao hơn ở Mỹ.

#### Tháng bất ổn cao và tháng bình thường

Bảng B7 có **12 dòng** ứng với 3 chỉ số × 2 nhóm nhiên liệu × 2 nhóm tháng. Phương thức `so_sanh_thang_bat_on_cao()` dùng hai tham số trong [cau_hinh.yaml](cau_hinh.yaml).

1. **Chia nhóm** · Với từng chỉ số, các tháng vượt phân vị 75 (`phan_vi_bat_on: 0.75`) thuộc nhóm cao. Các tháng còn lại có đủ dữ liệu thuộc nhóm bình thường.
2. **Kiểm tra số tháng** · Mỗi thị trường cần ít nhất 6 tháng trong nhóm (`min_thang_nhom: 6`). Nếu thiếu, B7 ghi `khong_du_du_lieu` và để trống các giá trị tính toán.
3. **Tính tỷ số** · Lấy trung bình mức thay đổi tuyệt đối của giá Việt Nam chia cho trung bình tương ứng của Mỹ. Chỉ tính khi hai thị trường có cùng tập tháng và mẫu số lớn hơn 0.

**Cách đọc H5** · Ba phần của hình lần lượt ứng với GPR, VIX và OxCGRT. Với từng nhiên liệu, hai cột xanh biểu diễn Mỹ, hai cột cam biểu diễn Việt Nam. Màu nhạt chỉ tháng bình thường, màu đậm chỉ tháng bất ổn cao. Mũi tên phía trên các cột cho biết tỷ số Việt Nam/Mỹ thay đổi theo hướng nào.

| Chỉ số | Nhiên liệu | Mỹ · bình thường → cao | Việt Nam · bình thường → cao | VN/Mỹ · bình thường → cao |
|---|---|---:|---:|---:|
| GPR · 25/98 tháng cao | Xăng | 8,15% → 10,30% | 4,67% → 6,62% | 0,57 → **0,64** |
| GPR | Diesel | 7,46% → 10,65% | 5,15% → 7,98% | 0,69 → **0,75** |
| VIX · 25/98 tháng cao | Xăng | 6,39% → 15,42% | 4,03% → 8,50% | 0,63 → **0,55** |
| VIX | Diesel | 6,16% → 14,45% | 4,81% → 8,97% | 0,78 → **0,62** |
| OxCGRT · 9/36 tháng cao | Xăng | 9,34% → 17,81% | 6,42% → 5,35% | — |
| OxCGRT | Diesel | 10,27% → 12,10% | 6,58% → 5,64% | — |

- **GPR** · Trong 25 tháng GPR cao, xăng Việt Nam biến động trung bình 6,62% và xăng Mỹ 10,30%. Tỷ số tương ứng là **0,64**, cao hơn mức **0,57** của 73 tháng bình thường.
- **VIX** · Mức biến động của xăng tăng ở cả hai nước, nhưng tăng nhanh hơn tại Mỹ. Vì vậy, tỷ số Việt Nam/Mỹ giảm từ **0,63 xuống 0,55**. Diesel cũng có xu hướng này.
- **OxCGRT** · Cả hai nước đều có 9 tháng thuộc nhóm cao, nhưng các tháng cụ thể khác nhau. B7 ghi `thang_cao_khac_nhau` và H5 không hiển thị tỷ số cho hai nhóm tháng này.

### Giới hạn của phân tích

- **Khác loại giá** · Giá giao ngay tại New York Harbor và giá bán lẻ Việt Nam khác nhau về thị trường và cách hình thành giá. Tỷ số Q4 so sánh mức thay đổi của hai chuỗi quan sát.
- **Khác tần suất** · Giá Việt Nam chỉ ghi nhận theo kỳ điều chỉnh. Hai thị trường có thể đạt cực trị vào các ngày khác nhau. Riêng giai đoạn Israel – Iran chỉ có một kỳ điều chỉnh tại Việt Nam.
- **Phạm vi mẫu** · Nhóm chọn 5 khoảng sự kiện cụ thể. Đổi ngày bắt đầu hoặc kết thúc có thể thay đổi mức cực trị và nhóm đối chứng.
- **Diễn giải tương quan** · Q2, Q3 và Q5 mô tả quan hệ tuyến tính. Các kết quả này chưa đủ để kết luận một chỉ số gây ra thay đổi giá.
- **Nhóm tháng bất ổn cao** · Kết quả B7 phụ thuộc ngưỡng phân vị 75. Nhóm OxCGRT chỉ có 9 tháng cao trên mỗi thị trường nên chỉ mang tính tham khảo.

### Tra cứu tệp kết quả

Các bảng nằm trong `ket_qua/bang/`, hình PNG nằm trong `ket_qua/hinh/`. Tên tệp được khai báo trong [cau_hinh.yaml](cau_hinh.yaml).

| Nội dung | Bảng CSV | Biểu đồ PNG |
|---|---|---|
| Kiểm tra làm sạch | `a1_bao_cao_lam_sach.csv` | — |
| Thống kê và diễn biến giá | `b1_thong_ke_mo_ta_gia.csv` | `h1_dien_bien_gia.png` |
| Q1 | `b2_bien_dong_brent_theo_su_kien.csv` | `h2_bien_dong_brent.png` |
| Q2–Q3 | `b5_tuong_quan_boi_canh_brent.csv` | `h3_tuong_quan_boi_canh_brent.png` |
| Q4 | `b3_ty_so_tang_giam_vn_us.csv` | `h4_muc_tang_giam_vn_us.png` |
| Q5 · Tương quan giá | `b4_tuong_quan_gia_vn_us.csv` | — |
| Q5 · Tương quan với bất ổn | `b6_tuong_quan_boi_canh_vn_us.csv` | — |
| Q5 · Tháng bất ổn cao | `b7_bat_on_cao_binh_thuong_vn_us.csv` | `h5_bat_on_cao_vn_us.png` |

Tệp `ket_qua/tom_tat.json` có 13 khóa cấp cao nhất. Mở `thong_ke_lam_sach` để xem bốn nhóm lỗi, `ket_qua` để tra 44 chỉ tiêu và `bang`, `hinh` để tìm đường dẫn đầu ra.

---

## Moi truong

[requirements.txt](requirements.txt) ghim phiên bản thư viện cho Python 3.14. Nhóm ghi nhận các môi trường sau.

| Mục đích | Phiên bản Python | Hệ điều hành |
|---|---|---|
| Chạy toàn bộ dự án | 3.14.4 | Ubuntu 26.04.1 LTS |
| Kiểm thử | 3.14.7 | Windows 11 |
| Đối chiếu 8 bảng CSV, 5 hình PNG và 44 chỉ tiêu | 3.12.3 | Ubuntu 24.04.5 LTS |

| Nhóm | Thư viện | Công việc |
|---|---|---|
| Xử lý dữ liệu | pandas, NumPy, python-calamine | Đọc CSV, Excel, xử lý chuỗi thời gian và tính thống kê |
| Cấu hình | PyYAML, python-dotenv | Đọc YAML và khóa EIA khi tải lại dữ liệu |
| Thu thập | requests, Playwright, Beautiful Soup, lxml | Gọi API và thu thập bảng giá trong notebook 1.0 |
| Trực quan và khảo sát | Matplotlib, ipykernel | Vẽ biểu đồ và chạy mã Python trong notebook |
| Kiểm thử | pytest | Kiểm tra từng mô-đun bằng dữ liệu mẫu |

### Kiểm thử

```bash
python -m pytest -q
```

Chạy lệnh trên từ thư mục gốc. Bộ kiểm thử chỉ dùng [dữ liệu mẫu](tests/du_lieu_mau/), không cần mạng hoặc thư mục `data/`. Kết quả lần kiểm tra gần nhất là **24/24 kiểm thử đạt**.

| Tệp | Số kiểm thử | Nội dung tiêu biểu |
|---|---:|---|
| [test_nap.py](tests/test_nap.py) | 3 | Tệp thiếu, cột thiếu và ký hiệu thiếu của VIX |
| [test_lam_sach.py](tests/test_lam_sach.py) | 7 | Ba ca biên, ghép bảng, tỷ giá và thống kê lỗi |
| [test_phan_tich.py](tests/test_phan_tich.py) | 10 | Đối chiếu phép tính thủ công, cực trị, tương quan, mẫu số bằng 0 và nhóm tháng bất ổn cao |
| [test_bieu_do.py](tests/test_bieu_do.py) | 4 | Dữ liệu rỗng, bảng giá dạng dọc, tên PNG theo cấu hình và nhãn tỷ số H5 |

**Đối chiếu mục 5.5** · Sáu hàm công khai có 16 kiểm thử trực tiếp. Tám kiểm thử còn lại kiểm tra các phương thức phân tích và biểu đồ, gồm 3 ca B7 và 1 ca H5.

| Hàm công khai | Số ca | Ca thường và ca biên tiêu biểu |
|---|---:|---|
| `nap_du_lieu` | 3 | Nạp đủ sáu nguồn, thiếu tệp, thiếu cột bắt buộc |
| `lam_sach` | 5 | Quy đổi và ghép bảng, bảng rỗng, thiếu cột, cột toàn giá trị thiếu |
| `thong_ke_lam_sach` | 2 | Đối chiếu tính tay và đếm ký hiệu thiếu của VIX |
| `tong_hop` | 2 | Thống kê theo nhóm và cột nhóm không tồn tại |
| `tra_loi_cau_hoi` | 2 | Kiểm tra kết quả Q5 và đầu vào rỗng |
| `ve_bieu_do` | 2 | Xuất đủ 5 PNG theo YAML và xử lý bảng rỗng |

Ba ca biên bắt buộc của `lam_sach` đều dùng `pytest.raises` để kiểm tra đúng loại ngoại lệ. Tất cả 13 tệp trong `tests/du_lieu_mau/` đều nhỏ hơn 100 KB.

Kiểm thử bất biến `test_thong_ke_lam_sach_tinh_tay` đối chiếu kết quả với đáp án tính tay trên [tệp mẫu 13 dòng](tests/du_lieu_mau/bang_tho_loi.csv). Tệp này có 1 ô thiếu, 1 dòng trùng, 2 ô sai kiểu và 10 ô cần chuẩn hóa.

Để kiểm tra riêng một mô-đun, dùng `python -m pytest tests/test_phan_tich.py -q`. Khi chạy với dữ liệu đầy đủ, đối chiếu thêm số dòng trong `tom_tat.json`, 8 tệp CSV và 5 hình PNG với [bảng đầu ra](#tra-cứu-tệp-kết-quả).

### Xử lý lỗi thường gặp

| Dấu hiệu | Cách kiểm tra |
|---|---|
| Báo thiếu tệp khi chạy `nap` | Đối chiếu 6 đường dẫn trong [nguồn dữ liệu](#nguon-du-lieu), đặc biệt các tệp `page_*.json`. |
| Không đọc được `bang_tho.csv` hoặc `gia_xang_dau.csv` | Chạy lại `nap` rồi `lam-sach`, hoặc chạy `tat-ca` để tạo lại các bảng. |
| Báo thiếu `gasoline_us` hoặc `diesel_us` | Kiểm tra bộ EIA có đủ 3 chuỗi. Bộ mẫu trong `tests/` có cả 3 chuỗi nhưng chỉ dùng cho kiểm thử. Để tái tạo Q5, dùng bộ dữ liệu đầy đủ. |
| Notebook không tìm thấy mô-đun | Mở từ thư mục gốc hoặc `notebooks/`, chọn kernel của `.venv` và chạy lại ô thiết lập đầu tiên. |
| Kết quả cũ sau khi sửa cấu hình | Chạy `tat-ca` và kiểm tra thời điểm ghi trong `ket_qua/nhat_ky.log`. |

[↑ Về đầu trang](#dau-trang)
