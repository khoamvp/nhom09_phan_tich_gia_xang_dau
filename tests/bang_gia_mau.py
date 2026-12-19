"""Dữ liệu giả dùng chung cho test_phan_tich.py và test_bieu_do.py.

Bảng tháng 15 tháng (01/2021 - 03/2022), đủ 5 chuỗi giá, giá trị chọn sẵn để tính tay:
- Mỹ (gasoline_us, diesel_us): một dòng ngày đầu tháng và một dòng ngày cuối tháng, cùng giá
  -> giá trung bình tháng đúng bằng giá trong danh sách.
- Việt Nam (e5_ron92, diesel_vn): điều chỉnh ngày đầu tháng, giữ nguyên cả tháng.
- Brent: một dòng giữa tháng.
- GPR, VIX: một giá trị mỗi tháng. Stringency: chỉ dòng Mỹ của 6 tháng đầu (không đủ mẫu).
- gpr_thang, vix_thang, stringency_thang: trung bình tháng do bước ghép tính sẵn, mọi dòng
  cùng tháng mang cùng giá trị; stringency_thang chỉ có 6 tháng đầu.
"""

from __future__ import annotations

import pandas as pd

GIA_XANG_MY = [100.0, 110.0, 99.0, 108.0, 120.0, 114.0, 125.0, 130.0,
               117.0, 121.0, 133.0, 128.0, 140.0, 150.0, 147.0]
GIA_XANG_VN = [20000.0, 21000.0, 20500.0, 21200.0, 22300.0, 22000.0, 22800.0, 23500.0,
               22600.0, 23000.0, 24100.0, 23700.0, 24600.0, 25500.0, 25200.0]
GIA_DIESEL_MY = [90.0, 95.0, 93.0, 99.0, 104.0, 101.0, 108.0, 112.0,
                 107.0, 110.0, 118.0, 115.0, 124.0, 131.0, 129.0]
GIA_DIESEL_VN = [17000.0, 17400.0, 17300.0, 17900.0, 18600.0, 18400.0, 19000.0, 19500.0,
                 19100.0, 19300.0, 20200.0, 19900.0, 20800.0, 21500.0, 21300.0]
GPR_THANG = [100.0, 140.0, 120.0, 110.0, 180.0, 130.0, 150.0, 90.0,
             160.0, 120.0, 200.0, 110.0, 170.0, 210.0, 130.0]
VIX_THANG = [18.0, 25.0, 22.0, 17.0, 30.0, 20.0, 24.0, 15.0,
             28.0, 19.0, 33.0, 16.0, 27.0, 35.0, 21.0]


def tao_dong(cau_hinh, ngay, ma_chuoi: str, gia: float) -> dict[str, object]:
    """Tạo một dòng bảng sạch đủ cột schema.sach; phân loại và sự kiện lấy theo YAML."""
    ngay = pd.Timestamp(ngay)
    phan_loai = cau_hinh["phan_loai"][ma_chuoi]
    la_vn = phan_loai["thi_truong"] == "viet_nam"

    # Sự kiện: tên sự kiện chứa ngày này, không thuộc sự kiện nào thì để None (đối chứng)
    su_kien = None
    for ten, moc in cau_hinh["su_kien"].items():
        if pd.Timestamp(moc["bat_dau"]) <= ngay <= pd.Timestamp(moc["ket_thuc"]):
            su_kien = ten

    dong = {cot: None for cot in cau_hinh["schema"]["sach"]}
    dong.update({
        "ngay": ngay,
        "ma_chuoi": ma_chuoi,
        "nguon": "pvoil" if la_vn else "eia",
        "khu_vuc": "viet_nam" if la_vn else "new_york_harbor",
        "loai_san_pham": phan_loai["loai_san_pham"],
        "nhom_nhien_lieu": phan_loai["nhom_nhien_lieu"],
        "thi_truong": phan_loai["thi_truong"],
        "gia_goc": float(gia),
        "gia_vnd_lit": float(gia),
        "su_kien": su_kien,
        "nam": ngay.year,
        "thang": ngay.month,
    })
    return dong


def tao_bang_thang(cau_hinh) -> pd.DataFrame:
    """Tạo bảng sạch 15 tháng.

    Tham số:
        cau_hinh: Đối tượng CauHinh.

    Trả về:
        DataFrame theo schema.sach.
    """
    cac_dong = []
    for i in range(15):
        dau_thang = pd.Timestamp("2021-01-01") + pd.DateOffset(months=i)
        cuoi_thang = dau_thang + pd.offsets.MonthEnd(0)
        giua_thang = dau_thang + pd.Timedelta(days=14)

        # Giá Mỹ: hai dòng cùng giá ở đầu và cuối tháng
        for ma_chuoi, gia in [("gasoline_us", GIA_XANG_MY[i]), ("diesel_us", GIA_DIESEL_MY[i])]:
            for ngay in [dau_thang, cuoi_thang]:
                dong = tao_dong(cau_hinh, ngay, ma_chuoi, gia)
                dong["gpr"] = GPR_THANG[i]
                dong["vix"] = VIX_THANG[i]
                if i < 6:
                    dong["stringency"] = 50.0 + i
                cac_dong.append(dong)

        # Giá VN: điều chỉnh ngày đầu tháng
        for ma_chuoi, gia in [("e5_ron92", GIA_XANG_VN[i]), ("diesel_vn", GIA_DIESEL_VN[i])]:
            dong = tao_dong(cau_hinh, dau_thang, ma_chuoi, gia)
            dong["gpr"] = GPR_THANG[i]
            dong["vix"] = VIX_THANG[i]
            cac_dong.append(dong)

        cac_dong.append(tao_dong(cau_hinh, giua_thang, "brent", 70.0 + i))

    # Tháng cuối: thêm giá VN ngày cuối tháng (giữ nguyên giá) để tháng 03/2022 là tháng trọn
    for ma_chuoi, gia in [("e5_ron92", GIA_XANG_VN[-1]), ("diesel_vn", GIA_DIESEL_VN[-1])]:
        cac_dong.append(tao_dong(cau_hinh, "2022-03-31", ma_chuoi, gia))

    df = pd.DataFrame(cac_dong)

    # Cột trung bình tháng: thứ tự tháng i = 0..14 tính từ 01/2021
    thu_tu_thang = (df["ngay"].dt.year - 2021) * 12 + df["ngay"].dt.month - 1
    df["gpr_thang"] = thu_tu_thang.map(lambda i: GPR_THANG[i])
    df["vix_thang"] = thu_tu_thang.map(lambda i: VIX_THANG[i])
    df["stringency_thang"] = thu_tu_thang.map(lambda i: 50.0 + i if i < 6 else float("nan"))
    return df


def phan_tram_thay_doi(gia: list[float]) -> pd.Series:
    """% thay đổi so với tháng trước, tính tay: (giá tháng này / giá tháng trước - 1) x 100."""
    return pd.Series(gia).pct_change() * 100
