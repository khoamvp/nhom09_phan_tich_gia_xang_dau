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
# Bảng thô mẫu cho kiểm thử bất biến: 10 dòng hợp lệ + 1 dòng trùng, 1 ô trống, 1 ô sai kiểu
TEP_BANG_THO_LOI = THU_MUC_GOC / "tests" / "du_lieu_mau" / "bang_tho_loi.csv"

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
    """Kiểm tra cấu trúc, đơn vị, khóa, phép quy đổi, tính bất biến, tái lập và tỷ giá."""
    ban_sao = bang_tho.copy(deep=True)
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

    # Bảng thô không bị thay đổi; làm sạch lần hai cho đúng kết quả lần một.
    pd.testing.assert_frame_equal(bang_tho, ban_sao)
    pd.testing.assert_frame_equal(lam_sach(bang_tho), df_sach)

    # Không dùng tỷ giá tương lai: ngày giá 2020-04-01 nằm giữa hai mốc 30/03 và 02/04.
    # Dù 02/04 gần hơn, vẫn chỉ được chọn mốc quá khứ 23000 VND/USD.
    moc_ty_gia = pd.DataFrame(
        [
            ["treasury", "usd_vnd.csv", "30/03/2020", "usd_vnd", "23,000.0", "VND/USD", "VietNam"],
            ["treasury", "usd_vnd.csv", "02/04/2020", "usd_vnd", "25,000.0", "VND/USD", "VietNam"],
        ],
        columns=COT_THO,
    )
    df_hai_moc = pd.concat(
        [bang_tho[bang_tho["nguon"] != "treasury"], moc_ty_gia], ignore_index=True
    )
    df_sach_hai_moc = lam_sach(df_hai_moc)
    assert df_sach_hai_moc["ty_gia"].tolist() == pytest.approx([23000.0] * len(df_sach_hai_moc))
    assert (df_sach_hai_moc["ngay_ty_gia"] == pd.Timestamp("2020-03-30")).all()
    assert (df_sach_hai_moc["ngay_ty_gia"] <= df_sach_hai_moc["ngay"]).all()


# 2. Kiểm thử các trường hợp biên.
def test_lam_sach_bang_rong() -> None:
    """Kiểm tra phát sinh DuLieuKhongHopLeError khi bảng đầu vào rỗng."""
    with pytest.raises(DuLieuKhongHopLeError):
        lam_sach(pd.DataFrame(columns=COT_THO))


def test_lam_sach_thieu_cot(bang_tho: pd.DataFrame) -> None:
    """Kiểm tra phát sinh ThieuCotError khi thiếu cột gia_tri."""
    with pytest.raises(ThieuCotError):
        lam_sach(bang_tho.drop(columns=["gia_tri"]))


def test_lam_sach_cot_toan_thieu(bang_tho) -> None:
    """Ca biên 3: cột gia_tri của PVOIL toàn ô trống -> DuLieuKhongHopLeError."""
    bang_loi = bang_tho.copy()
    bang_loi.loc[bang_loi["nguon"] == "pvoil", "gia_tri"] = ""

    with pytest.raises(DuLieuKhongHopLeError, match="gia_tri"):
        lam_sach(bang_loi)


# 3. Kiểm thử bất biến: thống kê làm sạch so với kết quả tính tay trên tệp mẫu.
def test_thong_ke_lam_sach_tinh_tay() -> None:
    """Đối chiếu bốn chỉ số thống kê làm sạch với kết quả tính tay trên bang_tho_loi.csv."""
    # Đọc mọi cột dạng chuỗi, giữ ô trống là "" như bảng thô thật
    df_tho = pd.read_csv(TEP_BANG_THO_LOI, dtype=str, keep_default_na=False)
    thong_ke = thong_ke_lam_sach(df_tho, lam_sach(df_tho))

    # Tính tay: 1 dòng GPR trùng ngày 20200401, 1 ô trống, ô "abc" và ô trống đều sai kiểu số,
    # 10 dòng có danh mục cần chuẩn hóa (mọi dòng hợp lệ của 6 nguồn).
    assert thong_ke == {
        "gia_tri_thieu": 1,
        "ban_ghi_trung": 1,
        "kieu_sai": 2,
        "danh_muc_chuan_hoa": 10,
    }


def test_thong_ke_lam_sach_vix_thieu(bang_tho) -> None:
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


# 4. Kiểm thử ghép OxCGRT theo thị trường.
def test_lam_sach_merge_khong_nhan_dong(bang_tho) -> None:
    """Fixture OxCGRT nhiều nước/ngày: merge không nhân số dòng giá; thiếu một nước không mất
    dòng giá."""
    bo_sung = pd.DataFrame(
        [
            # Thêm nhiều quốc gia khác trong cùng ngày 2020-04-01
            ["oxcgrt", "oxcgrt.csv", "20200401", "StringencyIndex_Average", "40", "index", "JPN"],
            ["oxcgrt", "oxcgrt.csv", "20200401", "StringencyIndex_Average", "100", "index", "GBR"],
            # Thêm một ngày khác (2020-04-02) có 1 dòng giá và nhiều nước OxCGRT
            ["eia", "eia.json", "2020-04-02", "RBRTE", "82", "$/BBL", "europe"],
            ["gpr", "gpr_daily.xls", "20200402", "GPRD", "110", "index", "toan_cau"],
            ["oxcgrt", "oxcgrt.csv", "20200402", "StringencyIndex_Average", "65", "index", "VNM"],
            ["oxcgrt", "oxcgrt.csv", "20200402", "StringencyIndex_Average", "85", "index", "USA"],
            ["oxcgrt", "oxcgrt.csv", "20200402", "StringencyIndex_Average", "45", "index", "JPN"],
        ],
        columns=bang_tho.columns,
    )
    df_tho = pd.concat([bang_tho, bo_sung], ignore_index=True)

    df_sach = lam_sach(df_tho)

    # 5 dòng giá ngày 2020-04-01 + 1 dòng giá ngày 2020-04-02 = 6 dòng, không bị nhân theo số nước
    assert len(df_sach) == 6
    assert not df_sach.duplicated(subset=KHOA_GIA).any()

    ngay_1 = df_sach[df_sach["ngay"] == pd.Timestamp("2020-04-01")]
    assert len(ngay_1) == 5

    mong_doi = {
        "quoc_te": (70, 4),
        "my": (80, 1),
        "viet_nam": (60, 1),
    }

    for thi_truong, (stringency, so_quoc_gia) in mong_doi.items():
        bang = ngay_1[ngay_1["thi_truong"] == thi_truong]

        assert not bang.empty
        assert (bang["stringency"] == stringency).all()
        assert (bang["so_quoc_gia"] == so_quoc_gia).all()

    ngay_2 = df_sach[df_sach["ngay"] == pd.Timestamp("2020-04-02")]
    assert len(ngay_2) == 1
    assert ngay_2["so_quoc_gia"].iloc[0] == 3
    assert ngay_2["stringency"].iloc[0] == pytest.approx(65.0)

    # Thiếu OxCGRT của Việt Nam: không mất dòng giá, VN để NaN, Mỹ và Brent vẫn có chỉ số
    df_thieu_vn = lam_sach(
        bang_tho[~((bang_tho["nguon"] == "oxcgrt") & (bang_tho["khu_vuc"] == "VNM"))]
    )
    assert len(df_thieu_vn) == 5

    vn = df_thieu_vn[df_thieu_vn["thi_truong"] == "viet_nam"]
    assert vn["stringency"].isna().all()
    assert vn["so_quoc_gia"].isna().all()

    for thi_truong in ["my", "quoc_te"]:  # Brent lấy trung bình các nước còn dữ liệu
        bang = df_thieu_vn[df_thieu_vn["thi_truong"] == thi_truong]
        assert (bang["stringency"] == 80).all()
        assert (bang["so_quoc_gia"] == 1).all()
