"""Kiểm thử cho mô-đun bieu_do (VeBieuDo)."""
from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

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


def test_ve_dien_bien_gia_bang_doc(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """H1 phải vẽ đủ năm đường theo VND/lít, bỏ giá đệm và nguồn VN khác."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    df = pd.DataFrame([
        ("2022-01-01", "brent", "quoc_te", "eia", 10000),
        ("2022-01-01", "gasoline_us", "my", "eia", 15000),
        ("2022-01-01", "diesel_us", "my", "eia", 16000),
        ("2022-01-01", "e5_ron92", "viet_nam", "pvoil", 20000),
        ("2022-01-01", "diesel_vn", "viet_nam", "pvoil", 21000),
        ("2022-01-01", "diesel_vn", "viet_nam", "khac", 99999),
        ("2018-08-01", "brent", "quoc_te", "eia", 99999),
    ], columns=["ngay", "ma_chuoi", "thi_truong", "nguon", "gia_vnd_lit"])
    ve = VeBieuDo(SimpleNamespace(bang_gia=SimpleNamespace(df=df)), cau_hinh)
    luu_hinh = ve._luu_hinh
    cac_duong = []

    def ghi_nhan(fig, *args, **kwargs):
        cac_duong.extend(duong.get_ydata().tolist() for duong in fig.axes[0].lines)
        return luu_hinh(fig, *args, **kwargs)

    monkeypatch.setattr(ve, "_luu_hinh", ghi_nhan)
    tep = ve.ve_dien_bien_gia(tmp_path)
    assert tep.is_file()
    assert sorted(cac_duong) == [[10000], [15000], [16000], [20000], [21000]]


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
