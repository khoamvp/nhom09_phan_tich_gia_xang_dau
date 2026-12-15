"""Kiểm thử cho mô-đun bieu_do (VeBieuDo).

Tệp chia làm hai mục: Danh (H4) và Đạt (H5, hàm ve_bieu_do). Mỗi thành viên chỉ sửa mục của
mình.

Các test vẽ dùng một lớp "phân tích mẫu" trả về bảng kết quả dựng sẵn, nên không cần dữ liệu
thật và không phụ thuộc phần tính toán của người khác.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
import pandas as pd
import pytest

matplotlib.use("Agg")  # vẽ không cần màn hình, không mở cửa sổ khi chạy pytest

THU_MUC_GOC = Path(__file__).resolve().parent.parent
if str(THU_MUC_GOC / "src") not in sys.path:
    sys.path.insert(0, str(THU_MUC_GOC / "src"))

from gia_xang_dau.bieu_do import VeBieuDo, ve_bieu_do  # noqa: E402, F401
from gia_xang_dau.cau_hinh import CauHinh  # noqa: E402
from gia_xang_dau.lop_co_so import DuLieuKhongHopLeError, ThieuCotError  # noqa: E402

CAU_HINH = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")

# 8 byte đầu của mọi tệp PNG
DAU_TEP_PNG = b"\x89PNG\r\n\x1a\n"


# =====================================================================================
# DANH: H4 - MỨC TĂNG, GIẢM VIỆT NAM SO VỚI MỸ
# =====================================================================================

class PhanTichQ4Mau:
    """Thay cho PhanTichGia trong test H4: chỉ trả bảng b3 dựng sẵn."""

    def __init__(self, b3: pd.DataFrame) -> None:
        self.b3 = b3

    def tinh_ty_so_bien_dong(self) -> pd.DataFrame:
        return self.b3.copy()


def tao_b3_mau() -> pd.DataFrame:
    """Bảng b3 nhỏ của sự kiện COVID: 4 dòng, có đủ ba loại trạng thái."""
    return pd.DataFrame({
        "su_kien": ["covid_2020", "covid_2020", "covid_2020", "covid_2020"],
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
    """Lưu đúng một tệp PNG, đúng tên trong YAML, trong thư mục được truyền."""
    thu_muc_ra = tmp_path / "hinh"  # thư mục chưa có: hàm phải tự tạo
    ve = VeBieuDo(PhanTichQ4Mau(tao_b3_mau()), CAU_HINH)

    duong_dan = ve.ve_ty_so_bien_dong(thu_muc_ra)

    assert duong_dan == thu_muc_ra / CAU_HINH["bieu_do"]["ten_tep"]["ty_so"]
    assert duong_dan.read_bytes()[:8] == DAU_TEP_PNG
    assert len(list(tmp_path.rglob("*.*"))) == 1  # không ghi thêm tệp nào khác


def test_ve_ty_so_bien_dong_bang_rong(tmp_path: Path) -> None:
    """b3 rỗng -> DuLieuKhongHopLeError; thiếu cột -> ThieuCotError; không tạo hình nào."""
    b3 = tao_b3_mau()

    with pytest.raises(DuLieuKhongHopLeError):
        VeBieuDo(PhanTichQ4Mau(b3.head(0)), CAU_HINH).ve_ty_so_bien_dong(tmp_path)

    with pytest.raises(ThieuCotError):
        VeBieuDo(PhanTichQ4Mau(b3.drop(columns=["ty_so"])), CAU_HINH).ve_ty_so_bien_dong(tmp_path)

    assert list(tmp_path.iterdir()) == []


# =====================================================================================
# ĐẠT: H5 VÀ HÀM VẼ BẮT BUỘC
# =====================================================================================

@pytest.mark.skip(reason="Đạt chưa cài đặt H5")
def test_ve_tuong_quan_gia_tao_png() -> None:
    """Đạt: H5 lưu đúng một tệp PNG, đúng tên trong YAML."""
    pass


@pytest.mark.skip(reason="Đạt chưa cài đặt ve_bieu_do")
def test_ve_bieu_do_du_lieu_rong() -> None:
    """Đạt: bảng rỗng -> báo lỗi của đồ án, không tạo hình nào."""
    pass
