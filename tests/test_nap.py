"""Kiểm thử giai đoạn nạp dữ liệu."""

from __future__ import annotations

import shutil
import struct
import sys
from pathlib import Path

import pandas as pd
import pytest

THU_MUC_GOC = Path(__file__).resolve().parent.parent
if str(THU_MUC_GOC / "src") not in sys.path:
    sys.path.insert(0, str(THU_MUC_GOC / "src"))

from gia_xang_dau.cau_hinh import CauHinh  # noqa: E402
from gia_xang_dau.lop_co_so import ThieuCotError  # noqa: E402
from gia_xang_dau.nap import BoNapDuLieu, NapGiaVietNam, nap_du_lieu  # noqa: E402


def _biff_record(rec_id: int, payload: bytes = b"") -> bytes:
    """Đóng gói một bản ghi nhị phân BIFF8 cho tệp Excel .xls mẫu."""
    return struct.pack("<HH", rec_id, len(payload)) + payload


def _tao_bytes_xls_mau(
    cac_dong: list[tuple[str, str]], ten_sheet: str = "Sheet1"
) -> bytes:
    """Tạo nội dung tệp .xls BIFF8 tối thiểu chứa các bản ghi gốc của GPR."""
    wb = bytearray()
    wb += _biff_record(
        0x0809, struct.pack("<HHHHII", 0x0600, 0x0005, 0x0DBB, 1996, 0, 6)
    )
    wb += _biff_record(0x0042, struct.pack("<H", 1200))
    for _ in range(16):
        wb += _biff_record(0x00E0, b"\x00" * 20)
    vi_tri_bs = len(wb)
    ten_bytes = ten_sheet.encode("ascii")
    wb += _biff_record(
        0x0085, struct.pack("<IBBBB", 0, 0, 0, len(ten_bytes), 0) + ten_bytes
    )
    wb += _biff_record(0x000A)
    struct.pack_into("<I", wb, vi_tri_bs + 4, len(wb))

    ws = bytearray()
    ws += _biff_record(
        0x0809, struct.pack("<HHHHII", 0x0600, 0x0010, 0x0DBB, 1996, 0, 6)
    )
    ws += _biff_record(
        0x0200, struct.pack("<IIHHH", 0, len(cac_dong), 0, len(cac_dong[0]), 0)
    )
    for chi_so_dong, dong in enumerate(cac_dong):
        for chi_so_cot, gia_tri in enumerate(dong):
            vb = str(gia_tri).encode("ascii")
            ws += _biff_record(
                0x0204,
                struct.pack("<HHHHB", chi_so_dong, chi_so_cot, 0, len(vb), 0) + vb,
            )
    ws += _biff_record(0x000A)

    luong = bytes(wb + ws)
    so_sector = max(8, (len(luong) + 511) // 512)
    luong_dem = luong.ljust(so_sector * 512, b"\x00")

    hdr = bytearray(512)
    hdr[0:8] = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
    struct.pack_into("<HH", hdr, 24, 0x003E, 0x0003)
    struct.pack_into("<HH", hdr, 28, 0xFFFE, 9)
    struct.pack_into("<I", hdr, 32, 6)
    struct.pack_into("<III", hdr, 44, 1, 1, 0)
    struct.pack_into("<IIII", hdr, 56, 0x1000, 0xFFFFFFFE, 0, 0xFFFFFFFE)
    hdr[76:512] = b"\xff" * (512 - 76)
    struct.pack_into("<I", hdr, 76, 0)

    fat = [0xFFFFFFFF] * 128
    fat[0] = 0xFFFFFFFD
    fat[1] = 0xFFFFFFFE
    for idx in range(so_sector - 1):
        fat[2 + idx] = 2 + idx + 1
    fat[2 + so_sector - 1] = 0xFFFFFFFE
    fat_bytes = struct.pack("<128I", *fat)

    def _muc_thu_muc(
        ten: str, loai: int, con_id: int, sector_dau: int, kich_thuoc: int
    ) -> bytes:
        muc = bytearray(128)
        ten_u16 = (ten + "\x00").encode("utf-16le") if ten else b""
        muc[0 : len(ten_u16)] = ten_u16
        struct.pack_into(
            "<HBBIII",
            muc,
            64,
            len(ten_u16),
            loai,
            1,
            0xFFFFFFFF,
            0xFFFFFFFF,
            con_id,
        )
        struct.pack_into("<II", muc, 116, sector_dau, kich_thuoc)
        return bytes(muc)

    dir_bytes = (
        _muc_thu_muc("Root Entry", 5, 1, 0xFFFFFFFE, 0)
        + _muc_thu_muc("Workbook", 2, 0xFFFFFFFF, 2, len(luong_dem))
        + _muc_thu_muc("", 0, 0xFFFFFFFF, 0, 0)
        + _muc_thu_muc("", 0, 0xFFFFFFFF, 0, 0)
    )
    return bytes(hdr) + fat_bytes + dir_bytes + luong_dem


def _chuan_bi_du_sau_nguon_mau(
    thu_muc_dich: Path, cau_hinh: CauHinh
) -> Path:
    """Sao chép fixture sẵn có và bổ sung lát cắt dữ liệu gốc cho nguồn tra cứu nếu thiếu."""
    thu_muc_mau = THU_MUC_GOC / "tests" / "du_lieu_mau"
    ban_sao = thu_muc_dich / "du_lieu_mau"
    shutil.copytree(thu_muc_mau, ban_sao)

    cfg_nguon = cau_hinh["nguon"]
    assert isinstance(cfg_nguon, dict)

    # Bổ sung lát cắt dữ liệu thật của Treasury nếu nhánh chưa có sẵn fixture này
    tep_ty_gia = ban_sao / cfg_nguon["treasury"]["tep"]
    if not tep_ty_gia.exists():
        tep_ty_gia.parent.mkdir(parents=True, exist_ok=True)
        tep_ty_gia.write_text(
            "Record Date,Country - Currency Description,Exchange Rate,Effective Date\n"
            "2026-09-30,Afghanistan-Afghani,65.15,2026-09-30\n"
            "2026-09-30,Vietnam-Dong,25959.0,2026-09-30\n"
            "2026-06-30,Vietnam-Dong,26255.0,2026-06-30\n"
            "2026-03-31,Vietnam-Dong,26323.0,2026-03-31\n"
            "2025-12-31,Vietnam-Dong,26295.0,2025-12-31\n"
            "2025-09-30,Vietnam-Dong,26425.0,2025-09-30\n",
            encoding="utf-8",
        )

    # Bổ sung lát cắt dữ liệu thật của GPR (.xls) nếu nhánh chưa có sẵn fixture này
    tep_gpr = ban_sao / cfg_nguon["gpr"]["tep"]
    if not tep_gpr.exists():
        tep_gpr.parent.mkdir(parents=True, exist_ok=True)
        ten_sheet = str(cfg_nguon["gpr"].get("sheet") or "Sheet1")
        tep_gpr.write_bytes(
            _tao_bytes_xls_mau(
                [
                    ("DAY", "GPRD"),
                    ("19850101", "230.0394287109375"),
                    ("19850102", "115.67697143554688"),
                    ("19850103", "97.42845916748047"),
                    ("19850104", "157.36663818359375"),
                    ("19850105", "81.36131286621094"),
                ],
                ten_sheet=ten_sheet,
            )
        )

    # Bổ sung lát cắt dữ liệu thật của OxCGRT nếu nhánh chưa có sẵn fixture này
    tep_oxcgrt = ban_sao / cfg_nguon["oxcgrt"]["tep"]
    if not tep_oxcgrt.exists():
        tep_oxcgrt.parent.mkdir(parents=True, exist_ok=True)
        tep_oxcgrt.write_text(
            "CountryName,CountryCode,RegionName,RegionCode,Jurisdiction,"
            "Date,StringencyIndex_Average\n"
            "Aruba,ABW,,,NAT_TOTAL,20200101,0.00\n"
            "Aruba,ABW,,,NAT_TOTAL,20200102,0.00\n"
            "Aruba,ABW,,,NAT_TOTAL,20200103,0.00\n"
            "Vietnam,VNM,,,NAT_TOTAL,20200401,85.19\n"
            "United States,USA,California,US_CA,STATE_TOTAL,20200401,75.00\n",
            encoding="utf-8",
        )

    return ban_sao


def test_nap_du_lieu_hop_le(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Kiểm thử: Tạo fixture sáu nguồn nhỏ; kiểm tra bảy cột raw, tổng dòng và giữ token gốc."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    thu_muc_mau = _chuan_bi_du_sau_nguon_mau(tmp_path, cau_hinh)

    bo_nap = BoNapDuLieu.tu_cau_hinh(thu_muc_mau, cau_hinh)
    so_dong_tung_nguon = {
        nguon.ten: len(nguon.doc()) for nguon in bo_nap.cac_nguon
    }
    df_tho = bo_nap.doc_tat_ca()

    # 1. Đúng schema 7 cột raw theo cấu hình
    cot_raw = cau_hinh["schema"]["raw"]
    assert list(df_tho.columns) == cot_raw

    # 2. Đủ 6 nguồn dữ liệu và tổng số dòng khớp tổng từng bộ nạp thành phần
    thu_tu_nguon = list(dict.fromkeys(df_tho["nguon"].tolist()))
    assert thu_tu_nguon == [
        "eia",
        "pvoil",
        "petrolimex",
        "treasury",
        "gpr",
        "oxcgrt",
    ]
    assert len(df_tho) == sum(so_dong_tung_nguon.values())

    # 3. Kiểm tra riêng fixture JSON EIA nhiều trang (page_001.json + page_002.json)
    df_eia = df_tho[df_tho["nguon"] == "eia"]
    assert len(df_eia) == 10
    assert set(df_eia["tep"]) == {"page_001.json", "page_002.json"}
    assert set(df_eia["khu_vuc"]) == {"europe", "new_york_harbor"}
    assert {"2.096", "72.28", "78.22"}.issubset(set(df_eia["gia_tri"]))
    assert set(df_eia["don_vi"]) == {"$/GAL", "$/BBL"}

    # 4. Giữ nguyên token gốc (nhãn cột gốc, token NA, không sinh chuỗi giả 'nan')
    df_petro = df_tho[df_tho["nguon"] == "petrolimex"]
    assert int((df_petro["gia_tri"] == "NA").sum()) == 4
    assert int((df_tho["gia_tri"] == "nan").sum()) == 0
    assert int((df_tho["ngay"] == "nan").sum()) == 0
    assert {"xang_e5_ron_92_ii", "dau_do_0_05s_ii"} == set(
        df_tho[df_tho["nguon"] == "pvoil"]["chuoi"]
    )

    # 5. Nếu wrapper public nap_du_lieu đã cài đặt, kết quả phải khớp BoNapDuLieu
    monkeypatch.chdir(THU_MUC_GOC)
    df_public = nap_du_lieu(thu_muc_mau)
    if df_public is not None:
        pd.testing.assert_frame_equal(df_public, df_tho)


@pytest.mark.skip(reason="Chưa cài đặt phần test thiếu tệp của Đạt")
def test_nap_du_lieu_thieu_tep() -> None:
    """Kiểm thử: Thiếu tệp nguồn đã cấu hình; dùng pytest.raises(DoAnError)."""
    pass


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

    # 5. Khi wrapper public nap_du_lieu đã cài đặt, kiểm tra luôn qua nap_du_lieu
    ban_sao_mau = _chuan_bi_du_sau_nguon_mau(tmp_path / "thieu_cot_all", cau_hinh)
    monkeypatch.chdir(THU_MUC_GOC)
    if nap_du_lieu(ban_sao_mau) is not None:
        (ban_sao_mau / "raw" / "raw_pvoil_oilprice.csv").write_text(
            "date,xang_e5_ron_92_ii\n2022-03-01,25000\n",
            encoding="utf-8",
        )
        with pytest.raises(ThieuCotError, match="dau_do_0_05s_ii"):
            nap_du_lieu(ban_sao_mau)
