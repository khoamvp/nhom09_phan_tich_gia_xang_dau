"""Khung kiểm thử; bỏ skip khi đã viết đầy đủ kiểm thử."""

from pathlib import Path

import pandas as pd
import pytest

from src.gia_xang_dau.cau_hinh import CauHinh
from src.gia_xang_dau.lam_sach import lam_sach, thong_ke_lam_sach
from src.gia_xang_dau.lop_co_so import DuLieuKhongHopLeError, ThieuCotError

GOC = Path(__file__).resolve().parents[1]


@pytest.fixture
def bang_tho():
    cot = ["nguon", "tep", "ngay", "chuoi", "gia_tri", "don_vi", "khu_vuc"]

    du_lieu = [
        ["eia", "eia.json", "2020-04-01", "RBRTE", "80", "$/BBL", "europe"],
        ["eia", "eia.json", "2020-04-01", "EER_EPMRU_PF4_Y35NY_DPG", "2", "$/GAL", "new_york_harbor"],
        ["eia", "eia.json", "2020-04-01", "EER_EPD2DXL0_PF4_Y35NY_DPG", "3", "$/GAL", "new_york_harbor"],
        ["pvoil", "pvoil.csv", "2020-04-01", "xang_e5_ron_92_ii", "20000", "VND/lit", "khong_ro"],
        ["pvoil", "pvoil.csv", "2020-04-01", "dau_do_0_05s_ii", "18000", "VND/lit", "khong_ro"],
        ["petrolimex", "petrolimex.csv", "2020-04-01", "xang_e5_ron_92_ii_zone1_price", "21000", "VND/lit", "zone1"],
        ["petrolimex", "petrolimex.csv", "2020-04-01", "do_0_05s_ii_zone1_price", "19000", "VND/lit", "zone1"],
        ["treasury", "usd_vnd.csv", "2020-03-31", "Vietnam-Dong", "23000", "VND/USD", "viet_nam"],
        ["gpr", "gpr_daily.xls", "20200401", "GPRD", "100", "index", "toan_cau"],
        ["oxcgrt", "oxcgrt.csv", "20200401", "StringencyIndex_Average", "60", "index", "VNM"],
        ["oxcgrt", "oxcgrt.csv", "20200401", "StringencyIndex_Average", "80", "index", "USA"]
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

    # Kiểm tra số dòng giá
    assert len(df_sach) == 7

    # Kiểm tra chỉ còn ba nguồn giá
    assert set(df_sach["nguon"]) == {"eia", "pvoil", "petrolimex"}

    # Kiểm tra khóa không trùng
    khoa = ["ngay", "ma_chuoi", "nguon", "khu_vuc"]
    assert not df_sach.duplicated(subset=khoa).any()

    # Kiểm tra đơn vị đã chuẩn hóa
    assert set(df_sach["don_vi"]) == {"usd_thung", "usd_gallon", "vnd_lit"}

    # Kiểm tra dữ liệu được ghép
    assert (df_sach["gpr"] == 100).all()
    assert (df_sach["stringency"] == 70).all()
    assert (df_sach["so_quoc_gia"] == 2).all()

    # Kiểm tra quy đổi giá Brent
    brent = df_sach[df_sach["ma_chuoi"] == "brent"].iloc[0]
    assert brent["ty_gia"] == 23000
    assert brent["gia_vnd_lit"] == pytest.approx(80 * 23000 / cau_hinh["quy_doi"]["lit_mot_thung"])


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
    pass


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

    # 7 dòng giá ngày 2020-04-01 + 1 dòng giá ngày 2020-04-02 = 8 dòng, không bị nhân theo số nước
    assert len(df_sach) == 8
    assert not df_sach.duplicated(subset=["ngay", "ma_chuoi", "nguon", "khu_vuc"]).any()

    ngay_1 = df_sach[df_sach["ngay"] == pd.Timestamp("2020-04-01")]
    assert len(ngay_1) == 7
    assert (ngay_1["so_quoc_gia"] == 4).all()
    assert (ngay_1["stringency"] == pytest.approx(70.0)).all()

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

    mong_doi = {
        "gia_tri_thieu": 1,
        "ban_ghi_trung": 1,
        "kieu_sai": 1,
        "danh_muc_chuan_hoa": 14
    }

    assert thong_ke == mong_doi
    assert all(type(gia_tri) is int for gia_tri in thong_ke.values())


def test_thong_ke_lam_sach_khong_co_loi() -> None:
    """Kiểm thử: Fixture raw không lỗi; kiểm tra bốn số đếm đều 0, không nhầm NA cấu trúc là lỗi."""
    


def test_ghep_ty_gia_khong_dung_tuong_lai() -> None:
    """Kiểm thử: Hai mốc hiệu lực bao quanh ngày giá; chỉ được chọn tỷ giá không sau ngày giá."""
    df_khong_ty_gia = bang_tho[bang_tho["nguon"] != "treasury"].copy()

    # Ngày giá trong bang_tho là 2020-04-01; đặt 2 mốc bao quanh: 2020-03-30 và 2020-04-02
    moc_ty_gia = pd.DataFrame(
        [
            ["treasury", "usd_vnd.csv", "2020-03-30", "Vietnam-Dong", "23000", "VND/USD", "viet_nam"],
            ["treasury", "usd_vnd.csv", "2020-04-02", "Vietnam-Dong", "25000", "VND/USD", "viet_nam"],
        ],
        columns=bang_tho.columns,
    )
    df_tho = pd.concat([df_khong_ty_gia, moc_ty_gia], ignore_index=True)

    df_sach = lam_sach(df_tho)

    # Dù 2020-04-02 gần hơn 2020-03-30, vẫn chỉ được chọn mốc quá khứ 23000
    assert (df_sach["ty_gia"] == 23000).all()
    assert (df_sach["ngay_ty_gia"] == pd.Timestamp("2020-03-30")).all()
    assert (df_sach["ngay_ty_gia"] <= df_sach["ngay"]).all()
    
