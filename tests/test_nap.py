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
from gia_xang_dau.lop_co_so import ThieuCotError, DoAnError  # noqa: E402
from gia_xang_dau.nap import BoNapDuLieu, NapGiaVietNam, nap_du_lieu  # noqa: E402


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
        "petrolimex",
        "treasury",
        "gpr",
        "oxcgrt",
    }
    assert len(df) == tong_dong_ky_vong

    # 3. Giữ nguyên token gốc ('NA', chuỗi thập phân, nhãn cột gốc), không sinh chuỗi giả 'nan'
    assert "NA" in set(df[df["nguon"] == "petrolimex"]["gia_tri"])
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
            for muc in [duong_dan_nguon, *duong_dan_nguon.rglob("*")]: 
                os.chmod(muc, stat.S_IWRITE)
                """Giải thích:
                - rglob("*"): tìm mọi file và thư mục con ở mọi cấp
                -[duong_dan_nguon, *...]:
                    +Tạo một danh sách gồm chính thư mục gốc và tất cả những gì nằm bên trong nó. 
                    +Dấu * có tác dụng trải kết quả của rglob vào danh sách
                -os.chmod(muc, stat.S_IWRITE) cho phép ghi vào từng mục (giống bỏ read-only trên file trong window)."""
                
            shutil.rmtree(duong_dan_nguon)
        else:
            os.chmod(duong_dan_nguon, stat.S_IWRITE)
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

    # 5. Kiểm tra qua hàm public nap_du_lieu
    monkeypatch.chdir(THU_MUC_GOC)

    assert (thu_muc_mau / "external").exists(), "Thiếu thư mục external"
    assert nap_du_lieu(thu_muc_mau) is not None, "Bộ nạp không trả về dữ liệu"

    ban_sao_mau = tmp_path / "du_lieu_mau"

    shutil.copytree(thu_muc_mau, ban_sao_mau)

    (ban_sao_mau / "raw" / "raw_pvoil_oilprice.csv").write_text(
        "date,xang_e5_ron_92_ii\n2022-03-01,25000\n",
        encoding="utf-8",
    )

    with pytest.raises(ThieuCotError, match="dau_do_0_05s_ii"):
        nap_du_lieu(ban_sao_mau)