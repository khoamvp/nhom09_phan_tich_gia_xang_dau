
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
from gia_xang_dau.lam_sach import GhepDuLieu, LamSachDuLieu  # noqa: E402
from gia_xang_dau.lop_co_so import DuLieuKhongHopLeError  # noqa: E402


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
                "nguon": "petrolimex",
                "tep": "raw_petrolimex_oilprice.csv",
                "ngay": "2022-03-01",
                "chuoi": "xang_e5_ron_92_ii_zone1_price",
                "gia_tri": "25000",
                "don_vi": "VND/lit",
                "khu_vuc": "zone1",
            },
            {
                "nguon": "treasury",
                "tep": "usd_vnd.csv",
                "ngay": "2021-12-31",
                "chuoi": "usd_vnd",
                "gia_tri": "23000",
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
        ]
    )


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_lam_sach_hop_le() -> None:
    """Kiểm thử: Fixture hợp lệ có sáu nguồn; kiểm tra schema sạch, đơn vị, khóa và dữ liệu ghép."""
    pass


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_lam_sach_bang_rong() -> None:
    """Kiểm thử: DataFrame rỗng; kiểm tra DuLieuKhongHopLeError bằng pytest.raises."""
    pass


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_lam_sach_thieu_cot() -> None:
    """Kiểm thử: Bỏ một cột raw bắt buộc; kiểm tra ThieuCotError."""
    pass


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


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_lam_sach_khong_sua_input() -> None:
    """Kiểm thử: Sao chép bảng trước khi clean; dùng assert_frame_equal để kiểm tra input không
    đổi.
    """
    pass


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_lam_sach_tai_lap() -> None:
    """Kiểm thử: Gọi hai lần trên cùng dữ liệu; so sánh hai bảng kết quả."""
    pass


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_lam_sach_merge_khong_nhan_dong() -> None:
    """Kiểm thử: Fixture OxCGRT nhiều nước/ngày; kiểm tra merge không nhân số dòng giá."""
    pass


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_thong_ke_lam_sach_tinh_tay() -> None:
    """Kiểm thử: Fixture lỗi biết trước đáp số; đối chiếu đúng bốn khóa và số nguyên tính tay."""
    pass


def test_thong_ke_lam_sach_khong_co_loi() -> None:
    """Kiểm thử: Fixture raw không lỗi; kiểm tra bốn số đếm đều 0, không nhầm NA cấu trúc là lỗi."""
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

    assert tong_loi == {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 0,
        "kieu_sai": 0,
        "danh_muc_chuan_hoa": 0,
    }


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_ghep_ty_gia_khong_dung_tuong_lai() -> None:
    """Kiểm thử: Hai mốc hiệu lực bao quanh ngày giá; chỉ được chọn tỷ giá không sau ngày giá."""
    pass
