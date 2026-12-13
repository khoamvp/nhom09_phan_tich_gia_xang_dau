
"""Kiểm thử giai đoạn làm sạch và hợp nhất dữ liệu."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

THU_MUC_GOC = Path(__file__).resolve().parent.parent
GOC = THU_MUC_GOC
if str(THU_MUC_GOC / "src") not in sys.path:
    sys.path.insert(0, str(THU_MUC_GOC / "src"))

from gia_xang_dau.cau_hinh import CauHinh  # noqa: E402
from gia_xang_dau.lam_sach import (  # noqa: E402
    GhepDuLieu,
    LamSachDuLieu,
    lam_sach,
    thong_ke_lam_sach,
)
from gia_xang_dau.lop_co_so import (  # noqa: E402
    DuLieuKhongHopLeError,
    ThieuCotError,
)
def _tao_raw_sach_6_nguon() -> pd.DataFrame:
    """Tạo bảng raw mẫu đủ 6 nguồn, không có khuyết tật để kiểm thử."""
    return pd.DataFrame(
        [
            {
                "nguon": "eia",
                "tep": "page_001.json",
                "ngay": "2022-02-24",
                "chuoi": "RBRTE",
                "gia_tri": "100.5",
                "don_vi": "$/BBL",
                "khu_vuc": "europe",
            },
            {
                "nguon": "pvoil",
                "tep": "raw_pvoil_oilprice.csv",
                "ngay": "2022-03-01",
                "chuoi": "xang_e5_ron_92_ii",
                "gia_tri": "25000",
                "don_vi": "VND/lit",
                "khu_vuc": "khong_ro",
            },
            {
                "nguon": "treasury",
                "tep": "usd_vnd.csv",
                "ngay": "31/12/2021",
                "chuoi": "usd_vnd",
                "gia_tri": "22,990.0",
                "don_vi": "VND/USD",
                "khu_vuc": "VietNam",
            },
            {
                "nguon": "gpr",
                "tep": "gpr_daily_recent.xls",
                "ngay": "20220224",
                "chuoi": "GPRD",
                "gia_tri": "350.0",
                "don_vi": "index",
                "khu_vuc": "toan_cau",
            },
            {
                "nguon": "oxcgrt",
                "tep": "OxCGRT_compact_national_v1.csv",
                "ngay": "20220224",
                "chuoi": "StringencyIndex_Average",
                "gia_tri": "42.5",
                "don_vi": "index",
                "khu_vuc": "VNM",
            },
            {
                "nguon": "vix",
                "tep": "vix.csv",
                "ngay": "2022-02-24",
                "chuoi": "VIXCLS",
                "gia_tri": "30.32",
                "don_vi": "index",
                "khu_vuc": "toan_cau",
            },
        ]
    )



@pytest.fixture
def bang_tho():
    cot = ["nguon", "tep", "ngay", "chuoi", "gia_tri", "don_vi", "khu_vuc"]

    du_lieu = [
        ["eia", "eia.json", "2020-04-01", "RBRTE", "80", "$/BBL", "europe"],
        ["eia", "eia.json", "2020-04-01", "EER_EPMRU_PF4_Y35NY_DPG", "2", "$/GAL",
         "new_york_harbor"],
        ["eia", "eia.json", "2020-04-01", "EER_EPD2DXL0_PF4_Y35NY_DPG", "3", "$/GAL",
         "new_york_harbor"],
        ["pvoil", "pvoil.csv", "2020-04-01", "xang_e5_ron_92_ii", "20000", "VND/lit", "khong_ro"],
        ["pvoil", "pvoil.csv", "2020-04-01", "dau_do_0_05s_ii", "18000", "VND/lit", "khong_ro"],
        # Tệp tỷ giá: ngày dd/mm/yyyy, giá VND/USD có dấu phẩy hàng nghìn
        ["treasury", "usd_vnd.csv", "31/03/2020", "usd_vnd", "25,000.0", "VND/USD", "VietNam"],
        ["gpr", "gpr_daily.xls", "20200401", "GPRD", "100", "index", "toan_cau"],
        ["oxcgrt", "oxcgrt.csv", "20200401", "StringencyIndex_Average", "60", "index", "VNM"],
        ["oxcgrt", "oxcgrt.csv", "20200401", "StringencyIndex_Average", "80", "index", "USA"],
        ["vix", "vix.csv", "2020-04-01", "VIXCLS", "57.06", "index", "toan_cau"],
    ]

    return pd.DataFrame(du_lieu, columns=cot)


def test_lam_sach_hop_le(bang_tho) -> None:
    """Kiểm tra schema sạch, đơn vị, khóa và dữ liệu ghép."""

    cau_hinh = CauHinh.tu_tep(GOC / "cau_hinh.yaml")
    df_sach = lam_sach(bang_tho)

    # Kiểm tra kiểu dữ liệu trả về
    assert isinstance(df_sach, pd.DataFrame)

    # Kiểm tra schema sạch
    assert list(df_sach.columns) == cau_hinh["schema"]["sach"]

    # Kiểm tra số dòng giá: 3 dòng EIA + 2 dòng PVOIL
    assert len(df_sach) == 5

    # Kiểm tra chỉ còn hai nguồn giá
    assert set(df_sach["nguon"]) == {"eia", "pvoil"}

    # Kiểm tra khóa không trùng
    khoa = ["ngay", "ma_chuoi", "nguon", "khu_vuc"]
    assert not df_sach.duplicated(subset=khoa).any()

    # Kiểm tra đơn vị đã chuẩn hóa
    assert set(df_sach["don_vi"]) == {"usd_thung", "usd_gallon", "vnd_lit"}

    # Kiểm tra GPR và VIX
    assert (df_sach["gpr"] == 100).all()
    assert df_sach["vix"].tolist() == pytest.approx([57.06] * 5)

    # Kiểm tra OxCGRT theo từng thị trường
    mong_doi = {
        "quoc_te": (70, 2),
        "my": (80, 1),
        "viet_nam": (60, 1),
    }

    for thi_truong, (stringency, so_quoc_gia) in mong_doi.items():
        bang = df_sach[df_sach["thi_truong"] == thi_truong]

        assert not bang.empty
        assert (bang["stringency"] == stringency).all()
        assert (bang["so_quoc_gia"] == so_quoc_gia).all()

    # Kiểm tra tỷ giá "25,000.0" đọc thành 25000 VND/USD và quy đổi giá Brent
    brent = df_sach[df_sach["ma_chuoi"] == "brent"].iloc[0]
    assert brent["ty_gia"] == pytest.approx(25000)
    assert brent["gia_vnd_lit"] == pytest.approx(80 * 25000 / cau_hinh["quy_doi"]["lit_mot_thung"])


def test_lam_sach_bang_rong() -> None:
    """Kiểm tra DataFrame rỗng."""

    df = pd.DataFrame(columns=[
        "nguon", "tep", "ngay", "chuoi",
        "gia_tri", "don_vi", "khu_vuc"
    ])
    with pytest.raises(DuLieuKhongHopLeError):
        lam_sach(df)

def test_lam_sach_thieu_cot() -> None:
    """Kiểm tra bảng thô thiếu cột bắt buộc."""

    df = pd.DataFrame({
        "nguon": ["eia"],
        "tep": ["eia.json"],
        "ngay": ["2020-04-01"],
        "chuoi": ["RBRTE"],
        "don_vi": ["$/BBL"],
        "khu_vuc": ["europe"]
    })

    with pytest.raises(ThieuCotError):
        lam_sach(df)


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
    """Kiểm thử: Fixture OxCGRT nhiều nước/ngày; kiểm tra merge không nhân số dòng giá."""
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
    assert not df_sach.duplicated(subset=["ngay", "ma_chuoi", "nguon", "khu_vuc"]).any()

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


def test_thong_ke_lam_sach_tinh_tay(bang_tho) -> None:
    """Kiểm tra thống kê bốn loại khuyết tật bằng đáp số tính tay."""

    du_lieu_loi = pd.DataFrame([
        ["gpr", "gpr_daily.xls", "20200401", "GPRD", "100", "index", "toan_cau"],
        ["gpr", "gpr_daily.xls", "20200402", "GPRD", "", "index", "toan_cau"],
        ["gpr", "gpr_daily.xls", "20200403", "GPRD", "abc", "index", "toan_cau"]
    ], columns=bang_tho.columns)

    df_tho = pd.concat([bang_tho, du_lieu_loi], ignore_index=True)

    df_sach = lam_sach(df_tho)
    thong_ke = thong_ke_lam_sach(df_tho, df_sach)

    # Tính tay:
    # - gia_tri_thieu = 1: ô giá "" của GPR ngày 20200402.
    # - ban_ghi_trung = 1: dòng GPR 20200401 giá 100 trùng hệt dòng có sẵn trong bang_tho.
    # - kieu_sai = 2: ô giá "abc" của GPR không đổi được sang số; ô tỷ giá "25,000.0" là số
    #   lưu dạng chữ, phải bỏ dấu phẩy mới đổi được. Ngày 20200401 đúng định dạng %Y%m%d
    #   khai báo trong YAML nên không tính.
    # - danh_muc_chuan_hoa = 10: EIA 3 dòng x (mã chuỗi + đơn vị) = 6; PVOIL 2 dòng x
    #   (mã chuỗi + đơn vị) = 4; ba nguồn tra cứu không đổi nhãn.
    mong_doi = {
        "gia_tri_thieu": 1,
        "ban_ghi_trung": 1,
        "kieu_sai": 2,
        "danh_muc_chuan_hoa": 10
    }

    assert thong_ke == mong_doi
    assert all(type(gia_tri) is int for gia_tri in thong_ke.values())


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
    """Kiểm thử: Hai mốc hiệu lực bao quanh ngày giá; chỉ được chọn tỷ giá không sau ngày giá."""
    df_khong_ty_gia = bang_tho[bang_tho["nguon"] != "treasury"].copy()

    # Ngày giá trong bang_tho là 2020-04-01; đặt 2 mốc bao quanh: 30/03/2020 và 02/04/2020
    moc_ty_gia = pd.DataFrame(
        [
            ["treasury", "usd_vnd.csv", "30/03/2020", "usd_vnd", "23,000.0", "VND/USD", "VietNam"],
            ["treasury", "usd_vnd.csv", "02/04/2020", "usd_vnd", "25,000.0", "VND/USD", "VietNam"],
        ],
        columns=bang_tho.columns,
    )
    df_tho = pd.concat([df_khong_ty_gia, moc_ty_gia], ignore_index=True)

    df_sach = lam_sach(df_tho)

    # Dù 02/04/2020 gần hơn 30/03/2020, vẫn chỉ được chọn mốc quá khứ 23000 VND/USD
    assert df_sach["ty_gia"].tolist() == pytest.approx([23000.0] * len(df_sach))
    assert (df_sach["ngay_ty_gia"] == pd.Timestamp("2020-03-30")).all()
    assert (df_sach["ngay_ty_gia"] <= df_sach["ngay"]).all()
    
