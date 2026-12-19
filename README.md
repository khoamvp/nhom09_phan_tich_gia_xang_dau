# Phân tích biến động giá dầu thô và giá xăng dầu thành phẩm (2018–2026)

![Python](https://img.shields.io/badge/Python-3.14-blue) ![Pandas](https://img.shields.io/badge/Data-Pandas-150458) ![NumPy](https://img.shields.io/badge/Analysis-NumPy-013243) ![Tests](https://img.shields.io/badge/pytest-23%20passed-brightgreen) ![Status](https://img.shields.io/badge/Status-Final-success)

Đồ án cuối kỳ **MTH10605 – Python cho Khoa học Dữ liệu**, nhóm 09. Dự án xây dựng pipeline nạp, làm sạch, hợp nhất, phân tích và trực quan hóa giá dầu thô Brent, giá xăng/diesel giao ngay tại New York Harbor và giá bán lẻ xăng/diesel tại Việt Nam qua các cú sốc kinh tế – địa chính trị.

| 6 bộ dữ liệu | 236.985 dòng thô | 6.940 dòng giá sạch | 5 sự kiện | 3 chỉ số bối cảnh | 5 câu hỏi nhỏ |
| :---: | :---: | :---: | :---: | :---: | :---: |
| JSON, CSV, Excel | 7 cột chung | 5 loại giá, 22 cột | 2020, 2022, 2023, 2025, 2026 | GPR, VIX, OxCGRT | Q1–Q5 |

> Mô tả chi tiết từng cột dữ liệu ở [`tai_lieu/tu_dien_du_lieu.md`](tai_lieu/tu_dien_du_lieu.md). Mọi con số trong README lấy từ lần chạy `python chay.py --giai-doan tat-ca` và trùng với `ket_qua/tom_tat.json`.

**Mục lục**

- [Cau hoi phan tich](#cau-hoi-phan-tich)
  - [1. Mục tiêu và phạm vi](#cau-hoi-phan-tich-01)
  - [2. Đối tượng nghiên cứu](#cau-hoi-phan-tich-02)
  - [3. Các cửa sổ sự kiện](#cau-hoi-phan-tich-03)
- [Nguon du lieu](#nguon-du-lieu)
  - [1. Danh sách nguồn và cách lấy](#nguon-du-lieu-01)
  - [2. Thu thập EIA và PVOIL](#nguon-du-lieu-02)
  - [3. Cấu trúc sáu bảng đầu vào](#nguon-du-lieu-03)
  - [4. Kiểm tra năm điều kiện dữ liệu](#nguon-du-lieu-04)
- [Cach chay](#cach-chay)
  - [1. Chuẩn bị môi trường và dữ liệu](#cach-chay-01)
  - [2. Chạy pipeline và kiểm thử](#cach-chay-02)
  - [3. Notebook khảo sát](#cach-chay-03)
- [Cau truc thu muc](#cau-truc-thu-muc)
  - [1. Kiến trúc xử lý tổng thể](#cau-truc-thu-muc-01)
  - [2. Cây thư mục](#cau-truc-thu-muc-02)
  - [3. Điểm vào chay.py](#cau-truc-thu-muc-03)
- [Danh sach lop](#danh-sach-lop)
  - [1. Bảng lớp](#danh-sach-lop-01)
  - [2. Phương thức chính của từng lớp](#danh-sach-lop-02)
  - [3. Kỹ thuật OOP theo mục 5.1](#danh-sach-lop-03)
  - [4. Sáu hàm công khai](#danh-sach-lop-04)
- [Quyet dinh lam sach du lieu](#quyet-dinh-lam-sach-du-lieu)
  - [1. Bảng khuyết tật và cách xử lý](#quyet-dinh-lam-sach-du-lieu-01)
  - [2. Thứ tự làm sạch từng nguồn](#quyet-dinh-lam-sach-du-lieu-02)
  - [3. Hợp nhất: concat trước, merge sau](#quyet-dinh-lam-sach-du-lieu-03)
  - [4. Quy đổi đơn vị và phân loại](#quyet-dinh-lam-sach-du-lieu-04)
  - [5. Schema sạch và ba file đầu ra](#quyet-dinh-lam-sach-du-lieu-05)
- [Ket qua chinh](#ket-qua-chinh)
  - [Q1. Brent biến động gấp bao nhiêu lần trong từng sự kiện](#ket-qua-chinh-01)
  - [Q2 và Q3. Biến động Brent có đi kèm GPR, VIX và OxCGRT cao không](#ket-qua-chinh-02)
  - [Q4. Giá Việt Nam tăng giảm bằng bao nhiêu phần giá Mỹ trong từng sự kiện](#ket-qua-chinh-03)
  - [Q5. Giá Việt Nam đi cùng chiều Mỹ và phản ứng với bất ổn thế nào theo tháng](#ket-qua-chinh-04)
  - [Trả lời câu hỏi chính](#ket-qua-chinh-05)
  - [Giới hạn của kết quả](#ket-qua-chinh-06)
  - [Bảng kết quả, biểu đồ và tom_tat.json](#ket-qua-chinh-07)
- [Moi truong](#moi-truong)
  - [1. Phiên bản và thư viện](#moi-truong-01)
  - [2. Kiểm thử](#moi-truong-02)
  - [3. Kiểm tra tái lập](#moi-truong-03)

---

<a name="cau-hoi-phan-tich"></a>

## Cau hoi phan tich

<a name="cau-hoi-phan-tich-01"></a>

### 1. Mục tiêu và phạm vi

Dự án có hai hướng nghiên cứu:  
(1) Đánh giá độ biến động của dầu thô trong các cú sốc lớn và mối tương quan với bối cảnh bất ổn.  
(2) So sánh mức biến động của các sản phẩm nhiên liệu tương ứng giữa Mỹ và Việt Nam.  
Sử dụng thống kê mô tả, chuỗi thời gian và tương quan; không dự báo, không hồi quy, không kiểm định giả thuyết và không khẳng định quan hệ nhân quả.

**Câu hỏi chính:** Trong giai đoạn 22/08/2018–10/12/2026, các cú sốc kinh tế – địa chính trị làm giá dầu Brent biến động mạnh gấp bao nhiêu lần giai đoạn bình thường, và giá bán lẻ xăng E5 RON92, diesel 0.05S tại Việt Nam biến động bằng bao nhiêu phần so với giá giao ngay tương ứng tại New York Harbor, trong các cú sốc cũng như khi mức bất ổn địa chính trị, tài chính và dịch bệnh tăng cao?

Câu hỏi chính có ba vế:

- **(A)** Các cú sốc làm giá Brent biến động mạnh gấp bao nhiêu lần giai đoạn bình thường.
- **(B)** Trong các cú sốc, giá bán lẻ Việt Nam biến động bằng bao nhiêu phần giá giao ngay New York Harbor.
- **(C)** Khi bất ổn địa chính trị (GPR), tài chính (VIX) và dịch bệnh (OxCGRT) tăng cao, giá Việt Nam phản ứng khác Mỹ thế nào.

| Mã | Vế | Câu hỏi nhỏ | Dữ liệu | Phương pháp | Phương thức trong `PhanTichGia` |
|---|---|---|---|---|---|
| Q1 | A | Trong từng sự kiện, độ biến động của giá Brent gấp bao nhiêu lần giai đoạn đối chứng? | Brent, 5 cửa sổ sự kiện | Lợi suất log, độ biến động quy năm, tỷ số sự kiện/đối chứng | `bien_dong_theo_su_kien` |
| Q2 | A | Những tháng rủi ro địa chính trị (GPR) và bất ổn tài chính (VIX) cao có đi kèm biến động Brent cao không? | Brent, GPR, VIX | Độ biến động tháng, trung bình chỉ số tháng, Pearson; tính lại khi bỏ 03–04/2020 | `tuong_quan_boi_canh` |
| Q3 | A | Trong 2020–2022, mức nghiêm ngặt chống dịch toàn cầu (OxCGRT) có đi kèm biến động Brent cao không? | Brent, OxCGRT quốc tế | Như Q2, chỉ các tháng có dữ liệu, không điền 0 | `tuong_quan_boi_canh` |
| Q4 | B | Trong từng sự kiện, mức tăng hoặc giảm **lớn nhất** của giá bán lẻ E5 RON92, diesel 0.05S Việt Nam bằng bao nhiêu phần mức tương ứng của giá giao ngay New York Harbor? | PVOIL, EIA thành phẩm, tỷ giá | Giá mốc trước sự kiện, cực trị %, tỷ số VN/Mỹ; số chính theo hướng chính của Brent | `tinh_ty_so_bien_dong` |
| Q5 | C | Theo tháng, giá Việt Nam đi cùng chiều Mỹ đến mức nào (cùng tháng, trễ 1 tháng), và khi GPR, VIX, Stringency tăng cao thì biến động giá VN tăng theo bằng bao nhiêu phần so với Mỹ? | PVOIL, EIA thành phẩm, GPR, VIX, OxCGRT USA/VNM | Trung bình tháng theo số ngày hiệu lực, % thay đổi, Pearson | `tuong_quan_gia`, `tuong_quan_bat_on` |

| Cụm chữ trong câu hỏi chính | Trả lời trực tiếp | Giải thích thêm |
|---|---|---|
| "biến động mạnh gấp bao nhiêu lần giai đoạn bình thường" | Q1 | Q2, Q3: biến động đó đi kèm loại bất ổn nào |
| "bằng bao nhiêu phần … trong các cú sốc" | Q4 | Q5: mức so sánh lúc bình thường |
| "khi mức bất ổn địa chính trị, tài chính và dịch bệnh tăng cao" | Q5 | GPR = địa chính trị, VIX = tài chính, OxCGRT = dịch bệnh |

```mermaid
flowchart TD
    A["Câu hỏi chính"] --> B["Vế A: Brent biến động gấp bao nhiêu lần"]
    A --> C["Vế B: VN bằng bao nhiêu phần Mỹ trong cú sốc"]
    A --> D["Vế C: VN so với Mỹ khi bất ổn tăng cao"]
    B --> Q1["Q1: Tỷ số volatility sự kiện / đối chứng"]
    Q1 -.-> Q2["Q2: GPR, VIX và volatility Brent"]
    Q1 -.-> Q3["Q3: OxCGRT và volatility Brent"]
    C --> Q4["Q4: Tỷ số tăng giảm VN / Mỹ theo sự kiện"]
    D --> Q5["Q5: Cùng chiều, trễ 1 tháng, mức phản ứng với GPR, VIX, Stringency"]
    Q5 -.-> Q4
```

<a name="cau-hoi-phan-tich-02"></a>

### 2. Đối tượng nghiên cứu

| Mã chuỗi | Loại sản phẩm | Thị trường | Đơn vị gốc | Số quan sát sạch |
|---|---|---|---|---:|
| `brent` | Dầu thô | Quốc tế | USD/thùng | 2.116 |
| `gasoline_us` | Xăng thành phẩm giao ngay | New York Harbor | USD/gallon Mỹ | 2.093 |
| `diesel_us` | Diesel thành phẩm giao ngay | New York Harbor | USD/gallon Mỹ | 2.093 |
| `e5_ron92` | Xăng E5 RON92 bán lẻ | Việt Nam | VND/lít | 319 |
| `diesel_vn` | Diesel 0.05S bán lẻ | Việt Nam | VND/lít | 319 |

Brent là chuẩn giá dầu thô; xăng và diesel là thành phẩm lọc dầu. Giá New York Harbor là giá giao ngay tại một thị trường cụ thể, **không phải giá bán lẻ Mỹ hay giá nhập khẩu Việt Nam**. Giá Việt Nam chỉ thay đổi vào ngày điều chỉnh (trung vị 7 ngày một lần), nên số quan sát ít hơn nhiều so với giá Mỹ theo phiên.

<a name="cau-hoi-phan-tich-03"></a>

### 3. Các cửa sổ sự kiện

| Mã sự kiện | Bắt đầu (bao gồm) | Kết thúc (bao gồm) | Số lợi suất Brent |
|---|---|---|---:|
| `covid_2020` | 2020-01-30 | 2020-06-30 | 105 |
| `nga_ukraine_2022` | 2022-02-24 | 2022-08-31 | 130 |
| `israel_hamas_2023` | 2023-10-07 | 2023-12-31 | 58 |
| `israel_iran_2025` | 2025-06-13 | 2025-06-24 | 8 |
| `iran_hormuz_2026` | 2026-02-28 | 2026-12-10 | 197 |
| `doi_chung` | Các ngày ngoài năm cửa sổ | Trong phạm vi nghiên cứu | 1.603 |

Ba cú sốc chính là COVID-19 (2020), Nga – Ukraine (2022) và Iran – Hormuz (2026); Israel – Hamas (2023) và Israel – Iran (2025) là hai sự kiện phụ dùng cùng phương pháp. Cửa sổ `iran_hormuz_2026` kết thúc ở mốc chốt dữ liệu 10/12/2026, không phải ngày sự kiện chấm dứt. Mọi mốc khai báo trong `cau_hinh.yaml`; `CauHinh.kiem_tra()` chặn cửa sổ chồng lấn hoặc ngày bắt đầu sau ngày kết thúc.

---

<a name="nguon-du-lieu"></a>

## Nguon du lieu

<a name="nguon-du-lieu-01"></a>

### 1. Danh sách nguồn và cách lấy

| Dataset / liên kết | Cách lấy | Vị trí cục bộ (tính từ gốc repo) | Kích thước | Vai trò |
|---|---|---|---:|---|
| [EIA Open Data](https://www.eia.gov/opendata/) | REST API phân trang, JSON | `data/raw/eia/page_*.json` | 7 trang, 6.302 dòng | 3 chuỗi giá quốc tế theo phiên |
| [PVOIL – Bảng giá xăng dầu](https://www.pvoil.com.vn/bang-gia-xang-dau) | Playwright + `fetch()` theo ngày, phân tích HTML, pivot, lưu CSV | `data/raw/raw_pvoil_oilprice.csv` | 319 ngày | Giá bán lẻ VN (E5 RON92, diesel 0.05S) |
| Tỷ giá USD/VND theo ngày | Tải CSV từ [Investing.com](https://vn.investing.com/currencies/usd-vnd-historical-data) | `data/raw/usd_vnd.csv` | 2.338 ngày | Quy đổi giá Mỹ sang VND |
| [GPR Excel](https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls) | Tải `.xls` | `data/external/gpr_daily_recent.xls` | 3,2 MB | Chỉ số rủi ro địa chính trị ngày |
| [OxCGRT CSV](https://raw.githubusercontent.com/OxCGRT/covid-policy-dataset/main/data/OxCGRT_compact_national_v1.csv) | Tải trực tiếp | `data/external/OxCGRT_compact_national_v1.csv` | **42 MB** | Stringency Index theo ngày và quốc gia |
| [FRED VIXCLS](https://fred.stlouisfed.org/series/VIXCLS) | Tải CSV | `data/external/vix.csv` | 9.637 ngày | Chỉ số biến động CBOE VIX theo ngày |

**Nguồn gốc và giấy phép:** EIA là dữ liệu công của chính phủ Mỹ; [GPR – Caldara & Iacoviello](https://www.matteoiacoviello.com/gpr.htm) công bố cho nghiên cứu; [OxCGRT](https://github.com/OxCGRT/covid-policy-dataset) theo giấy phép CC BY 4.0; [FRED – VIXCLS](https://fred.stlouisfed.org/series/VIXCLS) (dữ liệu CBOE, ghi nguồn). Bảng giá PVOIL là thông tin công khai trên website doanh nghiệp, do nhóm tự thu thập. Dữ liệu Investing.com chỉ dùng cho mục đích học tập, không phân phối lại. Không có dữ liệu định danh cá nhân.

<a name="nguon-du-lieu-02"></a>

### 2. Thu thập EIA và PVOIL

Mã thu thập nằm trong [`notebooks/1.0-khao-sat-ban-dau.ipynb`](notebooks/1.0-khao-sat-ban-dau.ipynb) (chỉ chạy khi đặt `THU_THAP_LAI = True`); pipeline `chay.py` **không gọi mạng**, chỉ đọc bản lưu cục bộ (bộ đệm) trong `data/raw/`.

| Series ID EIA | Mã chuẩn | Nội dung |
|---|---|---|
| `RBRTE` | `brent` | Europe Brent Spot Price FOB |
| `EER_EPMRU_PF4_Y35NY_DPG` | `gasoline_us` | New York Harbor Conventional Gasoline Regular |
| `EER_EPD2DXL0_PF4_Y35NY_DPG` | `diesel_us` | New York Harbor Ultra-Low Sulfur No. 2 Diesel |

- **EIA:** endpoint `https://api.eia.gov/v2/petroleum/pri/spt/data/`, lọc 3 series, từ 01/08/2018 (lấy dư 3 tuần trước mốc nghiên cứu để tính lợi suất ngày đầu). Phân trang `length = 1000`, tăng `offset` đến khi đủ `response.total`; lưu nguyên JSON từng trang (7 trang). Cần API key miễn phí đặt trong `.env` (`EIA_API_KEY`), không commit key.
- **PVOIL:** Playwright mở trang bảng giá, lấy danh sách ngày từ `#ddlpricedate option`, gọi `https://www.pvoil.com.vn/api/oilprice/load-view?date=` cho từng ngày, phân tích HTML bằng BeautifulSoup, chuẩn hóa tên mặt hàng thành tên cột không dấu rồi pivot sang bảng ngang (1 ngày × 10 mặt hàng) và lưu CSV. Có nghỉ ngẫu nhiên 1,5–3 giây giữa các lần gọi; dừng khi bị từ chối truy cập (HTTP 401/403/429).

<a name="nguon-du-lieu-03"></a>

### 3. Cấu trúc sáu bảng đầu vào

| Nguồn | Cột gốc được đọc | Một dòng biểu diễn | Số dòng thô | Định dạng ngày |
|---|---|---|---:|---|
| EIA | `period`, `series`, `value`, `units` | Một giá trong một phiên | 6.302 | `%Y-%m-%d` |
| PVOIL | `date`, `xang_e5_ron_92_ii`, `dau_do_0_05s_ii` (2 trong 10 cột giá) | Một ngày điều chỉnh giá | 319 → 638 sau `melt` | `%Y-%m-%d` |
| Tỷ giá | `Ngày`, `Lần cuối` (dấu phẩy hàng nghìn) | Tỷ giá một ngày | 2.338 | `%d/%m/%Y` |
| GPR | `DAY`, `GPRD` | Chỉ số toàn cầu một ngày | 15.310 | `%Y%m%d` |
| OxCGRT | `Date`, `CountryCode`, `Jurisdiction`, `StringencyIndex_Average` | Một quốc gia, một ngày (185 nước, 2020–2022) | 202.760 | `%Y%m%d` |
| VIX | `observation_date`, `VIXCLS` | Chỉ số một ngày (`.` là ngày nghỉ) | 9.637 | `%Y-%m-%d` |

EIA là bảng dọc (mỗi dòng một giá), CSV giá VN là bảng ngang (mỗi loại xăng một cột) nên `NapGiaVietNam` dùng `melt()` để chuyển về dạng dọc. Mọi bộ nạp trả cùng 7 cột `nguon, tep, ngay, chuoi, gia_tri, don_vi, khu_vuc`, giữ giá trị dạng chuỗi gốc để bước làm sạch đếm khuyết tật.

<a name="nguon-du-lieu-04"></a>

### 4. Kiểm tra năm điều kiện dữ liệu

| Điều kiện (mục 3.11) | Đáp ứng | Bằng chứng |
|---|---|---|
| ≥ 2 nguồn độc lập hợp nhất bằng mã | 6 nguồn, 4 phép ghép theo khóa ngày | `GhepDuLieu`: `merge_asof` tỷ giá, `merge` GPR, OxCGRT, VIX (mục [Hợp nhất](#quyet-dinh-lam-sach-du-lieu-03)); bỏ tỷ giá thì không quy đổi được giá Mỹ, bỏ GPR/VIX/OxCGRT thì không trả lời được Q2, Q3, Q5 |
| Tệp ≥ 5 MB hoặc REST API phân trang | Có cả hai | OxCGRT 42 MB; EIA API 7 trang |
| ≥ 20.000 dòng sau hợp nhất hoặc ghép ≥ 4 bảng | Ghép 5 bảng | Bảng giá 6.940 dòng ghép thêm tỷ giá, GPR, OxCGRT, VIX |
| ≥ 3/4 khuyết tật | 3/4 có thật, 1/4 đã kiểm tra bằng 0 | Thiếu 302, sai kiểu 2.338, danh mục 13.880, trùng 0 |
| Có cột ngày/giờ, giấy phép học tập | Có | Mọi nguồn có trường ngày; giấy phép ở mục 1 |

---

<a name="cach-chay"></a>

## Cach chay

<a name="cach-chay-01"></a>

### 1. Chuẩn bị môi trường và dữ liệu

Chạy từ thư mục gốc repository. Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Dữ liệu thô:** đặt sáu bộ dữ liệu ở mục [Nguon du lieu](#nguon-du-lieu-01) đúng tên tệp vào `data/raw/` và `data/external/` (bản nộp kèm sẵn hai thư mục này). Không sửa tệp thô bằng Excel; pipeline chỉ đọc hai thư mục này. Tệp `.env` chỉ cần khi tải lại EIA bằng notebook thu thập.

<a name="cach-chay-02"></a>

### 2. Chạy pipeline và kiểm thử

```bash
python chay.py --giai-doan tat-ca

# Hoặc chạy lần lượt (mỗi giai đoạn đọc kết quả của giai đoạn trước)
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do

pytest -q
```

Kết quả khi chạy `tat-ca` (không cần mạng, khoảng **9 giây**):

```text
[xong] nap
[xong] lam-sach
[xong] phan-tich
[xong] bieu-do
[xong] tat-ca
```

| Tham số | Giá trị | Ghi chú |
|---|---|---|
| `--giai-doan` | `nap`, `lam-sach`, `phan-tich`, `bieu-do`, `tat-ca` | Mặc định `tat-ca`; giá trị khác → argparse báo lỗi, thoát mã 2 |
| `--cau-hinh` | Đường dẫn YAML | Mặc định `cau_hinh.yaml` |

Thành công thoát mã 0. Khi lỗi, chương trình in đúng một dòng `[loi] <thông báo nêu tệp/cột>` ra stderr, thoát mã 1, không để traceback tràn ra màn hình; chi tiết ghi trong `ket_qua/nhat_ky.log`. Xóa `data/interim/`, `data/processed/`, `ket_qua/` rồi chạy lại sẽ tạo lại đủ. `pytest -q` cho **23 passed**, chỉ dùng dữ liệu mẫu trong `tests/du_lieu_mau/`.

<a name="cach-chay-03"></a>

### 3. Notebook khảo sát

| Notebook | Nội dung |
|---|---|
| `1.0-khao-sat-ban-dau.ipynb` | Thu thập EIA (API) và PVOIL (Playwright) khi cần tải lại; khảo sát 6 tệp nguồn và thử các lớp nạp đưa về bảng thô 7 cột |
| `2.0-lam-sach-va-hop-nhat-du-lieu.ipynb` | Khảo sát 4 khuyết tật, nháp từng phép ghép (số dòng trước/sau), đối chiếu với `lam_sach()` |
| `3.0-phan-tich.ipynb` | Nháp Q1–Q5 bằng pandas, vẽ hình nhanh, đối chiếu với các phương thức của `PhanTichGia` |

Notebook là bước nháp trước khi viết hàm, mỗi output có một dòng nhận xét. Mặc định (`THU_THAP_LAI = False` trong notebook 1.0) cả ba notebook chỉ đọc dữ liệu, không cần mạng và không ghi tệp; chỉ khi đổi thành `True` notebook 1.0 mới tải lại và ghi snapshot vào `data/raw/`. Chọn kernel `.venv` rồi chạy **Restart & Run All**.

---

<a name="cau-truc-thu-muc"></a>

## Cau truc thu muc

<a name="cau-truc-thu-muc-01"></a>

### 1. Kiến trúc xử lý tổng thể

```mermaid
flowchart TD
    A["6 nguồn JSON / CSV / Excel"] --> N["nap.py: 6 bộ nạp → bảng thô 7 cột"]
    N --> R["data/interim/bang_tho.csv (236.985 dòng)"]
    R --> C["lam_sach.py: làm sạch từng nguồn (4 bước)"]
    C --> E["EIA: 3 chuỗi giá"]
    C --> V["PVOIL: 2 loại giá VN"]
    C --> T["Tỷ giá USD/VND"]
    C --> G["GPR"]
    C --> O["OxCGRT → quốc tế + USA/VNM theo ngày"]
    C --> X["VIX"]
    E --> P["concat bảng giá (6.940 dòng)"]
    V --> P
    P --> L["phan_loai: thi_truong"]
    L --> M["Bảng giá + bối cảnh"]
    T -->|merge_asof ngày| M
    G -->|merge ngày| M
    O -->|merge ngày + thị trường| M
    X -->|merge ngày| M
    M --> U["Quy đổi VND/lít, gắn sự kiện"]
    U --> S["gia_xang_dau.csv"]
    S --> D["gia_dau_tho.csv (2.116)"]
    S --> H["gia_thanh_pham.csv (4.824)"]
    D --> Q["Q1 – Q3: Brent và bối cảnh"]
    H --> W["Q4 – Q5: so sánh Mỹ – VN"]
    Q --> K["b1–b6 CSV, H1–H5 PNG, tom_tat.json"]
    W --> K
```

**Nguyên tắc:** làm sạch riêng từng nguồn, nối dọc hai bảng giá, phân loại theo `ma_chuoi`, ghép bốn bảng tra cứu vào mọi dòng giá, rồi quy đổi và gắn sự kiện. Mọi phép ghép là ghép trái theo khóa ngày nên **số dòng giá giữ nguyên 6.940** qua từng bước. Ba file `processed/` sinh từ cùng một bảng, hai bảng con hợp lại đúng bảng chung.

<a name="cau-truc-thu-muc-02"></a>

### 2. Cây thư mục

```text
nhom09_phan_tich_gia_xang_dau/
├── README.md
├── PHAN_CONG.md
├── requirements.txt
├── cau_hinh.yaml
├── chay.py
├── .gitignore
├── data/
│   ├── raw/                         # chỉ đọc
│   │   ├── eia/page_001.json … page_007.json
│   │   ├── raw_pvoil_oilprice.csv
│   │   └── usd_vnd.csv
│   ├── external/                    # chỉ đọc
│   │   ├── gpr_daily_recent.xls
│   │   ├── OxCGRT_compact_national_v1.csv
│   │   └── vix.csv
│   ├── interim/bang_tho.csv         # sinh từ mã
│   └── processed/                   # sinh từ mã
│       ├── gia_xang_dau.csv
│       ├── gia_dau_tho.csv
│       └── gia_thanh_pham.csv
├── src/gia_xang_dau/
│   ├── __init__.py                  # xuất đúng 6 hàm công khai
│   ├── lop_co_so.py
│   ├── cau_hinh.py
│   ├── nap.py
│   ├── lam_sach.py
│   ├── phan_tich.py
│   └── bieu_do.py
├── notebooks/
│   ├── 1.0-khao-sat-ban-dau.ipynb
│   ├── 2.0-lam-sach-va-hop-nhat-du-lieu.ipynb
│   └── 3.0-phan-tich.ipynb
├── tests/
│   ├── du_lieu_mau/                 # fixture < 100 KB/tệp, cùng cấu trúc raw/ và external/
│   ├── bang_gia_mau.py              # bảng sạch giả 15 tháng dùng chung cho test phân tích, vẽ
│   ├── test_nap.py
│   ├── test_lam_sach.py
│   ├── test_phan_tich.py
│   └── test_bieu_do.py
├── ket_qua/                         # sinh từ mã
│   ├── bang/                        # a1, b1–b6
│   ├── hinh/                        # h1–h5
│   ├── tom_tat.json
│   └── nhat_ky.log
└── tai_lieu/
    ├── BAO_CAO.pdf
    ├── SLIDE.pdf
    └── tu_dien_du_lieu.md
```

| Module | Nhiệm vụ | Đầu ra |
|---|---|---|
| `lop_co_so.py` | Lớp ngoại lệ, lớp trừu tượng `NguonDuLieu` | Thành phần dùng chung |
| `cau_hinh.py` | Đọc, kiểm tra YAML | Đối tượng `CauHinh` |
| `nap.py` | Đọc JSON/CSV/Excel, chọn cột, `melt`, giữ giá trị gốc | Bảng thô 7 cột |
| `lam_sach.py` | Làm sạch từng nguồn, concat giá, phân loại, ghép tra cứu, quy đổi | Bảng sạch 22 cột |
| `phan_tich.py` | Tách lát cắt, thống kê mô tả, Q1–Q5 | Bảng b1–b6, dict kết quả |
| `bieu_do.py` | Vẽ 5 biểu đồ từ kết quả phân tích | PNG |
| `chay.py` | Điều phối giai đoạn, ghi tệp, logging, xử lý lỗi | Pipeline tái lập |

`.gitignore` loại `data/`, `ket_qua/`, `.venv/`, `__pycache__/`, `.env`. Mọi đường dẫn trong mã và YAML là đường dẫn tương đối từ gốc repo; `CauHinh.kiem_tra()` từ chối đường dẫn tuyệt đối.

<a name="cau-truc-thu-muc-03"></a>

### 3. Điểm vào `chay.py`

`chay.py` chỉ làm việc với đường dẫn, lưu tệp và logging; mọi phép tính nằm trong các lớp.

| Hàm | Đọc / gọi | Ghi / trả về |
|---|---|---|
| `chay_nap` | `BoNapDuLieu.tu_cau_hinh(...).doc_tat_ca()` | `data/interim/bang_tho.csv`, bảng thô |
| `chay_lam_sach` | Đọc interim; `LamSachDuLieu.bao_cao_lam_sach()`; `BangGia` tách bảng | 3 CSV processed, `a1_cac_buoc_lam_sach.csv` |
| `chay_phan_tich` | Đọc bảng sạch (`_tao_phan_tich`); 6 phương thức của `PhanTichGia` | `b1`–`b6`, dict kết quả |
| `chay_bieu_do` | `VeBieuDo.ve_tat_ca()` | 5 PNG |
| `chay_tat_ca` | 4 giai đoạn theo thứ tự, `thong_ke_lam_sach` | `tom_tat.json` 13 khóa |
| `main` | `argparse`, `CauHinh`, `logging`, bắt `DoAnError` | Mã thoát 0 / 1 |
| `_luu_csv` | Ghi CSV, tạo thư mục; **từ chối ghi vào `raw/`, `external/`** | — |

```mermaid
flowchart TD
    A["main: argparse + CauHinh + logging"] --> B["chay_nap"]
    B --> C["interim/bang_tho.csv"]
    C --> D["chay_lam_sach"]
    D --> E["processed: 3 CSV"]
    D --> AU["a1 audit"]
    E --> H["chay_phan_tich → b1–b6"]
    E --> I["chay_bieu_do → h1–h5"]
    H --> L["tom_tat.json"]
    I --> L
    AU --> L
```

Mỗi giai đoạn thành công in đúng một dòng `[xong] <giai-doan>`; log ghi thời điểm bắt đầu, số dòng vào/ra, số dòng loại và lý do của từng bước làm sạch, số dòng không khớp khi ghép, thời gian chạy. `tom_tat.json` được tạo từ kết quả của lần chạy hiện tại; giá trị không xác định ghi chuỗi `khong_du_du_lieu`, không ghi NaN/Infinity.

---

<a name="danh-sach-lop"></a>

## Danh sach lop

<a name="danh-sach-lop-01"></a>

### 1. Bảng lớp

Dự án có 17 lớp (3 lớp ngoại lệ, 1 lớp trừu tượng, 13 lớp nghiệp vụ). Kế thừa tập trung ở bộ nạp; làm sạch, phân tích và vẽ là các lớp theo trách nhiệm, nối với nhau bằng quan hệ chứa.

| Tên lớp | Tệp | Trách nhiệm |
|---|---|---|
| `DoAnError` | `lop_co_so.py` | Ngoại lệ gốc của đồ án; lỗi đọc tệp, cấu hình được chuyển thành lớp này. |
| `ThieuCotError` | `lop_co_so.py` | Báo bảng thiếu cột bắt buộc, nêu tên nguồn và tên cột. |
| `DuLieuKhongHopLeError` | `lop_co_so.py` | Báo bảng rỗng, cột bắt buộc toàn thiếu, khóa mâu thuẫn hoặc cấu hình sai. |
| `NguonDuLieu` | `lop_co_so.py` | Lớp trừu tượng của mọi bộ nạp, quy định phương thức `doc()` trả bảng thô 7 cột. |
| `CauHinh` | `cau_hinh.py` | Đọc `cau_hinh.yaml`, kiểm tra tính hợp lệ và cung cấp tham số cho các lớp. |
| `NapEIA` | `nap.py` | Đọc các trang JSON EIA đã lưu và đưa về bảng thô. |
| `NapGiaVietNam` | `nap.py` | Đọc CSV giá PVOIL dạng ngang và `melt` thành bảng thô dạng dọc. |
| `NapTyGia` | `nap.py` | Đọc CSV tỷ giá USD/VND, giữ số dạng chuỗi gốc. |
| `NapGPR` | `nap.py` | Đọc chỉ số GPR theo ngày từ tệp Excel. |
| `NapOxCGRT` | `nap.py` | Đọc OxCGRT cấp toàn quốc, giữ mã quốc gia. |
| `NapFRED` | `nap.py` | Đọc một chuỗi CSV tải từ FRED (dùng cho VIX). |
| `BoNapDuLieu` | `nap.py` | Tạo sáu bộ nạp từ cấu hình, gọi `doc()` của từng bộ và nối thành một bảng thô. |
| `LamSachDuLieu` | `lam_sach.py` | Làm sạch từng nguồn qua 4 bước, đếm 4 loại khuyết tật và ghi audit. |
| `GhepDuLieu` | `lam_sach.py` | Nối hai bảng giá, ghép tỷ giá và ba chỉ số bối cảnh theo khóa ngày, quy đổi và gắn sự kiện. |
| `BangGia` | `phan_tich.py` | Kiểm tra hợp đồng bảng sạch và cung cấp các lát cắt dầu thô, thành phẩm, Mỹ, Việt Nam. |
| `PhanTichGia` | `phan_tich.py` | Tính thống kê mô tả và trả lời Q1–Q5. |
| `VeBieuDo` | `bieu_do.py` | Vẽ và lưu năm biểu đồ H1–H5 từ kết quả của `PhanTichGia`. |

<a name="danh-sach-lop-02"></a>

### 2. Phương thức chính của từng lớp

Phương thức bắt đầu bằng `_` là phương thức nội bộ. Mọi phương thức công khai có type hint và docstring theo khuôn học phần (`Tham số`, `Trả về`, `Ngoại lệ`).

**`lop_co_so.py`, `cau_hinh.py`**

| Lớp | Phương thức | Việc làm |
|---|---|---|
| `NguonDuLieu` | `doc()` (trừu tượng) | Lớp con bắt buộc cài đè; trả 7 cột `schema.raw`. |
| | `kiem_tra_file()`, `kiem_tra_cot()` | Báo `DoAnError` nếu thiếu tệp, `ThieuCotError` nếu thiếu cột. |
| | `__repr__()` | Hiện tên lớp, tên nguồn, đường dẫn; dùng trong log `Đang nạp ...`. |
| `CauHinh` | `tu_tep()` (classmethod) | Đọc YAML bằng `yaml.safe_load`, tạo đối tượng. |
| | `kiem_tra()` | Kiểm tra khóa, kiểu, ngưỡng > 0, đường dẫn tương đối, hệ số quy đổi, cửa sổ sự kiện không chồng lấn. |
| | `__getitem__()`, `seed` (property) | `cau_hinh["phan_tich"]`; seed chỉ đọc, ghi vào `tom_tat.json`. |

**`nap.py`**

| Lớp | Phương thức | Việc làm |
|---|---|---|
| `NapEIA` | `doc()`, `_doc_trang()` | Đọc từng trang JSON theo thứ tự, lấy `response.data`, đổi tên cột theo YAML, nối các trang. |
| `NapGiaVietNam` | `doc()`, `_chuyen_dang_doc()` | Đọc CSV (bỏ BOM), kiểm tra cột ngày + 2 cột giá, `melt` thành bảng dọc. |
| `NapTyGia`, `NapGPR`, `NapOxCGRT`, `NapFRED` | `doc()` | Đọc tệp theo cấu hình (dấu phân cách, sheet Excel, lọc `NAT_TOTAL`), chọn cột ngày + giá trị. |
| `BoNapDuLieu` | `tu_cau_hinh()` (classmethod) | Tạo danh sách 6 bộ nạp từ `cau_hinh["nguon"]`. |
| | `doc_tat_ca()` | Gọi `doc()` đa hình của từng bộ, chặn nguồn rỗng, nối thành bảng thô. |

**`lam_sach.py`**

| Lớp | Phương thức | Việc làm |
|---|---|---|
| `LamSachDuLieu` | `tach_nguon()` | Kiểm tra bảng thô (rỗng, thiếu cột, mã nguồn lạ) và tách theo nguồn. |
| | `xu_ly_thieu()` → `chuyen_kieu()` → `chuan_hoa()` → `bo_trung()` | 4 bước làm sạch, mỗi bước trả `(bảng, số lỗi đã xử lý)`. |
| | `lam_sach_tung_nguon()` | Chạy 4 bước cho một nguồn, trả bảng sạch và 4 số đếm. |
| | `bao_cao_lam_sach()` | Làm sạch 6 nguồn, gọi `GhepDuLieu.ghep_tat_ca()`, trả bảng sạch + thống kê + audit (dùng trong `chay.py`). |
| | `lam_sach()`, `thong_ke_lam_sach()` | Giao diện cho hai hàm công khai; `thong_ke_lam_sach` chạy lại quy tắc trên `truoc` và đối chiếu với `sau`. |
| `GhepDuLieu` | `noi_bang_gia()` | `concat` EIA và PVOIL (cùng lược đồ). |
| | `tong_hop_oxcgrt()` | Gom OxCGRT thành bảng tra cứu khóa `(ngay, thi_truong)`. |
| | `ghep_ty_gia()` | `merge_asof` backward, giới hạn tuổi tỷ giá từ YAML. |
| | `ghep_boi_canh()` | 3 phép `merge` trái với `validate="many_to_one"`, kiểm tra số dòng giữ nguyên. |
| | `phan_loai()`, `quy_doi()`, `gan_su_kien()` | Thêm loại sản phẩm/thị trường, giá VND/lít, mã sự kiện. |
| | `ghep_tat_ca()` | Chạy toàn bộ các bước, trả đúng 22 cột `schema.sach`. |

**`phan_tich.py`, `bieu_do.py`**

| Lớp | Phương thức | Việc làm |
|---|---|---|
| `BangGia` | `kiem_tra()`, `__len__()` | Kiểm tra cột, kiểu, khóa không trùng, mã phân loại hợp lệ; `len(bang_gia)` = số dòng. |
| | `lay_tat_ca()`, `lay_gia_dau_tho()`, `lay_gia_thanh_pham()`, `lay_gia_my()`, `lay_gia_viet_nam()`, `lay_trong_pham_vi()` | Trả bản sao các lát cắt; giữ dữ liệu đệm, chỉ lọc phạm vi khi được gọi. |
| `PhanTichGia` | `thong_ke_mo_ta(theo)` | b1: count, mean, median, min, max, std của giá VND/lít theo cột nhóm. |
| | `tinh_loi_suat_log()`, `tinh_do_bien_dong()`, `bien_dong_theo_su_kien()` | Q1, b2. |
| | `do_bien_dong_theo_thang()`, `tuong_quan_boi_canh()` | Q2–Q3, b5. |
| | `tinh_phan_tram()` (staticmethod), `trung_binh_truot()`, `tinh_cuc_tri()`, `xac_dinh_huong_chinh()`, `tinh_ty_so_bien_dong()` | Q4, b3. |
| | `gia_trung_binh_thang()`, `thay_doi_gia_theo_thang()`, `tuong_quan_gia()`, `tuong_quan_bat_on()` | Q5, b4 và b6. |
| | `_pearson()` | Hàm Pearson dùng chung cho Q2, Q3, Q5: chỉ giữ cặp tháng đủ hai giá trị, trả trạng thái `khong_du_du_lieu` / `chuoi_hang` / `ok`. |
| | `tra_loi_cau_hoi()` | Gom các chỉ tiêu Q1–Q5 thành dict số/chuỗi/None. |
| `VeBieuDo` | `ve_dien_bien_gia()`, `ve_bien_dong_brent()`, `ve_tuong_quan_boi_canh()`, `ve_ty_so_bien_dong()`, `ve_tuong_quan_gia()` | H1–H5. |
| | `ve_tat_ca()`, `_luu_hinh()` | Vẽ đủ 5 hình; lưu PNG theo tên và dpi trong YAML, luôn đóng figure. |

<a name="danh-sach-lop-03"></a>

### 3. Kỹ thuật OOP theo mục 5.1

| Yêu cầu | Nơi triển khai | Cách dùng thật |
|---|---|---|
| ≥ 4 lớp, mỗi lớp một trách nhiệm | 13 lớp nghiệp vụ | Bảng lớp ở mục 1 |
| ABC + ≥ 2 lớp con cài đè | `NguonDuLieu.doc` + 6 lớp con | `BoNapDuLieu.doc_tat_ca()` gọi `doc()` đa hình, không cần `if isinstance` |
| ≥ 2 phương thức đặc biệt | `__repr__`, `__getitem__`, `__len__` | Log nguồn đang nạp; đọc YAML `cau_hinh["..."]`; `len(bang_gia)` |
| Quan hệ chứa | `BoNapDuLieu`–`NguonDuLieu`, `LamSachDuLieu`–`GhepDuLieu`, `PhanTichGia`–`BangGia`, `VeBieuDo`–`PhanTichGia` | Đối tượng nhận qua `__init__` rồi gọi phương thức |
| staticmethod / classmethod | `PhanTichGia.tinh_phan_tram`; `CauHinh.tu_tep`, `BoNapDuLieu.tu_cau_hinh` | Tính % so với mốc; tạo đối tượng |
| property | `CauHinh.seed` | Ghi seed vào `tom_tat.json` |
| Ngoại lệ riêng | 3 lớp ngoại lệ | Mọi `raise` chủ động dùng 3 lớp này; `pytest.raises` kiểm tra |

```mermaid
classDiagram
    Exception <|-- DoAnError
    DoAnError <|-- ThieuCotError
    DoAnError <|-- DuLieuKhongHopLeError
    NguonDuLieu <|-- NapEIA
    NguonDuLieu <|-- NapGiaVietNam
    NguonDuLieu <|-- NapTyGia
    NguonDuLieu <|-- NapGPR
    NguonDuLieu <|-- NapOxCGRT
    NguonDuLieu <|-- NapFRED
    BoNapDuLieu o-- NguonDuLieu : cac_nguon
    LamSachDuLieu o-- GhepDuLieu : bo_ghep
    PhanTichGia o-- BangGia : bang_gia
    VeBieuDo o-- PhanTichGia : phan_tich
    BoNapDuLieu ..> CauHinh
    LamSachDuLieu ..> CauHinh
    GhepDuLieu ..> CauHinh
    BangGia ..> CauHinh
    PhanTichGia ..> CauHinh
    VeBieuDo ..> CauHinh
    class NguonDuLieu {
        <<abstract>>
        +doc() DataFrame
        +kiem_tra_file()
        +kiem_tra_cot()
        +__repr__() str
    }
    class CauHinh {
        +tu_tep()$
        +kiem_tra()
        +__getitem__()
        +seed
    }
    class BoNapDuLieu {
        +tu_cau_hinh()$
        +doc_tat_ca()
    }
    class LamSachDuLieu {
        +tach_nguon()
        +xu_ly_thieu()
        +chuyen_kieu()
        +chuan_hoa()
        +bo_trung()
        +bao_cao_lam_sach()
        +lam_sach()
        +thong_ke_lam_sach()
    }
    class GhepDuLieu {
        +noi_bang_gia()
        +tong_hop_oxcgrt()
        +ghep_ty_gia()
        +ghep_boi_canh()
        +quy_doi()
        +gan_su_kien()
        +ghep_tat_ca()
    }
    class BangGia {
        +kiem_tra()
        +__len__()
        +lay_gia_dau_tho()
        +lay_gia_thanh_pham()
        +lay_gia_my()
        +lay_gia_viet_nam()
    }
    class PhanTichGia {
        +thong_ke_mo_ta()
        +bien_dong_theo_su_kien()
        +tuong_quan_boi_canh()
        +tinh_phan_tram()$
        +tinh_ty_so_bien_dong()
        +tuong_quan_gia()
        +tuong_quan_bat_on()
        +tra_loi_cau_hoi()
    }
    class VeBieuDo {
        +ve_dien_bien_gia()
        +ve_bien_dong_brent()
        +ve_tuong_quan_boi_canh()
        +ve_ty_so_bien_dong()
        +ve_tuong_quan_gia()
        +ve_tat_ca()
    }
```

<a name="danh-sach-lop-04"></a>

### 4. Sáu hàm công khai

```python
# src/gia_xang_dau/__init__.py
from .nap import nap_du_lieu
from .lam_sach import lam_sach, thong_ke_lam_sach
from .phan_tich import tong_hop, tra_loi_cau_hoi
from .bieu_do import ve_bieu_do
```

| Hàm (module) | Chữ ký | Đối tượng được tạo | Phương thức được gọi |
|---|---|---|---|
| `nap_du_lieu` (`nap.py`) | `(duong_dan: str \| Path) -> pd.DataFrame` | `BoNapDuLieu.tu_cau_hinh(...)` | `doc_tat_ca()` |
| `lam_sach` (`lam_sach.py`) | `(df: pd.DataFrame) -> pd.DataFrame` | `LamSachDuLieu(cau_hinh, GhepDuLieu(cau_hinh))` | `lam_sach(df)` |
| `thong_ke_lam_sach` (`lam_sach.py`) | `(truoc, sau) -> dict[str, int]` | `LamSachDuLieu(cau_hinh, GhepDuLieu(cau_hinh))` | `thong_ke_lam_sach(truoc, sau)` |
| `tong_hop` (`phan_tich.py`) | `(df, theo: list[str]) -> pd.DataFrame` | `PhanTichGia(BangGia(df, cau_hinh), cau_hinh)` | `thong_ke_mo_ta(theo)` |
| `tra_loi_cau_hoi` (`phan_tich.py`) | `(df) -> dict[str, object]` | `PhanTichGia(BangGia(df, cau_hinh), cau_hinh)` | `tra_loi_cau_hoi()` |
| `ve_bieu_do` (`bieu_do.py`) | `(df, thu_muc_ra: str \| Path) -> list[Path]` | `VeBieuDo(PhanTichGia(...), cau_hinh)` | `ve_tat_ca(thu_muc_ra)` |

Các hàm là **vỏ mỏng**: chỉ đọc `cau_hinh.yaml` (theo vị trí gói, không phụ thuộc thư mục đang đứng), tạo đối tượng và gọi một phương thức. Không hàm nào hard-code tên tệp, số dòng, mốc thời gian hay ngưỡng. `nap_du_lieu` và `lam_sach` không ghi tệp; chỉ `ve_bieu_do` ghi, và chỉ vào `thu_muc_ra`. `lam_sach` không sửa bảng đầu vào, gọi hai lần cho cùng kết quả.

---

<a name="quyet-dinh-lam-sach-du-lieu"></a>

## Quyet dinh lam sach du lieu

<a name="quyet-dinh-lam-sach-du-lieu-01"></a>

### 1. Bảng khuyết tật và cách xử lý

Bốn số trong bảng là kết quả của `thong_ke_lam_sach()` trên dữ liệu thật, trùng với `thong_ke_lam_sach` trong `ket_qua/tom_tat.json`. Chỉ đếm khuyết tật **có trong dữ liệu gốc**; giá trị thiếu sinh ra khi ghép bảng được ghi riêng ở dòng cuối, không cộng vào bốn số.

| Khuyết tật | Cách xử lý | Lý do và hậu quả nếu làm cách khác |
|---|---|---|
| **Giá trị thiếu: 302 ô** (toàn bộ ở VIX: ô `.` của FRED) | Đánh dấu thiếu theo token khai báo trong YAML (`gia_tri_na`), loại dòng VIX không có giá trị. Bảng giá EIA giữ dòng thiếu giá làm *marker* phiên lỗi. Không `dropna` toàn bảng, không điền 0 | Điền 0 sẽ tạo ngày "VIX = 0" giả, kéo trung bình tháng xuống và làm sai hệ số tương quan Q2, Q5. `dropna` toàn bảng sẽ xóa luôn dòng giá còn hợp lệ |
| **Sai kiểu: 2.338 ô** (toàn bộ cột giá của tệp tỷ giá) | Bỏ dấu phẩy hàng nghìn (`dau_hang_nghin` trong YAML) rồi `to_numeric`, ép `float64`. Ngày đọc theo đúng định dạng từng nguồn (`%Y-%m-%d`, `%d/%m/%Y`, `%Y%m%d`) | Số tỷ giá lưu dạng chữ như `"26,087.5"`: ép thẳng thì ra NaN, mất toàn bộ tỷ giá và không quy đổi được giá Brent, giá Mỹ về VND/lít. Đọc ngày sai định dạng sẽ đảo ngày/tháng (`11/12` thành 12/11) |
| **Chuẩn hóa danh mục: 13.880 ô** (EIA 12.604, PVOIL 1.276) | Đổi 5 mã chuỗi gốc (`RBRTE`, `EER_EPMRU_PF4_Y35NY_DPG`, …, `xang_e5_ron_92_ii`) về 5 mã chuẩn, và 3 nhãn đơn vị (`$/BBL`, `$/GAL`, `VND/lit`) về `usd_thung`, `usd_gallon`, `vnd_lit` theo mapping YAML; nhãn lạ thì báo lỗi. Nhật ký ghi rõ "N nhãn gốc → M mã chuẩn" | Các bước sau tra cứu theo mã chuẩn: quy đổi đơn vị chọn hệ số theo mã đơn vị, phân loại thị trường theo `ma_chuoi`, OxCGRT ghép theo `thi_truong` (`USA → my`, `VNM → viet_nam`). Không chuẩn hóa thì phép ghép không khớp khóa và quy đổi chọn sai hệ số |
| **Bản ghi trùng: 0 dòng** (đã kiểm tra) | Kiểm tra trùng theo khóa `(ngay, ma_chuoi, nguon, khu_vuc)` của bảng giá và khóa ngày của bảng tra cứu; bản sao giống hệt thì loại, trùng khóa nhưng khác giá thì báo lỗi | Bước kiểm tra vẫn giữ để chặn trường hợp tải lại dữ liệu bị lặp trang. Lấy trung bình hai giá mâu thuẫn sẽ tạo mức giá không có thật |
| *Thiếu do ghép bảng (không tính vào bốn số trên)* | Ghép trái theo ngày; dòng không khớp khóa để NaN: GPR 19 dòng, VIX 92 dòng, OxCGRT 4.518 dòng (chỉ số dừng sau 2022), tỷ giá 0 dòng | Đây là khác lịch công bố giữa các nguồn, không phải lỗi gốc. Điền 0 hoặc nội suy sẽ tạo chỉ số bất ổn giả cho các ngày không có quan sát |

**Định nghĩa sai kiểu** của nhóm: ô có giá trị nhưng không ép trực tiếp được sang ngày/số. Gồm ô không đổi được dù đã làm sạch, và ô giá là số lưu dạng chữ có dấu phân cách hàng nghìn, phải bỏ dấu mới đổi được. Ngày đúng định dạng nguồn khai báo trong YAML không tính là sai kiểu. Mỗi ô chỉ đếm một lần. Mọi ô đều chuyển kiểu thành công nên không dòng nào bị loại.

<a name="quyet-dinh-lam-sach-du-lieu-02"></a>

### 2. Thứ tự làm sạch từng nguồn

`LamSachDuLieu` làm sạch riêng từng nguồn theo đúng thứ tự sau, mỗi bước ghi một dòng vào `ket_qua/bang/a1_cac_buoc_lam_sach.csv` (số dòng vào, ra, loại, số ô xử lý, lý do):

| Bước | Phương thức | Việc làm | Kết quả trên dữ liệu thật |
|---|---|---|---|
| 1 | `xu_ly_thieu` | Đếm ô thiếu gốc ở `ngay`, `gia_tri`; loại dòng thiếu (EIA giữ marker); chặn cột toàn thiếu | VIX: 9.637 → 9.335 dòng |
| 2 | `chuyen_kieu` | Ép ngày theo định dạng YAML, ép số sau khi bỏ dấu phân cách | Tỷ giá: 2.338 ô dạng chữ |
| 3 | `chuan_hoa` | Đổi mã chuỗi, đơn vị, vùng về mã chuẩn; chỉ giữ cột cần cho ghép | EIA 12.604, PVOIL 1.276 ô |
| 4 | `bo_trung` | Loại bản sao giống hệt; trùng khóa nhưng khác giá thì báo lỗi | 0 dòng ở cả 6 nguồn |

Thứ tự này tránh đếm trùng: ô thiếu gốc đã đánh dấu ở bước 1 không bị đếm thêm là sai kiểu ở bước 2. Đổi tên cột kỹ thuật (vd `chuoi` → `ma_chuoi`) không tính là lỗi danh mục.

<a name="quyet-dinh-lam-sach-du-lieu-03"></a>

### 3. Hợp nhất: concat trước, merge sau

**Bước A – Nối hai bảng giá.** EIA và PVOIL sau làm sạch có cùng 6 cột nên nối dọc bằng `concat` (6.302 + 638 = 6.940 dòng). Đây là nối cùng lược đồ, **không tính là ghép hai nguồn**. Gọi `phan_loai()` để tạo `thi_truong` (`quoc_te`, `my`, `viet_nam`) trước khi ghép.

**Bước B – Ghép bốn bảng tra cứu theo khóa ngày.** Bảng giá là bảng bên trái; mọi phép ghép là ghép trái nên không mất dòng giá.

| Bảng phải | Khóa ghép | Kiểu ghép | Trái | Phải | Sau ghép | Không khớp (NaN) |
|---|---|---|---:|---:|---:|---:|
| Tỷ giá | `ngay` → `ngay_ty_gia` | `merge_asof` backward, tối đa 120 ngày | 6.940 | 2.338 | 6.940 | 0 |
| GPR | `ngay` | `merge` left, `validate="many_to_one"` | 6.940 | 15.310 | 6.940 | 19 |
| OxCGRT tổng hợp | `ngay`, `thi_truong` | `merge` left, `validate="many_to_one"` | 6.940 | 3.288 | 6.940 | 4.518 |
| VIX | `ngay` | `merge` left, `validate="many_to_one"` | 6.940 | 9.335 | 6.940 | 92 |

```mermaid
flowchart LR
    E["EIA"] --> P["Bảng giá (concat)"]
    V["PVOIL"] --> P
    P --> L["phan_loai()"]
    T["Tỷ giá: 1 dòng / ngày"] -->|merge_asof ngay| J["Bảng giá + bối cảnh"]
    G["GPR: 1 dòng / ngày"] -->|merge ngay| J
    C["OxCGRT: 185 nước / ngày"] --> A["Quốc tế + USA + VNM"]
    A -->|merge ngay + thi_truong| J
    X["VIX: 1 dòng / ngày"] -->|merge ngay| J
    L --> J
```

**Vì sao cùng giá trị khóa là cùng đối tượng?** Mọi bảng tra cứu có đúng một giá trị mỗi ngày (khóa `ngay` không trùng, được `validate` kiểm tra), nên dòng giá ngày t nhận đúng chỉ số của ngày t.

**Vì sao `merge_asof()` cho tỷ giá?** Giá Việt Nam có thể điều chỉnh vào cuối tuần, khi không có tỷ giá. `direction="backward"` lấy tỷ giá gần nhất **trước hoặc bằng** ngày giá, không dùng tỷ giá tương lai; trên dữ liệu thật mốc trễ nhiều nhất 2 ngày. Giữ cột `ngay_ty_gia` để kiểm tra.

**Vì sao tổng hợp OxCGRT trước khi ghép?** OxCGRT có 185 dòng mỗi ngày (mỗi nước một dòng); ghép trực tiếp theo ngày sẽ nhân mỗi dòng giá lên 185 lần. `tong_hop_oxcgrt()` tạo bảng 3.288 dòng (1.096 ngày × 3 thị trường), khóa `(ngay, thi_truong)` không trùng:

| Sản phẩm | `thi_truong` | `stringency` | `so_quoc_gia` |
|---|---|---|---:|
| Brent | `quoc_te` | Trung bình các quốc gia trong ngày | 185 |
| Xăng, diesel Mỹ | `my` | Chỉ số USA | 1 |
| Xăng, diesel VN | `viet_nam` | Chỉ số VNM | 1 |

Ngoài 2020–2022 (OxCGRT ngừng cập nhật) giữ NaN cho cả `stringency` và `so_quoc_gia`; không thay bằng 0 hay trung bình quốc tế.

<a name="quyet-dinh-lam-sach-du-lieu-04"></a>

### 4. Quy đổi đơn vị và phân loại

| Chuỗi giá | Công thức VND/lít |
|---|---|
| Brent (USD/thùng) | `gia_goc × ty_gia / 158,987294928` |
| Xăng, diesel Mỹ (USD/gallon) | `gia_goc × ty_gia / 3,785411784` |
| Xăng, diesel VN (VND/lít) | `gia_goc` |

Hệ số lít/thùng và lít/gallon khai báo trong `quy_doi` của YAML, `CauHinh.kiem_tra()` yêu cầu > 0. `quy_doi()` chọn hệ số theo **mã đơn vị chuẩn** (`usd_thung`, `usd_gallon`, `vnd_lit`), không theo thứ tự khóa YAML. Q4, Q5 dùng phần trăm thay đổi nên kết quả không phụ thuộc đơn vị; quy đổi giữ lại để đọc giá theo đồng tiền người Việt Nam trả. `phan_loai()` gắn `loai_san_pham`, `nhom_nhien_lieu`, `thi_truong` theo bảng `phan_loai` của YAML; `gan_su_kien()` gắn mã sự kiện, năm, tháng.

<a name="quyet-dinh-lam-sach-du-lieu-05"></a>

### 5. Schema sạch và ba file đầu ra

| Cột | Kiểu / ý nghĩa |
|---|---|
| `ngay` | datetime; ngày quan sát thực tế |
| `ma_chuoi`, `nguon`, `khu_vuc` | Định danh chuỗi, nguồn, vùng giá (`europe`, `new_york_harbor`, `viet_nam`) |
| `loai_san_pham`, `nhom_nhien_lieu`, `thi_truong` | Phân loại phục vụ lọc và ghép |
| `gia_goc`, `don_vi` | Giá gốc và mã đơn vị (`usd_thung`, `usd_gallon`, `vnd_lit`) |
| `ngay_ty_gia`, `ty_gia` | Ngày mốc và tỷ giá VND/USD đã áp dụng |
| `gia_vnd_lit` | Giá quy đổi VND/lít |
| `gpr`, `vix` | Chỉ số bối cảnh chung theo ngày; có thể thiếu |
| `gpr_thang`, `vix_thang`, `stringency_thang` | Trung bình cả tháng của chỉ số, tính trên mọi ngày của nguồn (Stringency theo thị trường); dùng cho Q5 |
| `stringency`, `so_quoc_gia` | Trung bình quốc tế (Brent) hoặc chỉ số USA/VNM (thành phẩm); NaN ngoài 2020–2022 |
| `su_kien`, `nam`, `thang` | Mã sự kiện (trống = đối chứng), năm, tháng |

Khóa nghiệp vụ: `(ngay, ma_chuoi, nguon, khu_vuc)`, không trùng (`BangGia.kiem_tra()` xác nhận).

| File | Số dòng | Thành phần | Dùng cho |
|---|---:|---|---|
| `gia_xang_dau.csv` | 6.940 | Toàn bộ dòng sạch | Giao diện chung |
| `gia_dau_tho.csv` | 2.116 | Brent kèm tỷ giá và bối cảnh | Q1, Q2, Q3 |
| `gia_thanh_pham.csv` | 4.824 | Xăng, diesel Mỹ và VN | Q4, Q5 |

Hai bảng con được `BangGia` tách từ cùng một bảng, không giao nhau và cộng lại đúng 6.940 dòng. Bảng sạch giữ 3 tuần dữ liệu đệm trước 22/08/2018 để tính lợi suất và trung bình trượt; các bảng kết quả chỉ tính trong phạm vi nghiên cứu (`BangGia.lay_trong_pham_vi()`).

---

<a name="ket-qua-chinh"></a>

## Ket qua chinh

Kết quả của lần chạy `python chay.py --giai-doan tat-ca` (khoảng 9 giây); mọi số dưới đây trùng với `ket_qua/tom_tat.json` và các bảng trong `ket_qua/bang/`.

| Chỉ số | Giá trị |
|---|---|
| Bảng thô `bang_tho.csv` | 236.985 dòng (6 nguồn) |
| Bảng giá sạch `gia_xang_dau.csv` | 6.940 dòng (EIA 6.302, PVOIL 638) |
| Khoảng thời gian | 01/08/2018 – 10/12/2026 (phạm vi nghiên cứu từ 22/08/2018) |
| Thống kê làm sạch | thiếu 302, trùng 0, sai kiểu 2.338, chuẩn hóa danh mục 13.880 |

**Thống kê mô tả (b1, giá VND/lít trong phạm vi nghiên cứu):**

| Chuỗi | Số quan sát | Trung bình | Trung vị | Nhỏ nhất | Lớn nhất | Độ lệch chuẩn |
|---|---:|---:|---:|---:|---:|---:|
| Brent | 2.101 | 11.503 | 11.455 | 1.346 | 22.893 | 3.245 |
| Xăng Mỹ | 2.078 | 14.255 | 14.045 | 2.703 | 27.619 | 4.456 |
| Diesel Mỹ | 2.078 | 16.199 | 15.149 | 3.730 | 36.847 | 6.253 |
| Xăng E5 RON92 VN | 319 | 20.843 | 20.490 | 10.940 | 31.300 | 3.262 |
| Diesel VN | 319 | 20.289 | 19.060 | 9.850 | 44.780 | 5.324 |

Phần lớn thời gian giá bán lẻ Việt Nam cao hơn giá giao ngay Mỹ vì đã gồm thuế, phí (96% số phiên với xăng, 90% với diesel). Giá Mỹ vượt giá VN trong các đợt sốc mạnh: diesel năm 2022 (30% số phiên của năm) và cả hai mặt hàng năm 2026 (xăng 33%, diesel 56%). Độ lệch chuẩn của giá VN nhỏ hơn giá Mỹ ở cả xăng (3.262 so với 4.456) và diesel (5.324 so với 6.253), nhưng mức cao nhất của diesel VN (44.780 VND/lít, năm 2026) vượt cả diesel Mỹ (hình H1).

<a name="ket-qua-chinh-01"></a>

### Q1. Brent biến động gấp bao nhiêu lần trong từng sự kiện

**Cách tính:** lợi suất log giữa hai phiên liên tiếp, độ biến động quy năm của từng nhóm ngày, chia cho nhóm đối chứng:

$$
r_t=\ln\left(\frac{P_t}{P_{t-1}}\right),\qquad
\sigma_E=\operatorname{std}_{ddof=1}(r_t\mid E)\sqrt{252}\times100,\qquad
R_E=\frac{\sigma_E}{\sigma_{doi\_chung}}
$$

Lợi suất tính trên chuỗi đầy đủ **trước khi** chia nhóm (không nối sai các đoạn đối chứng rời nhau); giá không dương hoặc thiếu thì lợi suất phiên đó và phiên sau để NaN. Nhóm có dưới 5 lợi suất không tính.

| Giai đoạn | Số lợi suất | Độ biến động (%/năm) | **Số lần so với đối chứng** | GPR TB | VIX TB | Stringency TB |
|---|---:|---:|---:|---:|---:|---:|
| Đối chứng | 1.603 | 31,9 | 1,00 | 121 | 18,6 | 44,8 |
| COVID 2020 | 105 | 173,8 | **5,44** | 81 | **36,4** | **51,9** |
| Nga – Ukraine 2022 | 130 | 56,5 | **1,77** | **193** | **26,1** | 26,6 |
| Israel – Hamas 2023 | 58 | 38,9 | **1,22** | **188** | 15,1 | – |
| Israel – Iran 2025 | 8 | 78,1 | **2,45** | **305** | 20,2 | – |
| Iran – Hormuz 2026 | 197 | 75,4 | **2,36** | **210** | 18,9 | – |

**Nhận xét:** mọi sự kiện đều làm Brent biến động mạnh hơn bình thường, từ **1,2 đến 5,4 lần**. COVID vượt hẳn và là cú sốc tài chính – dịch bệnh (VIX gấp đôi đối chứng); bốn sự kiện còn lại là cú sốc địa chính trị (GPR cao gấp 1,6–2,5 lần). Israel – Iran chỉ có 8 lợi suất (cửa sổ 12 ngày) nên tỷ số 2,45 kém chắc chắn. 5,44 nghĩa là **độ biến động** lớn gấp 5,44 lần, không phải giá tăng gấp 5,44 lần. Hình: `h2_bien_dong_brent.png`.

<a name="ket-qua-chinh-02"></a>

### Q2 và Q3. Biến động Brent có đi kèm GPR, VIX và OxCGRT cao không

**Cách tính:** gom lợi suất Brent theo tháng (tháng có ≥ 10 lợi suất), tính độ biến động tháng và trung bình GPR, VIX, Stringency (quốc tế) trong tháng; Pearson trên các cặp tháng có đủ hai giá trị (≥ 12 cặp), không điền 0 cho tháng thiếu. Kiểm tra độ vững: bỏ 03/2020 và 04/2020 (khai báo `thang_kiem_tra_do_vung` trong YAML) rồi tính lại.

| Chỉ số | Số cặp tháng | r toàn kỳ | r khi bỏ 03–04/2020 |
|---|---:|---:|---:|
| GPR (địa chính trị) | 99 → 97 | 0,12 | **0,51** |
| VIX (tài chính) | 99 → 97 | **0,60** | 0,39 |
| OxCGRT Stringency (dịch bệnh, 2020–2022) | 36 → 34 | 0,28 | −0,01 |

**Nhận xét:** hai tháng 03–04/2020 có biến động 155% và 335%, vượt xa mọi tháng khác nên chi phối hệ số. Bỏ hai tháng này, GPR tăng từ 0,12 lên **0,51** (COVID có biến động cực lớn nhưng GPR thấp, che mất quan hệ thật), còn VIX giảm từ 0,60 xuống **0,39**. Stringency về gần 0. Kết luận: biến động Brent đi cùng rủi ro địa chính trị và bất ổn tài chính ở mức vừa; mức nghiêm ngặt chống dịch gần như không liên quan khi bỏ cú sốc ban đầu. Đây là kiểm tra độ vững mô tả, không phải kiểm định thống kê. Hình: `h3_tuong_quan_boi_canh.png`.

<a name="ket-qua-chinh-03"></a>

### Q4. Giá Việt Nam tăng giảm bằng bao nhiêu phần giá Mỹ trong từng sự kiện

**Cách tính** (cùng đơn vị VND/lít):

1. Giá Mỹ làm mượt bằng trung bình 7 phiên (đủ 7 phiên mới tính); giá VN giữ nguyên vì là giá điều hành.
2. Mốc `P0` = quan sát gần nhất **trước** ngày bắt đầu sự kiện; mốc cũ quá 7 ngày (Mỹ) hoặc 30 ngày (VN) thì không tính.
3. Trong sự kiện, $\Delta_t=(P_t/P_0-1)\times100$; mức tăng $U=\max(0,\max\Delta_t)$, mức giảm $D=\max(0,-\min\Delta_t)$.
4. Ghép cực trị Mỹ và VN theo khóa `(su_kien, nhom_nhien_lieu, huong)` (`merge`, `validate="one_to_one"`), tỷ số = mức VN / mức Mỹ. Mỹ biến động dưới 2% (kể cả 0) thì không chia (`mau_so_qua_nho`, `mau_so_bang_0`), tránh tỷ số phóng đại. Cột phụ `gap_pp` = mức VN − mức Mỹ (điểm %).
5. Số trả lời chính là hướng chính của Brent trong sự kiện (`la_huong_chinh = True`, 10 dòng); bảng `b3` lưu cả hai hướng.

| Sự kiện | Hướng chính Brent | Sản phẩm | Mỹ | VN | **Tỷ số** | Chênh (điểm %) | Lần điều chỉnh giá VN |
|---|---|---|---:|---:|---:|---:|---:|
| COVID 2020 | Giảm | Xăng | 67,0% | 44,9% | **0,67** | −22,2 | 11 |
| COVID 2020 | Giảm | Diesel | 59,8% | 40,4% | **0,68** | −19,4 | 11 |
| Nga – Ukraine 2022 | Tăng | Xăng | 62,7% | 22,6% | **0,36** | −40,1 | 18 |
| Nga – Ukraine 2022 | Tăng | Diesel | 82,7% | 44,3% | **0,54** | −38,4 | 18 |
| Israel – Hamas 2023 | Giảm | Xăng | 16,1% | 12,7% | **0,79** | −3,4 | 9 |
| Israel – Hamas 2023 | Giảm | Diesel | 18,8% | 19,4% | **1,03** | +0,6 | 9 |
| Israel – Iran 2025 | Tăng | Xăng | 14,7% | 6,0% | **0,41** | −8,7 | 1 |
| Israel – Iran 2025 | Tăng | Diesel | 14,2% | 8,2% | **0,58** | −6,0 | 1 |
| Iran – Hormuz 2026 | Tăng | Xăng | 86,4% | 54,3% | **0,63** | −32,2 | 52 |
| Iran – Hormuz 2026 | Tăng | Diesel | 91,3% | 132,4% | **1,45** | +41,1 | 52 |

**Nhận xét:** trong các cú sốc, giá bán lẻ VN thường chỉ tăng/giảm bằng **0,36–0,79 phần** giá giao ngay Mỹ (8/10 dòng). Hai ngoại lệ đều là diesel: Israel – Hamas (1,03) và Iran – Hormuz (1,45, diesel VN tăng 132%). Mức "êm" nhất là xăng trong Nga – Ukraine 2022 (0,36). Israel – Iran chỉ có 1 lần điều chỉnh giá VN trong cửa sổ nên ghi kèm "ít mẫu". Tỷ số 0,67 nghĩa là mức giảm của VN bằng 67% mức giảm của Mỹ, không có nghĩa giá VN bằng 67% giá Mỹ và không phải hệ số truyền dẫn nhân quả. Hình: `h4_muc_tang_giam.png` (★ đánh dấu hướng chính).

<a name="ket-qua-chinh-04"></a>

### Q5. Giá Việt Nam đi cùng chiều Mỹ và phản ứng với bất ổn thế nào theo tháng

**Cách tính:** giá Mỹ lấy trung bình các phiên trong tháng; giá VN là giá có hiệu lực tới lần điều chỉnh sau nên kéo ra theo ngày (`reindex` + `ffill`) rồi mới lấy trung bình tháng. Bỏ tháng đầu và tháng cuối không trọn. % thay đổi tháng tính bằng `pct_change(fill_method=None) × 100` (tháng khuyết giữ NaN, không nối qua). Q5 gồm hai phần:

**Phần 1 – Cùng chiều (b4):** Pearson của %Mỹ và %VN cùng tháng, và khi Mỹ đi trước 1 tháng.

| Cặp | Số cặp tháng | r cùng tháng | r trễ 1 tháng |
|---|---:|---:|---:|
| Xăng Mỹ – E5 RON92 VN | 98 | **0,68** | 0,50 |
| Diesel Mỹ – diesel VN | 98 | **0,77** | 0,51 |

**Phần 2 – Mức phản ứng với bất ổn (b6):** Pearson của \|%VN\| và \|%Mỹ\| với chỉ số tháng. Chỉ số tháng là trung bình trên **mọi ngày** của nguồn (GPR có cả cuối tuần, VIX theo ngày giao dịch, Stringency mọi ngày), không chỉ những ngày có giá, vì giá VN chỉ có 2–3 ngày mỗi tháng. GPR, VIX dùng chung cho hai nước; Stringency dùng chỉ số của chính nước đó (USA cho Mỹ, VNM cho VN, chỉ 36 tháng 2020–2022).

| Chỉ số | Xăng Mỹ | Xăng VN | Diesel Mỹ | Diesel VN |
|---|---:|---:|---:|---:|
| Biến động trung bình mỗi tháng (98 tháng) | 8,7% | 5,2% | 8,3% | 5,9% |
| r với GPR | 0,17 | 0,22 | 0,34 | **0,44** |
| r với VIX | **0,61** | 0,42 | 0,46 | 0,28 |
| r với Stringency của chính nước đó | 0,15 | 0,06 | −0,11 | 0,14 |

**Nhận xét:** theo tháng, giá VN đi khá sát giá Mỹ (r = 0,68–0,77) và chủ yếu phản ứng ngay trong tháng (r trễ 1 tháng chỉ khoảng 0,50). Biến động tháng của giá VN chỉ bằng **0,59** (xăng) và **0,71** (diesel) lần giá Mỹ, cùng hướng với Q4. Giá VN nhạy với rủi ro địa chính trị ngang hoặc hơn Mỹ (diesel 0,44 so với 0,34) nhưng ít nhạy với bất ổn tài chính hơn (xăng 0,42 so với 0,61); chính sách chống dịch của từng nước gần như không đi kèm biến động giá nước đó. Hình: `h5_tuong_quan_gia.png`.

<a name="ket-qua-chinh-05"></a>

### Trả lời câu hỏi chính

| Vế | Trả lời bằng số |
|---|---|
| (A) Brent biến động gấp bao nhiêu lần bình thường | **1,22–5,44 lần**; COVID 5,44, Israel – Iran 2,45, Iran – Hormuz 2,36, Nga – Ukraine 1,77, Israel – Hamas 1,22 |
| (B) Trong cú sốc, giá VN biến động bằng bao nhiêu phần giá NY Harbor | Thường **0,36–0,79 phần** (8/10 trường hợp); diesel có lúc bằng hoặc vượt (1,03; 1,45) |
| (C) Khi bất ổn tăng cao, giá VN phản ứng khác Mỹ thế nào | Theo tháng giá VN biến động bằng **0,59–0,71 phần** Mỹ; nhạy với GPR ngang/hơn Mỹ, kém nhạy với VIX hơn Mỹ, không liên quan rõ với Stringency |

<a name="ket-qua-chinh-06"></a>

### Giới hạn của kết quả

- Giá New York Harbor là giá giao ngay bán buôn chưa thuế; giá VN là giá bán lẻ có thuế, phí cố định và quỹ bình ổn. Vì vậy tỷ số Q4 thiên về dưới 1 ngay cả khi VN chuyển đủ biến động thế giới vào giá.
- Giá VN chỉ có ở ngày điều chỉnh (khoảng 7–15 ngày một lần) nên cực trị quan sát có thể bỏ sót cực trị thực; Israel – Iran chỉ có 1 lần điều chỉnh và 8 lợi suất Brent.
- Cửa sổ sự kiện được chọn khi đã biết giá biến động, nên tỷ số Q1 lớn hơn 1 một phần do cách chọn; bảng GPR, VIX theo sự kiện kiểm tra cửa sổ bằng dữ liệu độc lập với giá.
- OxCGRT chỉ có 2020–2022 (36 tháng, gần như một đợt dịch); GPR dừng ở 01/12/2026.
- Năm sự kiện là mẫu nhỏ; mọi kết quả là tương quan mô tả, không khẳng định nhân quả, không có kiểm định thống kê.

<a name="ket-qua-chinh-07"></a>

### Bảng kết quả, biểu đồ và tom_tat.json

| CSV trong `ket_qua/bang/` | Nội dung |
|---|---|
| `a1_cac_buoc_lam_sach.csv` | Audit: số dòng vào/ra/loại và số ô xử lý từng bước, từng nguồn; số dòng không khớp khi ghép |
| `b1_thong_ke_mo_ta.csv` | Thống kê mô tả giá VND/lít theo `ma_chuoi`, `nguon` |
| `b2_bien_dong_su_kien.csv` | Q1: số lợi suất, độ biến động, số lần, GPR/VIX/Stringency trung bình, trạng thái |
| `b3_ty_so_bien_dong.csv` | Q4: mốc, cực trị, mức Mỹ/VN, tỷ số, `gap_pp`, trạng thái, hướng chính (20 dòng) |
| `b4_tuong_quan_gia.csv` | Q5 phần 1: r cùng tháng, trễ 1 tháng, số cặp tháng |
| `b5_tuong_quan_boi_canh.csv` | Q2–Q3: r toàn kỳ, r khi bỏ 03–04/2020, số cặp, tháng đầu/cuối |
| `b6_bien_dong_bat_on.csv` | Q5 phần 2: r của \|%Mỹ\|, \|%VN\| với GPR, VIX, Stringency; biến động trung bình |

| PNG trong `ket_qua/hinh/` | Loại biểu đồ | Phục vụ |
|---|---|---|
| `h1_dien_bien_gia.png` | Đường giá VND/lít, 2 ô xăng và diesel, giá VN dạng bậc thang, nền xám = sự kiện | Tổng quan |
| `h2_bien_dong_brent.png` | Cột độ biến động theo sự kiện, đường đối chứng, ghi × số lần và n | Q1 |
| `h3_tuong_quan_boi_canh.png` | Cột r toàn kỳ và r khi bỏ 03–04/2020, ghi số cặp tháng | Q2, Q3 |
| `h4_muc_tang_giam.png` | Cột ghép 2 × 2 (tăng/giảm × xăng/diesel), ★ hướng chính, ghi tỷ số | Q4 |
| `h5_tuong_quan_gia.png` | Heatmap r của chỉ số với biến động giá Mỹ/VN, kèm r của b4 | Q5 |

Mọi hình lưu 150 dpi, có tiêu đề, nhãn trục, đơn vị, chú giải; trục tung của biểu đồ cột bắt đầu từ 0; không dùng hai trục tung; ô thiếu để trống, không vẽ thành 0.

`ket_qua/tom_tat.json` có đúng 13 khóa: `nhom`, `thanh_vien`, `cau_hoi`, `nguon_du_lieu` (danh sách `{ten, loai, duong_dan}`), `so_dong_tho` (236.985), `so_dong_sach` (6.940), `thong_ke_lam_sach`, `ket_qua`, `hinh`, `bang`, `seed` (20262), `phien_ban_python`, `thoi_gian_chay_giay`. `ket_qua` có 36 chỉ tiêu, đặt tên theo câu hỏi:

| Nhóm khóa | Ví dụ | Giá trị |
|---|---|---:|
| `q1_so_lan_<su_kien>` | `q1_so_lan_covid_2020` | 5,44 |
| `q2_q3_<chi_so>_pearson_r`, `..._pearson_bo_covid` | `q2_q3_gpr_pearson_bo_covid` | 0,51 |
| `q4_<su_kien>_<nhom>` (chỉ hướng chính) | `q4_nga_ukraine_2022_xang` | 0,36 |
| `q5_<chuoi_my>_<chuoi_vn>_pearson_r`, `..._tre_1_thang` | `q5_diesel_us_diesel_vn_pearson_r` | 0,77 |
| `q5_<chi_so>_<nhom>_<thi_truong>_pearson_r` | `q5_gpr_diesel_viet_nam_pearson_r` | 0,44 |
| `q5_ty_le_bien_dong_<nhom>_vn_my` | `q5_ty_le_bien_dong_xang_vn_my` | 0,59 |

---

<a name="moi-truong"></a>

## Moi truong

<a name="moi-truong-01"></a>

### 1. Phiên bản và thư viện

Môi trường đã chạy: **Python 3.14.7**, **Windows 11 Pro 64-bit**, môi trường ảo `.venv`, pip. Phiên bản thư viện ghim bằng `==` trong `requirements.txt` theo `pip freeze` của `.venv`.

| Thư viện | Phiên bản | Mục đích |
|---|---|---|
| `pandas` | 3.1.2 | DataFrame, merge, groupby, chuỗi thời gian, thống kê |
| `numpy` | 2.5.5 | Lợi suất log, căn bậc hai, kiểm tra vô cực |
| `matplotlib` | 3.11.2 | Vẽ biểu đồ |
| `PyYAML` | 6.0.4 | Đọc `cau_hinh.yaml` |
| `python-calamine` | 0.10.0 | Đọc GPR `.xls` (pandas đã ngừng khuyến nghị `xlrd`) |
| `requests` | 2.34.2 | Gọi EIA API trong notebook thu thập |
| `python-dotenv` | 1.2.4 | Đọc `EIA_API_KEY` từ `.env` trong notebook thu thập |
| `pytest` | 9.2.0 | Kiểm thử |
| `ipykernel` | 7.4.0 | Chạy notebook bằng kernel `.venv` |

Thư viện chuẩn dùng cho hạ tầng: `abc`, `argparse`, `pathlib`, `json`, `logging`, `time`. Không dùng database, mô hình học máy hay framework điều phối. `cau_hinh.yaml` chứa mọi đường dẫn, mapping cột/sản phẩm/đơn vị, cửa sổ sự kiện, ngưỡng và seed (`20262`); đổi ngưỡng không cần mở tệp `.py`.

<a name="moi-truong-02"></a>

### 2. Kiểm thử

`pytest -q` cho **23 passed**, không cần mạng và không cần thư mục `data/`: test nạp dùng `tests/du_lieu_mau/` (fixture nhỏ cùng cấu trúc `raw/`, `external/`), test phân tích và vẽ dùng bảng giả 15 tháng trong `tests/bang_gia_mau.py`; đầu ra ghi vào `tmp_path`. Mỗi hàm công khai có ít nhất 2 test (thường + ca biên).

| Tệp test | Hàm test | Điều kiểm tra |
|---|---|---|
| `test_nap.py` | `test_nap_du_lieu_hop_le` | Đúng 7 cột, đủ 6 nguồn, tổng số dòng, giữ token gốc (`.`, `""`, `23,170.0`) |
| | `test_nap_du_lieu_thieu_tep` | Thiếu thư mục hoặc thiếu từng nguồn → `DoAnError` |
| | `test_nap_du_lieu_thieu_cot` | Tệp PVOIL thiếu cột giá → `ThieuCotError` nêu tên cột |
| `test_lam_sach.py` | `test_lam_sach_hop_le` | Đúng schema sạch, đơn vị chuẩn, khóa không trùng, quy đổi Brent tính tay; không sửa bảng đầu vào |
| | `test_lam_sach_bang_rong` | **Ca biên 1:** bảng rỗng → `DuLieuKhongHopLeError` |
| | `test_lam_sach_thieu_cot` | **Ca biên 2:** thiếu cột `gia_tri` → `ThieuCotError` |
| | `test_lam_sach_cot_toan_thieu` | **Ca biên 3:** cột giá PVOIL toàn trống → `DuLieuKhongHopLeError` |
| | `test_lam_sach_merge_khong_nhan_dong` | OxCGRT nhiều nước cùng ngày không nhân dòng giá; mỗi thị trường đúng chỉ số |
| | `test_lam_sach_khong_dung_ty_gia_tuong_lai` | `merge_asof` chỉ lấy mốc tỷ giá trước ngày giá |
| | `test_thong_ke_lam_sach_tinh_tay` | **Bất biến:** 4 số khuyết tật khớp số tính tay (1, 1, 2, 10) |
| | `test_thong_ke_lam_sach_vix_thieu_giu_nan` | VIX `.` đếm 1 ô thiếu, cột `vix` để NaN, không mất dòng giá |
| `test_phan_tich.py` | `test_bien_dong_theo_su_kien_ty_so` | Volatility tính tay; COVID gấp đôi đối chứng; sự kiện không có dữ liệu không có tỷ số |
| | `test_tuong_quan_boi_canh_bo_covid` | Pearson khớp pandas trước/sau khi bỏ tháng COVID; OxCGRT thiếu mẫu → NaN |
| | `test_tinh_cuc_tri_tinh_tay` | Mốc 100, giá 110/80/100 → tăng 10%, giảm 20%; thiếu cột → `ThieuCotError` |
| | `test_tinh_ty_so_bien_dong_mau_so_bang_0` | Mỹ không giảm → không chia, `mau_so_bang_0`, không ra vô cực |
| | `test_tong_hop_hop_le` | count, mean, min, max khớp số tính tay |
| | `test_tong_hop_thieu_cot` | Cột nhóm không tồn tại → `ThieuCotError` |
| | `test_tuong_quan_gia_tinh_tay` | Pearson cùng tháng và trễ 1 tháng khớp số tính tay |
| | `test_tra_loi_cau_hoi_hop_le` | Dict chỉ gồm số/chuỗi/None, không NaN/vô cực, ≥ 3 chỉ tiêu; chạy lại cho cùng kết quả |
| | `test_tra_loi_cau_hoi_bang_rong` | Bảng rỗng → `DuLieuKhongHopLeError` |
| `test_bieu_do.py` | `test_ve_bieu_do_tao_png` | Đủ 5 PNG đúng tên YAML, chỉ ghi trong thư mục được truyền |
| | `test_ve_bieu_do_du_lieu_rong` | Bảng rỗng → `DuLieuKhongHopLeError`, không tạo hình |
| | `test_ve_ty_so_bien_dong_tao_png` | H4 lưu đúng một PNG, tự tạo thư mục |

<a name="moi-truong-03"></a>

### 3. Kiểm tra tái lập

| Kiểm tra | Kết quả |
|---|---|
| `pytest -q` | 23 passed |
| `python chay.py --giai-doan tat-ca` | Thoát mã 0, khoảng 9 giây, stderr trống |
| `python chay.py --giai-doan sai` | argparse báo lỗi, thoát mã 2 |
| Xóa `data/interim/`, `data/processed/`, `ket_qua/` rồi chạy lại | Tạo lại đủ 3 CSV processed, 7 CSV kết quả, 5 PNG, `tom_tat.json`, `nhat_ky.log` |
| Chạy 2 lần liên tiếp | Các CSV và `tom_tat.json` giống hệt nhau (trừ `thoi_gian_chay_giay`) |
| SHA-256 của `data/raw/`, `data/external/` trước và sau khi chạy | Không đổi byte nào |
| Đường dẫn tuyệt đối trong mã, YAML | Không có; `CauHinh.kiem_tra()` từ chối đường dẫn tuyệt đối |
