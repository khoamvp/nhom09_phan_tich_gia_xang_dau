"""Kiểm thử giai đoạn nạp dữ liệu."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

THU_MUC_GOC = Path(__file__).resolve().parent.parent
THU_MUC_MAU = THU_MUC_GOC / "tests" / "du_lieu_mau"
if str(THU_MUC_GOC / "src") not in sys.path:
    sys.path.insert(0, str(THU_MUC_GOC / "src"))

from gia_xang_dau.cau_hinh import CauHinh  # noqa: E402
from gia_xang_dau.lop_co_so import DoAnError, ThieuCotError  # noqa: E402
from gia_xang_dau.nap import nap_du_lieu  # noqa: E402


def test_nap_du_lieu_hop_le() -> None:
    """Kiểm tra số dòng từng nguồn, bảy cột và các giá trị gốc của bộ mẫu."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    df = nap_du_lieu(THU_MUC_MAU)

    assert list(df.columns) == cau_hinh["schema"]["raw"]
    assert df["nguon"].value_counts().to_dict() == {
        "eia": 35, "pvoil": 12, "treasury": 7, "gpr": 5, "oxcgrt": 4, "vix": 8,
    }
    vix = df.loc[df["nguon"] == "vix", "gia_tri"]
    assert (vix == ".").sum() == 1
    assert (vix == "").sum() == 1
    assert "23,170.0" in set(df.loc[df["nguon"] == "treasury", "gia_tri"])
    assert "2.096" in set(df.loc[df["nguon"] == "eia", "gia_tri"])
    assert "xang_e5_ron_92_ii" in set(df.loc[df["nguon"] == "pvoil", "chuoi"])
    assert not (df["gia_tri"] == "nan").any()


def test_nap_du_lieu_thieu_tep(tmp_path: Path) -> None:
    """Thư mục trống không có tệp nguồn phải phát sinh DoAnError."""
    with pytest.raises(DoAnError):
        nap_du_lieu(tmp_path)


def test_nap_du_lieu_thieu_cot(tmp_path: Path) -> None:
    """Kiểm thử: Tệp PVOIL thiếu cột giá bắt buộc; nap_du_lieu báo ThieuCotError nêu tên cột."""
    ban_sao_mau = tmp_path / "du_lieu_mau"
    shutil.copytree(THU_MUC_MAU, ban_sao_mau)

    # Ghi đè tệp PVOIL bằng tệp thiếu cột dau_do_0_05s_ii
    (ban_sao_mau / "raw" / "raw_pvoil_oilprice.csv").write_text(
        "date,xang_e5_ron_92_ii\n2022-03-01,25000\n",
        encoding="utf-8",
    )
    with pytest.raises(ThieuCotError, match="dau_do_0_05s_ii"):
        nap_du_lieu(ban_sao_mau)
