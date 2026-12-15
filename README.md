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
    - [2.1. PVOIL – thu thập bảng giá lịch sử bằng Playwright](#nguon-du-lieu-02-pvoil)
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
  - [Q1. Brent biến động gấp bao nhiêu lần trong từng sự kiện](#ket-qua-chinh-01)
  - [Q2 và Q3. Biến động Brent có đi kèm GPR, VIX và OxCGRT cao không](#ket-qua-chinh-02)
  - [Q4. Giá bán lẻ Việt Nam tăng giảm bằng bao nhiêu phần giá giao ngay Mỹ trong từng sự kiện](#ket-qua-chinh-03)
  - [Q5. Giá Việt Nam đi cùng chiều Mỹ và phản ứng với bất ổn thế nào theo tháng](#ket-qua-chinh-04)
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

**Câu hỏi chính:** Trong giai đoạn 22/08/2018–10/12/2026, các cú sốc kinh tế – địa chính trị làm giá dầu Brent biến động mạnh gấp bao nhiêu lần giai đoạn bình thường, và giá bán lẻ xăng E5 RON92, diesel 0.05S tại Việt Nam biến động bằng bao nhiêu phần so với giá giao ngay tương ứng tại New York Harbor, trong các cú sốc cũng như khi mức bất ổn địa chính trị, tài chính và dịch bệnh tăng cao?

Câu hỏi chính có ba vế:

- **(A)** Các cú sốc làm giá Brent biến động mạnh gấp bao nhiêu lần giai đoạn bình thường.
- **(B)** Trong các cú sốc, giá bán lẻ Việt Nam biến động bằng bao nhiêu phần giá giao ngay New York Harbor.
- **(C)** Khi bất ổn địa chính trị (GPR), tài chính (VIX) và dịch bệnh (OxCGRT) tăng cao, giá Việt Nam phản ứng khác Mỹ thế nào.

| Mã | Vế | Câu hỏi nhỏ | Dữ liệu | Phương pháp | Bảng sử dụng |
|---|---|---|---|---|---|
| Q1 | A | Trong từng sự kiện, độ biến động của giá Brent gấp bao nhiêu lần giai đoạn đối chứng? | Brent, 5 cửa sổ sự kiện | Log return, độ biến động quy năm, tỷ số sự kiện/đối chứng | `gia_dau_tho.csv` |
| Q2 | A | Những tháng rủi ro địa chính trị (GPR) và bất ổn tài chính (VIX) cao có đi kèm biến động Brent cao không? | Brent, GPR, VIX | Độ biến động tháng, trung bình chỉ số tháng, Pearson; báo thêm r khi bỏ 03–04/2020 | `gia_dau_tho.csv` |
| Q3 | A | Trong 2020–2022, mức nghiêm ngặt chống dịch toàn cầu (OxCGRT) có đi kèm biến động Brent cao không? | Brent, OxCGRT quốc tế | Như Q2, chỉ các tháng có dữ liệu, không điền 0 | `gia_dau_tho.csv` |
| Q4 | B | Trong từng sự kiện, mức tăng hoặc giảm **lớn nhất** của giá bán lẻ xăng E5 RON92, diesel 0.05S Việt Nam bằng bao nhiêu phần mức tương ứng của giá giao ngay New York Harbor? | PVOIL, EIA thành phẩm, tỷ giá | Giá mốc trước sự kiện, cực trị %, tỷ số Việt Nam/Mỹ; số chính lấy theo hướng chính của Brent | `gia_thanh_pham.csv`, `gia_dau_tho.csv` |
| Q5 | C | Xét theo tháng trên cả giai đoạn, giá Việt Nam đi cùng chiều Mỹ đến mức nào (cùng tháng và trễ 1 tháng), và khi GPR, VIX, Stringency **của chính nước đó** tăng cao thì biến động giá Việt Nam tăng theo bằng bao nhiêu phần so với Mỹ? | PVOIL, EIA thành phẩm, GPR, VIX, OxCGRT USA/VNM | Trung bình tháng theo số ngày hiệu lực, % thay đổi, Pearson | `gia_thanh_pham.csv` |

| Cụm chữ trong câu hỏi chính | Trả lời trực tiếp | Giải thích thêm |
|---|---|---|
| "biến động mạnh gấp bao nhiêu lần giai đoạn bình thường" | Q1 | Q2, Q3: biến động đó đi kèm loại bất ổn nào; bảng chỉ số trung bình theo sự kiện cho biết cú sốc thuộc loại nào |
| "bằng bao nhiêu phần … trong các cú sốc" | Q4 | Q5: mốc lúc bình thường để so |
| "khi mức bất ổn địa chính trị, tài chính và dịch bệnh tăng cao" | Q5 | GPR = địa chính trị, VIX = tài chính, OxCGRT = dịch bệnh |

Thống kê mô tả là nội dung bổ trợ để kiểm tra và diễn giải dữ liệu, không phải câu hỏi chính riêng. Mỗi chỉ số bối cảnh đều được dùng ở ít nhất một câu: GPR ở Q2 và Q5, VIX ở Q2 và Q5, OxCGRT trung bình quốc tế ở Q3, OxCGRT riêng USA và VNM ở Q5 (mỗi thị trường dùng chỉ số của chính nước đó). Phần trăm thay đổi không có đơn vị nên việc quy đổi VND/lít không làm đổi kết quả Q4, Q5 (đã kiểm tra: tính theo USD thì tỷ số Q4 lệch tối đa 0,02); quy đổi giữ lại để đọc giá theo đồng tiền người Việt Nam trả.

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
| `iran_hormuz_2026` | 2026-02-28 | 2026-12-10 |
| `doi_chung` | Các ngày ngoài năm cửa sổ | Trong phạm vi nghiên cứu |

Ba cú sốc chính là COVID-19 (2020), Nga – Ukraine (2022) và Iran – Hormuz (2026). Israel – Hamas (2023) và Israel – Iran (2025) là hai sự kiện phụ dùng để đối chiếu theo cùng phương pháp Q1 và Q4.

Các cửa sổ được chọn để nghiên cứu biến động thị trường dầu trong những giai đoạn chịu ảnh hưởng của các cú sốc kinh tế – địa chính trị, không đại diện cho toàn bộ thời gian tồn tại của từng sự kiện. Giữ nguyên bốn cửa sổ đầu; mở rộng `iran_hormuz_2026` đến ngày 10/12/2026, là mốc chốt phạm vi nghiên cứu mới, không phải khẳng định sự kiện đã chấm dứt. Cần xác nhận độ phủ thực tế của từng chuỗi giá và nguồn tra cứu; không giả định mọi nguồn đều có quan sát đến ngày chốt. Giai đoạn đối chứng bao gồm các ngày trong phạm vi nghiên cứu nằm ngoài năm cửa sổ và có thể vẫn có các biến động khác. Khai báo toàn bộ mốc trong YAML; hai đầu cửa sổ đều được tính.

---

<a name="nguon-du-lieu"></a>

## Nguon du lieu

<a name="nguon-du-lieu-01"></a>

### 1. Danh sách nguồn và cách lấy

| Dataset / liên kết | Cách lấy | Vị trí cục bộ (tính từ gốc repo) | Vai trò |
|---|---|---|---|
| [EIA Open Data](https://www.eia.gov/opendata/) | REST API phân trang, JSON | `data/raw/eia/page_*.json` | 3 chuỗi giá quốc tế theo phiên |
| [PVOIL – Bảng giá xăng dầu](https://www.pvoil.com.vn/bang-gia-xang-dau) | Playwright + `fetch()` theo ngày, phân tích HTML bằng BeautifulSoup, pivot và lưu CSV | `data/raw/raw_pvoil_oilprice.csv` | Giá VN chính (E5 RON92 và diesel 0.05S) |
| Tỷ giá USD/VND theo ngày | Tải CSV từ [Investing.com](https://vn.investing.com/currencies/usd-vnd-historical-data), đổi tên thành `usd_vnd.csv` | `data/raw/usd_vnd.csv` | Quy đổi giá Mỹ sang VND |
| [GPR Excel](https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls) | Tải `.xls` | `data/external/gpr_daily_recent.xls` | Chỉ số rủi ro địa chính trị ngày |
| [OxCGRT CSV](https://raw.githubusercontent.com/OxCGRT/covid-policy-dataset/main/data/OxCGRT_compact_national_v1.csv) | Tải trực tiếp | `data/external/OxCGRT_compact_national_v1.csv` | Stringency Index theo ngày và quốc gia |
| [FRED VIXCLS](https://fred.stlouisfed.org/series/VIXCLS) | Tải CSV | `data/external/vix.csv` | Chỉ số biến động thị trường CBOE VIX theo ngày |

**Nguồn gốc và giấy phép:** [Bảng giá xăng dầu PVOIL chính thức](https://www.pvoil.com.vn/bang-gia-xang-dau) (snapshot CSV do nhóm thu thập; kiểm tra điều kiện sử dụng), [GPR – Caldara & Iacoviello](https://www.matteoiacoviello.com/gpr.htm), [OxCGRT](https://github.com/OxCGRT/covid-policy-dataset) (CC BY 4.0), [FRED – VIXCLS](https://fred.stlouisfed.org/series/VIXCLS) (dữ liệu CBOE, ghi nguồn). EIA là dữ liệu công của chính phủ Mỹ. CSV giá PVOIL và tệp tỷ giá chỉ dùng cho mục đích học tập. Ghi lại URL, ngày tải và giấy phép của từng tệp.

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
    "start": "2018-08-01", "end": "2026-12-10",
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

<a name="nguon-du-lieu-02-pvoil"></a>

#### 2.1. PVOIL – thu thập bảng giá lịch sử bằng Playwright

Nguồn chính thức: [Bảng giá xăng dầu PVOIL](https://www.pvoil.com.vn/bang-gia-xang-dau). Không tải CSV từ repository bên thứ ba. Nhóm sử dụng Playwright (Chromium) trong notebook để mở trang, lấy danh sách ngày từ `#ddlpricedate option` và truy xuất bảng giá của từng ngày từ endpoint `https://www.pvoil.com.vn/api/oilprice/load-view?date=` bằng `fetch()` trong phiên trình duyệt. Endpoint trả về nội dung HTML để phân tích bằng BeautifulSoup, không phải JSON phân trang như EIA.

**Chuẩn bị riêng cho notebook thu thập dữ liệu** (không bắt buộc khi chạy pipeline offline):

```bash
pip install playwright beautifulsoup4 lxml pandas
python -m playwright install chromium
```

**Cell 1 – Thu thập ngày, tên mặt hàng và giá niêm yết:**

```python
import asyncio
import random
import re
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

URL = "https://www.pvoil.com.vn/bang-gia-xang-dau"
API = "https://www.pvoil.com.vn/api/oilprice/load-view?date="


def parse(html):
    rows = []
    for tr in BeautifulSoup(html, "lxml").find_all("tr"):
        c = [x.get_text(" ", strip=True) for x in tr.find_all(["td", "th"])]
        if c and re.fullmatch(r"\d+", c[0]):
            c = c[1:]  # Bỏ cột số thứ tự nếu có
        if len(c) >= 2 and re.search(r"xăng|dầu", c[0], re.I):
            gia = int(re.sub(r"\D", "", c[1]) or 0) or None
            rows.append((c[0], gia))
    return rows


ket_qua, loi = [], []
async with async_playwright() as p:
    ctx = await p.chromium.launch_persistent_context(
        "./pw_profile_pvoil", headless=False, locale="vi-VN"
    )
    try:
        page = ctx.pages[0] if ctx.pages else await ctx.new_page()
        await page.goto(URL)
        # Nếu website yêu cầu xác minh, người dùng thực hiện trên trình duyệt.
        await page.wait_for_function(
            "document.body.innerText.includes('RON')", timeout=120000
        )
        ds_ngay = await page.eval_on_selector_all(
            "#ddlpricedate option", "e => e.map(x => x.value)"
        )
        ds_ngay = list(dict.fromkeys(d for d in ds_ngay if d))
        if not ds_ngay:
            raise RuntimeError("Không tìm thấy danh sách ngày PVOIL")

        for i, ngay in enumerate(ds_ngay, 1):
            try:
                html = await page.evaluate("""async u => {
                    const r = await fetch(u);
                    if (!r.ok) throw new Error('HTTP ' + r.status);
                    return await r.text();
                }""", API + ngay)
                rows = parse(html)
                if not rows:
                    raise ValueError("Không tìm thấy bảng giá")
                ket_qua.extend((ngay, ten, gia) for ten, gia in rows)
                print(f"[{i}/{len(ds_ngay)}] {ngay}")
            except Exception as e:
                loi.append(ngay)
                print(ngay, "lỗi:", e)
                if any(f"HTTP {ma}" in str(e) for ma in (401, 403, 429)):
                    raise  # Dừng khi bị từ chối truy cập hoặc giới hạn truy vấn
            await asyncio.sleep(random.uniform(1.5, 3))
    finally:
        await ctx.close()

print("Ngày lỗi:", loi)
```

**Cell 2 – Chuẩn hóa tên cột, chuyển sang wide format và lưu CSV:**

```python
import unicodedata
from pathlib import Path
import pandas as pd

COT = [
    "dau_do_0_001s_v", "dau_do_0_005s_iv", "dau_do_0_05s_ii",
    "dau_fo_3_s", "dau_fo_3_5_s", "dau_ko", "xang_e10_ron_95_iii",
    "xang_e5_ron_92_ii", "xang_ron_95_iii", "xang_ron_95_iv",
]


def khoa(s):
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", s.lower())


MAP = {khoa(c): c for c in COT}
df = pd.DataFrame(ket_qua, columns=["date", "mat_hang", "gia"])
df["cot"] = df["mat_hang"].map(lambda x: MAP.get(khoa(x)))
print("Tên chưa khớp:", sorted(df.loc[df["cot"].isna(), "mat_hang"].unique()))

pivot = (df.dropna(subset=["cot"])
           .pivot_table(index="date", columns="cot", values="gia", aggfunc="first")
           .reindex(columns=COT).sort_index().reset_index())

# Không ghi đè snapshot nếu lần thu thập còn ngày lỗi hoặc thiếu dữ liệu.
if loi or pivot.empty:
    raise ValueError("Cần kiểm tra lại các ngày lỗi trước khi lưu CSV")

# Chạy từ gốc repo; nếu notebook ở notebooks/ thì điều chỉnh đường dẫn về gốc.
tep_pvoil = Path("data/raw/raw_pvoil_oilprice.csv")
tep_pvoil.parent.mkdir(parents=True, exist_ok=True)
pivot.to_csv(tep_pvoil, index=False, encoding="utf-8-sig")
print("Đã lưu", pivot.shape, "->", tep_pvoil)
pivot.head()
```

CSV snapshot giữ `date` và 10 cột mặt hàng theo danh sách `COT` (wide format). Ô giá không có quan sát giữ trống. Trước khi lưu bản chính thức, kiểm tra ngày lỗi, tên chưa khớp, định dạng ngày theo YAML, số dòng, độ phủ từng mặt hàng và các khóa `(date, cot)` trùng/mâu thuẫn; `aggfunc="first"` chỉ phù hợp khi đã xác nhận các quan sát cùng khóa không mâu thuẫn. Trong phạm vi nghiên cứu hiện tại, `NapGiaVietNam` chỉ đọc `date`, `xang_e5_ron_92_ii`, `dau_do_0_05s_ii`, sau đó dùng `melt()` để đưa về long format. Các mặt hàng còn lại được lưu trong snapshot, không bổ sung chuỗi phân tích hay thay đổi schema pipeline.

Thu thập là bước chuẩn bị dữ liệu trong notebook, tuân thủ điều kiện truy cập của website; ghi lại URL và ngày thu thập, không đưa thư mục hồ sơ trình duyệt `pw_profile_pvoil/` vào Git. `chay.py` chỉ đọc snapshot CSV cục bộ và chạy offline, không gọi Playwright hoặc endpoint PVOIL. Đoạn minh họa dựa trên phương pháp thu thập của nhóm; cần kiểm tra lại selector, HTML, định dạng ngày và kết quả khi thu thập lại.

<a name="nguon-du-lieu-03"></a>

### 3. Cấu trúc sáu bảng đầu vào

| Nguồn | Cột gốc cần đọc | Một dòng biểu diễn | Khóa sau kiểm tra |
|---|---|---|---|
| EIA | `period`, `series`, `value`, `units` | Một giá trong một phiên | ngày + series |
| PVOIL | `date`, `xang_e5_ron_92_ii`, `dau_do_0_05s_ii` (chọn từ snapshot có 10 cột giá) | Một mốc công bố giá, tối đa hai giá được chọn để phân tích | ngày |
| Tỷ giá | `Ngày` (dd/mm/yyyy), `Lần cuối` (VND/USD, dấu phẩy hàng nghìn) | Tỷ giá một ngày | ngày |
| GPR | `DAY`, `GPRD` | Chỉ số toàn cầu một ngày | ngày |
| OxCGRT | `Date`, `CountryCode`, `Jurisdiction`, `StringencyIndex_Average` | Chỉ số một quốc gia, một ngày | ngày + quốc gia sau lọc `NAT_TOTAL` |
| VIX | `observation_date`, `VIXCLS` | Chỉ số một ngày (`.` là ngày nghỉ) | ngày |

Tệp tỷ giá có số liệu theo ngày giao dịch; tải đủ ngày trước mốc đầu nghiên cứu. VIX đo mức biến động kỳ vọng của thị trường chứng khoán Mỹ; ô `.` là ngày sàn nghỉ. GPR đo rủi ro địa chính trị phản ánh trên báo chí; OxCGRT đo mức nghiêm ngặt của chính sách chống dịch (0–100), không đo hiệu quả chống dịch. OxCGRT chỉ dùng trong phạm vi dữ liệu thực có. Khảo sát snapshot sau lọc `NAT_TOTAL`: 202.760 dòng, 185 quốc gia/vùng lãnh thổ, 1.096 ngày (01/01/2020–31/12/2022); mỗi ngày có đủ 185 mã quốc gia, không thiếu Stringency Index và không trùng khóa ngày + quốc gia.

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

Chuẩn bị sáu bộ dữ liệu theo phương pháp ở mục **Nguon du lieu**, trong đó PVOIL sử dụng snapshot CSV thu thập bằng notebook; đặt đúng tên tệp/thư mục trong `data/raw/` và `data/external/`. Chỉ khi tải lại EIA mới cần tệp `.env` chứa `EIA_API_KEY`. Không sửa tệp thô bằng Excel hoặc ghi đè trong pipeline. Cấu hình đường dẫn trong `cau_hinh.yaml`. Notebook dùng để khảo sát và chuẩn bị dữ liệu ban đầu; không phải điểm vào bắt buộc khi chạy đồ án.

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
    C --> O["OxCGRT: trung bình quốc tế + USA/VNM theo ngày"]
    C --> X["VIX: chỉ số ngày"]
    E --> P["Concat bảng giá long format"]
    V --> P
    P --> L["Phân loại theo ma_chuoi: thi_truong"]
    L --> M["GhepDuLieu: bổ sung 4 bảng tra cứu"]
    T -->|merge_asof| M
    G -->|merge ngày| M
    O -->|merge ngày + thị trường| M
    X -->|merge ngày| M
    M --> U["Quy đổi, gắn sự kiện"]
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

**Nguyên tắc:** Làm sạch riêng từng nguồn, nối dọc các bảng giá, phân loại theo `ma_chuoi`, ghép bốn bảng tra cứu cho mọi dòng giá, rồi quy đổi, gắn sự kiện và tách hai nhánh phân tích. OxCGRT ghép theo ngày + thị trường; GPR và VIX ghép theo ngày. `concat()` không tạo thêm ngày quan sát và không đồng nghĩa với merge theo ngày. Cả dầu thô và thành phẩm đều giữ các cột tỷ giá, GPR, OxCGRT, VIX. Giá VN không phải quy đổi sang VND lần nữa.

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
| `lam_sach.py` | Clean từng nguồn, concat giá, phân loại, merge tra cứu, quy đổi | DataFrame sạch chung |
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
| `chay_phan_tich` | Đọc bảng sạch chung; `PhanTichGia` | 5 bảng phân tích, dict kết quả |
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
    H --> J["5 CSV kết quả"]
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

    def lam_sach_tung_nguon(
        self, df: pd.DataFrame, nguon: str
    ) -> tuple[pd.DataFrame, dict[str, int]]: ...

    def _chay_co_thong_ke(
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
| `lam_sach_tung_nguon` | Gọi bốn thao tác theo thứ tự đã chốt, xử lý dòng không hợp lệ, trả bảng và 4 số audit. |
| `_chay_co_thong_ke` | Chạy clean sáu nguồn + `bo_ghep.ghep_tat_ca`, trả bảng sạch, dict 4 khóa và bảng audit chi tiết. Audit OxCGRT không khớp dựa trên `df_sach["stringency"].isna()`. |
| `bao_cao_lam_sach` | Trả ba kết quả của `_chay_co_thong_ke` để CLI ghi file mà không gọi private. |
| `lam_sach` | Chỉ lấy DataFrame từ quy trình trên; không ghi file. |
| `thong_ke_lam_sach` | Tái chạy cùng quy tắc trên `truoc`, đối chiếu với `sau` đã chuẩn hóa kiểu/thứ tự; trả dict bốn khóa, không dựa vào trạng thái từ lần gọi trước. |

`chay.py` có thể gọi `lam_sach()` và `thong_ke_lam_sach()` độc lập. Để xuất audit chi tiết mà không gọi phương thức private từ ngoài lớp, `bao_cao_lam_sach()` gọi `_chay_co_thong_ke()`. CLI dùng phương thức này để tính một lần rồi lưu cả ba đầu ra; wrapper public `lam_sach()` vẫn trả duy nhất DataFrame. Đây không phải hàm public cấp gói thứ bảy.

##### Class 14 — `GhepDuLieu`

```python
class GhepDuLieu:
    def __init__(self, cau_hinh: CauHinh) -> None: ...

    def noi_bang_gia(self, cac_bang_gia: list[pd.DataFrame]) -> pd.DataFrame: ...

    def tong_hop_oxcgrt(self, df: pd.DataFrame) -> pd.DataFrame: ...

    def ghep_ty_gia(self, gia: pd.DataFrame, ty_gia: pd.DataFrame) -> pd.DataFrame: ...

    def ghep_boi_canh(
        self, gia: pd.DataFrame, gpr: pd.DataFrame, oxcgrt: pd.DataFrame, vix: pd.DataFrame
    ) -> pd.DataFrame: ...

    def quy_doi(self, df: pd.DataFrame) -> pd.DataFrame: ...

    def phan_loai(self, df: pd.DataFrame) -> pd.DataFrame: ...

    def gan_su_kien(self, df: pd.DataFrame) -> pd.DataFrame: ...

    def ghep_tat_ca(self, cac_bang: dict[str, pd.DataFrame]) -> pd.DataFrame: ...
```

| Phương thức | Input → Output / trách nhiệm |
|---|---|
| `__init__` | Nhận cấu hình merge, đơn vị và sự kiện. |
| `noi_bang_gia` | Hai bảng giá long → một bảng giá; kiểm tra khóa `(ngay, ma_chuoi, nguon, khu_vuc)`. |
| `tong_hop_oxcgrt` | Quốc gia/ngày → tối đa ba dòng/ngày theo thị trường: trung bình quốc tế, USA, VNM; trả `ngay, thi_truong, stringency, so_quoc_gia`. Khóa ngày + thị trường. |
| `ghep_ty_gia` | Giá + tỷ giá → bảng có `ngay_ty_gia`, `ty_gia`; backward asof, kiểm tra số dòng. |
| `ghep_boi_canh` | Giá đã phân loại + GPR + OxCGRT tổng hợp + VIX → bảng thêm chỉ số; ba left merge N:1, OxCGRT theo ngày + thị trường, GPR/VIX theo ngày. |
| `quy_doi` | Tạo `gia_vnd_lit` theo đơn vị; giữ giá gốc. |
| `phan_loai` | Gắn `loai_san_pham`, `nhom_nhien_lieu`, `thi_truong` theo mapping `ma_chuoi` trước khi merge. |
| `gan_su_kien` | Gắn mã sự kiện, `nam`, `thang`; đánh dấu dữ liệu đệm ngoài phạm vi. |
| `ghep_tat_ca` | Điều phối: nối giá → phân loại → tổng hợp OxCGRT → ghép tỷ giá → ghép bối cảnh → quy đổi → gắn sự kiện; kiểm tra schema, không ghi CSV. |

```mermaid
flowchart TD
    A["LamSachDuLieu.lam_sach()"] --> B["_chay_co_thong_ke()"]
    B --> C["tach_nguon()"] --> D["lam_sach_tung_nguon() x 6"]
    D --> E["xu_ly_thieu / chuyen_kieu / chuan_hoa / bo_trung"]
    E --> F["GhepDuLieu.ghep_tat_ca()"]
    F --> G["noi_bang_gia()"] --> L["phan_loai()"] --> H["ghep_ty_gia()"]
    F --> I["tong_hop_oxcgrt()"]
    H --> J["ghep_boi_canh()"]
    I -->|ngay + thi_truong| J
    J --> K["quy_doi()"] --> M["gan_su_kien()"]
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

    def xac_dinh_huong_chinh(self) -> pd.Series: ...

    def tinh_ty_so_bien_dong(self) -> pd.DataFrame: ...

    def gia_trung_binh_thang(self) -> pd.DataFrame: ...

    def thay_doi_gia_theo_thang(self) -> pd.DataFrame: ...

    def tuong_quan_gia(self) -> pd.DataFrame: ...

    def tuong_quan_bat_on(self) -> pd.DataFrame: ...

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
| `tuong_quan_boi_canh` | Q2–Q3: Pearson riêng từng chỉ số (GPR, VIX, OxCGRT), thêm hệ số khi bỏ 03–04/2020, số cặp, thời gian và trạng thái. |
| `tinh_phan_tram` | Series giá và một giá mốc dương → Series phần trăm vectorized; không phụ thuộc `self`. |
| `trung_binh_truot` | Thành phẩm Mỹ đã quy đổi, theo từng chuỗi → cột `gia_ma7` (tên minh họa cho cửa sổ mặc định). |
| `tinh_cuc_tri` | Từng chuỗi và sự kiện → giá/ngày mốc, mức tăng/giảm, ngày cực trị, số quan sát; dùng giá Mỹ đã rolling, VN nguyên giá. |
| `xac_dinh_huong_chinh` | Dùng lại cách tính mốc và cực trị cho giá Brent USD → hướng chính (`tang`/`giam`) của từng sự kiện. |
| `tinh_ty_so_bien_dong` | Q4: ghép cực trị cùng nhóm, sự kiện và hướng; chia độ lớn VN/Mỹ (mẫu số 0 hoặc < 2% thì không chia), thêm `gap_pp` và `la_huong_chinh`. |
| `gia_trung_binh_thang` | EIA thành phẩm + PVOIL → bảng wide theo tháng và 4 mã giá; giá PVOIL kéo ra theo ngày hiệu lực trước khi lấy trung bình; reindex đủ lịch tháng. |
| `thay_doi_gia_theo_thang` | Bảng trung bình tháng → % thay đổi liên tiếp, không fill tháng khuyết. |
| `tuong_quan_gia` | Q5 phần 1: Pearson cho hai cặp chính Mỹ–VN, cùng tháng và trễ 1 tháng, số cặp tháng, trạng thái. |
| `tuong_quan_bat_on` | Q5 phần 2: Pearson của \|%VN\| và \|%Mỹ\| với GPR, VIX (cả giai đoạn) và Stringency của chính nước đó (2020–2022); tỷ lệ biến động VN/Mỹ. |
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
        +lam_sach_tung_nguon()
        +lam_sach()
        +thong_ke_lam_sach()
        +bao_cao_lam_sach()
    }
    class GhepDuLieu {
        +noi_bang_gia()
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

**Bước A – Làm sạch từng nguồn.** Các bảng giá đều có khóa `(ngay, ma_chuoi, nguon, khu_vuc)`; khóa EIA/PVOIL phải duy nhất theo định nghĩa của nguồn. Khu vực không rõ ghi `khong_ro`. Tỷ giá dùng khóa `ngay_ty_gia`, GPR và VIX dùng khóa `ngay`; OxCGRT sạch dùng `(ngay, khu_vuc)` và bảng tra cứu tổng hợp dùng `(ngay, thi_truong)`.

**Bước B – Concat và phân loại các bảng giá.** Nối dọc EIA và PVOIL, giữ nguyên các ngày quan sát và nguồn. Gọi `phan_loai()` dựa trên `ma_chuoi` trước khi ghép để tạo `thi_truong` (`quoc_te`, `my`, `viet_nam`). Không dùng `khu_vuc` hay `nguon` làm khóa ghép OxCGRT.

**Bước C – Merge bốn bảng tra cứu.** Bổ sung vào tất cả dòng giá, kể cả giá VN. Dùng left join để không mất quan sát; OxCGRT ghép một lần theo khóa kết hợp ngày + thị trường.

| Bảng trái | Bảng phải | Khóa | Kiểu ghép | Mục đích |
|---|---|---|---|---|
| Bảng giá chung | Tỷ giá | `ngay` → `ngay_ty_gia` | `merge_asof`, backward | Tỷ giá có hiệu lực gần nhất |
| Bảng giá chung | GPR | `ngay` | left, N:1 | Bối cảnh địa chính trị |
| Bảng giá chung | OxCGRT tổng hợp | `ngay, thi_truong` | left, N:1 | Bối cảnh COVID-19 theo thị trường |
| Bảng giá chung | VIX | `ngay` | left, N:1 | Bối cảnh thị trường tài chính |
| Thành phẩm Mỹ theo tháng | Thành phẩm VN theo tháng | tháng + nhóm nhiên liệu | outer, 1:1 | Q5 |
| Cực trị Mỹ theo sự kiện | Cực trị VN theo sự kiện | sự kiện + nhóm nhiên liệu + hướng | merge, 1:1 | Q4 |

```mermaid
flowchart LR
    E["EIA"] --> P["Bảng giá long"]
    V["PVOIL"] --> P
    T["Tỷ giá: ngày"] -->|asof| J["Bảng giá + bối cảnh"]
    G["GPR: 1 dòng / ngày"] -->|ngay| J
    C["OxCGRT: nhiều nước / ngày"] --> A["Trung bình quốc tế + USA/VNM"]
    A -->|ngay + thi_truong| J
    X["VIX: 1 dòng / ngày"] -->|ngay| J
    P --> L["phan_loai()"] --> J
```

**Tại sao cần `merge_asof()`?** Giả sử ngày giá là 24/02/2022 (thứ năm) nhưng tệp tỷ giá chỉ có 23/02 và 25/02. `merge_asof(direction="backward")` lấy 23/02, không dùng ngày tương lai. Cả hai khóa phải là datetime và sắp tăng dần. Giới hạn độ cũ 120 ngày (`tuoi_ty_gia_toi_da_ngay` trong YAML). Giữ `ngay_ty_gia` để kiểm tra tỷ giá đã áp dụng.

**Tại sao cần tổng hợp OxCGRT theo ngày và thị trường trước merge?** Dữ liệu quốc gia/ngày có nhiều dòng cùng ngày; ghép trực tiếp theo ngày sẽ nhân dòng giá. Sau lọc `NAT_TOTAL` và kiểm tra khóa ngày + quốc gia, tạo bảng tra cứu gồm ba nhóm:

| Sản phẩm | `thi_truong` | Quy tắc lấy `stringency` | `so_quoc_gia` khi khớp (snapshot hiện tại) |
|---|---|---|---:|
| Brent | `quoc_te` | Trung bình không trọng số các quốc gia trong ngày | 185 |
| Gasoline US, Diesel US | `my` | Giữ chỉ số USA trong ngày | 1 |
| E5 RON92, Diesel VN | `viet_nam` | Giữ chỉ số VNM trong ngày | 1 |

Mapping `USA → my`, `VNM → viet_nam` lấy từ `nguon.oxcgrt.mapping_thi_truong` trong YAML. `khu_vuc` giữ nguyên ý nghĩa nguồn (ví dụ `europe`, `new_york_harbor`, `khong_ro` hoặc mã quốc gia); `thi_truong` là mã phân loại theo sản phẩm dùng để ghép. Số quốc gia quốc tế tính động bằng `nunique()`, không hard-code 185. Bảng tra cứu dự kiến 3.288 dòng (1.096 ngày × 3 thị trường, với điều kiện USA và VNM có đủ dữ liệu). Khóa `(ngay, thi_truong)` duy nhất. Ngoài phạm vi 2020–2022 hoặc khi thiếu quốc gia tương ứng, giữ NaN cho cả `stringency` và `so_quoc_gia`; không thay bằng trung bình quốc tế hay 0.

Trung bình quốc tế cho Brent không có trọng số theo sản lượng hoặc tiêu thụ dầu, chỉ đại diện mức nghiêm ngặt chính sách trung bình của các quốc gia/vùng lãnh thổ trong mẫu. `so_quoc_gia` dùng kiểm tra độ phủ, không phải biến giải thích chính.

```python
# Minh họa logic sau khi các bảng đã làm sạch và kiểm tra khóa
mapping = cau_hinh["nguon"]["oxcgrt"]["mapping_thi_truong"]
covid_global = covid.groupby("ngay", as_index=False).agg(
    stringency=("stringency", "mean"),
    so_quoc_gia=("khu_vuc", "nunique"),
)
covid_global["thi_truong"] = cau_hinh["phan_loai"]["brent"]["thi_truong"]

covid_country = covid[covid["khu_vuc"].isin(mapping)].copy()
covid_country["thi_truong"] = covid_country["khu_vuc"].map(mapping)
covid_country["so_quoc_gia"] = 1
cot = ["ngay", "thi_truong", "stringency", "so_quoc_gia"]
covid_lookup = pd.concat(
    [covid_global[cot], covid_country[cot]], ignore_index=True
)

df = pd.concat([eia, pvoil], ignore_index=True)
# Phân loại trước merge, như GhepDuLieu.phan_loai()
df["thi_truong"] = df["ma_chuoi"].map({
    ma: cfg["thi_truong"] for ma, cfg in cau_hinh["phan_loai"].items()
})
df = pd.merge_asof(
    df.sort_values("ngay"), ty_gia.sort_values("ngay_ty_gia"),
    left_on="ngay", right_on="ngay_ty_gia", direction="backward",
    tolerance=pd.Timedelta(days=120),
)
df = df.merge(gpr, on="ngay", how="left", validate="many_to_one")
df = df.merge(
    covid_lookup, on=["ngay", "thi_truong"],
    how="left", validate="many_to_one",
)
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

Ví dụ xăng Mỹ 2,80 USD/gallon, tỷ giá 23.000 → khoảng 17.013 VND/lít. Tỷ giá thiếu thì giữ giá USD gốc, giá quy đổi để NaN; giá VN vẫn giữ nguyên. Gắn `su_kien` bằng khoảng ngày YAML, gắn `nam`, `thang` (dữ liệu đệm dùng `ngoai_pham_vi`). Ba cột phân loại được gắn trước khi merge từ mapping sản phẩm:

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
| `gpr`, `vix` | chỉ số bối cảnh chung theo ngày; có thể thiếu |
| `stringency` | trung bình quốc tế cho Brent, chỉ số USA/VNM cho thành phẩm Mỹ/VN; có thể thiếu |
| `so_quoc_gia` | số quốc gia có dữ liệu góp vào Stringency (185 cho Brent trên snapshot hiện tại; 1 cho thành phẩm nếu khớp); NaN khi không khớp |
| `su_kien`, `nam`, `thang` | mã sự kiện, năm, tháng YYYY-MM |

Khóa: `(ngay, ma_chuoi, nguon, khu_vuc)`. CSV lưu ngày ISO, khi đọc lại phải parse datetime và kiểm tra kiểu. `thang` dùng `Period[M]` hoặc chuyển từ `YYYY-MM` trong phân tích. Bảng dưới rút gọn cột, số giả định:

| ngay | ma_chuoi | nguon | loai_san_pham | thi_truong | gia_goc | gia_vnd_lit | ty_gia | gpr | stringency | so_quoc_gia |
|---|---|---|---|---|---:|---:|---:|---:|---:|---:|
| 2022-02-24 | brent | eia | dau_tho | quoc_te | 100 | 14467 | 23000 | 350 | 42 | 185 |
| 2022-02-24 | gasoline_us | eia | thanh_pham | my | 2.80 | 17013 | 23000 | 350 | 55 | 1 |
| 2022-02-24 | diesel_us | eia | thanh_pham | my | 3.00 | 18228 | 23000 | 350 | 55 | 1 |
| 2022-03-01 | e5_ron92 | pvoil | thanh_pham | viet_nam | 25000 | 25000 | 23000 | 410 | 70 | 1 |
| 2022-03-01 | diesel_vn | pvoil | thanh_pham | viet_nam | 21000 | 21000 | 23000 | 410 | 70 | 1 |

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
| OxCGRT tổng hợp | `ngay, thi_truong, stringency, so_quoc_gia` | Ngày + thị trường (tối đa 3 dòng/ngày) |
| VIX | `ngay, vix` | Một ngày |

**Thứ tự clean để audit nhất quán:** nhận diện ô thiếu gốc → parse kiểu → chuẩn hóa danh mục → loại bản ghi trùng → xử lý các dòng/cột không hợp lệ. Trước khi bỏ dòng, lưu số lỗi ở đúng bước xử lý; một token sai định dạng không được đếm thêm là ô thiếu gốc chỉ vì parse thành NaN. Token NA chỉ tính ở trường áp dụng cho nguồn. Không đếm việc ép raw string hợp lệ sang numeric/datetime là lỗi chỉ vì hợp đồng raw giữ văn bản. Quy tắc phân biệt format ngày/số đúng và sai phải chốt bằng khảo sát, không tự tạo lỗi để đạt rubric.

| Khóa audit | Đơn vị đếm đề xuất |
|---|---|
| `gia_tri_thieu` | Số ô thiếu gốc ở trường áp dụng đã xử lý (loại dòng hoặc giữ marker có chủ đích) |
| `ban_ghi_trung` | Số bản ghi trùng thực sự bị loại |
| `kieu_sai` | Số ô không thiếu nhưng sai format/kiểu nguồn đã xử lý |
| `danh_muc_chuan_hoa` | Số ô danh mục chưa chuẩn được map về chuẩn, không tính đổi tên cột kỹ thuật |

Ví dụ audit chi tiết cho `a1_cac_buoc_lam_sach.csv` (chưa phải số liệu thật): `nguon, buoc, so_dong_vao, so_dong_ra, so_dong_loai, so_o_xu_ly, ly_do`. Thêm các dòng merge ghi số dòng không khớp từng bảng tra cứu; riêng OxCGRT đếm từ `df_sach["stringency"].isna()` vì ngày có dữ liệu chưa chắc có chỉ số đúng thị trường. Không cộng số thiếu cấu trúc vào bốn số lỗi raw. Ví dụ một giá VN không có ngày hợp lệ phải loại, còn một giá VN không có Stringency năm 2026 vẫn giữ. Kiểm tra bảng rỗng, thiếu cột và cột bắt buộc toàn thiếu riêng; các cột bổ trợ ngoài phạm vi được phép thiếu.

**Bất biến bắt buộc khi tích hợp:**

- Số dòng sau `noi_bang_gia` bằng tổng số dòng các bảng giá sạch; khóa nghiệp vụ duy nhất.
- `ghep_ty_gia` và mỗi left merge không làm tăng/giảm số dòng; ngày tỷ giá không sau ngày giá và không vượt ngưỡng tuổi mốc.
- Khóa bảng tra cứu OxCGRT `(ngay, thi_truong)` duy nhất; Brent nhận trung bình quốc tế, thành phẩm nhận đúng chỉ số USA/VNM; không khớp giữ NaN ở cả hai cột.
- `gia_vnd_lit == gia_goc` đối với giá VN hợp lệ. Giá EIA giữ đơn vị gốc; thiếu FX không loại USD gốc.
- Ba file processed sinh từ cùng một bảng, có cùng cột; hai file chuyên biệt có khóa không giao nhau và hợp lại đúng bảng chung.
- `lam_sach(df)` không sửa `df`, gọi hai lần cho cùng kết quả. Đọc/ghi CSV trung gian phải giữ quy ước NA, dtype và ngày; không parse chuỗi raw thành số ở bước đọc lại `bang_tho.csv`.

**Dữ liệu đệm (warm-up) và phiên thiếu:** Giữ quan sát EIA trước mốc đầu nghiên cứu đủ cho log return/rolling trong bảng sạch và hai bảng chuyên biệt; gắn `su_kien = ngoai_pham_vi` cho dữ liệu đệm. Chỉ tổng hợp, vẽ và báo cáo trong phạm vi bằng `BangGia.lay_trong_pham_vi()`; tính lợi suất và rolling trên chuỗi trước khi lọc. Nếu EIA có dòng ghi nhận phiên giao dịch thiếu giá/sai giá, giữ marker `gia_goc = NaN` ở dòng có ngày/series hợp lệ (không dùng làm quan sát giá hợp lệ); điều này ngăn `shift` hay rolling nối qua phiên lỗi sau khi clean. Ngày nghỉ xác định được không xem là lỗi phiên. Với ngày hoàn toàn không có dòng trong snapshot, chỉ đánh dấu thiếu phiên nếu có lịch/đối chiếu đáng tin cậy; không mặc định mọi ngày không có giá là lỗi. Quy tắc marker và độ phủ phiên phải được xác nhận trong notebook trước triển khai. Không điền giá thay thế cho những marker này. Các dòng VN thiếu giá có thể loại theo từng sản phẩm, đồng thời lưu số lượng trong audit. Báo số dòng lưu và số quan sát giá hợp lệ riêng nếu có marker.

---

<a name="ket-qua-chinh"></a>

## Ket qua chinh

**Kết quả làm sạch và hợp nhất (lần chạy đã ghi nhận trước khi đổi khóa OxCGRT):**

| Chỉ số | Giá trị |
|---|---|
| Bảng giá sạch `gia_xang_dau.csv` | 6.940 dòng (EIA 6.302, PVOIL 638) |
| `gia_dau_tho.csv` / `gia_thanh_pham.csv` | 2.116 / 4.824 dòng |
| Khoảng thời gian | 01/08/2018 – 10/12/2026 |
| Thống kê làm sạch | thiếu 302, trùng 0, sai kiểu 2.338, chuẩn hóa danh mục 13.880 |

> Với logic OxCGRT mới, số dòng giá và bốn số thống kê lỗi dự kiến không đổi; cần chạy lại pipeline và kiểm thử để xác nhận, cập nhật audit tra cứu thực tế.

> Q1–Q3 và Q5 chưa có mã chính thức: các bảng ghi "ví dụ" chỉ minh họa cách tính, các bảng ghi "số tính thử" là số nhóm tính nhanh trên bảng sạch để kiểm tra hướng phân tích. Q4 đã có mã; bảng Q4 là kết quả chạy `tinh_ty_so_bien_dong()`. Sau khi chạy giai đoạn `phan-tich`, thay toàn bộ bằng kết quả thật khớp với `tom_tat.json`.

<a name="ket-qua-chinh-01"></a>

### Q1. Brent biến động gấp bao nhiêu lần trong từng sự kiện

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

**Bảng chỉ số bối cảnh theo sự kiện (thêm vào b2).** Tính trung bình GPR, VIX, Stringency trên các ngày Brent của từng sự kiện và của đối chứng:

```python
chi_so_su_kien = brent.groupby("su_kien")[["gpr", "vix", "stringency"]].mean()
```

Bảng này trả lời trước câu hỏi "dựa vào đâu gọi các cửa sổ này là cú sốc" bằng dữ liệu độc lập với giá, và chia sự kiện thành hai loại để diễn giải Q4. Số tính thử trên bảng sạch hiện tại (chưa phải kết quả chính thức):

| Giai đoạn | GPR | VIX | Stringency |
|---|---:|---:|---:|
| Đối chứng | 121 | 18,6 | 44,8 (chỉ 2020–2022) |
| COVID 2020 | 81 | **36,4** | **51,9** |
| Nga – Ukraine 2022 | **193** | **26,1** | 26,6 |
| Israel – Hamas 2023 | **188** | 15,1 | – |
| Israel – Iran 2025 | **305** | 20,2 | – |
| Iran – Hormuz 2026 | **210** | 18,9 | – |

COVID là cú sốc tài chính – dịch bệnh (VIX, Stringency cao); bốn sự kiện còn lại là cú sốc địa chính trị (GPR cao gấp 1,5–2,5 lần đối chứng). Israel – Iran chỉ có khoảng 8 lợi suất nên tỷ số của sự kiện này ghi kèm "ít mẫu".

<a name="ket-qua-chinh-02"></a>

### Q2 và Q3. Biến động Brent có đi kèm GPR, VIX và OxCGRT cao không

**Đầu vào:** `gia_dau_tho.csv`. Hai câu dùng cùng thuật toán; khác cột chỉ số: Q2 dùng GPR và VIX, Q3 dùng OxCGRT quốc tế. Dùng lợi suất Brent đã tính ở Q1, gom theo tháng để tính annualized volatility tháng. Tính trung bình chỉ số trên các ngày quan sát Brent trong tháng, ghép theo `thang`. Dùng Pearson trên các cặp tháng hợp lệ riêng cho từng chỉ số. Loại các tháng biên không trọn phạm vi nghiên cứu (tháng 08/2018 và 12/2026) trước khi tính tương quan; không loại các ngày thuộc tháng 12/2026 khỏi Q1 và Q4 nếu có quan sát hợp lệ. Q3 tiếp tục dùng trung bình không trọng số của các quốc gia/vùng lãnh thổ có chỉ số trong ngày (185 trên snapshot hiện tại), không sử dụng chỉ số USA/VNM riêng.

```mermaid
flowchart LR
    A["Brent theo phiên"] --> B["Lợi suất log"] --> C["Volatility tháng"]
    D["GPR theo ngày"] --> E["GPR trung bình tháng"]
    V["VIX theo ngày"] --> W["VIX trung bình tháng"]
    F["OxCGRT: trung bình quốc tế theo ngày"] --> G["Stringency trung bình tháng"]
    C --> H["Ghép theo tháng"]
    E --> H
    W --> H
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
r_vix = monthly["volatility_brent"].corr(monthly["vix_mean"])
r_covid = monthly["volatility_brent"].corr(monthly["stringency_mean"])

# Kiểm tra độ vững: bỏ hai tháng sập giá COVID rồi tính lại
bo_covid = monthly.drop([pd.Period("2020-03"), pd.Period("2020-04")], errors="ignore")
r_gpr_bo_covid = bo_covid["volatility_brent"].corr(bo_covid["gpr_mean"])
```

Hai tháng 03–04/2020 chi phối mạnh kết quả nên luôn báo hai hệ số: trên toàn bộ tháng và khi bỏ hai tháng này (số tính thử: GPR 0,12 → 0,50; VIX 0,60 → 0,38; OxCGRT 0,28 → −0,01). Đây là kiểm tra độ vững mô tả, không phải kiểm định thống kê.

Hệ số gần +1: tương quan tuyến tính thuận mạnh; gần -1: nghịch mạnh; gần 0: ít liên hệ tuyến tính. Báo cả số cặp tháng hợp lệ và khoảng thời gian của từng hệ số. Không gán Stringency = 0 trước/sau phạm vi nguồn, không ngoại suy đến 2026. Các ngày không có chỉ số được bỏ khỏi phép tính trung bình chỉ số, ghi nhận độ phủ. Không suy luận nhân quả.

<a name="ket-qua-chinh-03"></a>

### Q4. Giá bán lẻ Việt Nam tăng giảm bằng bao nhiêu phần giá giao ngay Mỹ trong từng sự kiện

**Đầu vào:** `gia_thanh_pham.csv`. Chọn EIA cho Mỹ và PVOIL cho VN.

| Nhóm | Chuỗi Mỹ | Chuỗi VN |
|---|---|---|
| Xăng | `gasoline_us` | `e5_ron92` |
| Diesel | `diesel_us` | `diesel_vn` |

**Quy trình:**

1. Sử dụng giá đã quy đổi VND/lít. Sắp xếp theo ngày và tính trung bình trượt 7 phiên riêng từng chuỗi Mỹ; yêu cầu đủ 7 phiên hợp lệ. Không rolling chung các loại nhiên liệu hoặc tính lại chỉ trên cửa sổ sự kiện. Giá VN giữ nguyên quan sát thực tế. Rolling là quy ước làm mượt, không phải công thức điều hành giá VN.
2. Với mỗi chuỗi, lấy `P0` là quan sát hợp lệ gần nhất **trước** ngày bắt đầu sự kiện (giá đã làm mượt đối với Mỹ). Ngưỡng tuổi mốc: 7 ngày Mỹ, 30 ngày VN; thiếu mốc thì không tính. Số quan sát tối thiểu trong sự kiện: Mỹ 2 phiên, VN 1 lần điều chỉnh (giá VN là giá bậc thang, một lần điều chỉnh đã là một phản ứng thật; `min_quan_sat_cuc_tri`, `min_quan_sat_vn_cuc_tri`).
3. Tính phần trăm thay đổi của mỗi quan sát trong sự kiện so với `P0`:

$$\Delta_t=\left(\frac{P_t}{P_0}-1\right)\times100$$

4. Tính cực trị tăng và giảm riêng, theo cùng hướng. Nếu có dữ liệu nhưng không tăng thì mức tăng bằng 0; tương tự với mức giảm. Nếu không đủ dữ liệu thì để thiếu.

$$U=\max(0,\max_t\Delta_t),\qquad D=\max(0,-\min_t\Delta_t)$$

5. Ghép các cực trị Mỹ và VN theo sự kiện + nhóm nhiên liệu + hướng; tính:

$$R_{tang}=\frac{U_{VN}}{U_{US}},\qquad R_{giam}=\frac{D_{VN}}{D_{US}}$$

Mỹ biến động dưới ngưỡng `min_muc_my_pct` = 2% (kể cả 0) thì không chia, vì mẫu số quá nhỏ làm tỷ số phóng đại (ví dụ Mỹ 0,26% cho tỷ số 6,69). Ngưỡng 2% được chọn sau khi thử 0,5–5%: từ 2% đến 5% kết quả không đổi. Giữ ngày mốc, ngày cực trị và số quan sát. Các cực trị có thể xuất hiện ở những ngày khác nhau; không cần ghép giá theo ngày để tính Q4.

6. Tính cột phụ **chênh lệch điểm %** `gap_pp` = mức VN − mức Mỹ. Cột này không có mẫu số nên có giá trị cả ở dòng không có tỷ số (ví dụ Mỹ không giảm nhưng VN giảm 8,6% → `gap_pp` = +8,6). Tỷ số vẫn là số chính vì `gap_pp` phình to theo độ lớn cú sốc: Nga – Ukraine xăng tăng chênh −40,1 điểm %, Israel – Iran chênh −8,7 điểm %, nhưng tỷ số gần như bằng nhau (0,36 và 0,41).
7. Xác định **hướng chính của Brent** trong từng sự kiện (`xac_dinh_huong_chinh`): dùng cùng cách tính mốc và cực trị cho giá Brent USD; hướng chính là hướng có mức lớn hơn. Dòng b3 cùng hướng chính có `la_huong_chinh = True` và là số trả lời chính của Q4 (10 dòng); dòng còn lại là thông tin phụ.

| `trang_thai` | Ý nghĩa |
|---|---|
| `ok` | Có tỷ số |
| `mau_so_bang_0` | Mỹ không biến động theo hướng đó |
| `mau_so_qua_nho` | Mỹ biến động dưới 2% |
| `khong_du_du_lieu` | Thiếu mốc hoặc thiếu quan sát ở một bên |

Kết quả chạy `tinh_ty_so_bien_dong()` trên bảng sạch hiện tại, 10 dòng hướng chính (cần chạy lại pipeline để khớp `tom_tat.json`):

| Sự kiện | Hướng chính Brent | Sản phẩm | Mỹ | VN | Tỷ số | Chênh (điểm %) |
|---|---|---|---:|---:|---:|---:|
| COVID-19 | Giảm | Xăng | 67,0% | 44,9% | 0,67 | −22,2 |
| COVID-19 | Giảm | Diesel | 59,8% | 40,4% | 0,68 | −19,4 |
| Nga – Ukraine | Tăng | Xăng | 62,7% | 22,6% | 0,36 | −40,1 |
| Nga – Ukraine | Tăng | Diesel | 82,7% | 44,3% | 0,54 | −38,4 |
| Israel – Hamas | Giảm | Xăng | 16,1% | 12,7% | 0,79 | −3,4 |
| Israel – Hamas | Giảm | Diesel | 18,8% | 19,4% | 1,03 | +0,6 |
| Israel – Iran | Tăng | Xăng | 14,7% | 6,0% | 0,41 | −8,7 |
| Israel – Iran | Tăng | Diesel | 14,2% | 8,2% | 0,58 | −6,0 |
| Iran – Hormuz | Tăng | Xăng | 86,4% | 54,3% | 0,63 | −32,2 |
| Iran – Hormuz | Tăng | Diesel | 91,3% | 132,4% | 1,45 | +41,1 |

Trong các cú sốc, giá bán lẻ VN biến động bằng 0,36–1,45 phần giá giao ngay Mỹ, tùy sự kiện và nhiên liệu. Israel – Iran chỉ có 1 lần điều chỉnh giá VN trong cửa sổ 11 ngày nên ghi kèm "ít mẫu". Tỷ số 0,70 nghĩa là mức tăng quan sát của VN bằng 70% mức tăng của Mỹ. Không có nghĩa giá VN bằng 70% giá Mỹ, không phải tỷ trọng chi phí và không phải hệ số truyền dẫn nhân quả. Do dữ liệu VN thưa, cực trị quan sát có thể bỏ sót cực trị thực.

<a name="ket-qua-chinh-04"></a>

### Q5. Giá Việt Nam đi cùng chiều Mỹ và phản ứng với bất ổn thế nào theo tháng

**Đầu vào:** `gia_thanh_pham.csv`, EIA và PVOIL; sử dụng giá VND/lít **chưa làm mượt**. Mỗi dòng PVOIL là giá có hiệu lực từ ngày đó đến lần điều chỉnh sau, nên kéo giá VN ra theo ngày (`resample("D").ffill()`) rồi mới lấy trung bình tháng; như vậy mức giá áp dụng 14 ngày nặng hơn mức giá áp dụng 1 ngày. Giá EIA lấy trung bình các phiên trong tháng. Ghép theo tháng và nhóm nhiên liệu.

Q5 gồm hai phần, cùng dùng bảng % thay đổi theo tháng:

1. **Cùng chiều (b4):** Pearson giữa %VN và %Mỹ trong cùng tháng, và khi Mỹ đi trước 1 tháng (`shift(1)` chuỗi Mỹ).
2. **Mức phản ứng với bất ổn (b6):** Pearson của \|%VN\| với từng chỉ số, đặt cạnh Pearson của \|%Mỹ\| với chính chỉ số đó. GPR và VIX lấy trung bình tháng từ các dòng giá Mỹ (có theo ngày), dùng chung cho hai nước, tính trên cả giai đoạn. Stringency dùng chỉ số của chính nước đó (USA cho Mỹ, VNM cho VN), chỉ 2020–2022. Thêm tỷ lệ trung bình \|%VN\| / \|%Mỹ\| làm mốc lúc bình thường để so với tỷ số Q4, và r khi bỏ 03–04/2020.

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
r_xang_tre_1 = changes["gasoline_us"].shift(1).corr(changes["e5_ron92"])  # Mỹ đi trước 1 tháng

# Phần 2: mức phản ứng của từng nước với một chỉ số (ví dụ GPR trung bình tháng)
r_gpr_vn = changes["e5_ron92"].abs().corr(chi_so_thang["gpr"])
r_gpr_my = changes["gasoline_us"].abs().corr(chi_so_thang["gpr"])
```

| Cặp sản phẩm (ví dụ) | Pearson r | Số cặp tháng hợp lệ |
|---|---:|---:|
| Xăng Mỹ – E5 RON92 VN | 0,78 | 80 |
| Diesel Mỹ – diesel VN | 0,85 | 80 |

Số tính thử phần 2 (chưa phải kết quả chính thức, 98 tháng; Stringency 36 tháng):

| Chỉ số | Xăng Mỹ | Xăng VN | Diesel Mỹ | Diesel VN |
|---|---:|---:|---:|---:|
| Biến động trung bình mỗi tháng | 8,7% | 5,2% | 8,3% | 5,9% |
| r với GPR | 0,16 | 0,22 | 0,35 | 0,44 |
| r với VIX | 0,61 | 0,42 | 0,46 | 0,28 |
| r với Stringency của chính nước đó | 0,15 | 0,05 | −0,11 | 0,14 |

Cách đọc: lúc bình thường giá VN biến động bằng khoảng 0,6–0,7 phần Mỹ; VN nhạy với rủi ro địa chính trị ngang hoặc hơn Mỹ nhưng ít nhạy với bất ổn tài chính hơn; chính sách chống dịch của từng nước gần như không đi kèm biến động giá nước đó.

Dùng phần trăm thay đổi để tập trung vào mức biến động, hạn chế ảnh hưởng xu hướng tăng dài hạn. Tương quan trễ 1 tháng chỉ mô tả mức đi cùng nhau khi lệch một tháng, không phải ước lượng độ trễ truyền dẫn. Không suy luận quan hệ nhân quả.

Không dùng khoảng cách D = \|%VN − %Mỹ\| làm thước đo chính: đã kiểm tra, D đi theo \|%Mỹ\| (r = 0,71 với xăng) gần như không đi theo \|%VN\| (r = 0,11), nên tương quan của D với chỉ số chủ yếu nói về thị trường Mỹ.

<a name="ket-qua-chinh-05"></a>

### Phân tích bổ trợ và kiểm chứng

- Thống kê mô tả mỗi chuỗi theo năm/tháng/sự kiện: `count`, `mean`, `median`, `min`, `max`, `std`. Giữ nhóm nguồn riêng, ghi rõ đơn vị.
- Ngưỡng phân tích: ít nhất 5 lợi suất mỗi sự kiện, 10 lợi suất mỗi tháng, 12 cặp tháng để tính tương quan; Q4 cần ít nhất 2 phiên Mỹ và 1 lần điều chỉnh giá VN trong sự kiện, mức Mỹ ≥ 2% mới tính tỷ số. Chuỗi hằng hoặc thiếu mẫu trả giá trị thiếu và trạng thái phù hợp. Các ngưỡng cấu hình trong YAML.
- **Giới hạn khi diễn giải:**
  - Giá New York Harbor là giá giao ngay bán buôn chưa thuế, giá VN là giá bán lẻ có thuế, phí cố định; vì vậy tỷ số Q4 thiên về dưới 1 ngay cả khi VN chuyển đủ biến động thế giới vào giá.
  - Cửa sổ sự kiện được thiết kế cho Brent và dùng chung cho Q4; không tính độ trễ điều chỉnh giá VN (đỉnh diesel VN năm 2022 trễ đỉnh Mỹ khoảng 1 tháng). Israel – Iran (11 ngày) có ít mẫu ở cả Q1 và Q4. Iran – Hormuz kết thúc tại mốc chốt dữ liệu.
  - Cửa sổ sự kiện được chọn khi đã biết giá biến động, nên tỷ số Q1 lớn hơn 1 một phần do cách chọn; bảng chỉ số theo sự kiện giúp kiểm tra cửa sổ bằng dữ liệu độc lập.
  - OxCGRT chỉ có 2020–2022 (khoảng 36 tháng, gần như một đợt dịch).
  - Năm sự kiện là mẫu nhỏ; mọi kết quả là tương quan mô tả, không khẳng định nhân quả.

<a name="ket-qua-chinh-06"></a>

### Bảng kết quả và biểu đồ

| CSV trong `ket_qua/bang/` | Nội dung |
|---|---|
| `b1_thong_ke_mo_ta.csv` | Thống kê giá |
| `b2_bien_dong_su_kien.csv` | Q1: volatility, số lần, số lợi suất, chỉ số bối cảnh trung bình theo sự kiện |
| `b3_ty_so_bien_dong.csv` | Q4: mốc, cực trị, tỷ số và chênh lệch điểm % từng hướng, hướng chính |
| `b4_tuong_quan_gia.csv` | Q5 phần 1: Pearson cùng tháng, trễ 1 tháng và số cặp tháng |
| `b5_tuong_quan_boi_canh.csv` | Q2–Q3: Pearson với GPR, VIX, OxCGRT, khi bỏ 03–04/2020, số cặp, thời gian |
| `b6_bien_dong_bat_on.csv` | Q5 phần 2: Pearson của \|%VN\| và \|%Mỹ\| với GPR, VIX, Stringency; tỷ lệ biến động VN/Mỹ |
| `a1_cac_buoc_lam_sach.csv` | Audit số dòng và khuyết tật |

| PNG trong `ket_qua/hinh/` | Loại biểu đồ | Phục vụ |
|---|---|---|
| `h1_dien_bien_gia.png` | Line chart, chia vùng dầu thô/thành phẩm, VND/lít | Tổng quan |
| `h2_bien_dong_brent.png` | Bar chart | Q1 |
| `h3_tuong_quan_boi_canh.png` | Bar chart GPR, VIX, OxCGRT, ghi số cặp tháng | Q2, Q3 |
| `h4_muc_tang_giam.png` | Grouped bar chart 2 × 2 (tăng/giảm × xăng/diesel), ★ hướng chính, ghi tỷ số hoặc chênh lệch | Q4 |
| `h5_tuong_quan_gia.png` | Heatmap từ b6: dòng là chỉ số, cột là xăng Mỹ, xăng VN, diesel Mỹ, diesel VN | Q5 |

Xuất PNG ≥150 dpi, đủ tiêu đề, nhãn trục, đơn vị, chú giải. Không dùng hai trục tung khác đơn vị trên cùng biểu đồ, không `plt.show()` trong pipeline. Không biểu diễn số thiếu thành 0.

`ket_qua/tom_tat.json` phải có đúng 13 khóa ngoài: `nhom`, `thanh_vien`, `cau_hoi`, `nguon_du_lieu`, `so_dong_tho`, `so_dong_sach`, `thong_ke_lam_sach`, `ket_qua`, `hinh`, `bang`, `seed`, `phien_ban_python`, `thoi_gian_chay_giay`. `ket_qua` có ít nhất 3 giá trị vô hướng trả lời câu hỏi, dự kiến khoảng 12–15 chỉ tiêu chính (tỷ số Brent theo 5 sự kiện; tỷ số xăng/diesel theo các sự kiện, chỉ lấy 10 dòng `la_huong_chinh = True` của b3; tương quan giá cùng tháng, trễ 1 tháng; tương quan với GPR, VIX, OxCGRT). Dùng chuỗi trạng thái cho chỉ tiêu tóm tắt không xác định theo mục 5.4; CSV giữ NA, không xuất NaN/Infinity vào JSON. Bảng CSV lưu đầy đủ cả hai hướng biến động. README, báo cáo và slide cuối kỳ dùng cùng kết quả chạy thật.

<a name="ket-qua-chinh-06-01"></a>

#### Hợp đồng bảng kết quả cho nhóm phân tích và vẽ biểu đồ

| Bảng | Grain / khóa | Cột kết quả tối thiểu đề xuất |
|---|---|---|
| `b1` | Cột nhóm được chọn | `count, mean, median, min, max, std` trên giá VND/lít |
| `b2` | `su_kien` (Brent) | `so_loi_suat, volatility_pct, so_lan, gpr_tb, vix_tb, stringency_tb, trang_thai` |
| `b3` | `su_kien, nhom_nhien_lieu, huong` | `ngay_moc_my, ngay_moc_vn, gia_moc_my, gia_moc_vn, ngay_cuc_tri_my, ngay_cuc_tri_vn, muc_my_pct, muc_vn_pct, so_quan_sat_my, so_quan_sat_vn, ty_so, gap_pp, trang_thai, la_huong_chinh` |
| `b4` | Cặp chuỗi | `chuoi_my, chuoi_vn, pearson_r, pearson_tre_1_thang, so_cap_thang, trang_thai` |
| `b5` | Chỉ số bối cảnh | `chi_so, pearson_r, pearson_bo_covid, so_cap_thang, thang_dau, thang_cuoi, trang_thai` |
| `b6` | `chi_so, nhom_nhien_lieu, thi_truong` | `pearson_r, pearson_bo_covid, bien_dong_tb_pct, so_cap_thang, thang_dau, thang_cuoi, trang_thai` |

Các tên cột là đề xuất triển khai để người viết phân tích và người vẽ thống nhất. `trang_thai` có thể là `ok`, `khong_du_du_lieu`, `mau_so_bang_0`, `mau_so_qua_nho`, `chuoi_hang`, `vung_khong_tuong_duong`. Q4: nếu có quan sát nhưng không có chiều tăng/giảm thì độ lớn là 0 và ngày cực trị chiều đó để thiếu; nếu không có dữ liệu hoặc mốc giá thì độ lớn cũng thiếu. Q5 và Q2–Q3 dùng số cặp hợp lệ riêng cho từng hệ số, không dùng số tháng toàn bảng làm mẫu số. Thống kê độ phủ VN phải nêu rõ mẫu số (ngày quan sát hoặc kỳ dự kiến đã xác minh), không tính theo số ngày lịch nếu dataset chỉ có kỳ điều chỉnh.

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
    url: https://www.pvoil.com.vn/bang-gia-xang-dau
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
    mapping_thi_truong:
      USA: my
      VNM: viet_nam
  vix:
    tep: external/vix.csv
phan_loai:
  brent: {loai_san_pham: dau_tho, nhom_nhien_lieu: dau_tho, thi_truong: quoc_te}
  gasoline_us: {loai_san_pham: thanh_pham, nhom_nhien_lieu: xang, thi_truong: my}
  diesel_us: {loai_san_pham: thanh_pham, nhom_nhien_lieu: diesel, thi_truong: my}
  e5_ron92: {loai_san_pham: thanh_pham, nhom_nhien_lieu: xang, thi_truong: viet_nam}
  diesel_vn: {loai_san_pham: thanh_pham, nhom_nhien_lieu: diesel, thi_truong: viet_nam}
thoi_gian:
  bat_dau: "2018-08-22"
  ket_thuc: "2026-12-10"
su_kien:
  covid_2020: {bat_dau: "2020-01-30", ket_thuc: "2020-06-30"}
  nga_ukraine_2022: {bat_dau: "2022-02-24", ket_thuc: "2022-08-31"}
  israel_hamas_2023: {bat_dau: "2023-10-07", ket_thuc: "2023-12-31"}
  israel_iran_2025: {bat_dau: "2025-06-13", ket_thuc: "2025-06-24"}
  iran_hormuz_2026: {bat_dau: "2026-02-28", ket_thuc: "2026-12-10"}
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

Đây là một khung YAML có tên khóa thống nhất, chưa đủ mapping định dạng ngày/số, đơn vị gốc, cột bắt buộc, tên sheet GPR, quy tắc NA, tên file đầu ra chi tiết và thông tin nhóm. Bổ sung những phần đó sau khi khảo sát file thật; không tự suy diễn định dạng chưa thấy. Cấu hình nguồn dùng đường dẫn tương đối dưới thư mục dữ liệu, cấu hình output dùng đường dẫn tương đối từ gốc repo. `nap_du_lieu(duong_dan)` lấy thư mục dữ liệu được truyền để ghép các đường dẫn nguồn.

<a name="moi-truong-02"></a>

### 2. Kế hoạch kiểm thử

Tối thiểu 12 test (hai test cho mỗi hàm public: thường và ca biên), mục tiêu 18–24 test; fixture dưới 100 KB trong `tests/du_lieu_mau/`, không phụ thuộc mạng hay thư mục data thật.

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

#### Danh sách 34 test

| Tệp test | Hàm test | Điều cần kiểm |
|---|---|---|
| `test_nap.py` | `test_nap_du_lieu_hop_le` | Đọc 6 fixture, đúng schema raw, giữ nguồn |
| | `test_nap_du_lieu_thieu_tep` | `DoAnError`, thông báo tên tệp |
| | `test_nap_du_lieu_thieu_cot` | `ThieuCotError` |
| `test_lam_sach.py` | `test_lam_sach_hop_le` | Giá quy đổi, mapping, sự kiện đúng; OxCGRT đúng theo từng thị trường |
| | `test_lam_sach_bang_rong` | `pytest.raises(DuLieuKhongHopLeError)` |
| | `test_lam_sach_thieu_cot` | `pytest.raises(ThieuCotError)` |
| | `test_lam_sach_cot_toan_thieu` | `pytest.raises(DuLieuKhongHopLeError)` ở cột bắt buộc |
| | `test_lam_sach_khong_sua_input` | So sánh input với bản sao deep |
| | `test_lam_sach_tai_lap` | Hai kết quả bằng nhau |
| | `test_lam_sach_merge_khong_nhan_dong` | Join N:1 giữ số dòng và gán đúng OxCGRT theo ngày + thị trường |
| | `test_thong_ke_lam_sach_tinh_tay` | Đúng 4 số đếm, so với đáp số tính tay |
| | `test_thong_ke_lam_sach_khong_co_loi` | Đếm đúng số ô tỷ giá dạng chữ và số ô đổi mã chuẩn của fixture |
| | `test_lam_sach_khong_dung_ty_gia_tuong_lai` | Backward, không dùng tỷ giá tương lai |
| | `test_lam_sach_vix_thieu_giu_nan` | VIX thiếu giữ NaN, không mất dòng giá |
| | `test_lam_sach_oxcgrt_thieu_thi_truong` | Có USA nhưng thiếu VNM: giữ NaN cho VN, Mỹ và Brent vẫn đúng; không mất dòng giá |
| `test_phan_tich.py` | `test_tach_bang_gia` | Dầu thô/thành phẩm, VN/thế giới tách đúng; giữ dữ liệu đệm; thiếu cột, trùng khóa báo lỗi |
| | `test_tinh_phan_tram` | Mốc 100: 110 → +10%, 80 → −20%; mốc 0, âm, NaN báo lỗi |
| | `test_tinh_cuc_tri_tinh_tay` | Mốc 100, giá 110/80/100 → tăng 10%, giảm 20%; VN 1 lần điều chỉnh vẫn tính; không sửa input |
| | `test_tinh_ty_so_bien_dong_mau_so_bang_0` | Mỹ = 0 thì không chia, `mau_so_bang_0`, không có vô cực |
| | `test_tinh_ty_so_bien_dong_mau_so_qua_nho` | Mỹ 0,5% (< 2%) thì không chia, `mau_so_qua_nho` |
| | `test_tinh_ty_so_bien_dong_gap_va_huong_chinh` | `gap_pp` tính tay đúng; chỉ dòng cùng hướng chính của Brent có `la_huong_chinh` |
| | `test_tinh_do_bien_dong_tinh_tay` | Log return; `std(ddof=1)` × căn(252) × 100; 1 lợi suất → NaN |
| | `test_bien_dong_theo_su_kien_ty_so` | Lợi suất gấp đôi đối chứng → tỷ số 2; `gpr_tb` đúng; sự kiện không dữ liệu không có tỷ số |
| | `test_tuong_quan_boi_canh_bo_covid` | Pearson GPR, VIX, OxCGRT; hệ số khi bỏ 03–04/2020; dưới 12 cặp → NaN |
| | `test_tong_hop` | Count, mean, median, min, max đúng theo nhóm; thiếu cột nhóm → `ThieuCotError` |
| | `test_gia_trung_binh_thang_theo_ngay_hieu_luc` | Giá VN trung bình theo số ngày hiệu lực; giá Mỹ trung bình các phiên |
| | `test_thay_doi_gia_theo_thang_bi_khuyet` | Không nối % qua tháng thiếu |
| | `test_tuong_quan_gia` | Pearson cùng tháng và trễ 1 tháng; thiếu diesel → `khong_du_du_lieu` |
| | `test_tuong_quan_bat_on` | Pearson \|%\| với GPR, VIX; Stringency thiếu tháng → `khong_du_du_lieu` |
| | `test_tra_loi_cau_hoi` | Chỉ số, chuỗi hoặc None; không vô cực; hàm công khai cho cùng kết quả |
| `test_bieu_do.py` | `test_ve_ty_so_bien_dong_tao_png` | H4: đúng một PNG, đúng tên tệp YAML, trong thư mục được truyền |
| | `test_ve_ty_so_bien_dong_bang_rong` | H4: b3 rỗng hoặc thiếu cột báo lỗi, không tạo hình |
| | `test_ve_tuong_quan_gia_tao_png` | H5: đúng một PNG, đúng tên tệp YAML |
| | `test_ve_bieu_do_du_lieu_rong` | Bảng rỗng → `DuLieuKhongHopLeError`, không sinh hình |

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

Tách fixture nhỏ cho từng source để `nap_du_lieu()` đọc được cả JSON/CSV/XLS; mỗi tệp dưới 100 KB. Test dùng cấu hình riêng, có thể hạ ngưỡng tối thiểu quan sát và thu hẹp cửa sổ để tính tay, không sửa ngưỡng của nghiên cứu thật. Dùng `tmp_path` cho output và `pytest.raises` cho lỗi. Danh sách trên là kế hoạch nghiệm thu; các test làm sạch hiện có được cập nhật theo khóa ghép mới, test thiếu thị trường cần bổ sung và chạy xác nhận. Có thể thêm test marker EIA, ngày đệm, chuỗi hằng, thiếu OxCGRT sau phạm vi, phân trang và đọc/ghi CSV không đổi kiểu khi cần.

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
