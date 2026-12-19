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


class _BangGiaGia:
    """Bảng giá giả cho H1: chỉ có hai phương thức H1 cần, lọc phạm vi dùng đúng hàm thật."""

    def __init__(self, df: pd.DataFrame, cau_hinh: CauHinh) -> None:
        self.df = df
        self.cau_hinh = cau_hinh

    def lay_tat_ca(self) -> pd.DataFrame:
        return self.df.copy()

    lay_trong_pham_vi = BangGia.lay_trong_pham_vi


def test_ve_dien_bien_gia_bang_doc(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """H1 vẽ hai ô (xăng, diesel), mỗi ô Brent + Mỹ + VN theo VND/lít; bỏ giá ngoài phạm vi."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    df = pd.DataFrame([
        ("2022-01-01", "brent", "quoc_te", "eia", 10000),
        ("2022-01-01", "gasoline_us", "my", "eia", 15000),
        ("2022-01-01", "diesel_us", "my", "eia", 16000),
        ("2022-01-01", "e5_ron92", "viet_nam", "pvoil", 20000),
        ("2022-01-01", "diesel_vn", "viet_nam", "pvoil", 21000),
        ("2018-08-01", "brent", "quoc_te", "eia", 99999),
    ], columns=["ngay", "ma_chuoi", "thi_truong", "nguon", "gia_vnd_lit"])
    df["ngay"] = pd.to_datetime(df["ngay"])
    ve = VeBieuDo(SimpleNamespace(bang_gia=_BangGiaGia(df, cau_hinh)), cau_hinh)
    luu_hinh = ve._luu_hinh
    cac_duong = []

    def ghi_nhan(fig, *args, **kwargs):
        for o in fig.axes:
            cac_duong.extend(duong.get_ydata().tolist() for duong in o.lines)
        return luu_hinh(fig, *args, **kwargs)

    monkeypatch.setattr(ve, "_luu_hinh", ghi_nhan)
    tep = ve.ve_dien_bien_gia(tmp_path)
    assert tep.is_file()
    # Brent có ở cả hai ô; giá đệm 2018-08-01 (99999) nằm ngoài phạm vi nên không được vẽ
    assert sorted(cac_duong) == [[10000], [10000], [15000], [16000], [20000], [21000]]


def test_ve_bieu_do_tao_png(tmp_path: Path) -> None:
    """ve_bieu_do tạo đủ 5 PNG đúng tên trong YAML, chỉ ghi trong thư mục được truyền."""
    cac_hinh = ve_bieu_do(tao_bang_thang(CAU_HINH), tmp_path)

    assert sorted(p.name for p in cac_hinh) == sorted(CAU_HINH["bieu_do"]["ten_tep"].values())
    for duong_dan in cac_hinh:
        assert duong_dan.parent == tmp_path
        assert duong_dan.read_bytes()[:8] == DAU_TEP_PNG
    assert len(list(tmp_path.iterdir())) == 5  # không ghi thêm tệp nào


def test_ve_bieu_do_du_lieu_rong(tmp_path: Path) -> None:
    """Bảng rỗng -> DuLieuKhongHopLeError, không tạo hình nào."""
    df_rong = pd.DataFrame(columns=CAU_HINH["schema"]["sach"])

    with pytest.raises(DuLieuKhongHopLeError):
        ve_bieu_do(df_rong, tmp_path)
    assert list(tmp_path.iterdir()) == []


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
