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
    GPR_THANG,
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

    xang = b4[b4["chuoi_my"] == "gasoline_us"].iloc[0]
    assert xang["so_cap_thang"] == 14  # 15 tháng -> 14 lần thay đổi
    assert xang["pearson_r"] == pytest.approx(my.corr(vn))
    assert xang["pearson_tre_1_thang"] == pytest.approx(my.shift(1).corr(vn))


def test_so_sanh_thang_bat_on_cao_tinh_tay() -> None:
    """b7: trung bình |% thay đổi| ở tháng GPR cao / bình thường và tỷ số VN / Mỹ khớp tính tay."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    cau_hinh["phan_tich"]["min_thang_nhom"] = 2  # dữ liệu mẫu chỉ có 14 tháng thay đổi
    b7 = PhanTichGia(BangGia(tao_bang_thang(cau_hinh), cau_hinh),
                     cau_hinh).so_sanh_thang_bat_on_cao()

    # Tính tay: tháng 2..15 có % thay đổi; GPR của các tháng đó là GPR_THANG[1:]
    my = phan_tram_thay_doi(GIA_XANG_MY).abs().iloc[1:].reset_index(drop=True)
    vn = phan_tram_thay_doi(GIA_XANG_VN).abs().iloc[1:].reset_index(drop=True)
    gpr = pd.Series(GPR_THANG[1:])
    cao = gpr > gpr.quantile(cau_hinh["phan_tich"]["phan_vi_bat_on"])

    dong = b7[(b7["chi_so"] == "gpr") & (b7["nhom_nhien_lieu"] == "xang")]
    dong = dong.set_index("nhom_thang")
    assert dong.loc["cao", "so_thang_my"] == cao.sum()
    assert dong.loc["cao", "bien_dong_my_pct"] == pytest.approx(my[cao].mean())
    assert dong.loc["cao", "bien_dong_vn_pct"] == pytest.approx(vn[cao].mean())
    assert dong.loc["cao", "ty_so_vn_my"] == pytest.approx(vn[cao].mean() / my[cao].mean())
    assert dong.loc["binh_thuong", "ty_so_vn_my"] == pytest.approx(
        vn[~cao].mean() / my[~cao].mean()
    )


def test_so_sanh_thang_bat_on_cao_it_thang() -> None:
    """Nhóm tháng ít hơn min_thang_nhom -> trạng thái không đủ dữ liệu, giá trị NaN (không 0)."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    cau_hinh["phan_tich"]["min_thang_nhom"] = 100
    b7 = PhanTichGia(BangGia(tao_bang_thang(cau_hinh), cau_hinh),
                     cau_hinh).so_sanh_thang_bat_on_cao()

    assert (b7["trang_thai"] == "khong_du_du_lieu").all()
    assert b7[["bien_dong_my_pct", "bien_dong_vn_pct", "ty_so_vn_my"]].isna().all().all()


def test_so_sanh_thang_bat_on_cao_phan_vi_sai() -> None:
    """phan_vi_bat_on ngoài khoảng (0, 1) -> DuLieuKhongHopLeError."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    cau_hinh["phan_tich"]["phan_vi_bat_on"] = 75
    phan_tich = PhanTichGia(BangGia(tao_bang_thang(cau_hinh), cau_hinh), cau_hinh)

    with pytest.raises(DuLieuKhongHopLeError):
        phan_tich.so_sanh_thang_bat_on_cao()


def test_tra_loi_cau_hoi_hop_le() -> None:
    """Dict chỉ gồm số, chuỗi hoặc None (không NaN, không vô cực); chạy lại cho cùng kết quả."""
    df = tao_bang_thang(CAU_HINH)
    ket_qua = tra_loi_cau_hoi(df)

    so_chi_tieu_so = 0
    for gia_tri in ket_qua.values():
        assert gia_tri is None or isinstance(gia_tri, (int, float, str))
        if isinstance(gia_tri, float):
            assert math.isfinite(gia_tri)
            so_chi_tieu_so = so_chi_tieu_so + 1
    assert so_chi_tieu_so >= 3  # đề bài: ít nhất 3 chỉ tiêu số
    assert tra_loi_cau_hoi(df) == ket_qua


def test_tra_loi_cau_hoi_bang_rong() -> None:
    """Bảng rỗng -> DuLieuKhongHopLeError, không trả dict rỗng."""
    df_rong = pd.DataFrame(columns=CAU_HINH["schema"]["sach"])

    with pytest.raises(DuLieuKhongHopLeError):
        tra_loi_cau_hoi(df_rong)