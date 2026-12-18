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

from bang_gia_mau import tao_bang_thang  # noqa: E402
from gia_xang_dau.bieu_do import VeBieuDo, ve_bieu_do  # noqa: E402
from gia_xang_dau.cau_hinh import CauHinh  # noqa: E402
from gia_xang_dau.lop_co_so import DuLieuKhongHopLeError  # noqa: E402
from gia_xang_dau.phan_tich import BangGia, PhanTichGia  # noqa: E402

CAU_HINH = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
DAU_TEP_PNG = b"\x89PNG\r\n\x1a\n"  # 8 byte đầu của mọi tệp PNG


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


def test_ve_ty_so_bien_dong_tao_png(tmp_path: Path) -> None:
    """H4 lưu đúng một PNG, đúng tên tệp trong YAML; tự tạo thư mục nếu chưa có."""
    phan_tich = PhanTichGia(BangGia(tao_bang_thang(CAU_HINH), CAU_HINH), CAU_HINH)
    thu_muc_ra = tmp_path / "hinh"  # thư mục chưa tồn tại

    duong_dan = VeBieuDo(phan_tich, CAU_HINH).ve_ty_so_bien_dong(thu_muc_ra)

    assert duong_dan == thu_muc_ra / CAU_HINH["bieu_do"]["ten_tep"]["ty_so"]
    assert duong_dan.read_bytes()[:8] == DAU_TEP_PNG
