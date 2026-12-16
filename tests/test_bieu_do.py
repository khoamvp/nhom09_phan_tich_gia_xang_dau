"""Kiểm thử cho mô-đun bieu_do (VeBieuDo)."""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
import pandas as pd
import pytest

matplotlib.use("Agg")  # vẽ không cần màn hình, tránh mở cửa sổ khi chạy pytest

THU_MUC_GOC = Path(__file__).resolve().parent.parent
if str(THU_MUC_GOC / "src") not in sys.path:
    sys.path.insert(0, str(THU_MUC_GOC / "src"))

from gia_xang_dau.bieu_do import VeBieuDo  # noqa: E402
from gia_xang_dau.cau_hinh import CauHinh  # noqa: E402
from gia_xang_dau.lop_co_so import DuLieuKhongHopLeError, ThieuCotError  # noqa: E402


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_ve_bieu_do_tao_png() -> None:
    """Kiểm thử: Dùng tmp_path; kiểm tra danh sách Path, PNG tồn tại và không ghi ngoài thư mục."""
    pass


@pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")
def test_ve_bieu_do_du_lieu_rong() -> None:
    """Kiểm thử: Truyền bảng rỗng; kiểm tra ngoại lệ của đồ án, không tạo hình sai."""
    pass


# =====================================================================================
# KIỂM THỬ H4: BIỂU ĐỒ MỨC TĂNG, GIẢM VIỆT NAM - MỸ
# =====================================================================================

class _PhanTichGia:
    """Bản thay thế PhanTichGia: chỉ trả bảng b3 dựng sẵn, để test H4 không cần dữ liệu thật."""

    def __init__(self, b3: pd.DataFrame) -> None:
        self.b3 = b3

    def tinh_ty_so_bien_dong(self) -> pd.DataFrame:
        return self.b3.copy()


def _b3_mau(cau_hinh: CauHinh) -> pd.DataFrame:
    """Bảng b3 nhỏ cho sự kiện đầu tiên: đủ 4 dòng, có đủ ba loại trạng thái."""
    ten = next(iter(cau_hinh["su_kien"]))
    return pd.DataFrame({
        "su_kien": [ten] * 4,
        "nhom_nhien_lieu": ["xang", "xang", "diesel", "diesel"],
        "huong": ["tang", "giam", "tang", "giam"],
        "muc_my_pct": [10.0, 0.0, 20.0, None],
        "muc_vn_pct": [5.0, 3.0, 10.0, None],
        "ty_so": [0.5, None, 0.5, None],
        "gap_pp": [-5.0, 3.0, -10.0, None],
        "trang_thai": ["ok", "mau_so_bang_0", "ok", "khong_du_du_lieu"],
        "la_huong_chinh": [True, False, True, False],
    })


def test_ve_ty_so_bien_dong_tao_png(tmp_path: Path) -> None:
    """Kiểm thử: Lưu đúng một PNG, đúng tên tệp trong YAML, nằm trong thư mục được truyền."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    thu_muc_ra = tmp_path / "hinh"  # thư mục chưa tồn tại: hàm phải tự tạo
    ve = VeBieuDo(_PhanTichGia(_b3_mau(cau_hinh)), cau_hinh)

    duong_dan = ve.ve_ty_so_bien_dong(thu_muc_ra)

    # Đúng tên tệp trong YAML, nằm trong thư mục được truyền, là tệp PNG thật
    assert duong_dan == thu_muc_ra / cau_hinh["bieu_do"]["ten_tep"]["ty_so"]
    assert duong_dan.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
    # Không ghi thêm tệp nào khác
    assert [p.name for p in tmp_path.rglob("*") if p.is_file()] == [duong_dan.name]


def test_ve_ty_so_bien_dong_bang_rong(tmp_path: Path) -> None:
    """Kiểm thử: b3 rỗng -> DuLieuKhongHopLeError; thiếu cột -> ThieuCotError; không tạo hình."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    b3 = _b3_mau(cau_hinh)

    with pytest.raises(DuLieuKhongHopLeError):
        VeBieuDo(_PhanTichGia(b3.iloc[0:0]), cau_hinh).ve_ty_so_bien_dong(tmp_path)

    with pytest.raises(ThieuCotError):
        VeBieuDo(_PhanTichGia(b3.drop(columns=["ty_so"])), cau_hinh).ve_ty_so_bien_dong(tmp_path)

    # Báo lỗi trước khi vẽ nên thư mục vẫn trống
    assert list(tmp_path.iterdir()) == []
