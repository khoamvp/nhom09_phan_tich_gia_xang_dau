"""Kiểm thử giai đoạn nạp dữ liệu."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

THU_MUC_GOC = Path(__file__).resolve().parent.parent
if str(THU_MUC_GOC / "src") not in sys.path:
    sys.path.insert(0, str(THU_MUC_GOC / "src"))

from gia_xang_dau.cau_hinh import CauHinh  # noqa: E402
from gia_xang_dau.lop_co_so import ThieuCotError, DoAnError  # noqa: E402
from gia_xang_dau.nap import BoNapDuLieu, NapGiaVietNam, nap_du_lieu  # noqa: E402


@pytest.mark.skip(reason="Chưa cài đặt phần BoNapDuLieu tổng hợp sáu nguồn")
def test_nap_du_lieu_hop_le() -> None:
    """Kiểm thử: Tạo fixture sáu nguồn nhỏ; kiểm tra bảy cột raw, tổng dòng và giữ token gốc."""
    pass


@pytest.mark.skip(reason="Chưa cài đặt phần ba bảng tra cứu và test thiếu tệp")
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
        if duong_dan_nguon.is_dir():
            shutil.rmtree(duong_dan_nguon)
        elif duong_dan_nguon.exists():
            duong_dan_nguon.unlink()

        with pytest.raises(DoAnError):
            nap_du_lieu(ban_sao_mau)


def test_nap_du_lieu_thieu_cot(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Kiểm thử: Tệp có thiếu cột cần đọc; kiểm tra ThieuCotError."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    thu_muc_mau = THU_MUC_GOC / "tests" / "du_lieu_mau"

    # 1. Xác nhận hai fixture giá Việt Nam hợp lệ đọc đúng schema thô 7 cột và giữ token gốc
    df_pvoil = NapGiaVietNam(
        "pvoil", thu_muc_mau / "raw" / "raw_pvoil_oilprice.csv", cau_hinh
    ).doc()
    df_petro = NapGiaVietNam(
        "petrolimex", thu_muc_mau / "raw" / "raw_petrolimex_oilprice.csv", cau_hinh
    ).doc()

    cot_raw = cau_hinh["schema"]["raw"]
    assert list(df_pvoil.columns) == cot_raw
    assert list(df_petro.columns) == cot_raw
    assert len(df_pvoil) == 12
    assert len(df_petro) == 12
    assert set(df_pvoil["khu_vuc"]) == {"khong_ro"}
    assert set(df_petro["khu_vuc"]) == {"zone1"}
    assert int((df_petro["gia_tri"] == "NA").sum()) == 4
    assert int((df_petro["gia_tri"] == "nan").sum()) == 0

    # 2. Thiếu cột giá bắt buộc ở PVOIL -> ThieuCotError nêu rõ nguồn và cột thiếu
    tep_pvoil_loi = tmp_path / "pvoil_thieu_cot.csv"
    tep_pvoil_loi.write_text(
        "date,xang_e5_ron_92_ii\n2022-03-01,25000\n",
        encoding="utf-8",
    )
    with pytest.raises(ThieuCotError, match="pvoil.*dau_do_0_05s_ii"):
        NapGiaVietNam("pvoil", tep_pvoil_loi, cau_hinh).doc()

    # 3. Thiếu cột giá vùng 1 bắt buộc ở Petrolimex -> ThieuCotError
    tep_petro_loi = tmp_path / "petrolimex_thieu_cot.csv"
    tep_petro_loi.write_text(
        "date,xang_e5_ron_92_ii_zone1_price\n2024-02-22,22470\n",
        encoding="utf-8",
    )
    with pytest.raises(ThieuCotError, match="petrolimex.*do_0_05s_ii_zone1_price"):
        NapGiaVietNam("petrolimex", tep_petro_loi, cau_hinh).doc()

    # 4. Thiếu cột ngày bắt buộc -> ThieuCotError
    tep_thieu_ngay = tmp_path / "pvoil_thieu_ngay.csv"
    tep_thieu_ngay.write_text(
        "xang_e5_ron_92_ii,dau_do_0_05s_ii\n25000,21000\n",
        encoding="utf-8",
    )
    with pytest.raises(ThieuCotError, match="date"):
        NapGiaVietNam("pvoil", tep_thieu_ngay, cau_hinh).doc()

    # 5. Khi BoNapDuLieu và đủ 6 nguồn fixture đã tích hợp, kiểm tra luôn qua hàm public nap_du_lieu
    bo_nap = BoNapDuLieu.tu_cau_hinh(thu_muc_mau, cau_hinh)
    if bo_nap is not None and (thu_muc_mau / "external").exists():
        ban_sao_mau = tmp_path / "du_lieu_mau"
        shutil.copytree(thu_muc_mau, ban_sao_mau)
        (ban_sao_mau / "raw" / "raw_pvoil_oilprice.csv").write_text(
            "date,xang_e5_ron_92_ii\n2022-03-01,25000\n",
            encoding="utf-8",
        )
        monkeypatch.chdir(THU_MUC_GOC)
        with pytest.raises(ThieuCotError, match="dau_do_0_05s_ii"):
            nap_du_lieu(ban_sao_mau)
