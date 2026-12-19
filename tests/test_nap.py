"""Kiểm thử giai đoạn nạp dữ liệu."""

from __future__ import annotations
import os
import stat
import shutil
import sys
from pathlib import Path

import pytest

THU_MUC_GOC = Path(__file__).resolve().parent.parent
if str(THU_MUC_GOC / "src") not in sys.path:
    sys.path.insert(0, str(THU_MUC_GOC / "src"))

from gia_xang_dau.cau_hinh import CauHinh  # noqa: E402
from gia_xang_dau.lop_co_so import (  # noqa: E402
    DoAnError,
    DuLieuKhongHopLeError,
    ThieuCotError,
)
from gia_xang_dau.nap import BoNapDuLieu, NapFRED, nap_du_lieu  # noqa: E402


def test_nap_du_lieu_hop_le() -> None:
    """Kiểm thử: Tạo fixture sáu nguồn nhỏ; kiểm tra bảy cột raw, tổng dòng và giữ token gốc."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    thu_muc_mau = THU_MUC_GOC / "tests" / "du_lieu_mau"

    bo_nap = BoNapDuLieu.tu_cau_hinh(thu_muc_mau, cau_hinh)
    tong_dong_ky_vong = sum(len(nguon.doc()) for nguon in bo_nap.cac_nguon)
    df = bo_nap.doc_tat_ca()

    # 1. Đúng 7 cột chuẩn schema.raw
    assert list(df.columns) == cau_hinh["schema"]["raw"]

    # 2. Đủ 6 nguồn và tổng số dòng bằng đúng tổng dòng của 6 nguồn thành phần
    assert set(df["nguon"]) == {
        "eia",
        "pvoil",
        "treasury",
        "gpr",
        "oxcgrt",
        "vix",
    }
    assert len(df) == tong_dong_ky_vong

    # 3. Giữ nguyên token gốc ('.', ô trống, chuỗi thập phân, nhãn cột gốc),
    #    không sinh chuỗi giả 'nan'
    assert {".", ""} <= set(df[df["nguon"] == "vix"]["gia_tri"])
    # Tỷ giá: đọc được tệp có BOM, lấy đủ 7 ngày, giữ chuỗi gốc của cột "Lần cuối"
    ty_gia = df[df["nguon"] == "treasury"]
    assert len(ty_gia) == 7
    assert "23,170.0" in set(ty_gia["gia_tri"])
    assert "2.096" in set(df[df["nguon"] == "eia"]["gia_tri"])
    assert "xang_e5_ron_92_ii" in set(df[df["nguon"] == "pvoil"]["chuoi"])
    assert int((df["gia_tri"] == "nan").sum()) == 0


def test_nap_du_lieu_thieu_tep(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Kiểm thử: Thiếu tệp nguồn đã cấu hình; dùng pytest.raises(DoAnError)."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    thu_muc_mau = THU_MUC_GOC / "tests" / "du_lieu_mau"
    monkeypatch.chdir(THU_MUC_GOC)

    # 1. Thư mục đầu vào trống hoàn toàn -> DoAnError
    with pytest.raises(DoAnError):
        BoNapDuLieu.tu_cau_hinh(tmp_path, cau_hinh).doc_tat_ca()

    with pytest.raises(DoAnError):
        nap_du_lieu(tmp_path)

    # 2. Lần lượt xóa từng nguồn trong bộ 6 nguồn fixture -> nguồn nào thiếu cũng báo DoAnError
    for ten_nguon, cau_hinh_nguon in cau_hinh["nguon"].items():
        ban_sao_mau = tmp_path / f"thieu_{ten_nguon}"
        shutil.copytree(thu_muc_mau, ban_sao_mau)

        duong_dan_nguon = ban_sao_mau / cau_hinh_nguon["tep"]
        assert duong_dan_nguon.exists(), (f"Thiếu fixture của nguồn {ten_nguon}")
        if duong_dan_nguon.is_dir():
            shutil.rmtree(duong_dan_nguon)
        else:
            duong_dan_nguon.unlink()

        with pytest.raises(DoAnError):
            nap_du_lieu(ban_sao_mau)


def test_nap_du_lieu_thieu_cot(tmp_path: Path) -> None:
    """Kiểm thử: Tệp PVOIL thiếu cột giá bắt buộc; nap_du_lieu báo ThieuCotError nêu tên cột."""
    thu_muc_mau = THU_MUC_GOC / "tests" / "du_lieu_mau"
    ban_sao_mau = tmp_path / "du_lieu_mau"
    shutil.copytree(thu_muc_mau, ban_sao_mau)

    # Ghi đè tệp PVOIL bằng tệp thiếu cột dau_do_0_05s_ii
    (ban_sao_mau / "raw" / "raw_pvoil_oilprice.csv").write_text(
        "date,xang_e5_ron_92_ii\n2022-03-01,25000\n",
        encoding="utf-8",
    )
    with pytest.raises(ThieuCotError, match="dau_do_0_05s_ii"):
        nap_du_lieu(ban_sao_mau)


def test_nap_du_lieu_vix_giu_token_thieu(tmp_path: Path) -> None:
    """Kiểm thử: NapFRED đọc fixture VIX đủ 8 dòng, giữ '.' và ô trống; tệp rỗng thì báo lỗi."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    tep_vix = THU_MUC_GOC / "tests" / "du_lieu_mau" / "external" / "vix.csv"

    # 1. Đọc đúng 7 cột schema.raw, đủ 8 dòng của fixture, nhãn chuỗi lấy từ YAML
    df = NapFRED(tep_vix, cau_hinh).doc()
    assert list(df.columns) == cau_hinh["schema"]["raw"]
    assert len(df) == 8
    assert set(df["chuoi"]) == {"VIXCLS"}
    assert set(df["khu_vuc"]) == {"toan_cau"}

    # 2. Hai dòng thiếu gốc vẫn giữ nguyên token để khâu làm sạch kiểm đếm
    assert int((df["gia_tri"] == ".").sum()) == 1
    assert int((df["gia_tri"] == "").sum()) == 1

    # 3. Tệp có BOM ở đầu vẫn đọc được tên cột (encoding utf-8-sig)
    tep_bom = tmp_path / "vix_bom.csv"
    tep_bom.write_text("observation_date,VIXCLS\n2022-02-24,30.32\n", encoding="utf-8-sig")
    assert len(NapFRED(tep_bom, cau_hinh).doc()) == 1

    # 4. Tệp rỗng hoàn toàn -> DoAnError (không đọc được);
    #    tệp chỉ có dòng tiêu đề -> 0 dòng, BoNapDuLieu.doc_tat_ca sẽ chặn nguồn rỗng
    tep_rong = tmp_path / "vix_rong.csv"
    tep_rong.write_text("", encoding="utf-8")
    with pytest.raises(DoAnError):
        NapFRED(tep_rong, cau_hinh).doc()

    tep_chi_tieu_de = tmp_path / "vix_chi_tieu_de.csv"
    tep_chi_tieu_de.write_text("observation_date,VIXCLS\n", encoding="utf-8")
    assert NapFRED(tep_chi_tieu_de, cau_hinh).doc().empty
