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
from gia_xang_dau.phan_tich import BangGia  # noqa: E402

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
    cau_hinh["bieu_do"]["ten_tep"]["dien_bien"] = "dien_bien_thu.png"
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
    assert tep == tmp_path / "dien_bien_thu.png"
    assert tep.is_file()
    # Brent có ở cả hai ô; giá đệm 2018-08-01 (99999) nằm ngoài phạm vi nên không được vẽ
    assert sorted(cac_duong) == [[10000], [10000], [15000], [16000], [20000], [21000]]


def test_ve_bieu_do_tao_png(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Vẽ đủ năm PNG theo YAML trong thư mục mới và kiểm tra ghi chú H5."""
    ghi_chu = []
    luu_hinh = VeBieuDo._luu_hinh

    def ghi_nhan(self, fig, thu_muc_ra, ma_hinh):
        if ma_hinh == "tuong_quan_gia":
            ghi_chu.extend(fig.axes[0].get_xlabel().splitlines()[1:])
        return luu_hinh(self, fig, thu_muc_ra, ma_hinh)

    monkeypatch.setattr(VeBieuDo, "_luu_hinh", ghi_nhan)
    monkeypatch.chdir(tmp_path)
    thu_muc = tmp_path / "hinh"
    cac_hinh = ve_bieu_do(tao_bang_thang(CAU_HINH), thu_muc)

    assert sorted(p.name for p in cac_hinh) == sorted(CAU_HINH["bieu_do"]["ten_tep"].values())
    assert set(tmp_path.iterdir()) == {thu_muc}
    assert set(thu_muc.iterdir()) == set(cac_hinh)
    for tep in cac_hinh:
        assert tep.read_bytes().startswith(DAU_TEP_PNG)

    # Hệ số Q5 làm tròn hai chữ số từ bộ mẫu 15 tháng.
    assert set(ghi_chu) == {
        "Xăng: Cùng tháng (r = 0.98) | Việt Nam tháng này và Mỹ tháng trước (r = -0.35)",
        "Dầu diesel: Cùng tháng (r = 0.98) | Việt Nam tháng này và Mỹ tháng trước (r = -0.34)",
    }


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


def test_h5_ten_tep_va_ghi_chu(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """H5 dùng tên tệp cấu hình và gắn đúng tên nhiên liệu cho từng dòng B4."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    cau_hinh["bieu_do"]["ten_tep"]["tuong_quan_gia"] = "tuong_quan_thu.png"
    b4 = pd.DataFrame([
        ("diesel_us", 0.77, 0.51),
        ("gasoline_us", 0.68, 0.50),
    ], columns=["chuoi_my", "pearson_r", "pearson_tre_1_thang"])
    b6 = pd.DataFrame([("gpr", "xang", "my", 0.16)],
                      columns=["chi_so", "nhom_nhien_lieu", "thi_truong", "pearson_r"])
    ve = VeBieuDo(SimpleNamespace(tuong_quan_gia=lambda: b4, tuong_quan_bat_on=lambda: b6),
                  cau_hinh)
    luu_hinh = ve._luu_hinh
    ghi_chu = []

    def ghi_nhan(fig, *args, **kwargs):
        ghi_chu.extend(fig.axes[0].get_xlabel().splitlines())
        return luu_hinh(fig, *args, **kwargs)

    monkeypatch.setattr(ve, "_luu_hinh", ghi_nhan)
    tep = ve.ve_tuong_quan_gia(tmp_path)
    assert tep == tmp_path / "tuong_quan_thu.png"
    assert tep.is_file()
    assert ghi_chu[1:] == [
        "Dầu diesel: Cùng tháng (r = 0.77) | Việt Nam tháng này và Mỹ tháng trước (r = 0.51)",
        "Xăng: Cùng tháng (r = 0.68) | Việt Nam tháng này và Mỹ tháng trước (r = 0.50)",
    ]
