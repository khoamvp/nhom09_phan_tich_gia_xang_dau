# Phân tích biến động giá dầu thô và giá xăng dầu thành phẩm (2018–2026)

![Python](https://img.shields.io/badge/Python-3.14-blue) ![Pandas](https://img.shields.io/badge/Data-Pandas-150458) ![NumPy](https://img.shields.io/badge/Analysis-NumPy-013243) ![Status](https://img.shields.io/badge/Status-Design-orange)

Đồ án cuối kỳ **MTH10605 – Python cho Khoa học Dữ liệu**. Dự án xây dựng pipeline thu thập, làm sạch, hợp nhất, phân tích và trực quan hóa giá dầu thô Brent, giá xăng/diesel giao ngay tại New York Harbor và giá bán lẻ xăng/diesel tại Việt Nam qua các cú sốc kinh tế – địa chính trị.

| 6 bộ dữ liệu | 5 loại giá | 5 sự kiện (3 chính + 2 phụ) | 3 chỉ số bối cảnh | 5 câu hỏi nhỏ |
| :---: | :---: | :---: | :---: | :---: |
| JSON, CSV, Excel | 1 dầu thô, 4 thành phẩm | 2020, 2022, 2023, 2025, 2026 | GPR, OxCGRT, VIX | Q1–Q5 |

> Mô tả chi tiết từng cột dữ liệu ở [`tai_lieu/tu_dien_du_lieu.md`](tai_lieu/tu_dien_du_lieu.md).

**Mục lục**

- [Cau hoi phan tich](#cau-hoi-phan-tich)
  - [1. Mục tiêu và phạm vi](#cau-hoi-phan-tich-01)
  - [2. Đối tượng nghiên cứu](#cau-hoi-phan-tich-02)
  - [3. Các cửa sổ sự kiện](#cau-hoi-phan-tich-03)
- [Nguon du lieu](#nguon-du-lieu)
  - [1. Danh sách nguồn và cách lấy](#nguon-du-lieu-01)
  - [2. EIA – thu thập ba chuỗi từ một API](#nguon-du-lieu-02)
  - [3. Cấu trúc sáu bảng đầu vào](#nguon-du-lieu-03)
  - [4. Kiểm tra điều kiện dữ liệu trước khi viết OOP](#nguon-du-lieu-04)
- [Cach chay](#cach-chay)
  - [1. Chuẩn bị môi trường và dữ liệu](#cach-chay-01)
  - [2. Chạy pipeline và kiểm thử](#cach-chay-02)
- [Cau truc thu muc](#cau-truc-thu-muc)
  - [1. Kiến trúc xử lý tổng thể](#cau-truc-thu-muc-01)
  - [2. Cây thư mục](#cau-truc-thu-muc-02)
  - [3. Đặc tả điểm vào chay.py](#cau-truc-thu-muc-03)
- [Danh sach lop](#danh-sach-lop)
  - [1. Thiết kế OOP](#danh-sach-lop-01)
  - [2. Đặc tả chi tiết 17 class và các phương thức](#danh-sach-lop-02)
    - [2.1. lop_co_so.py — lớp nền tảng (4 class)](#danh-sach-lop-02-01)
    - [2.2. cau_hinh.py — cấu hình (1 class)](#danh-sach-lop-02-02)
    - [2.3. nap.py — bộ nạp (7 class)](#danh-sach-lop-02-03)
    - [2.4. lam_sach.py — xử lý và hợp nhất (2 class)](#danh-sach-lop-02-04)
    - [2.5. phan_tich.py — dữ liệu nghiệp vụ và thống kê (2 class)](#danh-sach-lop-02-05)
    - [2.6. bieu_do.py — trực quan hóa (1 class)](#danh-sach-lop-02-06)
    - [2.7. Kiểm tra kỹ thuật OOP theo mục 5.1](#danh-sach-lop-02-07)
  - [3. Giao diện public bắt buộc](#danh-sach-lop-03)
    - [Ánh xạ giao diện public sang class nghiệp vụ](#danh-sach-lop-03-01)
    - [Docstring và quy tắc module](#danh-sach-lop-03-02)
- [Quyet dinh lam sach du lieu](#quyet-dinh-lam-sach-du-lieu)
  - [1. Schema và nguyên tắc chuẩn hóa](#quyet-dinh-lam-sach-du-lieu-01)
  - [2. Quy tắc làm sạch](#quyet-dinh-lam-sach-du-lieu-02)
  - [3. Hợp nhất: concat trước, merge sau](#quyet-dinh-lam-sach-du-lieu-03)
  - [4. Quy đổi đơn vị và phân loại](#quyet-dinh-lam-sach-du-lieu-04)
  - [5. Schema sạch và ba file đầu ra](#quyet-dinh-lam-sach-du-lieu-05)
  - [6. Hợp đồng dữ liệu trung gian và kiểm tra bất biến](#quyet-dinh-lam-sach-du-lieu-06)
- [Ket qua chinh](#ket-qua-chinh)
  - [Q1. Độ biến động Brent theo sự kiện](#ket-qua-chinh-01)
  - [Q2 và Q3. Tương quan GPR/OxCGRT với độ biến động Brent](#ket-qua-chinh-02)
  - [Q4. Tỷ số tăng giảm giá thành phẩm Việt Nam / Mỹ qua các cú sốc](#ket-qua-chinh-03)
  - [Q5. Tương quan biến động thành phẩm Mỹ và VN theo tháng](#ket-qua-chinh-04)
  - [Phân tích bổ trợ và kiểm chứng](#ket-qua-chinh-05)
  - [Bảng kết quả và biểu đồ](#ket-qua-chinh-06)
- [Moi truong](#moi-truong)
  - [1. Công nghệ và cấu hình](#moi-truong-01)
  - [2. Kế hoạch kiểm thử](#moi-truong-02)
  - [3. Lộ trình triển khai nhóm](#moi-truong-03)

---

<a name="cau-hoi-phan-tich"></a>

## Cau hoi phan tich

<a name="cau-hoi-phan-tich-01"></a>

### 1. Mục tiêu và phạm vi

Dự án có hai hướng nghiên cứu:   
(1) Đánh giá độ biến động của dầu thô trong các cú sốc lớn và mối tương quan với bối cảnh  
(2) So sánh mức biến động của các sản phẩm nhiên liệu tương ứng giữa Mỹ và Việt Nam.   
Sử dụng thống kê mô tả, phân tích chuỗi thời gian và tương quan; không dự báo, hồi quy hay khẳng định quan hệ nhân quả.

**Câu hỏi chính:** Trong giai đoạn 22/08/2018–16/04/2026, giá dầu thô Brent biến động mạnh gấp bao nhiêu lần trong năm sự kiện kinh tế – địa chính trị so với giai đoạn đối chứng, và mức tăng giảm giá bán lẻ xăng E5 RON92, diesel 0.05S tại Việt Nam bằng bao nhiêu phần so với mức tăng giảm của các sản phẩm tương ứng tại New York Harbor khi cùng quy đổi về VND/lít?

| Mã | Câu hỏi nhỏ | Phương pháp | Bảng sử dụng |
|---|---|---|---|
| Q1 | Brent biến động mạnh gấp bao nhiêu lần qua các cú sốc? | Log return, annualized volatility | `gia_dau_tho.csv` |
| Q2 | GPR tương quan thế nào với độ biến động Brent? | Trung bình tháng, Pearson | `gia_dau_tho.csv` |
| Q3 | OxCGRT tương quan thế nào với độ biến động Brent? | Tổng hợp quốc gia, Pearson theo tháng | `gia_dau_tho.csv` |
| Q4 | Xăng/diesel Việt Nam tăng giảm bằng bao nhiêu phần so với thành phẩm Mỹ? | Rolling 7 phiên, cực trị phần trăm, tỷ số | `gia_thanh_pham.csv` |
| Q5 | Thay đổi giá thành phẩm Mỹ và Việt Nam tương quan thế nào theo tháng? | Trung bình tháng, pct_change, Pearson | `gia_thanh_pham.csv` |

Thống kê mô tả là nội dung bổ trợ để kiểm tra và diễn giải dữ liệu, không phải câu hỏi chính riêng. VIX được ghép vào bảng sạch làm chỉ số bối cảnh thị trường tài chính.

```mermaid
flowchart TD
    A["Câu hỏi nghiên cứu"] --> B["Dầu thô Brent"]
    A --> C["Xăng dầu thành phẩm"]
    B --> Q1["Q1: Volatility theo sự kiện"]
    B --> Q2["Q2: GPR và volatility"]
    B --> Q3["Q3: OxCGRT và volatility"]
    C --> Q4["Q4: Tỷ số tăng giảm Mỹ - VN"]
    C --> Q5["Q5: Tương quan giá theo tháng"]
```

<a name="cau-hoi-phan-tich-02"></a>

### 2. Đối tượng nghiên cứu

| Mã chuỗi | Loại sản phẩm | Thị trường | Đơn vị gốc |
|---|---|---|---|
| `brent` | Dầu thô | Quốc tế | USD/thùng |
| `gasoline_us` | Xăng thành phẩm giao ngay | New York Harbor | USD/gallon Mỹ |
| `diesel_us` | Diesel thành phẩm giao ngay | New York Harbor | USD/gallon Mỹ |
| `e5_ron92` | Xăng E5 RON92 bán lẻ | Việt Nam | VND/lít |
| `diesel_vn` | Diesel 0.05S bán lẻ | Việt Nam | VND/lít |

Brent là một chuẩn giá dầu thô; xăng và diesel là thành phẩm lọc dầu. Không có giá dầu thô riêng cho RON92 hoặc diesel. Giá New York là giá giao ngay tại một thị trường cụ thể, **không phải giá bán lẻ Mỹ hay giá nhập khẩu Việt Nam**. Hai cặp nhiên liệu cùng nhóm nhưng khác tiêu chuẩn kỹ thuật và khâu định giá; phép so sánh chỉ phản ánh biến động quan sát được.

<a name="cau-hoi-phan-tich-03"></a>

### 3. Các cửa sổ sự kiện

| Mã sự kiện | Bắt đầu (bao gồm) | Kết thúc (bao gồm) |
|---|---|---|
| `covid_2020` | 2020-01-30 | 2020-06-30 |
| `nga_ukraine_2022` | 2022-02-24 | 2022-08-31 |
| `israel_hamas_2023` | 2023-10-07 | 2023-12-31 |
| `israel_iran_2025` | 2025-06-13 | 2025-06-24 |
| `iran_hormuz_2026` | 2026-02-28 | 2026-04-16 |
| `doi_chung` | Các ngày ngoài năm cửa sổ | Trong phạm vi nghiên cứu |

Ba cú sốc chính là COVID-19 (2020), Nga – Ukraine (2022) và Iran – Hormuz (2026). Israel – Hamas (2023) và Israel – Iran (2025) là hai sự kiện phụ dùng để đối chiếu theo cùng phương pháp Q1 và Q4.

Phạm vi trên dự kiến dựa vào độ phủ dữ liệu giá Việt Nam; cần xác nhận sau khi tải. Ngày kết thúc là giới hạn quan sát của nghiên cứu, không phải khẳng định sự kiện đã chấm dứt. Giai đoạn đối chứng có thể vẫn có các biến động khác. Khai báo toàn bộ mốc trong YAML.

---

<a name="nguon-du-lieu"></a>

## Nguon du lieu

<a name="nguon-du-lieu-01"></a>

### 1. Danh sách nguồn và cách lấy

| Dataset / liên kết | Cách lấy | Vị trí cục bộ (tính từ gốc repo) | Vai trò |
|---|---|---|---|
| [EIA Open Data](https://www.eia.gov/opendata/) | REST API phân trang, JSON | `data/raw/eia/page_*.json` | 3 chuỗi giá quốc tế theo phiên |
| [PVOIL CSV](https://raw.githubusercontent.com/KanaxNguyen/Oil_Price_Crawl/main/data_raw/raw_pvoil_oilprice.csv) | Tải trực tiếp | `data/raw/raw_pvoil_oilprice.csv` | Giá VN chính |
| Tỷ giá USD/VND theo ngày | Tải CSV từ [Investing.com](https://vn.investing.com/currencies/usd-vnd-historical-data), đổi tên thành `usd_vnd.csv` | `data/raw/usd_vnd.csv` | Quy đổi giá Mỹ sang VND |
| [GPR Excel](https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls) | Tải `.xls` | `data/external/gpr_daily_recent.xls` | Chỉ số rủi ro địa chính trị ngày |
| [OxCGRT CSV](https://raw.githubusercontent.com/OxCGRT/covid-policy-dataset/main/data/OxCGRT_compact_national_v1.csv) | Tải trực tiếp | `data/external/OxCGRT_compact_national_v1.csv` | Stringency Index theo ngày và quốc gia |
| [FRED VIXCLS](https://fred.stlouisfed.org/series/VIXCLS) | Tải CSV | `data/external/vix.csv` | Chỉ số biến động thị trường CBOE VIX theo ngày |

**Nguồn gốc và giấy phép:** [Repository giá VN](https://github.com/KanaxNguyen/Oil_Price_Crawl), [dataset lịch sử cần truy vết](https://www.kaggle.com/datasets/suthcong/fuel-prices-in-vietnam), [GPR – Caldara & Iacoviello](https://www.matteoiacoviello.com/gpr.htm), [OxCGRT](https://github.com/OxCGRT/covid-policy-dataset) (CC BY 4.0), [FRED – VIXCLS](https://fred.stlouisfed.org/series/VIXCLS) (dữ liệu CBOE, ghi nguồn). EIA là dữ liệu công của chính phủ Mỹ. CSV giá PVOIL và tệp tỷ giá chỉ dùng cho mục đích học tập. Ghi lại URL, ngày tải và giấy phép của từng tệp.

<a name="nguon-du-lieu-02"></a>

### 2. EIA – thu thập ba chuỗi từ một API

Endpoint: `https://api.eia.gov/v2/petroleum/pri/spt/data/` ([tài liệu API](https://www.eia.gov/opendata/documentation.php)). Đăng ký API key miễn phí, đặt biến môi trường `EIA_API_KEY`; không commit key.

| Series ID | Mã chuẩn | Nội dung |
|---|---|---|
| `RBRTE` | `brent` | Europe Brent Spot Price FOB |
| `EER_EPMRU_PF4_Y35NY_DPG` | `gasoline_us` | New York Harbor Conventional Gasoline Regular |
| `EER_EPD2DXL0_PF4_Y35NY_DPG` | `diesel_us` | New York Harbor Ultra-Low Sulfur No. 2 Diesel |

Thử một trang trong notebook trước khi viết bộ nạp:

```python
import os
import requests
import pandas as pd

url = "https://api.eia.gov/v2/petroleum/pri/spt/data/"
params = {
    "api_key": os.environ["EIA_API_KEY"],
    "frequency": "daily",
    "data[0]": "value",
    "facets[series][]": [
        "RBRTE", "EER_EPMRU_PF4_Y35NY_DPG", "EER_EPD2DXL0_PF4_Y35NY_DPG"
    ],
    "start": "2018-08-01", "end": "2026-04-16",
    "sort[0][column]": "period", "sort[0][direction]": "asc",
    "sort[1][column]": "series", "sort[1][direction]": "asc",
    "offset": 0, "length": 1000,
}
r = requests.get(url, params=params, timeout=30)
r.raise_for_status()
page = r.json()["response"]
pd.DataFrame(page["data"]).head()
```

Phân trang: tăng `offset` theo số dòng thực nhận đến khi đạt `response.total`; kiểm tra trang rỗng bất thường và khóa trùng, lưu nguyên JSON từng trang. Tải vào khu vực chuẩn bị bên ngoài repo, sau đó đặt bản snapshot vào `data/raw/eia/`; pipeline chính chỉ đọc. Lấy dư thời gian trước mốc đầu để tính rolling và lợi suất. Đoạn code minh họa chưa chạy với API key thật; xác nhận series, đơn vị và tổng số trang khi khảo sát.

<a name="nguon-du-lieu-03"></a>

### 3. Cấu trúc sáu bảng đầu vào

| Nguồn | Cột gốc cần đọc | Một dòng biểu diễn | Khóa sau kiểm tra |
|---|---|---|---|
| EIA | `period`, `series`, `value`, `units` | Một giá trong một phiên | ngày + series |
| PVOIL | `date`, `xang_e5_ron_92_ii`, `dau_do_0_05s_ii` | Hai giá trong một ngày | ngày |
| Tỷ giá | `Ngày` (dd/mm/yyyy), `Lần cuối` (VND/USD, dấu phẩy hàng nghìn) | Tỷ giá một ngày | ngày |
| GPR | `DAY`, `GPRD` | Chỉ số toàn cầu một ngày | ngày |
| OxCGRT | `Date`, `CountryCode`, `Jurisdiction`, `StringencyIndex_Average` | Chỉ số một quốc gia, một ngày | ngày + quốc gia sau lọc `NAT_TOTAL` |
| VIX | `observation_date`, `VIXCLS` | Chỉ số một ngày (`.` là ngày nghỉ) | ngày |

Tệp tỷ giá có số liệu theo ngày giao dịch; tải đủ ngày trước mốc đầu nghiên cứu. VIX đo mức biến động kỳ vọng của thị trường chứng khoán Mỹ; ô `.` là ngày sàn nghỉ. GPR đo rủi ro địa chính trị phản ánh trên báo chí; OxCGRT đo mức nghiêm ngặt của chính sách chống dịch (0–100), không đo hiệu quả chống dịch. OxCGRT chỉ dùng trong phạm vi dữ liệu thực có (dự kiến 2020–2022).

**Ví dụ dạng gốc (số giả định):**

| period | series | value | units |
|---|---|---:|---|
| 2022-02-24 | RBRTE | 100 | $/BBL |
| 2022-02-24 | EER_EPMRU_PF4_Y35NY_DPG | 2.80 | $/GAL |

| date | xang_e5_ron_92_ii | dau_do_0_05s_ii |
|---|---:|---:|
| 2022-03-01 | 25000 | 21000 |
| 2022-03-11 | 28000 | 23000 |

EIA là long format, CSV giá VN là wide format. Dùng `melt()` để chuyển giá VN thành mỗi dòng một sản phẩm. Không ghép ngang hai bảng giá theo ngày ngay từ đầu vì tần suất khác nhau.

<a name="nguon-du-lieu-04"></a>

### 4. Kiểm tra điều kiện dữ liệu trước khi viết OOP

| Tiêu chí | Thiết kế đáp ứng | Cần kiểm chứng |
|---|---|---|
| Ít nhất 2 nguồn độc lập | EIA, tỷ giá, GPR, OxCGRT, VIX, giá VN | Nguồn gốc và quyền sử dụng |
| Tệp ≥5 MB hoặc REST API phân trang | EIA | Thực sự tải nhiều trang |
| ≥20.000 dòng hoặc ≥4 bảng cần ghép | EIA + tỷ giá + GPR + OxCGRT + VIX, thêm giá VN | Log và khóa ghép thật |
| Ít nhất 3/4 khuyết tật | Khảo sát missing, duplicate, sai kiểu, danh mục | Số liệu trước/sau thật |
| Có ngày/giờ và giấy phép học tập | Mọi nguồn đều có trường thời gian | Xác nhận giấy phép |

Không nhân bản dòng hoặc tạo lỗi giả để đủ tiêu chí. Nếu nguồn VN thiếu nghiêm trọng, giấy phép không phù hợp hoặc không đủ loại khuyết tật, nhóm phải đổi nguồn hoặc điều chỉnh phạm vi hợp lệ trước khi triển khai.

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

Tải sáu bộ dữ liệu từ các liên kết ở mục **Nguon du lieu**, đặt đúng tên tệp/thư mục trong `data/raw/` và `data/external/`. Chỉ khi tải lại EIA mới cần tệp `.env` chứa `EIA_API_KEY`. Không sửa tệp thô bằng Excel hoặc ghi đè trong pipeline. Cấu hình đường dẫn trong `cau_hinh.yaml`. Notebook dùng để khảo sát và chuẩn bị dữ liệu ban đầu; không phải điểm vào bắt buộc khi chạy đồ án.

<a name="cach-chay-02"></a>

### 2. Chạy pipeline và kiểm thử

```bash
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml

# Hoặc chạy lần lượt (cần kết quả giai đoạn trước)
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do

pytest -q
```

`chay.py` nhận đúng năm giá trị cho `--giai-doan`, dùng argparse, mặc định cấu hình gốc `cau_hinh.yaml`. Mỗi giai đoạn thành công in một dòng `[xong] <giai-doan>`, ghi log chi tiết. Lỗi phải nêu rõ tệp/cột, trả exit code khác 0, không để traceback tràn ra màn hình. Chạy toàn bộ offline dưới 5 phút từ raw/external; tái tạo được interim, processed và ket_qua sau khi xóa. Đây là tiêu chí nghiệm thu, chưa phải kết quả đã đo.

---

<a name="cau-truc-thu-muc"></a>

## Cau truc thu muc

<a name="cau-truc-thu-muc-01"></a>

### 1. Kiến trúc xử lý tổng thể

```mermaid
flowchart TD
    A["6 nguồn JSON / CSV / Excel"] --> N["nap.py: đưa về schema thô"]
    N --> R["interim/bang_tho.csv"]
    R --> C["lam_sach.py: làm sạch từng nguồn"]
    C --> E["EIA: 3 chuỗi giá"]
    C --> V["PVOIL: 2 loại giá VN"]
    C --> T["Tỷ giá USD/VND"]
    C --> G["GPR: chỉ số ngày"]
    C --> O["OxCGRT: tổng hợp theo ngày"]
    C --> X["VIX: chỉ số ngày"]
    E --> P["Concat bảng giá long format"]
    V --> P
    P --> M["GhepDuLieu: bổ sung 4 bảng tra cứu"]
    T -->|merge_asof| M
    G -->|merge ngày| M
    O -->|merge ngày| M
    X -->|merge ngày| M
    M --> U["Quy đổi, gắn sự kiện, phân loại sản phẩm"]
    U --> S["DataFrame sạch chung"]
    S --> F["gia_xang_dau.csv"]
    S --> B["Tách theo loại sản phẩm"]
    B --> D["gia_dau_tho.csv"]
    B --> H["gia_thanh_pham.csv"]
    D --> Q["Q1 - Q3: Brent và bối cảnh"]
    H --> W["Q4 - Q5: so sánh Mỹ - VN"]
    Q --> K["Bảng kết quả, JSON, PNG"]
    W --> K
```

**Nguyên tắc:** Làm sạch riêng từng nguồn, nối dọc các bảng giá, ghép bốn bảng tra cứu một lần cho mọi dòng giá, rồi phân loại và tách hai nhánh phân tích. `concat()` không tạo thêm ngày quan sát và không đồng nghĩa với merge theo ngày. Cả dầu thô và thành phẩm đều giữ các cột tỷ giá, GPR, OxCGRT, VIX. Giá VN không phải quy đổi sang VND lần nữa.

Ba file `processed/` sinh từ cùng một DataFrame, không sửa độc lập. Hai bảng chuyên biệt giữ nguyên schema long của bảng chung; có thể pivot sang wide trong phân tích. Sáu hàm public chỉ truyền một DataFrame; `chay.py` chịu trách nhiệm ghi ba file, còn `BangGia` tách các lát cắt khi cần phân tích.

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
│   ├── raw/
│   │   ├── eia/page_*.json
│   │   ├── raw_pvoil_oilprice.csv
│   │   └── usd_vnd.csv
│   ├── external/
│   │   ├── gpr_daily_recent.xls
│   │   ├── OxCGRT_compact_national_v1.csv
│   │   └── vix.csv
│   ├── interim/bang_tho.csv
│   └── processed/
│       ├── gia_xang_dau.csv
│       ├── gia_dau_tho.csv
│       └── gia_thanh_pham.csv
├── src/gia_xang_dau/
│   ├── __init__.py
│   ├── cau_hinh.py
│   ├── lop_co_so.py
│   ├── nap.py
│   ├── lam_sach.py
│   ├── phan_tich.py
│   └── bieu_do.py
├── notebooks/1.0-khao-sat-ban-dau.ipynb
├── tests/
│   ├── du_lieu_mau/
│   ├── test_nap.py
│   ├── test_lam_sach.py
│   ├── test_phan_tich.py
│   └── test_bieu_do.py
├── ket_qua/
│   ├── hinh/
│   ├── bang/
│   ├── tom_tat.json
│   └── nhat_ky.log
└── tai_lieu/
    ├── BAO_CAO.pdf
    ├── SLIDE.pdf
    └── tu_dien_du_lieu.md
```

| Module | Nhiệm vụ | Đầu ra |
|---|---|---|
| `nap.py` | Đọc JSON/CSV/Excel, chọn cột, melt, giữ giá trị gốc | Bảng thô chung |
| `lam_sach.py` | Clean từng nguồn, concat giá, merge tra cứu, quy đổi, phân loại | DataFrame sạch chung |
| `phan_tich.py` | Tách dầu thô/thành phẩm, tính Q1–Q5 và thống kê mô tả | DataFrame thống kê, dict kết quả |
| `bieu_do.py` | Vẽ biểu đồ từ dữ liệu đã phân tích | PNG |
| `cau_hinh.py`, `lop_co_so.py` | YAML, ABC, ngoại lệ | Thành phần dùng chung |
| `chay.py` | Điều phối, ghi log và lưu các tệp | Pipeline tái lập |

`raw/` và `external/` chỉ đọc; đường dẫn tương đối từ gốc. `.gitignore` loại `data/`, `ket_qua/`, `.venv/`, `__pycache__/`, `.env`. Repo private dưới 50 MB; không commit dữ liệu thô hoặc API key.

<a name="cau-truc-thu-muc-03"></a>

### 3. Đặc tả điểm vào `chay.py`

Không cần class thứ 17 để điều phối CLI. Các `def` đề xuất sau chỉ làm việc với đường dẫn, tham số, lưu kết quả và logging; logic Pandas nằm trong lớp nghiệp vụ.

```python
def chay_nap(cau_hinh: CauHinh) -> pd.DataFrame: ...
def chay_lam_sach(cau_hinh: CauHinh) -> pd.DataFrame: ...
def chay_phan_tich(cau_hinh: CauHinh) -> dict[str, object]: ...
def chay_bieu_do(cau_hinh: CauHinh) -> list[Path]: ...
def chay_tat_ca(cau_hinh: CauHinh) -> None: ...
def main() -> int: ...


if __name__ == "__main__":
    raise SystemExit(main())
```

| Hàm | Đọc / gọi | Ghi / trả về |
|---|---|---|
| `chay_nap` | `BoNapDuLieu.doc_tat_ca()` | `interim/bang_tho.csv`, raw DataFrame |
| `chay_lam_sach` | Đọc interim; `LamSachDuLieu.bao_cao_lam_sach()` | 3 CSV processed, audit CSV, bảng sạch |
| `chay_phan_tich` | Đọc bảng sạch chung; `PhanTichGia` | 6 bảng phân tích, dict kết quả |
| `chay_bieu_do` | Đọc bảng sạch; `VeBieuDo.ve_tat_ca()` | 5 PNG và danh sách đường dẫn |
| `chay_tat_ca` | Gọi 4 giai đoạn theo đúng thứ tự | `tom_tat.json` đầy đủ, log |
| `main` | `argparse`, cấu hình, logging, xử lý ngoại lệ | Mã thoát 0 hoặc khác 0 |

```mermaid
flowchart TD
    A["main: argparse + CauHinh"] --> B["chay_nap"]
    B --> C["interim/bang_tho.csv"]
    C --> D["chay_lam_sach"]
    D --> E["gia_xang_dau.csv"]
    D --> F["gia_dau_tho.csv"]
    D --> G["gia_thanh_pham.csv"]
    D --> AU["Audit CSV"]
    E --> H["chay_phan_tich"]
    E --> I["chay_bieu_do"]
    H --> J["6 CSV kết quả"]
    I --> K["5 PNG"]
    J --> L["tom_tat.json"]
    K --> L
    AU --> L
```

**Quy tắc chạy:** Khi chạy từng giai đoạn, báo lỗi có ngữ cảnh nếu thiếu tệp của giai đoạn trước. Khi chạy `tat-ca`, tạo các thư mục đầu ra nếu chưa có, đọc cấu hình đúng một lần, gọi cùng logic như chạy riêng. Tổng hợp JSON từ các kết quả vừa sinh; không đọc số liệu cũ sau một giai đoạn lỗi. `so_dong_tho` là số dòng raw chuẩn hóa (bao gồm dòng tra cứu), `so_dong_sach` là số dòng bảng giá sạch chung, không cộng thêm hai bảng chuyên biệt. Audit giữ các dòng tổng số theo nguồn và theo bước; thống kê 4 loại lỗi lấy từ audit/tính lại, không dùng chênh lệch `so_dong_tho - so_dong_sach` vì hai bảng khác grain. Ghi thời gian bằng `time.perf_counter()`. Chỉ in `[xong] nap`, `[xong] lam-sach`, `[xong] phan-tich`, `[xong] bieu-do` khi giai đoạn tương ứng thành công; log chi tiết vào `nhat_ky.log`. Lỗi thư viện ở biên IO cần chuyển sang `DoAnError`, lỗi không dự kiến được xử lý ở `main` để không tràn traceback ra terminal. Không ghi dữ liệu gốc.

---

<a name="danh-sach-lop"></a>

## Danh sach lop

<a name="danh-sach-lop-01"></a>

### 1. Thiết kế OOP

Dự án có 17 lớp, bao gồm 3 ngoại lệ. Kế thừa tập trung ở bộ nạp; khâu làm sạch, phân tích và vẽ sử dụng các phương thức theo trách nhiệm thay vì tạo một lớp cho từng phép tính.

| Tên lớp | Tệp chứa | Trách nhiệm |
|---|---|---|
| `DoAnError` | `lop_co_so.py` | Ngoại lệ gốc do nhóm định nghĩa. |
| `ThieuCotError` | `lop_co_so.py` | Báo thiếu cột bắt buộc. |
| `DuLieuKhongHopLeError` | `lop_co_so.py` | Báo bảng rỗng, khóa mâu thuẫn hoặc cột bắt buộc không có giá trị hợp lệ. |
| `NguonDuLieu` | `lop_co_so.py` | ABC định nghĩa phương thức trừu tượng `doc()`. |
| `CauHinh` | `cau_hinh.py` | Đọc, xác thực và cung cấp tham số YAML. |
| `NapEIA` | `nap.py` | Đọc các trang JSON EIA cục bộ. |
| `NapGiaVietNam` | `nap.py` | Đọc CSV giá PVOIL và chuyển dạng long. |
| `NapTyGia` | `nap.py` | Đọc CSV tỷ giá USD/VND theo ngày. |
| `NapGPR` | `nap.py` | Đọc bảng Excel GPR. |
| `NapOxCGRT` | `nap.py` | Đọc các cột cần thiết của CSV OxCGRT. |
| `NapFRED` | `nap.py` | Đọc chuỗi VIX tải từ FRED. |
| `BoNapDuLieu` | `nap.py` | Điều phối danh sách bộ nạp, hợp nhất schema thô. |
| `LamSachDuLieu` | `lam_sach.py` | Clean theo nguồn, ghi nhận khuyết tật và điều phối ghép. |
| `GhepDuLieu` | `lam_sach.py` | Concat giá, merge bốn bảng tra cứu và quy đổi. |
| `BangGia` | `phan_tich.py` | Kiểm tra schema và cung cấp các lát cắt dầu thô/thành phẩm. |
| `PhanTichGia` | `phan_tich.py` | Tính Q1–Q5 và thống kê mô tả. |
| `VeBieuDo` | `bieu_do.py` | Vẽ và lưu năm biểu đồ. |

Áp dụng đa hình khi `BoNapDuLieu` gọi `doc()` của các bộ nạp. Truyền đối tượng qua `__init__` để thể hiện quan hệ chứa thực tế. Dùng `BangGia.__len__()` kiểm tra số quan sát, `CauHinh.__getitem__()` đọc cấu hình, `__repr__()` hỗ trợ log, `@property` cho seed và `@staticmethod` cho công thức phần trăm. Không cần lớp mới chỉ để tách hoặc xuất CSV.

<a name="danh-sach-lop-02"></a>

### 2. Đặc tả chi tiết 17 class và các phương thức

> Các đoạn Python sau là **class skeleton** (khung giao diện, chưa triển khai phần thân). Dấu `...` đánh dấu logic nhóm cần viết. Tên nội bộ có thể điều chỉnh khi tích hợp; sáu hàm public ở mục 3 phải giữ đúng chữ ký. Các ví dụ nhỏ chỉ giải thích cách dùng, không phải mã nguồn hoàn chỉnh để nộp. Sử dụng `from __future__ import annotations` nếu cần tham chiếu lớp khai báo sau; import `Path`, `pandas as pd`, các lớp từ module tương ứng. Mỗi class và phương thức công khai khi cài đặt phải có docstring theo khuôn học phần.

**Quy ước:** `df` là DataFrame; `cau_hinh` là đối tượng `CauHinh` đã kiểm tra; `nguon` là mã nguồn. Phương thức nội bộ bắt đầu bằng `_`. Các phương thức clean không sửa DataFrame đầu vào. Constructor lưu đối tượng/phụ thuộc, kiểm tra điều kiện cần thiết, không tự tải mạng hoặc ghi tệp. Các bảng kết quả phân tích được dùng chung cho CSV, JSON và biểu đồ.

<a name="danh-sach-lop-02-01"></a>

#### 2.1. `lop_co_so.py` — lớp nền tảng (4 class)

##### Class 01–03 — Ngoại lệ

```python
class DoAnError(Exception):
    """Base exception for the project."""
    pass


class ThieuCotError(DoAnError):
    """Required columns are missing."""
    pass


class DuLieuKhongHopLeError(DoAnError):
    """Input data violates the data contract."""
    pass
```

| Class | Khi dùng | Ví dụ thông báo |
|---|---|---|
| `DoAnError` | Không tìm thấy tệp, cấu hình không đọc được, lỗi IO được chuyển đổi | `Khong doc duoc ...` |
| `ThieuCotError` | Thiếu một hoặc nhiều cột bắt buộc | `EIA: thieu cot period` |
| `DuLieuKhongHopLeError` | Bảng rỗng, cột bắt buộc toàn thiếu, giá trị cấu hình sai, khóa xung đột | `GPR: khoa ngay khong duy nhat` |

Không cần tự định nghĩa `__init__` cho ba class này; kế thừa chức năng của `Exception`. Bắt các lỗi thư viện dự kiến tại ranh giới IO/validation rồi chuyển sang ngoại lệ riêng có ngữ cảnh (`raise DoAnError(...) from exc`). `chay.py` chịu trách nhiệm thông báo và exit code, không nuốt lỗi bằng `except: pass`.

##### Class 04 — `NguonDuLieu`

```python
from abc import ABC, abstractmethod
from pathlib import Path
import pandas as pd


class NguonDuLieu(ABC):
    def __init__(self, ten: str, duong_dan: Path) -> None: ...

    @abstractmethod
    def doc(self) -> pd.DataFrame: ...

    def kiem_tra_cot(self, df: pd.DataFrame, cac_cot: list[str]) -> None: ...

    def __repr__(self) -> str: ...
```

| Phương thức | Trách nhiệm / hợp đồng |
|---|---|
| `__init__` | Lưu tên và đường dẫn nguồn. |
| `doc` | Bắt buộc lớp con override; đọc cục bộ, trả đúng bảy cột raw chuẩn, không sửa tệp. |
| `kiem_tra_cot` | So sánh cột bắt buộc với `df.columns`, nêu tên nguồn và cột thiếu trong `ThieuCotError`. |
| `__repr__` | Trả thông tin bộ nạp; dùng thật trong log của `BoNapDuLieu`, không hiển thị API key. |

Năm lớp con có cùng giao diện nhưng khác định dạng/logic đọc. Lớp điều phối không cần `if isinstance(...)` để lựa chọn cách đọc. Đây là vị trí tự nhiên để minh họa abstraction, inheritance và polymorphism.

<a name="danh-sach-lop-02-02"></a>

#### 2.2. `cau_hinh.py` — cấu hình (1 class)

##### Class 05 — `CauHinh`

```python
class CauHinh:
    def __init__(self, du_lieu: dict[str, object]) -> None: ...

    @classmethod
    def tu_tep(cls, duong_dan: str | Path) -> "CauHinh": ...

    def kiem_tra(self) -> None: ...

    def __getitem__(self, khoa: str) -> object: ...

    @property
    def seed(self) -> int: ...
```

| Phương thức | Trách nhiệm / hợp đồng |
|---|---|
| `__init__` | Lưu bản cấu hình và gọi kiểm tra; không đọc file ngầm. |
| `tu_tep` | `yaml.safe_load`, xác thực nội dung và tạo instance; lỗi đọc/parse chuyển sang `DoAnError`. |
| `kiem_tra` | Kiểm tra đủ khóa, kiểu, ngưỡng dương, ngày bắt đầu/kết thúc, cửa sổ sự kiện không chồng lấn, mapping và đường dẫn tương đối. Không kiểm tra sự tồn tại của dữ liệu thật khi chạy test phân tích. |
| `__getitem__` | Cho phép `cau_hinh["phan_tich"]`, `cau_hinh["su_kien"]`; báo lỗi cấu hình nếu khóa không có. |
| `seed` | Thuộc tính chỉ đọc; dùng cho thao tác có yếu tố ngẫu nhiên nếu có và ghi vào JSON. |

```python
cau_hinh = CauHinh.tu_tep("cau_hinh.yaml")
params = cau_hinh["phan_tich"]
seed = cau_hinh.seed
```

Dùng một đối tượng cấu hình đã chọn cho cả pipeline. Không tạo cấu hình mặc định bên trong các lớp nghiệp vụ. Thay ngưỡng, mốc sự kiện hoặc mapping không cần sửa thuật toán.

<a name="danh-sach-lop-02-03"></a>

#### 2.3. `nap.py` — bộ nạp (7 class)

**Hợp đồng chung:** mỗi `doc()` trả `nguon, tep, ngay, chuoi, gia_tri, don_vi, khu_vuc`. Chọn và đổi tên cột kỹ thuật, giữ token giá/ngày gốc dưới dạng văn bản (không biến giá trị thiếu thành chuỗi giả `"nan"`). Chưa chuyển kiểu, chưa bỏ trùng, chưa quy đổi tiền. `chuoi` giữ nhãn gốc để bước chuẩn hóa kiểm đếm được; `khu_vuc` là vùng giá hoặc mã quốc gia. Dùng cấu hình nguồn thay vì gắn tên tệp/cột cố định vào hàm.

##### Class 06 — `NapEIA`

```python
class NapEIA(NguonDuLieu):
    def __init__(self, duong_dan: Path, cau_hinh: CauHinh) -> None: ...

    def doc(self) -> pd.DataFrame: ...

    def _doc_trang(self, duong_dan: Path) -> pd.DataFrame: ...
```

| Phương thức | Trách nhiệm |
|---|---|
| `__init__` | Nhận thư mục JSON, cấu hình series và pattern tệp; gọi constructor cha. |
| `_doc_trang` | Đọc một JSON, lấy `response.data`, kiểm tra trường `period`, `series`, `value`, `units`; thêm tên tệp. |
| `doc` | Duyệt các trang theo thứ tự ổn định, gọi `_doc_trang`, concat; báo thiếu trang/nguồn rỗng bất thường. |

API phân trang thực hiện khi chuẩn bị dataset trong notebook; `NapEIA` đọc snapshot, không gọi mạng. Không loại dòng trùng ở bước nạp.

##### Class 07 — `NapGiaVietNam`

```python
class NapGiaVietNam(NguonDuLieu):
    def __init__(self, ten: str, duong_dan: Path, cau_hinh: CauHinh) -> None: ...

    def doc(self) -> pd.DataFrame: ...

    def _chuyen_long(self, df: pd.DataFrame) -> pd.DataFrame: ...
```

| Phương thức | Trách nhiệm |
|---|---|
| `__init__` | Nhận mã `pvoil`, đường dẫn và cấu hình cột/vùng tương ứng. |
| `doc` | Đọc CSV, kiểm tra cột ngày + hai giá sản phẩm, gọi `_chuyen_long`. |
| `_chuyen_long` | `melt` hai cột giá thành `chuoi` và `gia_tri`, thêm đơn vị, nguồn, vùng; giữ cả ô giá thiếu cho audit. |

Mỗi nguồn giá Việt Nam là một **instance** của class này (hiện chỉ có PVOIL), không tạo class riêng cho từng doanh nghiệp.

##### Class 08 — `NapTyGia`

```python
class NapTyGia(NguonDuLieu):
    def __init__(self, duong_dan: Path, cau_hinh: CauHinh) -> None: ...

    def doc(self) -> pd.DataFrame: ...
```

`__init__` nhận cấu hình tỷ giá; `doc()` đọc CSV theo dấu phân cách khai báo trong YAML, kiểm tra cột ngày và cột giá rồi chuẩn hóa cấu trúc thô. Không nội suy hay ghép tỷ giá ở đây.

##### Class 09 — `NapGPR`

```python
class NapGPR(NguonDuLieu):
    def __init__(self, duong_dan: Path, cau_hinh: CauHinh) -> None: ...

    def doc(self) -> pd.DataFrame: ...
```

`__init__` nhận đường dẫn và tên sheet/cột theo khảo sát; `doc()` đọc Excel `.xls` (engine `calamine`), chọn `DAY`, `GPRD` và đưa về schema raw. Không tổng hợp tháng ở khâu nạp.

##### Class 10 — `NapOxCGRT`

```python
class NapOxCGRT(NguonDuLieu):
    def __init__(self, duong_dan: Path, cau_hinh: CauHinh) -> None: ...

    def doc(self) -> pd.DataFrame: ...
```

`__init__` nhận cấu hình cột, phạm vi quốc gia; `doc()` đọc đúng cột CSV, lọc `Jurisdiction == NAT_TOTAL`, giữ `CountryCode` trong `khu_vuc`. Không groupby ngày trước khi kiểm tra khóa quốc gia + ngày. Có thể dùng `usecols` để giảm bộ nhớ.

##### Class 11 — `NapFRED`

```python
class NapFRED(NguonDuLieu):
    def __init__(self, ten: str, duong_dan: Path, cau_hinh: CauHinh) -> None: ...

    def doc(self) -> pd.DataFrame: ...
```

`__init__` nhận mã chuỗi FRED (hiện là `vix`) và cấu hình; `doc()` đọc CSV `observation_date`, `VIXCLS`, giữ nguyên token `.` (ngày nghỉ) để khâu làm sạch đếm là giá trị thiếu.

##### Class 12 — `BoNapDuLieu`

```python
class BoNapDuLieu:
    def __init__(self, cac_nguon: list[NguonDuLieu]) -> None: ...

    @classmethod
    def tu_cau_hinh(
        cls, duong_dan: Path, cau_hinh: CauHinh
    ) -> "BoNapDuLieu": ...

    def doc_tat_ca(self) -> pd.DataFrame: ...
```

| Phương thức | Trách nhiệm |
|---|---|
| `__init__` | Nhận danh sách đối tượng bộ nạp; giữ chúng để sử dụng thực tế. |
| `tu_cau_hinh` | Tạo sáu bộ nạp từ cấu hình và thư mục dữ liệu được truyền; không âm thầm đọc thư mục `data/` của nhóm nếu đang dùng fixture. |
| `doc_tat_ca` | Gọi `doc()` lần lượt; kiểm tra schema/số dòng, log từng nguồn bằng `repr`, concat và trả DataFrame thô. |

Ví dụ logic điều phối (không phải toàn bộ cài đặt):

```python
cac_bang = []
for nguon in self.cac_nguon:
    logger.info("Loading %r", nguon)
    bang = nguon.doc()
    cac_bang.append(bang)
return pd.concat(cac_bang, ignore_index=True)
```

```mermaid
classDiagram
    class NguonDuLieu {
        <<abstract>>
        +doc() DataFrame
        +kiem_tra_cot(df, cac_cot)
        +__repr__() str
    }
    NguonDuLieu <|-- NapEIA
    NguonDuLieu <|-- NapGiaVietNam
    NguonDuLieu <|-- NapTyGia
    NguonDuLieu <|-- NapGPR
    NguonDuLieu <|-- NapOxCGRT
    NguonDuLieu <|-- NapFRED
    BoNapDuLieu o-- NguonDuLieu : cac_nguon
    class BoNapDuLieu {
        +tu_cau_hinh(duong_dan, cau_hinh)
        +doc_tat_ca() DataFrame
    }
```

<a name="danh-sach-lop-02-04"></a>

#### 2.4. `lam_sach.py` — xử lý và hợp nhất (2 class)

##### Class 13 — `LamSachDuLieu`

```python
class LamSachDuLieu:
    def __init__(self, cau_hinh: CauHinh, bo_ghep: GhepDuLieu) -> None: ...

    def tach_nguon(self, df: pd.DataFrame) -> dict[str, pd.DataFrame]: ...

    def chuyen_kieu(
        self, df: pd.DataFrame, nguon: str
    ) -> tuple[pd.DataFrame, int]: ...

    def xu_ly_thieu(
        self, df: pd.DataFrame, nguon: str
    ) -> tuple[pd.DataFrame, int]: ...

    def chuan_hoa(
        self, df: pd.DataFrame, nguon: str
    ) -> tuple[pd.DataFrame, int]: ...

    def bo_trung(
        self, df: pd.DataFrame, nguon: str
    ) -> tuple[pd.DataFrame, int]: ...

    def clean_tung_nguon(
        self, df: pd.DataFrame, nguon: str
    ) -> tuple[pd.DataFrame, dict[str, int]]: ...

    def _chay_co_audit(
        self, df: pd.DataFrame
    ) -> tuple[pd.DataFrame, dict[str, int], pd.DataFrame]: ...

    def bao_cao_lam_sach(
        self, df: pd.DataFrame
    ) -> tuple[pd.DataFrame, dict[str, int], pd.DataFrame]: ...

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame: ...

    def thong_ke_lam_sach(
        self, truoc: pd.DataFrame, sau: pd.DataFrame
    ) -> dict[str, int]: ...
```

| Phương thức | Input → Output / trách nhiệm |
|---|---|
| `__init__` | Nhận cấu hình và đối tượng ghép, không tự tạo cấu hình mới. |
| `tach_nguon` | Raw → dict bảng theo nguồn; kiểm tra schema, mã nguồn và dữ liệu bắt buộc. |
| `xu_ly_thieu` | Chuẩn hóa token NA, nhận diện thiếu gốc ở trường áp dụng; trả bảng và số lỗi. |
| `chuyen_kieu` | Parse ngày/số theo nguồn, nhận diện token sai định dạng không phải NA gốc; trả bảng và số lỗi. |
| `chuan_hoa` | Map mã sản phẩm, đơn vị, vùng; đếm nhãn thực sự chưa chuẩn được xử lý. |
| `bo_trung` | Xóa bản sao cùng khóa/giá (không dùng tên tệp làm khóa nghiệp vụ); khóa xung đột báo lỗi. |
| `clean_tung_nguon` | Gọi bốn thao tác theo thứ tự đã chốt, xử lý dòng không hợp lệ, trả bảng và 4 số audit. |
| `_chay_co_audit` | Chạy clean sáu nguồn + `bo_ghep.ghep_tat_ca`, trả bảng sạch, dict 4 khóa và bảng audit chi tiết. |
| `bao_cao_lam_sach` | Trả ba kết quả của `_chay_co_audit` để CLI ghi file mà không gọi private. |
| `lam_sach` | Chỉ lấy DataFrame từ quy trình trên; không ghi file. |
| `thong_ke_lam_sach` | Tái chạy cùng quy tắc trên `truoc`, đối chiếu với `sau` đã chuẩn hóa kiểu/thứ tự; trả dict bốn khóa, không dựa vào trạng thái từ lần gọi trước. |

`chay.py` có thể gọi `lam_sach()` và `thong_ke_lam_sach()` độc lập. Để xuất audit chi tiết mà không gọi phương thức private từ ngoài lớp, `bao_cao_lam_sach()` gọi `_chay_co_audit()`. CLI dùng phương thức này để tính một lần rồi lưu cả ba đầu ra; wrapper public `lam_sach()` vẫn trả duy nhất DataFrame. Đây không phải hàm public cấp gói thứ bảy.

##### Class 14 — `GhepDuLieu`

```python
class GhepDuLieu:
    def __init__(self, cau_hinh: CauHinh) -> None: ...

    def concat_gia(self, cac_bang_gia: list[pd.DataFrame]) -> pd.DataFrame: ...

    def tong_hop_oxcgrt(self, df: pd.DataFrame) -> pd.DataFrame: ...

    def ghep_ty_gia(self, gia: pd.DataFrame, ty_gia: pd.DataFrame) -> pd.DataFrame: ...

    def ghep_boi_canh(
        self, gia: pd.DataFrame, gpr: pd.DataFrame, oxcgrt: pd.DataFrame
    ) -> pd.DataFrame: ...

    def quy_doi(self, df: pd.DataFrame) -> pd.DataFrame: ...

    def phan_loai(self, df: pd.DataFrame) -> pd.DataFrame: ...

    def gan_su_kien(self, df: pd.DataFrame) -> pd.DataFrame: ...

    def ghep_tat_ca(self, cac_bang: dict[str, pd.DataFrame]) -> pd.DataFrame: ...
```

| Phương thức | Input → Output / trách nhiệm |
|---|---|
| `__init__` | Nhận cấu hình merge, đơn vị và sự kiện. |
| `concat_gia` | Ba bảng giá long → một bảng giá; kiểm tra khóa `(ngay, ma_chuoi, nguon, khu_vuc)`. |
| `tong_hop_oxcgrt` | Quốc gia/ngày → một dòng/ngày; mean Stringency và count quốc gia. |
| `ghep_ty_gia` | Giá + tỷ giá → bảng có `ngay_ty_gia`, `ty_gia`; backward asof, kiểm tra số dòng. |
| `ghep_boi_canh` | Giá + GPR + OxCGRT tổng hợp → bảng thêm chỉ số; hai left merge N:1. |
| `quy_doi` | Tạo `gia_vnd_lit` theo đơn vị; giữ giá gốc. |
| `phan_loai` | Gắn `loai_san_pham`, `nhom_nhien_lieu`, `thi_truong` theo mapping. |
| `gan_su_kien` | Gắn mã sự kiện, `nam`, `thang`; đánh dấu dữ liệu đệm ngoài phạm vi. |
| `ghep_tat_ca` | Điều phối các bước trên; kiểm tra schema và khóa cuối; không ghi CSV. |

```mermaid
flowchart TD
    A["LamSachDuLieu.lam_sach()"] --> B["_chay_co_audit()"]
    B --> C["tach_nguon()"] --> D["clean_tung_nguon() x 6"]
    D --> E["xu_ly_thieu / chuyen_kieu / chuan_hoa / bo_trung"]
    E --> F["GhepDuLieu.ghep_tat_ca()"]
    F --> G["concat_gia()"] --> H["ghep_ty_gia()"]
    F --> I["tong_hop_oxcgrt()"]
    H --> J["ghep_boi_canh()"]
    I --> J
    J --> K["quy_doi()"] --> L["phan_loai()"] --> M["gan_su_kien()"]
    M --> N["DataFrame sạch chung + audit"]
```

Quan hệ chứa: `LamSachDuLieu(cau_hinh, GhepDuLieu(cau_hinh))` giữ `self.bo_ghep` và gọi `self.bo_ghep.ghep_tat_ca(cac_bang_sach)`. Không nhét toàn bộ clean + merge trong wrapper `lam_sach()`.

<a name="danh-sach-lop-02-05"></a>

#### 2.5. `phan_tich.py` — dữ liệu nghiệp vụ và thống kê (2 class)

##### Class 15 — `BangGia`

```python
class BangGia:
    def __init__(self, df: pd.DataFrame, cau_hinh: CauHinh) -> None: ...

    def kiem_tra(self) -> None: ...

    def __len__(self) -> int: ...

    def lay_tat_ca(self) -> pd.DataFrame: ...

    def lay_gia_dau_tho(self) -> pd.DataFrame: ...

    def lay_gia_thanh_pham(self) -> pd.DataFrame: ...

    def lay_gia_viet_nam(self) -> pd.DataFrame: ...

    def lay_gia_the_gioi(self) -> pd.DataFrame: ...

    def lay_trong_pham_vi(self, df: pd.DataFrame) -> pd.DataFrame: ...
```

| Phương thức | Trách nhiệm |
|---|---|
| `__init__` | Giữ bản sao bảng sạch đã kiểm tra, chuẩn hóa kiểu cần thiết khi đọc lại CSV. |
| `kiem_tra` | Kiểm tra schema, khóa, cột bắt buộc có giá trị hợp lệ; không yêu cầu GPR/Stringency đầy đủ toàn kỳ. |
| `__len__` | Số dòng lưu trong bảng; CLI dùng để ghi `so_dong_sach` và kiểm tra phân hoạch. |
| `lay_tat_ca` | Bản sao toàn bộ bảng sạch. |
| `lay_gia_dau_tho` | Chỉ `loai_san_pham == dau_tho`; giữ schema chung và dữ liệu đệm. |
| `lay_gia_thanh_pham` | Chỉ `loai_san_pham == thanh_pham`; giữ các nguồn độc lập. |
| `lay_gia_viet_nam` | Lọc thị trường `viet_nam`; dùng trong đối chiếu hai doanh nghiệp. |
| `lay_gia_the_gioi` | Lọc thị trường quốc tế và Mỹ; dùng trong biểu đồ diễn biến quốc tế. |
| `lay_trong_pham_vi` | Lọc ngày trong phạm vi nghiên cứu; gọi **sau** khi tính lợi suất/rolling nếu cần lịch sử đệm. |

```python
bang_gia = BangGia(df_sach, cau_hinh)
dau_tho = bang_gia.lay_gia_dau_tho()
thanh_pham = bang_gia.lay_gia_thanh_pham()
assert len(dau_tho) + len(thanh_pham) == len(bang_gia)
```

Ví dụ minh họa bất biến, không dùng `assert` thay cho ngoại lệ chủ động trong pipeline thật. `chay.py` xuất hai bảng trên cùng bảng tổng hợp. Không có ghi file trong `BangGia`.

##### Class 16 — `PhanTichGia`

```python
class PhanTichGia:
    def __init__(self, bang_gia: BangGia, cau_hinh: CauHinh) -> None: ...

    def thong_ke_mo_ta(self, theo: list[str]) -> pd.DataFrame: ...

    def tinh_log_return(self, df: pd.DataFrame) -> pd.DataFrame: ...

    def tinh_volatility(self, loi_suat: pd.Series) -> float: ...

    def bien_dong_theo_su_kien(self) -> pd.DataFrame: ...

    def volatility_theo_thang(self) -> pd.DataFrame: ...

    def tuong_quan_boi_canh(self) -> pd.DataFrame: ...

    @staticmethod
    def tinh_phan_tram(gia: pd.Series, gia_goc: float) -> pd.Series: ...

    def trung_binh_truot(self, df: pd.DataFrame) -> pd.DataFrame: ...

    def tinh_cuc_tri(self, df: pd.DataFrame) -> pd.DataFrame: ...

    def tinh_ty_so_bien_dong(self) -> pd.DataFrame: ...

    def gia_trung_binh_thang(self) -> pd.DataFrame: ...

    def thay_doi_gia_theo_thang(self) -> pd.DataFrame: ...

    def tuong_quan_gia(self) -> pd.DataFrame: ...

    def doi_chieu_nguon_viet_nam(self) -> pd.DataFrame: ...

    def tra_loi_cau_hoi(self) -> dict[str, object]: ...
```

| Phương thức | Input / kết quả / mục đích |
|---|---|
| `__init__` | Nhận và dùng `BangGia` cùng cấu hình. |
| `thong_ke_mo_ta` | `theo` là cột nhóm hợp lệ; thống kê `gia_vnd_lit` trong phạm vi, trả count/mean/median/min/max/std, không trộn đơn vị gốc. Với bảng b1 mặc định nhóm theo mã chuỗi và nguồn; nếu `theo` rỗng, báo lỗi cấu hình nhóm hoặc thống nhất quy ước tổng hợp toàn bảng trước khi code. |
| `tinh_log_return` | Dữ liệu Brent có thứ tự phiên → thêm `log_return`; không tính qua giá không hợp lệ. |
| `tinh_volatility` | Series lợi suất → annualized volatility; thiếu mẫu trả NaN, caller áp ngưỡng theo mục đích. |
| `bien_dong_theo_su_kien` | Q1: nhóm lợi suất theo sự kiện, tính số lần so với đối chứng. |
| `volatility_theo_thang` | Brent → volatility tháng, số lợi suất và chỉ số bối cảnh trung bình trên ngày có giá. |
| `tuong_quan_boi_canh` | Q2–Q3: Pearson riêng từng chỉ số, số cặp, thời gian và trạng thái. |
| `tinh_phan_tram` | Series giá và một giá mốc dương → Series phần trăm vectorized; không phụ thuộc `self`. |
| `trung_binh_truot` | Thành phẩm Mỹ đã quy đổi, theo từng chuỗi → cột `gia_ma7` (tên minh họa cho cửa sổ mặc định). |
| `tinh_cuc_tri` | Từng chuỗi và sự kiện → giá/ngày mốc, mức tăng/giảm, ngày cực trị, số quan sát; dùng giá Mỹ đã rolling, VN nguyên giá. |
| `tinh_ty_so_bien_dong` | Q4: ghép cực trị cùng nhóm, sự kiện và hướng; chia độ lớn VN/Mỹ, xử lý mẫu số 0. |
| `gia_trung_binh_thang` | EIA thành phẩm + PVOIL → bảng wide theo tháng và 4 mã giá; reindex đủ lịch tháng. |
| `thay_doi_gia_theo_thang` | Bảng trung bình tháng → % thay đổi liên tiếp, không fill tháng khuyết. |
| `tuong_quan_gia` | Q5: Pearson cho hai cặp chính Mỹ–VN, số cặp tháng, trạng thái. |
| `doi_chieu_nguon_viet_nam` | Đối chiếu theo ngày, sản phẩm và vùng tương đương; độ phủ/chênh lệch. |
| `tra_loi_cau_hoi` | Gọi các phương thức kết quả Q1–Q5 và rút chỉ tiêu vô hướng, không ghi file. |

Ví dụ phương thức tĩnh được gọi thật trong `tinh_cuc_tri` (khung minh họa; cài đặt hoàn chỉnh cần kiểm tra finite và docstring):

```python
@staticmethod
def tinh_phan_tram(gia: pd.Series, gia_goc: float) -> pd.Series:
    if not np.isfinite(gia_goc) or gia_goc <= 0:
        raise DuLieuKhongHopLeError("Gia moc phai la so duong huu han")
    return (gia / gia_goc - 1) * 100
```

Dùng Series để tính vectorized, không `apply` theo từng dòng. Thiếu mốc giá là trạng thái không đủ dữ liệu của Q4: caller kiểm tra và không gọi hàm tĩnh với mốc không hợp lệ. Các phương thức Q4/Q5 dùng PVOIL làm nguồn giá VN. Không cần viết lại công thức trong biểu đồ hoặc CLI.

```mermaid
flowchart TD
    A["BangGia"] --> B["lay_gia_dau_tho()"]
    A --> C["lay_gia_thanh_pham()"]
    B --> D["tinh_log_return()"]
    D --> E["bien_dong_theo_su_kien()"]
    D --> F["volatility_theo_thang()"]
    F --> G["tuong_quan_boi_canh()"]
    C --> H["trung_binh_truot()"] --> I["tinh_cuc_tri()"] --> J["tinh_ty_so_bien_dong()"]
    C --> K["gia_trung_binh_thang()"] --> L["thay_doi_gia_theo_thang()"] --> M["tuong_quan_gia()"]
    C --> N["doi_chieu_nguon_viet_nam()"]
    E --> O["tra_loi_cau_hoi()"]
    G --> O
    J --> O
    M --> O
    N --> P["Bảng kiểm chứng"]
```

`tinh_volatility()` được tái sử dụng ở Q1 và volatility tháng; `tinh_phan_tram()` ở cực trị Q4. Các sơ đồ mô tả phụ thuộc logic, không yêu cầu mỗi nhánh phải tính lại dữ liệu nếu đã có kết quả.

<a name="danh-sach-lop-02-06"></a>

#### 2.6. `bieu_do.py` — trực quan hóa (1 class)

##### Class 17 — `VeBieuDo`

```python
class VeBieuDo:
    def __init__(self, phan_tich: PhanTichGia, cau_hinh: CauHinh) -> None: ...

    def ve_dien_bien_gia(self, thu_muc_ra: Path) -> Path: ...

    def ve_bien_dong_brent(self, thu_muc_ra: Path) -> Path: ...

    def ve_tuong_quan_boi_canh(self, thu_muc_ra: Path) -> Path: ...

    def ve_ty_so_bien_dong(self, thu_muc_ra: Path) -> Path: ...

    def ve_tuong_quan_gia(self, thu_muc_ra: Path) -> Path: ...

    def ve_tat_ca(self, thu_muc_ra: Path) -> list[Path]: ...
```

| Phương thức | Dữ liệu lấy từ | File kết quả |
|---|---|---|
| `__init__` | Giữ đối tượng phân tích và cấu hình | — |
| `ve_dien_bien_gia` | `BangGia` qua `phan_tich`, giá trong phạm vi | `h1_dien_bien_gia.png` |
| `ve_bien_dong_brent` | `bien_dong_theo_su_kien()` | `h2_bien_dong_brent.png` |
| `ve_tuong_quan_boi_canh` | `tuong_quan_boi_canh()` | `h3_tuong_quan_boi_canh.png` |
| `ve_ty_so_bien_dong` | `tinh_ty_so_bien_dong()` | `h4_muc_tang_giam.png` |
| `ve_tuong_quan_gia` | `thay_doi_gia_theo_thang()` + `tuong_quan_gia()` | `h5_tuong_quan_gia.png` |
| `ve_tat_ca` | Gọi năm phương thức vẽ theo thứ tự cố định | Danh sách 5 `Path` |

Heatmap cần tính Pearson với cùng ngưỡng số cặp và cùng quy tắc thiếu dữ liệu như Q5; ưu tiên lấy các cặp đã tính, nếu mở rộng toàn ma trận thì áp dụng đúng quy tắc đó. Mỗi hình dùng một `Figure` riêng, lưu PNG >=150 dpi theo YAML, đóng hình bằng `plt.close(fig)`. Tạo thư mục đầu ra nếu thiếu, không ghi ngoài thư mục được truyền. Với dữ liệu hợp lệ nhưng thiếu kết quả phân tích, ghi rõ “không đủ dữ liệu” thay vì vẽ giá trị 0. Bảng rỗng/sai schema phải báo ngoại lệ phù hợp.

<a name="danh-sach-lop-02-07"></a>

#### 2.7. Kiểm tra kỹ thuật OOP theo mục 5.1

| Yêu cầu | Nơi triển khai | Cách chứng minh có dùng thật |
|---|---|---|
| ≥4 class nghiệp vụ | 12 class cụ thể ngoài ABC và 3 ngoại lệ | Mỗi lớp có đầu vào/đầu ra rõ ràng |
| ABC + ≥2 lớp con override | `NguonDuLieu.doc` + 5 lớp con | `BoNapDuLieu` gọi `doc()` đa hình |
| ≥2 special methods | `__repr__`, `__getitem__`, `__len__` | log nguồn, đọc YAML, đếm bảng sạch |
| Quan hệ chứa | `BoNapDuLieu`–`NguonDuLieu`, `LamSachDuLieu`–`GhepDuLieu`, `PhanTichGia`–`BangGia`, `VeBieuDo`–`PhanTichGia` | Instance được nhận qua `__init__` và gọi phương thức |
| Class/static method | `CauHinh.tu_tep`, `BoNapDuLieu.tu_cau_hinh`, `PhanTichGia.tinh_phan_tram` | Tạo đối tượng, tính % vectorized |
| Property | `CauHinh.seed` | CLI đưa seed vào tổng hợp; dùng cho thao tác ngẫu nhiên nếu có |
| Ngoại lệ riêng | Ba lớp ngoại lệ | Validation + pytest.raises |
| Type hint, docstring | Tất cả phương thức công khai, 6 wrapper | Review trước merge code |

**Sơ đồ lớp tổng thể có phương thức chính** (tam giác: kế thừa; hình thoi rỗng: quan hệ chứa; nét đứt: phụ thuộc; các method còn lại xem đặc tả phía trên):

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
    NguonDuLieu ..> CauHinh : lop con dung
    LamSachDuLieu ..> CauHinh
    GhepDuLieu ..> CauHinh
    BangGia ..> CauHinh
    PhanTichGia ..> CauHinh
    VeBieuDo ..> CauHinh
    class NguonDuLieu {
        <<abstract>>
        +doc() DataFrame
        +kiem_tra_cot()
        +__repr__() str
    }
    class CauHinh {
        +tu_tep()
        +kiem_tra()
        +__getitem__()
        +seed
    }
    class BoNapDuLieu {
        +tu_cau_hinh()
        +doc_tat_ca()
    }
    class LamSachDuLieu {
        +tach_nguon()
        +chuyen_kieu()
        +xu_ly_thieu()
        +chuan_hoa()
        +bo_trung()
        +clean_tung_nguon()
        +lam_sach()
        +thong_ke_lam_sach()
        +bao_cao_lam_sach()
    }
    class GhepDuLieu {
        +concat_gia()
        +tong_hop_oxcgrt()
        +ghep_ty_gia()
        +ghep_boi_canh()
        +quy_doi()
        +phan_loai()
        +gan_su_kien()
        +ghep_tat_ca()
    }
    class BangGia {
        +kiem_tra()
        +__len__()
        +lay_tat_ca()
        +lay_gia_dau_tho()
        +lay_gia_thanh_pham()
        +lay_trong_pham_vi()
    }
    class PhanTichGia {
        +thong_ke_mo_ta()
        +tinh_log_return()
        +tinh_volatility()
        +bien_dong_theo_su_kien()
        +tuong_quan_boi_canh()
        +tinh_ty_so_bien_dong()
        +tuong_quan_gia()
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

<a name="danh-sach-lop-03"></a>

### 3. Giao diện public bắt buộc

```python
def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame: ...
def lam_sach(df: pd.DataFrame) -> pd.DataFrame: ...
def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]: ...
def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame: ...
def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]: ...
def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]: ...
```

Xuất đúng sáu hàm qua `__init__.py`. Các hàm là wrapper mỏng tạo/gọi lớp nghiệp vụ, không ghi file trừ `ve_bieu_do()` vào thư mục được truyền. `lam_sach()` không sửa DataFrame đầu vào và chạy lại trên cùng đầu vào cho kết quả như nhau. Dùng chung cấu hình đã chọn; không tự tải dữ liệu thật trong các hàm public khi test. Tên định danh tiếng Việt không dấu thống nhất, PEP 8, type hint và docstring theo khuôn học phần.

<a name="danh-sach-lop-03-01"></a>

#### Ánh xạ giao diện public sang class nghiệp vụ

| Hàm public (module) | Đối tượng gọi | Phương thức trả kết quả |
|---|---|---|
| `nap_du_lieu` (`nap.py`) | `BoNapDuLieu.tu_cau_hinh(...)` | `doc_tat_ca()` |
| `lam_sach` (`lam_sach.py`) | `LamSachDuLieu(config, GhepDuLieu(config))` | `lam_sach(df)` |
| `thong_ke_lam_sach` (`lam_sach.py`) | `LamSachDuLieu(config, GhepDuLieu(config))` | `thong_ke_lam_sach(truoc, sau)` |
| `tong_hop` (`phan_tich.py`) | `PhanTichGia(BangGia(df, config), config)` | `thong_ke_mo_ta(theo)` |
| `tra_loi_cau_hoi` (`phan_tich.py`) | `PhanTichGia(BangGia(df, config), config)` | `tra_loi_cau_hoi()` |
| `ve_bieu_do` (`bieu_do.py`) | `VeBieuDo(PhanTichGia(...), config)` | `ve_tat_ca(Path(thu_muc_ra))` |

`src/gia_xang_dau/__init__.py`:

```python
from .nap import nap_du_lieu
from .lam_sach import lam_sach, thong_ke_lam_sach
from .phan_tich import tong_hop, tra_loi_cau_hoi
from .bieu_do import ve_bieu_do

__all__ = [
    "nap_du_lieu", "lam_sach", "thong_ke_lam_sach",
    "tong_hop", "tra_loi_cau_hoi", "ve_bieu_do",
]
```

Ví dụ wrapper trong `lam_sach.py` (minh họa, bổ sung docstring khi cài đặt):

```python
def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    config = CauHinh.tu_tep("cau_hinh.yaml")
    bo_ghep = GhepDuLieu(config)
    bo_lam_sach = LamSachDuLieu(config, bo_ghep)
    return bo_lam_sach.lam_sach(df)
```

Wrapper sử dụng YAML mặc định; CLI khi có `--cau-hinh` khác sẽ tạo trực tiếp các lớp bằng cấu hình được chọn và dùng cùng phương thức nghiệp vụ. Không đặt trạng thái cấu hình global có thể thay đổi hoặc đọc YAML lúc import. Quy ước đề xuất: `duong_dan` của `nap_du_lieu` là thư mục gốc dữ liệu chứa `raw/` và `external/`; cấu hình nguồn lưu đường dẫn tương đối dưới thư mục đó. Như vậy truyền `tests/du_lieu_mau/` sẽ đọc fixture, không đọc dữ liệu thật. Test thay cấu hình bằng fixture (qua `monkeypatch` hoặc thư mục làm việc tạm), không sửa YAML repo.

<a name="danh-sach-lop-03-02"></a>

#### Docstring và quy tắc module

```python
def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop gia theo cac cot duoc chi dinh.

    Tham so:
        df: Bang gia da lam sach.
        theo: Danh sach cot nhom.

    Tra ve:
        Bang thong ke gia VND/lit theo tung nhom.

    Ngoai le:
        ThieuCotError: Khi cot bat buoc hoac cot nhom khong ton tai.
        DuLieuKhongHopLeError: Khi du lieu khong hop le.
    """
    config = CauHinh.tu_tep("cau_hinh.yaml")
    bang_gia = BangGia(df, config)
    return PhanTichGia(bang_gia, config).thong_ke_mo_ta(theo)
```

Theo mục 5.6: tên CamelCase cho class, snake_case cho hàm/biến, tối đa 100 ký tự/dòng, 4 khoảng trắng thụt lề. Thống nhất định danh tiếng Việt không dấu theo giao diện của học phần; comment kỹ thuật có thể viết tiếng Anh ngắn gọn. Không có mã chạy gây tác dụng phụ khi import, không `print` dò lỗi, không hàm chết. Các class skeleton chưa có docstring đầy đủ vì đây là đặc tả thiết kế, không phải bản code nộp.

---

<a name="quyet-dinh-lam-sach-du-lieu"></a>

## Quyet dinh lam sach du lieu

<a name="quyet-dinh-lam-sach-du-lieu-01"></a>

### 1. Schema và nguyên tắc chuẩn hóa

**Bảng thô `bang_tho.csv`:** `nguon, tep, ngay, chuoi, gia_tri, don_vi, khu_vuc`. Mỗi bộ nạp chọn cột, chuyển cấu trúc và ghi nguồn; chưa sửa giá trị gốc. `khu_vuc` giữ mã quốc gia của OxCGRT hoặc vùng giá của doanh nghiệp. Lọc `NAT_TOTAL` cho OxCGRT trước khi tổng hợp. Giữ raw/external nguyên vẹn để truy vết. Các cột không áp dụng cho nguồn được ghi NA; khóa bắt buộc thiếu (ví dụ ngày không parse được) phải xử lý trước khi merge.

Ví dụ cách dùng `melt()` với PVOIL (số giả định):

| ngay | e5_ron92 | diesel_vn |
|---|---:|---:|
| 2022-03-01 | 25000 | 21000 |

```python
vn = vn.melt(
    id_vars="ngay", var_name="ma_chuoi", value_name="gia_goc"
)
```

| ngay | ma_chuoi | gia_goc |
|---|---|---:|
| 2022-03-01 | e5_ron92 | 25000 |
| 2022-03-01 | diesel_vn | 21000 |

Thêm `nguon`, `khu_vuc`, `don_vi` để đồng nhất với EIA.

<a name="quyet-dinh-lam-sach-du-lieu-02"></a>

### 2. Quy tắc làm sạch

| Khuyết tật cần khảo sát | Cách xử lý | Lý do |
|---|---|---|
| Giá trị thiếu (302 ô) | Chuẩn hóa NA; loại quan sát VN có ngày/giá bắt buộc không hợp lệ; giữ marker phiên EIA thiếu giá nếu xác định được (mục 6) | Không tạo giá giả, không làm mất sản phẩm còn hợp lệ |
| Kiểu/định dạng sai (2.338 ô) | `to_datetime`, `to_numeric` theo định dạng của từng nguồn | Tránh nhầm ngày và dấu phân cách hàng nghìn |
| Danh mục chưa chuẩn hóa (13.880 ô) | Mapping mã, tên sản phẩm và đơn vị trong YAML | Một mã thống nhất cho một loại giá |
| Bản ghi trùng (0 dòng) | Loại bản sao cùng khóa và giá; khóa có giá mâu thuẫn cần kiểm tra/cách ly hoặc báo lỗi | Không lấy trung bình tùy ý |
| Thiếu do khác tần suất hoặc ngoài phạm vi | Giữ NaN ở các cột tra cứu không khớp; không nội suy giá VN hoặc gán COVID bằng 0 ngoài phạm vi | Không coi thiếu cấu trúc là lỗi dữ liệu gốc |

Số liệu trong bảng lấy từ `python chay.py --giai-doan lam-sach` trên dữ liệu thật. **Định nghĩa sai kiểu** của nhóm: ô có giá trị nhưng không ép trực tiếp được sang ngày/số. Gồm ô không đổi được dù đã làm sạch, và ô giá là số lưu dạng chữ có dấu phẩy hàng nghìn (cả 2.338 ô giá của tệp tỷ giá, vd `"26,087.5"`), phải bỏ dấu phẩy mới đổi được. Ngày đúng định dạng nguồn khai báo trong YAML (vd `20200401` của GPR, OxCGRT với `%Y%m%d`, `11/12/2026` của tệp tỷ giá với `%d/%m/%Y`) không tính là sai kiểu. Mỗi ô chỉ đếm một lần. Mọi ô đều chuyển kiểu thành công nên không dòng nào bị loại. Chuẩn hóa danh mục gồm EIA 12.604 ô và PVOIL 1.276 ô (mã chuỗi và đơn vị).

`thong_ke_lam_sach()` trả đúng bốn khóa số nguyên: `gia_tri_thieu`, `ban_ghi_trung`, `kieu_sai`, `danh_muc_chuan_hoa`. Ghi audit theo từng quy tắc; định nghĩa đơn vị đếm (ô hay dòng) nhất quán. Tái áp dụng cùng quy tắc trên bảng `truoc` để kiểm chứng `sau` khi cần, không chỉ lấy hiệu số dòng. Báo riêng số dòng không khớp khi merge và số thiếu cấu trúc; không tính lặp các lỗi phát sinh từ việc gộp schema.

<a name="quyet-dinh-lam-sach-du-lieu-03"></a>

### 3. Hợp nhất: concat trước, merge sau

**Bước A – Làm sạch từng nguồn.** Các bảng giá đều có khóa `(ngay, ma_chuoi, nguon, khu_vuc)`; khóa EIA/PVOIL phải duy nhất theo định nghĩa của nguồn. Khu vực không rõ ghi `khong_ro`. Tỷ giá dùng khóa `ngay_ty_gia`, GPR, OxCGRT tổng hợp và VIX dùng khóa `ngay`.

**Bước B – Concat các bảng giá.** Nối dọc EIA và PVOIL, giữ nguyên các ngày quan sát và nguồn.

**Bước C – Merge bốn bảng tra cứu.** Bổ sung vào tất cả dòng giá, kể cả giá VN. Dùng left join để không mất quan sát; không cần ghép lặp theo thị trường.

| Bảng trái | Bảng phải | Khóa | Kiểu ghép | Mục đích |
|---|---|---|---|---|
| Bảng giá chung | Tỷ giá | `ngay` → `ngay_ty_gia` | `merge_asof`, backward | Tỷ giá có hiệu lực gần nhất |
| Bảng giá chung | GPR | `ngay` | left, N:1 | Bối cảnh địa chính trị |
| Bảng giá chung | OxCGRT tổng hợp | `ngay` | left, N:1 | Bối cảnh COVID-19 |
| Bảng giá chung | VIX | `ngay` | left, N:1 | Bối cảnh thị trường tài chính |
| Thành phẩm Mỹ theo tháng | Thành phẩm VN theo tháng | tháng + nhóm nhiên liệu | outer, 1:1 | Q5 |
| Cực trị Mỹ theo sự kiện | Cực trị VN theo sự kiện | sự kiện + nhóm nhiên liệu + hướng | merge, 1:1 | Q4 |

```mermaid
flowchart LR
    E["EIA"] --> P["Bảng giá long"]
    V["PVOIL"] --> P
    T["Tỷ giá: ngày"] -->|asof| J["Bảng giá + bối cảnh"]
    G["GPR: 1 dòng / ngày"] -->|ngay| J
    C["OxCGRT: nhiều nước / ngày"] --> A["groupby ngày: mean"]
    A -->|ngay| J
    X["VIX: 1 dòng / ngày"] -->|ngay| J
    P --> J
```

**Tại sao cần `merge_asof()`?** Giả sử ngày giá là 24/02/2022 (thứ năm) nhưng tệp tỷ giá chỉ có 23/02 và 25/02. `merge_asof(direction="backward")` lấy 23/02, không dùng ngày tương lai. Cả hai khóa phải là datetime và sắp tăng dần. Giới hạn độ cũ 120 ngày (`tuoi_ty_gia_toi_da_ngay` trong YAML). Giữ `ngay_ty_gia` để kiểm tra tỷ giá đã áp dụng.

**Tại sao phải `groupby()` OxCGRT trước merge?** Một ngày có nhiều quốc gia. Nếu ghép trực tiếp theo ngày, một quan sát giá sẽ nhân lên theo số quốc gia. Lọc quốc gia cấp `NAT_TOTAL`, kiểm tra khóa ngày + quốc gia duy nhất; lấy trung bình không trọng số theo ngày. Ví dụ 3 quốc gia có chỉ số 40, 30, 80 → trung bình 50. Ghi số quốc gia có dữ liệu để kiểm tra độ phủ, không dùng nó như biến giải thích chính. Không kéo dài chỉ số sau mốc kết thúc nguồn.

```python
# Minh họa logic sau khi các bảng đã chuẩn hóa và kiểm tra khóa
covid_global = (
    covid.groupby("ngay", as_index=False)
    .agg(stringency=("stringency", "mean"),
         so_quoc_gia=("stringency", "count"))
)
df = pd.concat([eia, pvoil], ignore_index=True)
df = pd.merge_asof(
    df.sort_values("ngay"), ty_gia.sort_values("ngay_ty_gia"),
    left_on="ngay", right_on="ngay_ty_gia", direction="backward",
    tolerance=pd.Timedelta(days=120),
)
df = df.merge(gpr, on="ngay", how="left", validate="many_to_one")
df = df.merge(covid_global, on="ngay", how="left", validate="many_to_one")
df = df.merge(vix, on="ngay", how="left", validate="many_to_one")
```

Đoạn trên minh họa thuật toán; ngưỡng trong mã thực tế đọc từ YAML. Mỗi phép merge kiểm tra khóa bên phải duy nhất, log số dòng vào/ra và số dòng không khớp. Các phép ghép trái phải giữ nguyên số dòng bảng giá. Không nội suy giá PVOIL.

<a name="quyet-dinh-lam-sach-du-lieu-04"></a>

### 4. Quy đổi đơn vị và phân loại

| Chuỗi giá | Công thức VND/lít |
|---|---|
| Brent (USD/thùng) | `gia_goc * ty_gia / 158.987294928` |
| Xăng/diesel Mỹ (USD/gallon Mỹ) | `gia_goc * ty_gia / 3.785411784` |
| Xăng/diesel VN (VND/lít) | `gia_goc` |

Ví dụ xăng Mỹ 2,80 USD/gallon, tỷ giá 23.000 → khoảng 17.013 VND/lít. Tỷ giá thiếu thì giữ giá USD gốc, giá quy đổi để NaN; giá VN vẫn giữ nguyên. Gắn `su_kien` bằng khoảng ngày YAML, gắn `nam`, `thang` (dữ liệu đệm dùng `ngoai_pham_vi`) và ba cột phân loại từ mapping sản phẩm:

| ma_chuoi | loai_san_pham | nhom_nhien_lieu | thi_truong |
|---|---|---|---|
| brent | dau_tho | dau_tho | quoc_te |
| gasoline_us | thanh_pham | xang | my |
| diesel_us | thanh_pham | diesel | my |
| e5_ron92 | thanh_pham | xang | viet_nam |
| diesel_vn | thanh_pham | diesel | viet_nam |

<a name="quyet-dinh-lam-sach-du-lieu-05"></a>

### 5. Schema sạch và ba file đầu ra

| Cột | Kiểu / ý nghĩa |
|---|---|
| `ngay` | datetime; ngày quan sát thực tế |
| `ma_chuoi`, `nguon`, `khu_vuc` | string; định danh chuỗi, nguồn và vùng |
| `loai_san_pham`, `nhom_nhien_lieu`, `thi_truong` | string; phân loại phục vụ lọc |
| `gia_goc`, `don_vi` | số và mã đơn vị gốc (`usd_thung`, `usd_gallon`, `vnd_lit`) |
| `ngay_ty_gia`, `ty_gia` | datetime, số VND/USD; có thể thiếu |
| `gia_vnd_lit` | số; giá quy đổi |
| `gpr`, `stringency`, `so_quoc_gia`, `vix` | chỉ số và số quốc gia hợp lệ; có thể thiếu |
| `su_kien`, `nam`, `thang` | mã sự kiện, năm, tháng YYYY-MM |

Khóa: `(ngay, ma_chuoi, nguon, khu_vuc)`. CSV lưu ngày ISO, khi đọc lại phải parse datetime và kiểm tra kiểu. `thang` dùng `Period[M]` hoặc chuyển từ `YYYY-MM` trong phân tích. Bảng dưới rút gọn cột, số giả định:

| ngay | ma_chuoi | nguon | loai_san_pham | gia_goc | gia_vnd_lit | ty_gia | gpr | stringency |
|---|---|---|---|---:|---:|---:|---:|---:|
| 2022-02-24 | brent | eia | dau_tho | 100 | 14467 | 23000 | 350 | 42 |
| 2022-02-24 | gasoline_us | eia | thanh_pham | 2.80 | 17013 | 23000 | 350 | 42 |
| 2022-02-24 | diesel_us | eia | thanh_pham | 3.00 | 18228 | 23000 | 350 | 42 |
| 2022-03-01 | e5_ron92 | pvoil | thanh_pham | 25000 | 25000 | 23000 | 410 | 43 |
| 2022-03-01 | diesel_vn | pvoil | thanh_pham | 21000 | 21000 | 23000 | 410 | 43 |

Sau `lam_sach()`, trong `chay.py`:

```python
bang_gia = BangGia(df_sach, cau_hinh)
df_dau_tho = bang_gia.lay_gia_dau_tho()
df_thanh_pham = bang_gia.lay_gia_thanh_pham()
# chay.py ghi 3 CSV vào đường dẫn processed trong YAML
```

| File | Thành phần | Mục đích |
|---|---|---|
| `gia_xang_dau.csv` | Toàn bộ dòng sạch | Giao diện chung của pipeline |
| `gia_dau_tho.csv` | Brent, kèm đầy đủ tỷ giá và bối cảnh | Q1, Q2, Q3 |
| `gia_thanh_pham.csv` | Xăng/diesel Mỹ và VN, giữ nguồn riêng | Q4, Q5 |

Kiểm tra hai bảng chuyên biệt không giao nhau và tổng số dòng bằng bảng chung. Tất cả dùng cùng schema, không phải ba bản dữ liệu xử lý độc lập. Không `dropna()` toàn bảng vì GPR/Stringency thiếu không đồng nghĩa với giá không hợp lệ.

<a name="quyet-dinh-lam-sach-du-lieu-06"></a>

### 6. Hợp đồng dữ liệu trung gian và kiểm tra bất biến

| Bảng sau clean từng nguồn | Các cột cần cho ghép | Grain / khóa |
|---|---|---|
| EIA | `ngay, ma_chuoi, nguon, khu_vuc, gia_goc, don_vi` | Phiên + series + nguồn + vùng |
| PVOIL | Như EIA | Ngày + sản phẩm + nguồn + vùng |
| Tỷ giá | `ngay_ty_gia, ty_gia` | Một ngày |
| GPR | `ngay, gpr` | Một ngày |
| OxCGRT | `ngay, khu_vuc, stringency` | Ngày + quốc gia |
| OxCGRT tổng hợp | `ngay, stringency, so_quoc_gia` | Một ngày |
| VIX | `ngay, vix` | Một ngày |

**Thứ tự clean để audit nhất quán:** nhận diện ô thiếu gốc → parse kiểu → chuẩn hóa danh mục → loại bản ghi trùng → xử lý các dòng/cột không hợp lệ. Trước khi bỏ dòng, lưu số lỗi ở đúng bước xử lý; một token sai định dạng không được đếm thêm là ô thiếu gốc chỉ vì parse thành NaN. Token NA chỉ tính ở trường áp dụng cho nguồn. Không đếm việc ép raw string hợp lệ sang numeric/datetime là lỗi chỉ vì hợp đồng raw giữ văn bản. Quy tắc phân biệt format ngày/số đúng và sai phải chốt bằng khảo sát, không tự tạo lỗi để đạt rubric.

| Khóa audit | Đơn vị đếm đề xuất |
|---|---|
| `gia_tri_thieu` | Số ô thiếu gốc ở trường áp dụng đã xử lý (loại dòng hoặc giữ marker có chủ đích) |
| `ban_ghi_trung` | Số bản ghi trùng thực sự bị loại |
| `kieu_sai` | Số ô không thiếu nhưng sai format/kiểu nguồn đã xử lý |
| `danh_muc_chuan_hoa` | Số ô danh mục chưa chuẩn được map về chuẩn, không tính đổi tên cột kỹ thuật |

Ví dụ audit chi tiết cho `a1_cac_buoc_lam_sach.csv` (chưa phải số liệu thật): `nguon, buoc, so_dong_vao, so_dong_ra, so_dong_loai, so_o_xu_ly, ly_do`. Thêm các dòng merge ghi số dòng không khớp từng bảng tra cứu; không cộng số thiếu cấu trúc vào bốn số lỗi raw. Ví dụ một giá VN không có ngày hợp lệ phải loại, còn một giá VN không có Stringency năm 2026 vẫn giữ. Kiểm tra bảng rỗng, thiếu cột và cột bắt buộc toàn thiếu riêng; các cột bổ trợ ngoài phạm vi được phép thiếu.

**Bất biến bắt buộc khi tích hợp:**

- Số dòng sau `concat_gia` bằng tổng số dòng các bảng giá sạch; khóa nghiệp vụ duy nhất.
- `ghep_ty_gia` và mỗi left merge không làm tăng/giảm số dòng; ngày tỷ giá không sau ngày giá và không vượt ngưỡng tuổi mốc.
- `gia_vnd_lit == gia_goc` đối với giá VN hợp lệ. Giá EIA giữ đơn vị gốc; thiếu FX không loại USD gốc.
- Ba file processed sinh từ cùng một bảng, có cùng cột; hai file chuyên biệt có khóa không giao nhau và hợp lại đúng bảng chung.
- `lam_sach(df)` không sửa `df`, gọi hai lần cho cùng kết quả. Đọc/ghi CSV trung gian phải giữ quy ước NA, dtype và ngày; không parse chuỗi raw thành số ở bước đọc lại `bang_tho.csv`.

**Dữ liệu đệm (warm-up) và phiên thiếu:** Giữ quan sát EIA trước mốc đầu nghiên cứu đủ cho log return/rolling trong bảng sạch và hai bảng chuyên biệt; gắn `su_kien = ngoai_pham_vi` cho dữ liệu đệm. Chỉ tổng hợp, vẽ và báo cáo trong phạm vi bằng `BangGia.lay_trong_pham_vi()`; tính lợi suất và rolling trên chuỗi trước khi lọc. Nếu EIA có dòng ghi nhận phiên giao dịch thiếu giá/sai giá, giữ marker `gia_goc = NaN` ở dòng có ngày/series hợp lệ (không dùng làm quan sát giá hợp lệ); điều này ngăn `shift` hay rolling nối qua phiên lỗi sau khi clean. Ngày nghỉ xác định được không xem là lỗi phiên. Với ngày hoàn toàn không có dòng trong snapshot, chỉ đánh dấu thiếu phiên nếu có lịch/đối chiếu đáng tin cậy; không mặc định mọi ngày không có giá là lỗi. Quy tắc marker và độ phủ phiên phải được xác nhận trong notebook trước triển khai. Không điền giá thay thế cho những marker này. Các dòng VN thiếu giá có thể loại theo từng sản phẩm, đồng thời lưu số lượng trong audit. Báo số dòng lưu và số quan sát giá hợp lệ riêng nếu có marker.

---

<a name="ket-qua-chinh"></a>

## Ket qua chinh

**Kết quả làm sạch và hợp nhất (đã chạy thật):**

| Chỉ số | Giá trị |
|---|---|
| Bảng giá sạch `gia_xang_dau.csv` | 6.940 dòng (EIA 6.302, PVOIL 638) |
| `gia_dau_tho.csv` / `gia_thanh_pham.csv` | 2.116 / 4.824 dòng |
| Khoảng thời gian | 01/08/2018 – 10/12/2026 |
| Thống kê làm sạch | thiếu 302, trùng 0, sai kiểu 2.338, chuẩn hóa danh mục 13.880 |

> Kết quả Q1–Q5 chưa có: các bảng và số dưới đây chỉ minh họa cách tính. Sau khi chạy giai đoạn `phan-tich`, thay bằng kết quả thật khớp với `tom_tat.json`.

<a name="ket-qua-chinh-01"></a>

### Q1. Độ biến động Brent theo sự kiện

**Đầu vào:** `gia_dau_tho.csv`, giá USD/thùng gốc. Tính lợi suất log giữa hai phiên giao dịch liên tiếp, sau đó đo độ phân tán của lợi suất quy năm:

$$
 r_t=\ln\left(\frac{P_t}{P_{t-1}}\right),\qquad
 \sigma_E=\operatorname{std}_{ddof=1}(r_t\mid E)\sqrt{252}\times100
$$

$$R_E=\frac{\sigma_E}{\sigma_{doi\_chung}}$$

- Sắp xếp theo ngày; chỉ dùng cặp phiên liên tiếp có giá dương và hợp lệ. Không bắc cầu qua phiên thiếu bất thường.
- Tính `shift()` trên chuỗi đầy đủ **trước khi** chia nhóm sự kiện theo ngày của lợi suất hiện tại. Nếu chia trước, các đoạn đối chứng rời nhau có thể bị nối sai.
- Lấy dữ liệu giá trước mốc bắt đầu nếu đủ để tính lợi suất đầu kỳ; loại các ngày ngoài phạm vi khi tổng hợp.
- Dùng `std(ddof=1)`, ghi số lợi suất hợp lệ. Thiếu mẫu hoặc độ biến động đối chứng bằng 0 thì không tính tỷ số.

| Bối cảnh (ví dụ) | Số lợi suất | Volatility (%) | Số lần so với đối chứng |
|---|---:|---:|---:|
| Đối chứng | 1500 | 30 | 1,00 |
| COVID-19 | 105 | 165 | 5,50 |
| Nga – Ukraine | 130 | 60 | 2,00 |
| Israel – Hamas | 58 | 40,5 | 1,35 |
| Israel – Iran | 8 | 54 | 1,80 |
| Iran – Hormuz | 30 | 75 | 2,50 |

Các số liệu trong bảng chỉ là ví dụ giả định. 5,50 nghĩa là độ biến động lớn gấp 5,5 lần, **không phải giá tăng gấp 5,5 lần**. Không áp dụng hệ số 252 phiên cho chuỗi bán lẻ VN có tần suất không đều.

<a name="ket-qua-chinh-02"></a>

### Q2 và Q3. Tương quan GPR/OxCGRT với độ biến động Brent

**Đầu vào:** `gia_dau_tho.csv`. Hai câu dùng cùng thuật toán; khác cột chỉ số. Dùng lợi suất Brent đã tính ở Q1, gom theo tháng để tính annualized volatility tháng. Tính trung bình chỉ số trên các ngày quan sát Brent trong tháng, ghép theo `thang`. Dùng Pearson trên các cặp tháng hợp lệ riêng cho từng chỉ số.

```mermaid
flowchart LR
    A["Brent theo phiên"] --> B["Lợi suất log"] --> C["Volatility tháng"]
    D["GPR theo ngày"] --> E["GPR trung bình tháng"]
    F["OxCGRT toàn cầu theo ngày"] --> G["Stringency trung bình tháng"]
    C --> H["Ghép theo tháng"]
    E --> H
    G --> H
    H --> I["Pearson r và số cặp tháng"]
```

| thang (ví dụ) | volatility_brent | gpr_mean | stringency_mean |
|---|---:|---:|---:|
| 2020-01 | 25 | 110 | 10 |
| 2020-02 | 40 | 130 | 20 |
| 2020-03 | 180 | 155 | 65 |
| 2020-04 | 200 | 125 | 80 |

```python
r_gpr = monthly["volatility_brent"].corr(monthly["gpr_mean"])
r_covid = monthly["volatility_brent"].corr(monthly["stringency_mean"])
```

Hệ số gần +1: tương quan tuyến tính thuận mạnh; gần -1: nghịch mạnh; gần 0: ít liên hệ tuyến tính. Báo cả số cặp tháng hợp lệ và khoảng thời gian của từng hệ số. Không gán Stringency = 0 trước/sau phạm vi nguồn, không ngoại suy đến 2026. Các ngày không có chỉ số được bỏ khỏi phép tính trung bình chỉ số, ghi nhận độ phủ. Không suy luận nhân quả.

<a name="ket-qua-chinh-03"></a>

### Q4. Tỷ số tăng giảm giá thành phẩm Việt Nam / Mỹ qua các cú sốc

**Đầu vào:** `gia_thanh_pham.csv`. Chọn EIA cho Mỹ và PVOIL cho VN.

| Nhóm | Chuỗi Mỹ | Chuỗi VN |
|---|---|---|
| Xăng | `gasoline_us` | `e5_ron92` |
| Diesel | `diesel_us` | `diesel_vn` |

**Quy trình:**

1. Sử dụng giá đã quy đổi VND/lít. Sắp xếp theo ngày và tính trung bình trượt 7 phiên riêng từng chuỗi Mỹ; yêu cầu đủ 7 phiên hợp lệ. Không rolling chung các loại nhiên liệu hoặc tính lại chỉ trên cửa sổ sự kiện. Giá VN giữ nguyên quan sát thực tế. Rolling là quy ước làm mượt, không phải công thức điều hành giá VN.
2. Với mỗi chuỗi, lấy `P0` là quan sát hợp lệ gần nhất **trước** ngày bắt đầu sự kiện (giá đã làm mượt đối với Mỹ). Ngưỡng tuổi mốc dự kiến: 7 ngày Mỹ, 30 ngày VN; thiếu mốc thì không tính.
3. Tính phần trăm thay đổi của mỗi quan sát trong sự kiện so với `P0`:

$$\Delta_t=\left(\frac{P_t}{P_0}-1\right)\times100$$

4. Tính cực trị tăng và giảm riêng, theo cùng hướng. Nếu có dữ liệu nhưng không tăng thì mức tăng bằng 0; tương tự với mức giảm. Nếu không đủ dữ liệu thì để thiếu.

$$U=\max(0,\max_t\Delta_t),\qquad D=\max(0,-\min_t\Delta_t)$$

5. Ghép các cực trị Mỹ và VN theo sự kiện + nhóm nhiên liệu + hướng; tính:

$$R_{tang}=\frac{U_{VN}}{U_{US}},\qquad R_{giam}=\frac{D_{VN}}{D_{US}}$$

Mẫu số bằng 0 hoặc thiếu thì kết quả thiếu (không chia cho 0). Giữ ngày mốc, ngày cực trị và số quan sát. Các cực trị có thể xuất hiện ở những ngày khác nhau; không cần ghép giá theo ngày để tính Q4.

| Sự kiện (ví dụ) | Sản phẩm | Hướng | Mỹ | VN | Tỷ số |
|---|---|---|---:|---:|---:|
| COVID-19 | Xăng | Giảm | 50% | 30% | 0,60 |
| Nga – Ukraine | Xăng | Tăng | 40% | 28% | 0,70 |
| Nga – Ukraine | Diesel | Tăng | 60% | 48% | 0,80 |
| Israel – Hamas | Xăng | Tăng | 10% | 7% | 0,70 |
| Israel – Iran | Diesel | Giảm | 15% | 9% | 0,60 |
| Iran – Hormuz | Diesel | Tăng | 50% | 45% | 0,90 |

Các số liệu trong bảng chỉ là ví dụ giả định. Tỷ số 0,70 nghĩa là mức tăng quan sát của VN bằng 70% mức tăng của Mỹ. Không có nghĩa giá VN bằng 70% giá Mỹ, không phải tỷ trọng chi phí và không phải hệ số truyền dẫn nhân quả. Do dữ liệu VN thưa, cực trị quan sát có thể bỏ sót cực trị thực.

<a name="ket-qua-chinh-04"></a>

### Q5. Tương quan biến động thành phẩm Mỹ và VN theo tháng

**Đầu vào:** `gia_thanh_pham.csv`, EIA và PVOIL; sử dụng giá VND/lít **chưa làm mượt**. Tổng hợp riêng từng chuỗi về trung bình các quan sát trong tháng; đối với VN, đây không phải giá trung bình gia quyền theo số ngày có hiệu lực. Ghép theo tháng và nhóm nhiên liệu.

| thang (ví dụ) | gasoline_us | e5_ron92 | diesel_us | diesel_vn |
|---|---:|---:|---:|---:|
| 2022-01 | 15000 | 22000 | 16000 | 18000 |
| 2022-02 | 16500 | 24200 | 18000 | 20000 |
| 2022-03 | 19800 | 26620 | 23400 | 25000 |

Tạo đủ lịch tháng liên tục, kể cả tháng thiếu, loại các tháng đầu/cuối không trọn phạm vi. Tính `% change` giữa hai tháng liên tiếp rồi mới tính Pearson; không điền giá tháng thiếu hoặc nối qua tháng khuyết.

```python
# monthly_wide đã có index Period[M] và đầy đủ lịch tháng
changes = monthly_wide.pct_change(fill_method=None) * 100
r_xang = changes["gasoline_us"].corr(changes["e5_ron92"])
r_diesel = changes["diesel_us"].corr(changes["diesel_vn"])
```

| Cặp sản phẩm (ví dụ) | Pearson r | Số cặp tháng hợp lệ |
|---|---:|---:|
| Xăng Mỹ – E5 RON92 VN | 0,78 | 80 |
| Diesel Mỹ – diesel VN | 0,85 | 80 |

Dùng phần trăm thay đổi để tập trung vào mức biến động, hạn chế ảnh hưởng xu hướng tăng dài hạn. Không suy luận quan hệ nhân quả hay độ trễ truyền dẫn.

<a name="ket-qua-chinh-05"></a>

### Phân tích bổ trợ và kiểm chứng

- Thống kê mô tả mỗi chuỗi theo năm/tháng/sự kiện: `count`, `mean`, `median`, `min`, `max`, `std`. Giữ nhóm nguồn riêng, ghi rõ đơn vị.
- Ngưỡng phân tích đề xuất: ít nhất 5 lợi suất mỗi sự kiện, 10 lợi suất mỗi tháng, 12 cặp tháng để tính tương quan, ít nhất 2 quan sát hợp lệ trong sự kiện đối với Q4. Chuỗi hằng hoặc thiếu mẫu trả giá trị thiếu và trạng thái phù hợp. Kiểm chứng các ngưỡng sau khảo sát; cấu hình trong YAML.

<a name="ket-qua-chinh-06"></a>

### Bảng kết quả và biểu đồ

| CSV trong `ket_qua/bang/` | Nội dung |
|---|---|
| `b1_thong_ke_mo_ta.csv` | Thống kê giá |
| `b2_bien_dong_su_kien.csv` | Q1: volatility, số lần, số lợi suất |
| `b3_ty_so_bien_dong.csv` | Q4: mốc, cực trị, tỷ số từng hướng |
| `b4_tuong_quan_gia.csv` | Q5: Pearson và số cặp tháng |
| `b5_tuong_quan_boi_canh.csv` | Q2–Q3: Pearson, số cặp, thời gian |
| `a1_cac_buoc_lam_sach.csv` | Audit số dòng và khuyết tật |

| PNG trong `ket_qua/hinh/` | Loại biểu đồ | Phục vụ |
|---|---|---|
| `h1_dien_bien_gia.png` | Line chart, chia vùng dầu thô/thành phẩm, VND/lít | Tổng quan |
| `h2_bien_dong_brent.png` | Bar chart | Q1 |
| `h3_tuong_quan_boi_canh.png` | Bar chart, ghi số cặp tháng | Q2, Q3 |
| `h4_muc_tang_giam.png` | Grouped bar chart, tăng/giảm rõ ràng | Q4 |
| `h5_tuong_quan_gia.png` | Heatmap thay đổi giá theo tháng | Q5 |

Xuất PNG ≥150 dpi, đủ tiêu đề, nhãn trục, đơn vị, chú giải. Không dùng hai trục tung khác đơn vị trên cùng biểu đồ, không `plt.show()` trong pipeline. Không biểu diễn số thiếu thành 0.

`ket_qua/tom_tat.json` phải có đúng 13 khóa ngoài: `nhom`, `thanh_vien`, `cau_hoi`, `nguon_du_lieu`, `so_dong_tho`, `so_dong_sach`, `thong_ke_lam_sach`, `ket_qua`, `hinh`, `bang`, `seed`, `phien_ban_python`, `thoi_gian_chay_giay`. `ket_qua` có ít nhất 3 giá trị vô hướng trả lời câu hỏi, dự kiến khoảng 12–15 chỉ tiêu chính (tỷ số Brent theo 5 sự kiện; tỷ số xăng/diesel theo các sự kiện; tương quan giá và bối cảnh). Dùng chuỗi trạng thái cho chỉ tiêu tóm tắt không xác định theo mục 5.4; CSV giữ NA, không xuất NaN/Infinity vào JSON. Bảng CSV lưu đầy đủ cả hai hướng biến động. README, báo cáo và slide cuối kỳ dùng cùng kết quả chạy thật.

<a name="ket-qua-chinh-06-01"></a>

#### Hợp đồng bảng kết quả cho nhóm phân tích và vẽ biểu đồ

| Bảng | Grain / khóa | Cột kết quả tối thiểu đề xuất |
|---|---|---|
| `b1` | Cột nhóm được chọn | `count, mean, median, min, max, std` trên giá VND/lít |
| `b2` | `su_kien` (Brent) | `so_loi_suat, volatility_pct, so_lan, trang_thai` |
| `b3` | `su_kien, nhom_nhien_lieu, huong` | `ngay_moc_my, ngay_moc_vn, gia_moc_my, gia_moc_vn, ngay_cuc_tri_my, ngay_cuc_tri_vn, muc_my_pct, muc_vn_pct, so_quan_sat_my, so_quan_sat_vn, ty_so, trang_thai` |
| `b4` | Cặp chuỗi | `chuoi_my, chuoi_vn, pearson_r, so_cap_thang, trang_thai` |
| `b5` | Chỉ số bối cảnh | `chi_so, pearson_r, so_cap_thang, thang_dau, thang_cuoi, trang_thai` |

Các tên cột là đề xuất triển khai để người viết phân tích và người vẽ thống nhất. `trang_thai` có thể là `ok`, `khong_du_du_lieu`, `mau_so_bang_0`, `chuoi_hang`, `vung_khong_tuong_duong`. Q4: nếu có quan sát nhưng không có chiều tăng/giảm thì độ lớn là 0 và ngày cực trị chiều đó để thiếu; nếu không có dữ liệu hoặc mốc giá thì độ lớn cũng thiếu. Q5 và Q2–Q3 dùng số cặp hợp lệ riêng cho từng hệ số, không dùng số tháng toàn bảng làm mẫu số. Thống kê độ phủ VN phải nêu rõ mẫu số (ngày quan sát hoặc kỳ dự kiến đã xác minh), không tính theo số ngày lịch nếu dataset chỉ có kỳ điều chỉnh.

Ví dụ cấu trúc `ket_qua` (chỉ minh họa tên khóa; không phải kết quả đã chạy):

```json
{
  "volatility_brent_doi_chung": 30.0,
  "volatility_covid_2020_so_lan": 5.5,
  "volatility_nga_ukraine_2022_so_lan": 2.0,
  "volatility_israel_hamas_2023_so_lan": 1.35,
  "volatility_israel_iran_2025_so_lan": 1.8,
  "ty_so_xang_covid_2020_giam": 0.6,
  "ty_so_xang_israel_hamas_2023_tang": 0.7,
  "ty_so_diesel_israel_iran_2025_giam": 0.6,
  "tuong_quan_gpr_brent": 0.62,
  "tuong_quan_xang_my_vn": 0.78
}
```

Mục 5.4 yêu cầu các khóa trong `ket_qua` trả lời bằng số hoặc chuỗi và ít nhất ba chỉ tiêu. Vì vậy, các chỉ tiêu không xác định có thể ghi chuỗi trạng thái `khong_du_du_lieu` trong **dict tóm tắt**, không ghi số 0 giả; bảng CSV giữ NA và `trang_thai`. Dùng `json.dump(..., ensure_ascii=False, allow_nan=False)`, chuyển scalar NumPy sang kiểu Python trước khi ghi. Chọn danh sách chỉ tiêu tóm tắt từ Q1–Q5 nhất quán với báo cáo, không giới hạn bảng chi tiết ở số lượng chỉ tiêu JSON. Các số ví dụ không được copy vào tệp kết quả thực tế.

---

<a name="moi-truong"></a>

## Moi truong

<a name="moi-truong-01"></a>

### 1. Công nghệ và cấu hình

Môi trường đã chạy: **Python 3.14.7, Windows 11 Pro 64-bit, `.venv`, pip**. Phiên bản thư viện ghim trong `requirements.txt` (pandas 3.1.2, numpy 2.5.5, matplotlib 3.11.2, PyYAML 6.0.4, requests 2.34.2, python-calamine 0.10.0, python-dotenv 1.2.4, pytest 9.2.0, ipykernel 7.4.0).

| Thư viện | Mục đích |
|---|---|
| `pandas`, `numpy` | DataFrame, merge, groupby, chuỗi thời gian, thống kê |
| `requests` | EIA API khi chuẩn bị dữ liệu |
| `python-dotenv` | Quản lý key nếu dùng `.env` trong notebook |
| `python-calamine` | Đọc GPR `.xls` (pandas đã ngừng khuyến nghị `xlrd`) |
| `pyyaml` | Cấu hình YAML |
| `matplotlib` | Vẽ biểu đồ |
| `pytest` | Kiểm thử |

Chỉ giữ thư viện thực sự sử dụng; ghim phiên bản chính xác bằng `==` sau khi cài và test (`pip freeze`). Dùng thư viện chuẩn `abc`, `argparse`, `pathlib`, `json`, `logging` cho hạ tầng. Không cần database, ML hay orchestration framework.

`cau_hinh.yaml` phải chứa mọi đường dẫn, mapping cột/sản phẩm/đơn vị, cửa sổ sự kiện, seed, hằng số và ngưỡng. Ví dụ một phần cấu hình (chưa phải YAML đầy đủ):

```yaml
seed: 20262
nhom: "09"
thanh_vien: []
duong_dan:
  du_lieu: data
  interim: data/interim/bang_tho.csv
  bang_sach: data/processed/gia_xang_dau.csv
  dau_tho: data/processed/gia_dau_tho.csv
  thanh_pham: data/processed/gia_thanh_pham.csv
  bang_ket_qua: ket_qua/bang
  hinh: ket_qua/hinh
  tom_tat: ket_qua/tom_tat.json
  nhat_ky: ket_qua/nhat_ky.log
nguon:
  eia:
    tep: raw/eia
    pattern: "page_*.json"
    mapping_chuoi:
      RBRTE: brent
      EER_EPMRU_PF4_Y35NY_DPG: gasoline_us
      EER_EPD2DXL0_PF4_Y35NY_DPG: diesel_us
  pvoil:
    tep: raw/raw_pvoil_oilprice.csv
    cot_ngay: date
    khu_vuc: khong_ro
    mapping_chuoi:
      xang_e5_ron_92_ii: e5_ron92
      dau_do_0_05s_ii: diesel_vn
  treasury:          # tỷ giá USD/VND theo ngày (Investing.com)
    tep: raw/usd_vnd.csv
    phan_cach: ","
    cot_ngay: Ngày
    cot_gia: Lần cuối
    dinh_dang_ngay: "%d/%m/%Y"
    dau_hang_nghin: ","
  gpr:
    tep: external/gpr_daily_recent.xls
  oxcgrt:
    tep: external/OxCGRT_compact_national_v1.csv
    jurisdiction: NAT_TOTAL
  vix:
    tep: external/vix.csv
thoi_gian:
  bat_dau: "2018-08-22"
  ket_thuc: "2026-04-16"
su_kien:
  covid_2020: {bat_dau: "2020-01-30", ket_thuc: "2020-06-30"}
  nga_ukraine_2022: {bat_dau: "2022-02-24", ket_thuc: "2022-08-31"}
  israel_hamas_2023: {bat_dau: "2023-10-07", ket_thuc: "2023-12-31"}
  israel_iran_2025: {bat_dau: "2025-06-13", ket_thuc: "2025-06-24"}
  iran_hormuz_2026: {bat_dau: "2026-02-28", ket_thuc: "2026-04-16"}
phan_tich:
  nguon_vn_chinh: pvoil
  so_phien_nam: 252
  cua_so_truot: 7
  tuoi_ty_gia_toi_da_ngay: 120
  tuoi_moc_my_toi_da_ngay: 7
  tuoi_moc_vn_toi_da_ngay: 30
  min_loi_suat_su_kien: 5
  min_loi_suat_thang: 10
  min_cap_thang: 12
  min_quan_sat_cuc_tri: 2
quy_doi:
  lit_mot_thung: 158.987294928
  lit_mot_gallon_my: 3.785411784
bieu_do:
  dpi: 150
```

Đây là một khung YAML có tên khóa thống nhất, chưa đủ mapping định dạng ngày/số, đơn vị gốc, cột bắt buộc, tên sheet GPR, quy tắc NA, phân loại năm mã giá, tên file đầu ra chi tiết và thông tin nhóm. Bổ sung những phần đó sau khi khảo sát file thật; không tự suy diễn định dạng chưa thấy. Cấu hình nguồn dùng đường dẫn tương đối dưới thư mục dữ liệu, cấu hình output dùng đường dẫn tương đối từ gốc repo. `nap_du_lieu(duong_dan)` lấy thư mục dữ liệu được truyền để ghép các đường dẫn nguồn.

<a name="moi-truong-02"></a>

### 2. Kế hoạch kiểm thử

Tối thiểu 12 test (hai test cho mỗi hàm public: thường và ca biên), mục tiêu 18–22 test; fixture dưới 100 KB trong `tests/du_lieu_mau/`, không phụ thuộc mạng hay thư mục data thật.

| Hàm | Ca thường và ca biên cần có |
|---|---|
| `nap_du_lieu` | Nạp fixture đúng schema; thiếu tệp hoặc sai định dạng |
| `lam_sach` | Clean + merge + quy đổi đúng; bảng rỗng, thiếu cột, cột bắt buộc toàn thiếu (`pytest.raises`); không sửa input |
| `thong_ke_lam_sach` | Đúng 4 khóa, số đếm khớp tính tay; dữ liệu không có lỗi |
| `tong_hop` | Groupby đúng kết quả; thiếu cột nhóm |
| `tra_loi_cau_hoi` | Volatility, tỷ số, tương quan tính tay; mẫu số 0, chuỗi hằng, tháng khuyết, thiếu mẫu |
| `ve_bieu_do` | Tạo PNG đúng thư mục; dữ liệu thiếu/không hợp lệ xử lý theo đặc tả |

Kiểm tra thêm: `merge_asof` không dùng tỷ giá tương lai; join N:1 không nhân dòng; hai bảng chuyên biệt không giao nhau và hợp lại đúng bảng chung; chạy hai lần cho cùng số liệu. Ghi vào `ket_qua/nhat_ky.log` bằng logging số dòng vào/ra/bị loại và lý do.

<a name="moi-truong-02-01"></a>

#### Danh sách 22 test đề xuất

| Tệp test | Hàm test | Điều cần kiểm |
|---|---|---|
| `test_nap.py` | `test_nap_du_lieu_hop_le` | Đọc 6 fixture, đúng schema raw, giữ nguồn |
| | `test_nap_du_lieu_thieu_tep` | `DoAnError`, thông báo tên tệp |
| | `test_nap_du_lieu_thieu_cot` | `ThieuCotError` |
| `test_lam_sach.py` | `test_lam_sach_hop_le` | Giá quy đổi, mapping, sự kiện đúng |
| | `test_lam_sach_bang_rong` | `pytest.raises(DuLieuKhongHopLeError)` |
| | `test_lam_sach_thieu_cot` | `pytest.raises(ThieuCotError)` |
| | `test_lam_sach_cot_toan_thieu` | `pytest.raises(DuLieuKhongHopLeError)` ở cột bắt buộc |
| | `test_lam_sach_khong_sua_input` | So sánh input với bản sao deep |
| | `test_lam_sach_tai_lap` | Hai kết quả bằng nhau |
| | `test_lam_sach_merge_khong_nhan_dong` | Join giữ số dòng, trùng khóa báo lỗi |
| | `test_thong_ke_lam_sach_tinh_tay` | Đúng 4 số đếm, so với đáp số tính tay |
| | `test_thong_ke_lam_sach_khong_co_loi` | Bốn khóa đều 0 với fixture chuẩn |
| | `test_ghep_ty_gia_khong_dung_tuong_lai` | Backward và tolerance đúng |
| `test_phan_tich.py` | `test_tong_hop_hop_le` | Count, mean, median đúng theo nhóm |
| | `test_tong_hop_thieu_cot` | `ThieuCotError` |
| | `test_tra_loi_cau_hoi_hop_le` | Đối chiếu Q1–Q5 với số tính tay |
| | `test_tra_loi_cau_hoi_mau_so_bang_0` | Không chia 0, không xuất Infinity |
| | `test_tinh_volatility_tinh_tay` | Log return, `ddof=1`, sqrt(252), sự kiện |
| | `test_tuong_quan_gia_thang_bi_khuyet` | Không nối qua tháng thiếu |
| | `test_tach_bang_gia` | Hai lát cắt hợp lại đúng bảng chung |
| `test_bieu_do.py` | `test_ve_bieu_do_tao_png` | 5 tệp PNG có thật trong `tmp_path` |
| | `test_ve_bieu_do_du_lieu_rong` | Ngoại lệ đúng, không sinh hình giả |

**Ví dụ fixture tính tay:** một bảng giá thử có hai dòng trùng khóa và giá (bản thứ hai bị loại), một ô giá rỗng thật, một ô giá token `abc` không chuyển thành số và một nhãn sai chuẩn có mapping. Các dòng lỗi đặt riêng để audit dễ kiểm chứng; các bảng tra cứu đi kèm hợp lệ. Kỳ vọng: `gia_tri_thieu=1`, `ban_ghi_trung=1`, `kieu_sai=1`, `danh_muc_chuan_hoa=1`, nếu các trường khác đều chuẩn và quy tắc xác định lỗi đúng như mục làm sạch. Fixture là dữ liệu kiểm thử tổng hợp, không tính vào điều kiện khuyết tật của dữ liệu thật.

Ví dụ khung test bất biến (fixture `raw_fixture` do nhóm xây dựng từ thư mục test):

```python
def test_lam_sach_khong_sua_input(raw_fixture):
    before = raw_fixture.copy(deep=True)
    first = lam_sach(raw_fixture)
    second = lam_sach(raw_fixture)
    pd.testing.assert_frame_equal(raw_fixture, before)
    pd.testing.assert_frame_equal(first, second)
```

Tách fixture nhỏ cho từng source để `nap_du_lieu()` đọc được cả JSON/CSV/XLS; mỗi tệp dưới 100 KB. Test dùng cấu hình riêng, có thể hạ ngưỡng tối thiểu quan sát và thu hẹp cửa sổ để tính tay, không sửa ngưỡng của nghiên cứu thật. Dùng `tmp_path` cho output và `pytest.raises` cho lỗi. Các kiểm thử ở bảng trên là kế hoạch, chưa được viết/chạy. Có thể thêm test marker EIA, ngày đệm, chuỗi hằng, thiếu OxCGRT sau phạm vi, phân trang và đọc/ghi CSV không đổi kiểu khi cần.

<a name="moi-truong-03"></a>

### 3. Lộ trình triển khai nhóm

| Giai đoạn | Công việc | Tiêu chí hoàn thành |
|---|---|---|
| 1. Khảo sát | Tải dữ liệu, kiểm tra license, `head`, `shape`, `info`, missing, duplicate, khóa và độ phủ | Có bằng chứng 5 điều kiện dữ liệu |
| 2. Thiết kế schema | Thử `melt`, `concat`, `merge_asof`, `merge`, quy đổi trong notebook | Chốt schema, số dòng và quy tắc làm sạch |
| 3. Phân tích thử | Tính Q1–Q5 trên notebook, kiểm chứng bằng ví dụ nhỏ | Chốt công thức, ngưỡng, bảng kết quả |
| 4. OOP | Chuyển logic đã thử vào các lớp; thống nhất sáu hàm public | Module hoạt động độc lập bằng fixture |
| 5. Tích hợp | YAML, CLI, logging, ba file processed, PNG/CSV/JSON | Chạy offline từ dữ liệu gốc |
| 6. Nghiệm thu | pytest, chạy lại, đối chiếu kết quả, README/báo cáo/slide | Test qua, kết quả thật nhất quán |

Phân công theo nhóm việc: nạp/cấu hình, làm sạch/merge, phân tích, trực quan hóa/tích hợp; thống nhất schema trước khi tách nhánh. Mỗi người viết test cho phần mình phụ trách. `PHAN_CONG.md` có đúng bốn cột MSSV, họ tên, mô-đun và lớp phụ trách, số commit. Mỗi thành viên ≥10 commit rải đều bốn tuần; dùng nhánh và thông điệp commit có ý nghĩa. Báo cáo 8–12 trang không kể bìa/phụ lục; slide 10–12 trang; repo chia sẻ quyền đọc cho giảng viên.

**Trước khi code:** xác nhận giấy phép và nguồn gốc CSV giá VN và tệp tỷ giá; đo độ phủ từng sản phẩm và thời gian của cả sáu nguồn; chứng minh ít nhất 3 loại khuyết tật thật; kiểm tra nhiều trang EIA và khóa các bảng tra cứu; chốt các ngưỡng xử lý. Nếu không đạt, sửa phương án dữ liệu trước khi triển khai lớp. Không điền kết quả nghiên cứu khi chưa chạy thật.
