"""Kiểm thử giai đoạn làm sạch và hợp nhất dữ liệu."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

THU_MUC_GOC = Path(__file__).resolve().parent.parent
if str(THU_MUC_GOC / "src") not in sys.path:
    sys.path.insert(0, str(THU_MUC_GOC / "src"))

from gia_xang_dau.cau_hinh import CauHinh  # noqa: E402
from gia_xang_dau.lam_sach import lam_sach, thong_ke_lam_sach  # noqa: E402
from gia_xang_dau.lop_co_so import DuLieuKhongHopLeError, ThieuCotError  # noqa: E402

CAU_HINH = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
COT_THO = ["nguon", "tep", "ngay", "chuoi", "gia_tri", "don_vi", "khu_vuc"]
KHOA_GIA = ["ngay", "ma_chuoi", "nguon", "khu_vuc"]


@pytest.fixture
def bang_tho() -> pd.DataFrame:
    """Tạo bảng dữ liệu thô gồm sáu nguồn với năm dòng giá và sáu dòng tra cứu."""
    du_lieu = [
        ["eia", "eia.json", "2020-04-01", "RBRTE", "80", "$/BBL", "europe"],
        [
            "eia", "eia.json", "2020-04-01", "EER_EPMRU_PF4_Y35NY_DPG",
            "2", "$/GAL", "new_york_harbor",
        ],
        [
            "eia", "eia.json", "2020-04-01", "EER_EPD2DXL0_PF4_Y35NY_DPG",
            "3", "$/GAL", "new_york_harbor",
        ],
        ["pvoil", "pvoil.csv", "2020-04-01", "xang_e5_ron_92_ii", "20000", "VND/lit", "viet_nam"],
        ["pvoil", "pvoil.csv", "2020-04-01", "dau_do_0_05s_ii", "18000", "VND/lit", "viet_nam"],
        ["treasury", "usd_vnd.csv", "30/03/2020", "usd_vnd", "25,000.0", "VND/USD", "VietNam"],
        ["treasury", "usd_vnd.csv", "02/04/2020", "usd_vnd", "26,000.0", "VND/USD", "VietNam"],
        ["gpr", "gpr_daily.xls", "20200401", "GPRD", "100", "index", "toan_cau"],
        ["oxcgrt", "oxcgrt.csv", "20200401", "StringencyIndex_Average", "60", "index", "VNM"],
        ["oxcgrt", "oxcgrt.csv", "20200401", "StringencyIndex_Average", "80", "index", "USA"],
        ["vix", "vix.csv", "2020-04-01", "VIXCLS", "57.06", "index", "toan_cau"],
    ]

    return pd.DataFrame(du_lieu, columns=COT_THO)


# 1. Kiểm thử làm sạch dữ liệu hợp lệ.
def test_lam_sach_hop_le(bang_tho: pd.DataFrame) -> None:
    """Kiểm tra cấu trúc, đơn vị, khóa, phép quy đổi và tính bất biến của bảng thô."""
    ban_sao = bang_tho.copy()
    df_sach = lam_sach(bang_tho)

    # Kiểm tra cấu trúc, số dòng, khóa và đơn vị chuẩn.
    assert list(df_sach.columns) == CAU_HINH["schema"]["sach"]
    assert len(df_sach) == 5  # 3 dòng EIA và 2 dòng PVOIL.
    assert not df_sach.duplicated(subset=KHOA_GIA).any()
    assert set(df_sach["don_vi"]) == {"usd_thung", "usd_gallon", "vnd_lit"}

    # Giá ngày 01/04 phải dùng tỷ giá 30/03 dù 02/04 gần hơn.
    assert (df_sach["ngay_ty_gia"] == pd.Timestamp("2020-03-30")).all()
    assert (df_sach["ty_gia"] == 25000).all()
    brent = df_sach[df_sach["ma_chuoi"] == "brent"].iloc[0]

    lit_mot_thung = CAU_HINH["quy_doi"]["lit_mot_thung"]
    assert brent["gia_vnd_lit"] == pytest.approx(80 * 25000 / lit_mot_thung)

    # Kiểm tra bảng dữ liệu thô không bị thay đổi.
    pd.testing.assert_frame_equal(bang_tho, ban_sao)


# 2. Kiểm thử các trường hợp biên.
def test_lam_sach_bang_rong() -> None:
    """Kiểm tra phát sinh DuLieuKhongHopLeError khi bảng đầu vào rỗng."""
    with pytest.raises(DuLieuKhongHopLeError):
        lam_sach(pd.DataFrame(columns=COT_THO))


def test_lam_sach_thieu_cot(bang_tho: pd.DataFrame) -> None:
    """Kiểm tra phát sinh ThieuCotError khi thiếu cột gia_tri."""
    with pytest.raises(ThieuCotError):
        lam_sach(bang_tho.drop(columns=["gia_tri"]))


def test_lam_sach_cot_toan_thieu(bang_tho: pd.DataFrame) -> None:
    """Cột gia_tri của PVOIL toàn ô trống phải phát sinh lỗi."""
    bang_tho.loc[bang_tho["nguon"] == "pvoil", "gia_tri"] = ""
    with pytest.raises(DuLieuKhongHopLeError, match="gia_tri"):
        lam_sach(bang_tho)


def test_lam_sach_merge_khong_nhan_dong(bang_tho: pd.DataFrame) -> None:
    """Ghép nhiều nước cùng ngày, kể cả ngày thiếu OxCGRT của Việt Nam."""
    # Ngày đầu có đủ hai thị trường và hai nước khác. Ngày sau chỉ có chỉ số Mỹ.
    them = pd.DataFrame([
        ["oxcgrt", "oxcgrt.csv", "20200401", "StringencyIndex_Average", "40", "index", "JPN"],
        ["oxcgrt", "oxcgrt.csv", "20200401", "StringencyIndex_Average", "100", "index", "GBR"],
        ["oxcgrt", "oxcgrt.csv", "20200402", "StringencyIndex_Average", "85", "index", "USA"],
    ], columns=COT_THO)
    gia_ngay_hai = bang_tho[bang_tho["nguon"].isin(["eia", "pvoil"])].assign(ngay="2020-04-02")
    sach = lam_sach(pd.concat([bang_tho, gia_ngay_hai, them], ignore_index=True))

    assert len(sach) == 10
    assert not sach.duplicated(subset=KHOA_GIA).any()
    ngay_mot = sach[sach["ngay"] == pd.Timestamp("2020-04-01")]
    ngay_hai = sach[sach["ngay"] == pd.Timestamp("2020-04-02")]
    assert len(ngay_mot) == len(ngay_hai) == 5

    for thi_truong, chi_so, so_nuoc in [("quoc_te", 70, 4), ("my", 80, 1), ("viet_nam", 60, 1)]:
        nhom = ngay_mot[ngay_mot["thi_truong"] == thi_truong]
        assert not nhom.empty
        assert (nhom["stringency"] == chi_so).all()
        assert (nhom["so_quoc_gia"] == so_nuoc).all()

    la_vn = ngay_hai["thi_truong"] == "viet_nam"
    assert la_vn.sum() == 2
    assert ngay_hai.loc[la_vn, ["stringency", "so_quoc_gia"]].isna().all().all()
    assert (ngay_hai.loc[~la_vn, "stringency"] == 85).all()
    assert (ngay_hai.loc[~la_vn, "so_quoc_gia"] == 1).all()


def test_thong_ke_lam_sach_tinh_tay() -> None:
    """Đối chiếu bốn số đếm với đáp án tính tay trên tệp mẫu 13 dòng."""
    tep = THU_MUC_GOC / "tests" / "du_lieu_mau" / "bang_tho_loi.csv"
    tho = pd.read_csv(tep, dtype=str, keep_default_na=False)

    # GPR có một ô trống, một dòng trùng và một ô "abc". Tỷ giá có dấu phẩy.
    # Năm dòng giá cần chuẩn hóa cả mã chuỗi và đơn vị.
    assert thong_ke_lam_sach(tho, lam_sach(tho)) == {
        "gia_tri_thieu": 1,
        "ban_ghi_trung": 1,
        "kieu_sai": 2,
        "danh_muc_chuan_hoa": 10,
    }


def test_thong_ke_lam_sach_vix_thieu(bang_tho: pd.DataFrame) -> None:
    """Dấu chấm của VIX được tính là một ô thiếu, giữ nguyên năm dòng giá."""
    bang_tho.loc[bang_tho["nguon"] == "vix", "gia_tri"] = "."
    # Giữ một ngày VIX hợp lệ để nguồn vẫn có dữ liệu sau khi làm sạch.
    bang_tho.loc[len(bang_tho)] = [
        "vix", "vix.csv", "2020-04-02", "VIXCLS", "50.5", "index", "toan_cau",
    ]
    sach = lam_sach(bang_tho)
    assert len(sach) == 5
    assert sach["vix"].isna().all()
    assert thong_ke_lam_sach(bang_tho, sach)["gia_tri_thieu"] == 1
