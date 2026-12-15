"""Kiểm thử cho mô-đun phan_tich (BangGia và PhanTichGia)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

THU_MUC_GOC = Path(__file__).resolve().parent.parent
if str(THU_MUC_GOC / "src") not in sys.path:
    sys.path.insert(0, str(THU_MUC_GOC / "src"))

from gia_xang_dau.cau_hinh import CauHinh  # noqa: E402
from gia_xang_dau.lop_co_so import DuLieuKhongHopLeError, ThieuCotError  # noqa: E402
from gia_xang_dau.phan_tich import BangGia, PhanTichGia  # noqa: E402


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_tong_hop_hop_le() -> None:
    """Kiểm thử: Nhóm fixture theo cột hợp lệ; đối chiếu count, mean, min, max tính tay."""
    pass


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_tong_hop_thieu_cot() -> None:
    """Kiểm thử: Truyền cột nhóm không tồn tại; dùng pytest.raises(ThieuCotError)."""
    pass

@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")

def test_tra_loi_cau_hoi_hop_le(phan_tich_khoa):
    """Kiểm thử: Fixture đủ quan sát theo cấu hình test; so sánh các chỉ tiêu với đáp số độc lập."""


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_tra_loi_cau_hoi_mau_so_bang_0() -> None:
    """Kiểm thử: Tạo trường hợp cực trị Mỹ bằng 0; không được trả Infinity hoặc chia cho 0."""
    pass


# =====================================================================================
# 3. KHOA: Q1-Q3
# =====================================================================================

import math

CAU_HINH = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")


def tao_dong_gia(ngay, gia):
    """Tạo một dòng Brent đủ schema và gán sự kiện theo ngày."""
    ngay = pd.Timestamp(ngay)
    su_kien = next((
        ten for ten, moc in CAU_HINH["su_kien"].items()
        if pd.Timestamp(moc["bat_dau"]) <= ngay <= pd.Timestamp(moc["ket_thuc"])
    ), None)

    dong = {cot: None for cot in CAU_HINH["schema"]["sach"]}
    dong.update({
        "ngay": ngay, "ma_chuoi": "brent", "nguon": "eia", "khu_vuc": "europe",
        "loai_san_pham": "dau_tho", "nhom_nhien_lieu": "dau_tho",
        "thi_truong": "quoc_te", "gia_goc": float(gia), "don_vi": "usd_thung",
        "su_kien": su_kien, "nam": ngay.year, "thang": str(ngay.to_period("M"))
    })
    return dong


def test_tinh_do_bien_dong_tinh_tay() -> None:
    """Log Return và Volatility quy năm khớp kết quả tính tay."""
    phan_tich = PhanTichGia(None, CAU_HINH)
    df = pd.DataFrame({
        "ngay": pd.to_datetime(["2022-01-03", "2022-01-04", "2022-01-05"]),
        "gia_goc": [100.0, 110.0, 99.0]
    })
    loi_suat = phan_tich.tinh_loi_suat_log(df)["log_return"]
    assert pd.isna(loi_suat.iloc[0])
    assert loi_suat.iloc[1] == pytest.approx(math.log(1.1))
    assert loi_suat.iloc[2] == pytest.approx(math.log(0.9))

    # Giá lỗi không được nối với phiên hợp lệ kế tiếp.
    df_loi = pd.DataFrame({
        "ngay": pd.date_range("2022-01-03", periods=4),
        "gia_goc": [100.0, 110.0, 0.0, 121.0]
    })
    loi_suat_loi = phan_tich.tinh_loi_suat_log(df_loi)["log_return"]
    assert pd.isna(loi_suat_loi.iloc[2]) and pd.isna(loi_suat_loi.iloc[3])

    # Phương sai mẫu = 0,00025; Volatility = std mẫu × căn số phiên năm × 100.
    mau = pd.Series([0.01, -0.01, 0.02, 0.0, -0.02])
    ky_vong = math.sqrt(0.00025) * math.sqrt(CAU_HINH["phan_tich"]["so_phien_nam"]) * 100
    assert phan_tich.tinh_do_bien_dong(mau) == pytest.approx(ky_vong)
    assert math.isnan(phan_tich.tinh_do_bien_dong(pd.Series([0.01])))


def test_bien_dong_theo_su_kien_ty_so() -> None:
    """COVID có lợi suất gấp đôi đối chứng; kiểm tra tỷ số và GPR trung bình."""
    a, gia, ngay = 0.01, 100.0, pd.Timestamp("2019-03-04")
    cac_dong = []

    # Nhóm đối chứng: 6 lợi suất luân phiên +a, -a.
    dong = tao_dong_gia(ngay, gia)
    dong["gpr"] = 100.0
    cac_dong.append(dong)
    for r in [a, -a, a, -a, a, -a]:
        ngay += pd.Timedelta(days=1)
        gia *= math.exp(r)
        dong = tao_dong_gia(ngay, gia)
        dong["gpr"] = 100.0
        cac_dong.append(dong)

    # COVID: 6 lợi suất luân phiên +2a, -2a.
    ngay = pd.Timestamp("2020-02-02")
    for r in [2*a, -2*a, 2*a, -2*a, 2*a, -2*a]:
        ngay += pd.Timedelta(days=1)
        gia *= math.exp(r)
        dong = tao_dong_gia(ngay, gia)
        dong["gpr"] = 300.0
        cac_dong.append(dong)

    bang_gia = BangGia(pd.DataFrame(cac_dong), CAU_HINH)
    b2 = PhanTichGia(bang_gia, CAU_HINH).bien_dong_theo_su_kien()
    ma_doi_chung = CAU_HINH["phan_tich"]["ma_doi_chung"]
    doi_chung = b2[b2["su_kien"] == ma_doi_chung].iloc[0]
    covid = b2[b2["su_kien"] == "covid_2020"].iloc[0]

    vol_doi_chung = (
        math.sqrt(6 * a**2 / 5)
        * math.sqrt(CAU_HINH["phan_tich"]["so_phien_nam"])
        * 100
    )
    assert doi_chung["volatility_pct"] == pytest.approx(vol_doi_chung)
    assert covid["volatility_pct"] == pytest.approx(2 * vol_doi_chung)
    assert covid["so_loi_suat"] == 6 and covid["so_lan"] == pytest.approx(2.0)
    assert covid["gpr_tb"] == pytest.approx(300.0)
    assert doi_chung["gpr_tb"] == pytest.approx(100.0)

    # Sự kiện không có dữ liệu vẫn phải có dòng và không có tỷ số.
    israel_iran = b2[b2["su_kien"] == "israel_iran_2025"].iloc[0]
    assert israel_iran["so_loi_suat"] == 0
    assert pd.isna(israel_iran["so_lan"])
    assert israel_iran["trang_thai"] != "ok"


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_tuong_quan_gia_thang_bi_khuyet() -> None:
    """Kiểm thử: Bỏ một tháng giữa chuỗi; kiểm tra không tính phần trăm nối qua tháng thiếu."""
    pass


# Bảng tháng giả Q2-Q3: 24 tháng; OxCGRT chỉ có dữ liệu trong năm 2020.
# Dùng PeriodIndex và tên cột giống đầu ra do_bien_dong_theo_thang().
BANG_THANG_Q2 = pd.DataFrame(
    {
        "volatility_brent": [
            20, 22, 18, 25, 19, 23, 21, 24, 20, 26, 22, 25,
            18, 25, 90, 120, 40, 30, 26, 24, 22, 21, 23, 25
        ],
        "gpr_tb": [
            100, 120, 110, 105, 115, 130, 125, 118, 140, 135, 128, 150,
            110, 105, 90, 85, 115, 130, 125, 118, 140, 135, 128, 150
        ],
        "vix_tb": [
            14, 15, 16, 20, 18, 22, 21, 19, 23, 25, 22, 24,
            16, 20, 60, 45, 30, 28, 25, 24, 27, 30, 22, 21
        ],
        "stringency_tb": [np.nan] * 12 + [10, 20, 70, 80, 70, 60, 55, 60, 65, 70, 72, 75]
    },
    index=pd.period_range("2019-01", "2020-12", freq="M")
)


class PhanTichThangMau(PhanTichGia):
    """Dùng bảng tháng dựng sẵn để kiểm thử riêng phép tính Pearson."""

    def do_bien_dong_theo_thang(self) -> pd.DataFrame:
        return BANG_THANG_Q2.copy()


def test_tuong_quan_boi_canh_bo_covid() -> None:
    """Pearson khớp pandas; kiểm tra bỏ 02–06/2020 và ngưỡng mẫu OxCGRT."""
    b5 = PhanTichThangMau(None, CAU_HINH).tuong_quan_boi_canh()
    bang = BANG_THANG_Q2
    bang_bo_covid = bang.drop(pd.period_range("2020-02", "2020-06", freq="M"), errors="ignore")

    # GPR và VIX có 24 cặp toàn kỳ, còn 19 cặp sau khi bỏ 5 tháng COVID.
    for chi_so, cot in [("gpr", "gpr_tb"), ("vix", "vix_tb")]:
        dong = b5[b5["chi_so"] == chi_so].iloc[0]
        assert dong["so_cap_thang"] == 24
        assert dong["so_cap_thang_bo_covid"] == 19
        assert dong["pearson_r"] == pytest.approx(bang["volatility_brent"].corr(bang[cot]))
        assert dong["pearson_bo_covid"] == pytest.approx(
            bang_bo_covid["volatility_brent"].corr(bang_bo_covid[cot])
        )

    # OxCGRT chỉ có 12 tháng; sau khi bỏ COVID còn 7 cặp, dưới ngưỡng 12.
    stringency = b5[b5["chi_so"] == "stringency"].iloc[0]
    assert stringency["so_cap_thang"] == 12
    assert stringency["so_cap_thang_bo_covid"] == 7
    assert stringency["pearson_r"] == pytest.approx(
        bang["volatility_brent"].corr(bang["stringency_tb"])
    )
    assert pd.isna(stringency["pearson_bo_covid"])
    assert stringency["trang_thai_bo_covid"] == "khong_du_du_lieu"


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_gia_trung_binh_thang_theo_ngay_hieu_luc() -> None:
    """Kiểm thử: VN giá 20.000 từ ngày 1, đổi 30.000 từ ngày 31 của tháng 31 ngày; trung bình
    tháng = (20.000 x 30 + 30.000 x 1) / 31, không phải (20.000 + 30.000) / 2."""
    pass


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_tuong_quan_bat_on_tinh_tay() -> None:
    """Kiểm thử: Bảng tháng nhỏ; Pearson của |%VN| và |%Mỹ| với GPR, VIX khớp số tính tay;
    bien_dong_tb_pct đúng trung bình |%|."""
    pass


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_tuong_quan_bat_on_thieu_stringency() -> None:
    """Kiểm thử: Stringency chỉ có một phần tháng; chỉ dùng tháng có dữ liệu, không điền 0;
    VN dùng chỉ số VNM, Mỹ dùng USA; thiếu cặp dưới ngưỡng thì trang_thai khong_du_du_lieu."""
    pass


def test_tach_bang_gia() -> None:
    """Kiểm thử: Kiểm tra hai bảng con không giao nhau, tổng dòng bằng bảng chung, giữ schema."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    df_sach = pd.DataFrame(
        [
            {
                "ngay": "2018-08-15",
                "ma_chuoi": "brent",
                "nguon": "eia",
                "khu_vuc": "europe",
                "loai_san_pham": "dau_tho",
                "nhom_nhien_lieu": "dau_tho",
                "thi_truong": "quoc_te",
                "gia_goc": 70.0,
                "don_vi": "usd_thung",
                "ngay_ty_gia": "2018-06-30",
                "ty_gia": 22900.0,
                "gia_vnd_lit": 10082.57,
                "gpr": 100.0,
                "stringency": None,
                "so_quoc_gia": None,
                "vix": None,
                "su_kien": "ngoai_pham_vi",
                "nam": 2018,
                "thang": "2018-08",
            },
            {
                "ngay": "2022-02-24",
                "ma_chuoi": "brent",
                "nguon": "eia",
                "khu_vuc": "europe",
                "loai_san_pham": "dau_tho",
                "nhom_nhien_lieu": "dau_tho",
                "thi_truong": "quoc_te",
                "gia_goc": 100.0,
                "don_vi": "usd_thung",
                "ngay_ty_gia": "2021-12-31",
                "ty_gia": 23000.0,
                "gia_vnd_lit": 14466.56,
                "gpr": 350.0,
                "stringency": 42.0,
                "so_quoc_gia": 150,
                "vix": 30.32,
                "su_kien": "nga_ukraine_2022",
                "nam": 2022,
                "thang": "2022-02",
            },
            {
                "ngay": "2022-02-24",
                "ma_chuoi": "gasoline_us",
                "nguon": "eia",
                "khu_vuc": "new_york_harbor",
                "loai_san_pham": "thanh_pham",
                "nhom_nhien_lieu": "xang",
                "thi_truong": "my",
                "gia_goc": 2.8,
                "don_vi": "usd_gallon",
                "ngay_ty_gia": "2021-12-31",
                "ty_gia": 23000.0,
                "gia_vnd_lit": 17012.68,
                "gpr": 350.0,
                "stringency": 42.0,
                "so_quoc_gia": 150,
                "vix": 30.32,
                "su_kien": "nga_ukraine_2022",
                "nam": 2022,
                "thang": "2022-02",
            },
            {
                "ngay": "2022-03-01",
                "ma_chuoi": "e5_ron92",
                "nguon": "pvoil",
                "khu_vuc": "khong_ro",
                "loai_san_pham": "thanh_pham",
                "nhom_nhien_lieu": "xang",
                "thi_truong": "viet_nam",
                "gia_goc": 25000.0,
                "don_vi": "vnd_lit",
                "ngay_ty_gia": "2021-12-31",
                "ty_gia": 23000.0,
                "gia_vnd_lit": 25000.0,
                "gpr": 410.0,
                "stringency": 43.0,
                "so_quoc_gia": 150,
                "vix": 33.32,
                "su_kien": "nga_ukraine_2022",
                "nam": 2022,
                "thang": "2022-03",
            },
        ]
    )

    bang_gia = BangGia(df_sach, cau_hinh)
    dau_tho = bang_gia.lay_gia_dau_tho()
    thanh_pham = bang_gia.lay_gia_thanh_pham()
    vn = bang_gia.lay_gia_viet_nam()
    the_gioi = bang_gia.lay_gia_the_gioi()

    # 1. Hai bảng con không giao nhau về khóa, hợp lại đúng bảng chung và giữ nguyên schema
    cot_khoa = list(cau_hinh["schema"]["khoa_gia"])
    khoa_dau_tho = set(dau_tho[cot_khoa].itertuples(index=False, name=None))
    khoa_thanh_pham = set(thanh_pham[cot_khoa].itertuples(index=False, name=None))
    assert khoa_dau_tho.isdisjoint(khoa_thanh_pham)
    assert len(dau_tho) + len(thanh_pham) == len(bang_gia)
    assert list(dau_tho.columns) == list(bang_gia.lay_tat_ca().columns)
    assert list(thanh_pham.columns) == list(bang_gia.lay_tat_ca().columns)

    # 2. Phân hoạch thị trường Việt Nam / Thế giới
    assert len(vn) == 1
    assert len(the_gioi) == 3
    assert len(vn) + len(the_gioi) == len(bang_gia)

    # 3. Giữ dữ liệu đệm (2018-08-15), chỉ lọc khi gọi lay_trong_pham_vi()
    assert len(dau_tho) == 2
    dau_tho_trong_pham_vi = bang_gia.lay_trong_pham_vi(dau_tho)
    assert len(dau_tho_trong_pham_vi) == 1
    assert dau_tho_trong_pham_vi.loc[0, "ngay"] == pd.Timestamp("2022-02-24")

    # 4. Ca biên: thiếu cột -> ThieuCotError, trùng khóa -> DuLieuKhongHopLeError
    with pytest.raises(ThieuCotError):
        BangGia(df_sach.drop(columns=["gia_goc"]), cau_hinh)

    with pytest.raises(DuLieuKhongHopLeError):
        BangGia(pd.concat([df_sach, df_sach.iloc[[0]]], ignore_index=True), cau_hinh)

# =====================================================================================
# KIỂM THỬ Q4: TỶ SỐ BIẾN ĐỘNG GIÁ VIỆT NAM SO VỚI MỸ
# =====================================================================================

# Hàm phụ: tạo dữ liệu giả cho các test Q4 bên dưới
def _su_kien_dau_tien(cau_hinh: CauHinh) -> tuple[str, pd.Timestamp, pd.Timestamp]:
    """Lấy tên, ngày bắt đầu, ngày kết thúc của sự kiện đầu tiên trong YAML."""
    ten, khoang = next(iter(cau_hinh["su_kien"].items()))
    return ten, pd.Timestamp(khoang["bat_dau"]), pd.Timestamp(khoang["ket_thuc"])


def _dong_gia(cau_hinh: CauHinh, ngay: pd.Timestamp, ma_chuoi: str, nguon: str,
              thi_truong: str, gia: float) -> dict[str, object]:
    """Tạo một dòng giá xăng đủ các cột của schema.sach (cột không dùng để trống)."""
    dong = {cot: None for cot in cau_hinh["schema"]["sach"]}
    dong.update({
        "ngay": ngay, "ma_chuoi": ma_chuoi, "nguon": nguon, "khu_vuc": "khong_ro",
        "loai_san_pham": "thanh_pham", "nhom_nhien_lieu": "xang",
        "thi_truong": thi_truong, "gia_goc": gia, "gia_vnd_lit": gia,
    })
    return dong

# Test phần trăm so với giá mốc
def test_tinh_phan_tram_moc_khong_hop_le() -> None:
    """Kiểm thử: Mốc 100 cho đúng % tính tay; mốc 0, âm, NaN phải báo lỗi."""
    gia = pd.Series([100.0, 110.0, 80.0])

    # Trường hợp thường: (110/100 - 1) x 100 = 10; (80/100 - 1) x 100 = -20
    assert PhanTichGia.tinh_phan_tram(gia, 100.0).tolist() == pytest.approx([0.0, 10.0, -20.0])

    # Ca biên: mốc không hợp lệ thì không được chia, phải báo DuLieuKhongHopLeError
    for moc_sai in [0.0, -5.0, float("nan")]:
        with pytest.raises(DuLieuKhongHopLeError):
            PhanTichGia.tinh_phan_tram(gia, moc_sai)

# Test mốc và cực trị tăng/giảm trong sự kiện
def test_tinh_cuc_tri_tinh_tay() -> None:
    """Kiểm thử: Mốc 100, trong sự kiện có 110, 80, 100 -> tăng 10%, giảm 20% (tính tay)."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    ten, bat_dau, _ = _su_kien_dau_tien(cau_hinh)

    # 1 phiên ngay trước sự kiện (làm mốc) + 3 phiên trong sự kiện
    ngay = [bat_dau - pd.Timedelta(days=1)] + [bat_dau + pd.Timedelta(days=i) for i in range(3)]
    df = pd.DataFrame({
        "ngay": ngay,
        "ma_chuoi": "gasoline_us",
        "nhom_nhien_lieu": "xang",
        "thi_truong": "my",
        "gia_so_sanh": [100.0, 110.0, 80.0, 100.0],
    })

    # tinh_cuc_tri không dùng bang_gia nên truyền None cho gọn
    phan_tich = PhanTichGia(None, cau_hinh)
    cuc_tri = phan_tich.tinh_cuc_tri(df)
    dong = cuc_tri[cuc_tri["su_kien"] == ten].set_index("huong")

    # Mốc là phiên ngay trước sự kiện, giá 100
    assert dong.loc["tang", "gia_moc"] == 100.0
    assert dong.loc["tang", "ngay_moc"] == ngay[0]

    # Tăng: max(0, 10) = 10 tại ngày thứ 2; giảm: max(0, 20) = 20 tại ngày thứ 3
    assert dong.loc["tang", "muc_pct"] == pytest.approx(10.0)
    assert dong.loc["tang", "ngay_cuc_tri"] == ngay[1]
    assert dong.loc["giam", "muc_pct"] == pytest.approx(20.0)
    assert dong.loc["giam", "ngay_cuc_tri"] == ngay[2]

    # Bất biến: không sửa bảng đầu vào của người gọi
    assert "su_kien" not in df.columns

    # Ca biên: thiếu cột gia_so_sanh (chưa gọi trung_binh_truot) -> ThieuCotError
    with pytest.raises(ThieuCotError):
        phan_tich.tinh_cuc_tri(df.drop(columns=["gia_so_sanh"]))

# Test tỷ số VN/Mỹ khi mẫu số bằng 0
def test_tinh_ty_so_bien_dong_mau_so_bang_0() -> None:
    """Kiểm thử: Mỹ chỉ tăng (giảm = 0) -> dòng giảm không chia cho 0, ghi mau_so_bang_0."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    ten, bat_dau, _ = _su_kien_dau_tien(cau_hinh)
    nguon_vn = cau_hinh["phan_tich"]["nguon_vn_chinh"]
    ngay_thu = [bat_dau + pd.Timedelta(days=i) for i in range(1, 3)]

    # Mỹ: 7 phiên trước sự kiện giá 100 -> trung bình 7 phiên ở mốc = 100.
    # Trong sự kiện giá 107 rồi 114 -> trung bình 7 phiên = 101 rồi 103 (chỉ tăng).
    cac_dong = [
        _dong_gia(cau_hinh, bat_dau - pd.Timedelta(days=i), "gasoline_us", "eia", "my", 100.0)
        for i in range(1, 8)
    ]
    cac_dong += [
        _dong_gia(cau_hinh, ngay_thu[0], "gasoline_us", "eia", "my", 107.0),
        _dong_gia(cau_hinh, ngay_thu[1], "gasoline_us", "eia", "my", 114.0),
    ]

    # VN: mốc 20.000, trong sự kiện 20.600 (tăng 3%) rồi 19.000 (giảm 5%)
    cac_dong += [
        _dong_gia(cau_hinh, bat_dau - pd.Timedelta(days=1), "e5_ron92", nguon_vn,
                  "viet_nam", 20000.0),
        _dong_gia(cau_hinh, ngay_thu[0], "e5_ron92", nguon_vn, "viet_nam", 20600.0),
        _dong_gia(cau_hinh, ngay_thu[1], "e5_ron92", nguon_vn, "viet_nam", 19000.0),
    ]
    bang_gia = BangGia(pd.DataFrame(cac_dong), cau_hinh)
    b3 = PhanTichGia(bang_gia, cau_hinh).tinh_ty_so_bien_dong()
    dong = b3[b3["su_kien"] == ten].set_index("huong")

    # Hướng tăng: Mỹ 3%, VN 3% -> tỷ số 1
    assert dong.loc["tang", "muc_my_pct"] == pytest.approx(3.0)
    assert dong.loc["tang", "muc_vn_pct"] == pytest.approx(3.0)
    assert dong.loc["tang", "ty_so"] == pytest.approx(1.0)
    assert dong.loc["tang", "trang_thai"] == "ok"

    # Hướng giảm: Mỹ không giảm (0%) -> không chia, tỷ số NaN, không được ra Infinity
    assert dong.loc["giam", "muc_my_pct"] == 0.0
    assert pd.isna(dong.loc["giam", "ty_so"])
    assert dong.loc["giam", "trang_thai"] == "mau_so_bang_0"
    assert not np.isinf(b3["ty_so"]).any()

    # Sự kiện không có dữ liệu -> khong_du_du_lieu, không bị bỏ dòng
    assert (b3.loc[b3["su_kien"] != ten, "trang_thai"] == "khong_du_du_lieu").all()
    assert len(b3) == len(cau_hinh["su_kien"]) * 2
# Test VN chỉ có 1 lần điều chỉnh giá trong sự kiện vẫn tính được cực trị
def test_tinh_cuc_tri_vn_mot_quan_sat() -> None:
    """Kiểm thử: Giá VN bậc thang, 1 lần điều chỉnh trong sự kiện vẫn đủ để tính mức tăng."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    ten, bat_dau, _ = _su_kien_dau_tien(cau_hinh)

    # Mốc 20.000 trước sự kiện; trong sự kiện chỉ điều chỉnh 1 lần lên 21.000 (+5%)
    df = pd.DataFrame({
        "ngay": [bat_dau - pd.Timedelta(days=3), bat_dau + pd.Timedelta(days=5)],
        "ma_chuoi": "e5_ron92",
        "nhom_nhien_lieu": "xang",
        "thi_truong": "viet_nam",
        "gia_so_sanh": [20000.0, 21000.0],
    })
    cuc_tri = PhanTichGia(None, cau_hinh).tinh_cuc_tri(df)
    dong = cuc_tri[cuc_tri["su_kien"] == ten].set_index("huong")

    assert dong.loc["tang", "so_quan_sat"] == 1
    assert dong.loc["tang", "muc_pct"] == pytest.approx(5.0)
    assert dong.loc["giam", "muc_pct"] == 0.0


# Test mẫu số quá nhỏ: Mỹ chỉ nhích dưới ngưỡng min_muc_my_pct
def test_tinh_ty_so_bien_dong_mau_so_qua_nho() -> None:
    """Kiểm thử: Mỹ tăng 0,5% (dưới ngưỡng YAML) -> không tính tỷ số, ghi mau_so_qua_nho."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    ten, bat_dau, _ = _su_kien_dau_tien(cau_hinh)
    nguon_vn = cau_hinh["phan_tich"]["nguon_vn_chinh"]
    ngay_thu = [bat_dau + pd.Timedelta(days=i) for i in range(1, 3)]

    # Mỹ: 7 phiên giá 100 -> mốc 100. Trong sự kiện 101,75 hai phiên liền
    # -> trung bình 7 phiên = 100,25 rồi 100,5 -> tăng lớn nhất 0,5%
    cac_dong = [
        _dong_gia(cau_hinh, bat_dau - pd.Timedelta(days=i), "gasoline_us", "eia", "my", 100.0)
        for i in range(1, 8)
    ]
    cac_dong += [_dong_gia(cau_hinh, d, "gasoline_us", "eia", "my", 101.75) for d in ngay_thu]
    # VN: mốc 20.000, trong sự kiện lên 20.200 (+1%)
    cac_dong += [
        _dong_gia(cau_hinh, bat_dau - pd.Timedelta(days=1), "e5_ron92", nguon_vn,
                  "viet_nam", 20000.0),
        _dong_gia(cau_hinh, ngay_thu[0], "e5_ron92", nguon_vn, "viet_nam", 20200.0),
    ]
    b3 = PhanTichGia(BangGia(pd.DataFrame(cac_dong), cau_hinh), cau_hinh).tinh_ty_so_bien_dong()
    dong = b3[b3["su_kien"] == ten].set_index("huong")

    assert dong.loc["tang", "muc_my_pct"] == pytest.approx(0.5)
    assert dong.loc["tang", "muc_vn_pct"] == pytest.approx(1.0)
    assert pd.isna(dong.loc["tang", "ty_so"])  # không ra 1/0,5 = 2 (phóng đại)
    assert dong.loc["tang", "trang_thai"] == "mau_so_qua_nho"
    # Mỹ không giảm -> vẫn là mau_so_bang_0 (ưu tiên hơn mau_so_qua_nho)
    assert dong.loc["giam", "trang_thai"] == "mau_so_bang_0"


# Test cột phụ gap_pp và đánh dấu hướng chính theo Brent
def test_tinh_ty_so_bien_dong_gap_va_huong_chinh() -> None:
    """Kiểm thử: gap_pp = mức VN - mức Mỹ; chỉ dòng cùng hướng chính của Brent được đánh dấu."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    ten, bat_dau, _ = _su_kien_dau_tien(cau_hinh)
    nguon_vn = cau_hinh["phan_tich"]["nguon_vn_chinh"]
    ngay_thu = [bat_dau + pd.Timedelta(days=i) for i in range(1, 3)]

    # Mỹ: 7 phiên giá 100 làm mốc; trong sự kiện 107 hai phiên
    # -> trung bình 7 phiên = 101 rồi 102 -> tăng lớn nhất 2%
    cac_dong = [
        _dong_gia(cau_hinh, bat_dau - pd.Timedelta(days=i), "gasoline_us", "eia", "my", 100.0)
        for i in range(1, 8)
    ]
    cac_dong += [_dong_gia(cau_hinh, d, "gasoline_us", "eia", "my", 107.0) for d in ngay_thu]
    # VN: mốc 20.000, trong sự kiện giảm còn 19.000 (-5%), không tăng
    cac_dong += [
        _dong_gia(cau_hinh, bat_dau - pd.Timedelta(days=1), "e5_ron92", nguon_vn,
                  "viet_nam", 20000.0),
        _dong_gia(cau_hinh, ngay_thu[0], "e5_ron92", nguon_vn, "viet_nam", 19000.0),
    ]
    # Brent: mốc 80; trong sự kiện 84 (+5%) và 70 (-12,5%) -> hướng chính là giảm
    for ngay, gia in [(bat_dau - pd.Timedelta(days=1), 80.0), (ngay_thu[0], 84.0),
                      (ngay_thu[1], 70.0)]:
        dong = _dong_gia(cau_hinh, ngay, "brent", "eia", "quoc_te", gia)
        dong.update({"loai_san_pham": "dau_tho", "nhom_nhien_lieu": "dau_tho",
                     "khu_vuc": "europe"})
        cac_dong.append(dong)

    phan_tich = PhanTichGia(BangGia(pd.DataFrame(cac_dong), cau_hinh), cau_hinh)
    assert phan_tich.xac_dinh_huong_chinh()[ten] == "giam"

    dong = phan_tich.tinh_ty_so_bien_dong()
    dong = dong[dong["su_kien"] == ten].set_index("huong")
    # Tăng: Mỹ 2%, VN 0% -> chênh -2 điểm %; giảm: Mỹ 0%, VN 5% -> chênh +5 điểm %
    assert dong.loc["tang", "gap_pp"] == pytest.approx(-2.0)
    assert dong.loc["giam", "gap_pp"] == pytest.approx(5.0)
    # Dòng giảm không có tỷ số (Mỹ = 0) nhưng vẫn có gap_pp và là hướng chính
    assert dong.loc["giam", "trang_thai"] == "mau_so_bang_0"
    assert bool(dong.loc["giam", "la_huong_chinh"]) is True
    assert bool(dong.loc["tang", "la_huong_chinh"]) is False
