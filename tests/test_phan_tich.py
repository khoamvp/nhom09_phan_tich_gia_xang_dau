"""Kiểm thử cho mô-đun phan_tich (BangGia và PhanTichGia)."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

THU_MUC_GOC = Path(__file__).resolve().parent.parent
if str(THU_MUC_GOC / "src") not in sys.path:
    sys.path.insert(0, str(THU_MUC_GOC / "src"))

from gia_xang_dau.cau_hinh import CauHinh  # noqa: E402
from gia_xang_dau.lop_co_so import DuLieuKhongHopLeError, ThieuCotError  # noqa: E402
from gia_xang_dau.phan_tich import BangGia  # noqa: E402


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_tong_hop_hop_le() -> None:
    """Kiểm thử: Nhóm fixture theo cột hợp lệ; đối chiếu count, mean, min, max tính tay."""
    pass


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_tong_hop_thieu_cot() -> None:
    """Kiểm thử: Truyền cột nhóm không tồn tại; dùng pytest.raises(ThieuCotError)."""
    pass


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_tra_loi_cau_hoi_hop_le() -> None:
    """Kiểm thử: Fixture đủ quan sát theo cấu hình test; so sánh các chỉ tiêu với đáp số độc lập."""
    pass


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_tra_loi_cau_hoi_mau_so_bang_0() -> None:
    """Kiểm thử: Tạo trường hợp cực trị Mỹ bằng 0; không được trả Infinity hoặc chia cho 0."""
    pass


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_tinh_do_bien_dong_tinh_tay() -> None:
    """Kiểm thử: Chuỗi giá nhỏ, tính lợi suất log và std(ddof=1) độc lập để đối chiếu."""
    pass


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_tuong_quan_gia_thang_bi_khuyet() -> None:
    """Kiểm thử: Bỏ một tháng giữa chuỗi; kiểm tra không tính phần trăm nối qua tháng thiếu."""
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