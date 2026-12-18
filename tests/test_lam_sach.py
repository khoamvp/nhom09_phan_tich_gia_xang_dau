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
    """Tạo bảng dữ liệu thô gồm sáu nguồn với năm dòng giá và năm dòng tra cứu."""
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
        ["treasury", "usd_vnd.csv", "31/03/2020", "usd_vnd", "25,000.0", "VND/USD", "VietNam"],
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

    # Kiểm tra tỷ giá và phép quy đổi giá Brent từ USD/thùng sang VND/lít.
    brent = df_sach[df_sach["ma_chuoi"] == "brent"].iloc[0]
    assert brent["ty_gia"] == pytest.approx(25000)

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


# 3. Kiểm thử thống kê làm sạch bằng kết quả tính tay.
def test_thong_ke_lam_sach_tinh_tay(bang_tho: pd.DataFrame) -> None:
    """Đối chiếu bốn chỉ số thống kê làm sạch với kết quả tính tay trên bảng mẫu."""
    them_loi = pd.DataFrame(
        [
            ["gpr", "gpr_daily.xls", "20200401", "GPRD", "100", "index", "toan_cau"],  # Trùng.
            ["gpr", "gpr_daily.xls", "20200402", "GPRD", "", "index", "toan_cau"],  # Thiếu.
            ["gpr", "gpr_daily.xls", "20200403", "GPRD", "abc", "index", "toan_cau"],  # Sai kiểu.
        ],
        columns=COT_THO,
    )
    df_tho = pd.concat([bang_tho, them_loi], ignore_index=True)
    thong_ke = thong_ke_lam_sach(df_tho, lam_sach(df_tho))
    assert thong_ke == {
        "gia_tri_thieu": 1,
        "ban_ghi_trung": 1,
        "kieu_sai": 2,
        "danh_muc_chuan_hoa": 10,
    }



def test_lam_sach_cot_toan_thieu() -> None:
    """Kiểm thử: Cột bắt buộc toàn NA ở nguồn phù hợp; kiểm tra DuLieuKhongHopLeError."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    bo_lam_sach = LamSachDuLieu(cau_hinh, GhepDuLieu(cau_hinh))

    # 1. Cột gia_tri toàn giá trị thiếu gốc ("", "NA")
    df_thieu_gia = pd.DataFrame(
        [
            {
                "nguon": "pvoil",
                "tep": "raw_pvoil_oilprice.csv",
                "ngay": "2022-03-01",
                "chuoi": "xang_e5_ron_92_ii",
                "gia_tri": "",
                "don_vi": "VND/lit",
                "khu_vuc": "khong_ro",
            },
            {
                "nguon": "pvoil",
                "tep": "raw_pvoil_oilprice.csv",
                "ngay": "2022-03-11",
                "chuoi": "dau_do_0_05s_ii",
                "gia_tri": "NA",
                "don_vi": "VND/lit",
                "khu_vuc": "khong_ro",
            },
        ]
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

    df_sach = lam_sach(bang_vix)
    thong_ke = thong_ke_lam_sach(bang_vix, df_sach)

    # Số dòng giá không đổi, cột vix để NaN đúng như dữ liệu gốc
    assert len(df_sach) == 5
    assert df_sach["vix"].isna().all()
    # Ô "." được đếm là một giá trị thiếu gốc
    assert thong_ke["gia_tri_thieu"] == 1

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

    
