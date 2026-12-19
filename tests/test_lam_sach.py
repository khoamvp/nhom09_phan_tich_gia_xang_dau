"""Kiểm thử cho mô-đun phan_tich (BangGia và PhanTichGia)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

THU_MUC_GOC = Path(__file__).resolve().parent.parent
if str(THU_MUC_GOC / "src") not in sys.path:
    sys.path.insert(0, str(THU_MUC_GOC / "src"))

from bang_gia_mau import (  # noqa: E402
    GIA_XANG_MY,
    GIA_XANG_VN,
    phan_tram_thay_doi,
    tao_bang_thang,
    tao_dong,
)
from gia_xang_dau.cau_hinh import CauHinh  # noqa: E402
from gia_xang_dau.lop_co_so import DuLieuKhongHopLeError, ThieuCotError  # noqa: E402
from gia_xang_dau.phan_tich import (  # noqa: E402
    BangGia,
    PhanTichGia,
    tong_hop,
    tra_loi_cau_hoi,
)

CAU_HINH = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")


# =====================================================================================
# 1. KHOA: Q1-Q3
# =====================================================================================

def test_bien_dong_theo_su_kien_ty_so() -> None:
    """COVID có lợi suất gấp đôi đối chứng -> volatility gấp đôi, so_lan = 2."""
    a = 0.01
    gia = 100.0
    cac_dong = [tao_dong(CAU_HINH, "2019-03-04", "brent", gia)]

    # Đối chứng (2019): 6 lợi suất luân phiên +a, -a
    ngay = pd.Timestamp("2019-03-04")
    for r in [a, -a, a, -a, a, -a]:
        ngay = ngay + pd.Timedelta(days=1)
        gia = gia * math.exp(r)
        cac_dong.append(tao_dong(CAU_HINH, ngay, "brent", gia))

    # COVID (2020): 6 lợi suất luân phiên +2a, -2a
    ngay = pd.Timestamp("2020-02-02")
    for r in [2 * a, -2 * a, 2 * a, -2 * a, 2 * a, -2 * a]:
        ngay = ngay + pd.Timedelta(days=1)
        gia = gia * math.exp(r)
        cac_dong.append(tao_dong(CAU_HINH, ngay, "brent", gia))

    b2 = PhanTichGia(BangGia(pd.DataFrame(cac_dong), CAU_HINH), CAU_HINH).bien_dong_theo_su_kien()
    doi_chung = b2[b2["su_kien"] == CAU_HINH["phan_tich"]["ma_doi_chung"]].iloc[0]
    covid = b2[b2["su_kien"] == "covid_2020"].iloc[0]

    # Volatility = độ lệch chuẩn mẫu x căn(252) x 100
    vol_tinh_tay = math.sqrt(6 * a ** 2 / 5) * math.sqrt(252) * 100
    assert doi_chung["volatility_pct"] == pytest.approx(vol_tinh_tay)
    assert covid["volatility_pct"] == pytest.approx(2 * vol_tinh_tay)
    assert covid["so_lan"] == pytest.approx(2.0)

    # Sự kiện không có dữ liệu vẫn có dòng, không có tỷ số
    israel_iran = b2[b2["su_kien"] == "israel_iran_2025"].iloc[0]
    assert israel_iran["so_loi_suat"] == 0
    assert pd.isna(israel_iran["so_lan"])


class PhanTichThangMau(PhanTichGia):
    """Dùng bảng tháng dựng sẵn để kiểm thử riêng phép tính Pearson của Q2-Q3."""

    def do_bien_dong_theo_thang(self) -> pd.DataFrame:
        thang = pd.period_range("2019-01", "2020-12", freq="M")
        return pd.DataFrame({
            "volatility_brent": [20, 22, 18, 25, 19, 23, 21, 24, 20, 26, 22, 25,
                                 18, 25, 90, 120, 40, 30, 26, 24, 22, 21, 23, 25],
            "gpr_tb": [100, 120, 110, 105, 115, 130, 125, 118, 140, 135, 128, 150,
                       110, 105, 90, 85, 115, 130, 125, 118, 140, 135, 128, 150],
            "vix_tb": [14, 15, 16, 20, 18, 22, 21, 19, 23, 25, 22, 24,
                       16, 20, 60, 45, 30, 28, 25, 24, 27, 30, 22, 21],
            # OxCGRT chỉ có 12 tháng của năm 2020
            "stringency_tb": [np.nan] * 12 + [10, 20, 70, 80, 70, 60, 55, 60, 65, 70, 72, 75],
        }, index=thang)


def test_tuong_quan_boi_canh_bo_covid() -> None:
    """Pearson khớp pandas trước và sau khi bỏ tháng sốc COVID; OxCGRT thiếu mẫu -> NaN."""
    phan_tich = PhanTichThangMau(None, CAU_HINH)
    bang = phan_tich.do_bien_dong_theo_thang()
    thang_bo = pd.PeriodIndex(CAU_HINH["phan_tich"]["thang_kiem_tra_do_vung"], freq="M")
    bang_bo_covid = bang.drop(thang_bo)

    b5 = phan_tich.tuong_quan_boi_canh()

    gpr = b5[b5["chi_so"] == "gpr"].iloc[0]
    assert gpr["so_cap_thang"] == 24
    assert gpr["pearson_r"] == pytest.approx(bang["volatility_brent"].corr(bang["gpr_tb"]))
    assert gpr["pearson_bo_covid"] == pytest.approx(
        bang_bo_covid["volatility_brent"].corr(bang_bo_covid["gpr_tb"])
    )
    with pytest.raises(DuLieuKhongHopLeError, match="gia_tri"):
        bo_lam_sach.xu_ly_thieu(df_thieu_gia, "pvoil")

    # 2. Cột ngay toàn giá trị thiếu gốc
    df_thieu_ngay = df_thieu_gia.copy()
    df_thieu_ngay["ngay"] = ["", "NA"]
    df_thieu_ngay["gia_tri"] = ["25000", "21000"]
    with pytest.raises(DuLieuKhongHopLeError, match="ngay"):
        bo_lam_sach.xu_ly_thieu(df_thieu_ngay, "pvoil")


def test_lam_sach_khong_sua_input(bang_tho) -> None:
    """Kiểm tra bảng thô không bị thay đổi sau khi làm sạch."""

    ban_sao = bang_tho.copy(deep=True)
    lam_sach(bang_tho)

    pd.testing.assert_frame_equal(bang_tho, ban_sao)

def test_lam_sach_tai_lap(bang_tho) -> None:
    """Kiểm tra hai lần làm sạch cho cùng kết quả."""
    df_sach_1 = lam_sach(bang_tho)
    df_sach_2 = lam_sach(bang_tho)

    pd.testing.assert_frame_equal(df_sach_1, df_sach_2)


def test_lam_sach_merge_khong_nhan_dong(bang_tho) -> None:
    """OxCGRT nhiều nước cùng ngày: merge không nhân số dòng giá; mỗi thị trường đúng chỉ số."""
    them_nuoc = pd.DataFrame([
        ["oxcgrt", "oxcgrt.csv", "20200401", "StringencyIndex_Average", "40", "index", "JPN"],
        ["oxcgrt", "oxcgrt.csv", "20200401", "StringencyIndex_Average", "100", "index", "GBR"],
    ], columns=COT_THO)

    df_sach = lam_sach(pd.concat([bang_tho, them_nuoc], ignore_index=True))

    assert len(df_sach) == 5  # vẫn 5 dòng giá, không bị nhân theo số nước
    # Mỹ lấy chỉ số USA, VN lấy VNM, Brent lấy trung bình 4 nước (60+80+40+100)/4 = 70
    mong_doi = {"my": 80, "viet_nam": 60, "quoc_te": 70}
    for thi_truong, stringency in mong_doi.items():
        bang = df_sach[df_sach["thi_truong"] == thi_truong]
        assert (bang["stringency"] == stringency).all()


def test_lam_sach_oxcgrt_thieu_thi_truong(bang_tho) -> None:
    """Kiểm tra thiếu OxCGRT theo thị trường không làm mất dòng giá."""

    # Loại dữ liệu OxCGRT của Việt Nam
    df_tho = bang_tho[
        ~(
            (bang_tho["nguon"] == "oxcgrt")
            & (bang_tho["khu_vuc"] == "VNM")
        )
    ].copy()

    df_sach = lam_sach(df_tho)

    # Không làm mất dòng giá
    assert len(df_sach) == 5

    # Việt Nam không có chỉ số tương ứng
    vn = df_sach[df_sach["thi_truong"] == "viet_nam"]

    assert vn["stringency"].isna().all()
    assert vn["so_quoc_gia"].isna().all()

    # Mỹ vẫn giữ chỉ số gốc
    us = df_sach[df_sach["thi_truong"] == "my"]

    assert (us["stringency"] == 80).all()
    assert (us["so_quoc_gia"] == 1).all()

    # Brent lấy trung bình các quốc gia còn dữ liệu
    brent = df_sach[df_sach["ma_chuoi"] == "brent"]

    assert (brent["stringency"] == 80).all()
    assert (brent["so_quoc_gia"] == 1).all()

def test_thong_ke_lam_sach_khong_co_loi() -> None:
    """Kiểm thử: Fixture raw không lỗi rác; đếm đúng 1 ô số dạng chữ và 4 ô đổi mã chuẩn."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    bo_lam_sach = LamSachDuLieu(cau_hinh, GhepDuLieu(cau_hinh))
    df_raw = _tao_raw_sach_6_nguon()

    tong_loi = {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 0,
        "kieu_sai": 0,
        "danh_muc_chuan_hoa": 0,
    }
    for nguon, bang in df_raw.groupby("nguon"):
        _, thong_ke = bo_lam_sach.lam_sach_tung_nguon(bang.copy(), str(nguon))
        assert set(thong_ke.keys()) == set(tong_loi.keys())
        for khoa in tong_loi:
            tong_loi[khoa] += thong_ke[khoa]

    # kieu_sai = 1: ô tỷ giá "22,990.0" có dấu phẩy hàng nghìn.
    # danh_muc_chuan_hoa = 4: EIA và PVOIL mỗi nguồn đổi 1 mã chuỗi + 1 đơn vị.
    assert tong_loi == {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 0,
        "kieu_sai": 1,
        "danh_muc_chuan_hoa": 4,
    }


def test_lam_sach_vix_thieu_giu_nan(bang_tho) -> None:
    """Kiểm thử: VIX thiếu ('.') ở ngày có giá thì cột vix là NaN, không điền 0, không mất dòng."""
    bang_vix = bang_tho.copy()
    # Ngày giá 2020-04-01 có VIX là "." (thiếu); thêm một ngày VIX khác để nguồn không rỗng
    bang_vix.loc[bang_vix["nguon"] == "vix", "gia_tri"] = "."
    dong_vix_khac = pd.DataFrame(
        [["vix", "vix.csv", "2020-04-02", "VIXCLS", "50.5", "index", "toan_cau"]],
        columns=bang_tho.columns,
    )
    bang_vix = pd.concat([bang_vix, dong_vix_khac], ignore_index=True)

    # Ca biên: OxCGRT còn 10 cặp sau khi bỏ 2 tháng, dưới ngưỡng 12 -> không tính
    stringency = b5[b5["chi_so"] == "stringency"].iloc[0]
    assert pd.isna(stringency["pearson_bo_covid"])
    assert stringency["trang_thai_bo_covid"] == "khong_du_du_lieu"


# =====================================================================================
# 2. DANH: Q4
# =====================================================================================

def test_tinh_cuc_tri_tinh_tay() -> None:
    """Mốc 100, trong sự kiện có 110, 80, 100 -> tăng 10%, giảm 20% (tính tay)."""
    ten, khoang = next(iter(CAU_HINH["su_kien"].items()))
    bat_dau = pd.Timestamp(khoang["bat_dau"])
    ngay = [bat_dau - pd.Timedelta(days=1)] + [bat_dau + pd.Timedelta(days=i) for i in range(3)]
    df = pd.DataFrame({
        "ngay": ngay,
        "ma_chuoi": "gasoline_us",
        "nhom_nhien_lieu": "xang",
        "thi_truong": "my",
        "gia_so_sanh": [100.0, 110.0, 80.0, 100.0],
    })

    cuc_tri = PhanTichGia(None, CAU_HINH).tinh_cuc_tri(df)
    dong = cuc_tri[cuc_tri["su_kien"] == ten].set_index("huong")

    assert dong.loc["tang", "gia_moc"] == 100.0
    assert dong.loc["tang", "muc_pct"] == pytest.approx(10.0)
    assert dong.loc["giam", "muc_pct"] == pytest.approx(20.0)
    assert dong.loc["giam", "ngay_cuc_tri"] == ngay[2]

    # Ca biên: thiếu cột gia_so_sanh -> ThieuCotError
    with pytest.raises(ThieuCotError):
        PhanTichGia(None, CAU_HINH).tinh_cuc_tri(df.drop(columns=["gia_so_sanh"]))


def test_tinh_ty_so_bien_dong_mau_so_bang_0() -> None:
    """Mỹ chỉ tăng (giảm = 0) -> dòng giảm không chia cho 0, ghi mau_so_bang_0."""
    ten, khoang = next(iter(CAU_HINH["su_kien"].items()))
    bat_dau = pd.Timestamp(khoang["bat_dau"])
    ngay_1 = bat_dau + pd.Timedelta(days=1)
    ngay_2 = bat_dau + pd.Timedelta(days=2)

    # Mỹ: 7 phiên giá 100 làm mốc; trong sự kiện 107 rồi 114
    # -> trung bình 7 phiên = 101 rồi 103 -> tăng 3%, không giảm
    cac_dong = [tao_dong(CAU_HINH, bat_dau - pd.Timedelta(days=i), "gasoline_us", 100.0)
                for i in range(1, 8)]
    cac_dong.append(tao_dong(CAU_HINH, ngay_1, "gasoline_us", 107.0))
    cac_dong.append(tao_dong(CAU_HINH, ngay_2, "gasoline_us", 114.0))
    # VN: mốc 20.000, trong sự kiện 20.600 (+3%) rồi 19.000 (-5%)
    cac_dong.append(tao_dong(CAU_HINH, bat_dau - pd.Timedelta(days=1), "e5_ron92", 20000.0))
    cac_dong.append(tao_dong(CAU_HINH, ngay_1, "e5_ron92", 20600.0))
    cac_dong.append(tao_dong(CAU_HINH, ngay_2, "e5_ron92", 19000.0))

    b3 = PhanTichGia(BangGia(pd.DataFrame(cac_dong), CAU_HINH), CAU_HINH).tinh_ty_so_bien_dong()
    dong = b3[b3["su_kien"] == ten].set_index("huong")

    # Hướng tăng: Mỹ 3%, VN 3% -> tỷ số 1
    assert dong.loc["tang", "ty_so"] == pytest.approx(1.0)
    assert dong.loc["tang", "trang_thai"] == "ok"
    # Hướng giảm: Mỹ 0% -> không chia, không ra vô cực
    assert pd.isna(dong.loc["giam", "ty_so"])
    assert dong.loc["giam", "trang_thai"] == "mau_so_bang_0"
    assert not np.isinf(b3["ty_so"]).any()


# =====================================================================================
# 3. ĐẠT: TỔNG HỢP, Q5 VÀ TRẢ LỜI CÂU HỎI
# =====================================================================================

def test_tong_hop_hop_le() -> None:
    """count, mean, min, max của tong_hop khớp số tính tay."""
    df = pd.DataFrame([
        tao_dong(CAU_HINH, "2022-01-03", "gasoline_us", 100.0),
        tao_dong(CAU_HINH, "2022-01-04", "gasoline_us", 110.0),
        tao_dong(CAU_HINH, "2022-01-05", "gasoline_us", 120.0),
        tao_dong(CAU_HINH, "2022-01-03", "e5_ron92", 20000.0),
    ])

    ket_qua = tong_hop(df, ["ma_chuoi"])

    xang_my = ket_qua[ket_qua["ma_chuoi"] == "gasoline_us"].iloc[0]
    assert xang_my["count"] == 3
    assert xang_my["mean"] == pytest.approx(110.0)
    assert xang_my["min"] == pytest.approx(100.0)
    assert xang_my["max"] == pytest.approx(120.0)


def test_tong_hop_thieu_cot() -> None:
    """Cột nhóm không tồn tại -> ThieuCotError."""
    df = pd.DataFrame([tao_dong(CAU_HINH, "2022-01-03", "gasoline_us", 100.0)])

    with pytest.raises(ThieuCotError):
        tong_hop(df, ["khong_co_cot_nay"])


def test_tuong_quan_gia_tinh_tay() -> None:
    """Pearson % thay đổi Mỹ - VN cùng tháng và trễ 1 tháng khớp số tính tay."""
    b4 = PhanTichGia(BangGia(tao_bang_thang(CAU_HINH), CAU_HINH), CAU_HINH).tuong_quan_gia()
    my = phan_tram_thay_doi(GIA_XANG_MY)
    vn = phan_tram_thay_doi(GIA_XANG_VN)

def test_lam_sach_khong_dung_ty_gia_tuong_lai(bang_tho) -> None:
    """Hai mốc tỷ giá bao quanh ngày giá: chỉ được dùng mốc trước, không dùng mốc sau."""
    df_tho = bang_tho[bang_tho["nguon"] != "treasury"]
    hai_moc = pd.DataFrame([
        ["treasury", "usd_vnd.csv", "30/03/2020", "usd_vnd", "23,000.0", "VND/USD", "VietNam"],
        ["treasury", "usd_vnd.csv", "02/04/2020", "usd_vnd", "25,000.0", "VND/USD", "VietNam"],
    ], columns=COT_THO)

    df_sach = lam_sach(pd.concat([df_tho, hai_moc], ignore_index=True))

    # Mốc 02/04 gần hơn nhưng nằm sau ngày giá 01/04 -> phải chọn mốc 30/03 (23000)
    assert (df_sach["ty_gia"] == 23000.0).all()
    assert (df_sach["ngay_ty_gia"] <= df_sach["ngay"]).all()

    
