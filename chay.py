"""Điểm vào CLI; điều phối và lưu kết quả, không chứa thuật toán phân tích."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
import json
import time
import numpy as np
import pandas as pd

from src.gia_xang_dau.cau_hinh import CauHinh
from src.gia_xang_dau.phan_tich import PhanTichGia
from src.gia_xang_dau.lop_co_so import DoAnError, DuLieuKhongHopLeError
from src.gia_xang_dau.nap import BoNapDuLieu
from src.gia_xang_dau.lam_sach import LamSachDuLieu, GhepDuLieu
from src.gia_xang_dau.phan_tich import BangGia
import logging

logger = logging.getLogger(__name__)



def _luu_csv(df: pd.DataFrame, duong_dan: str | Path) -> None:
    """Lưu bảng CSV vào đường dẫn được chỉ định."""

    if isinstance(duong_dan, str):
        if not duong_dan.strip():
            raise DuLieuKhongHopLeError(
                "Đường dẫn lưu tệp không hợp lệ"
            )
        tep_dich = Path(duong_dan)

    elif isinstance(duong_dan, Path):
        tep_dich = duong_dan

    else:
        raise DuLieuKhongHopLeError(
            "Đường dẫn lưu tệp không hợp lệ"
        )

    cac_phan = {
        phan.lower() for phan in tep_dich.resolve().parts
    }

    if "raw" in cac_phan or "external" in cac_phan:
        raise DuLieuKhongHopLeError(
            f"Không được phép ghi dữ liệu vào thư mục raw hoặc external: {tep_dich}"
        )

    if tep_dich.exists() and tep_dich.is_dir():
        raise DuLieuKhongHopLeError(
            f"Đường dẫn đích là thư mục, không phải tệp: {tep_dich}"
        )

    try:
        tep_dich.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(tep_dich, index=False, encoding="utf-8")

    except OSError as err:
        raise DoAnError(
            f"Lỗi khi lưu tệp CSV {tep_dich}: {err}"
        ) from err
    


def chay_nap(cau_hinh: CauHinh) -> pd.DataFrame:
    """Chạy giai đoạn nạp.

    Tham số:
        cau_hinh: Đối tượng CauHinh dùng chung.

    Trả về:
        DataFrame raw.

    Ngoại lệ:
        DoAnError: Khi giai đoạn không hoàn thành; main xử lý ở ranh giới CLI.
    """
    if not isinstance(cau_hinh, CauHinh):
        raise DuLieuKhongHopLeError("Cấu hình không hợp lệ")

    goc = Path(__file__).resolve().parent
    try:
        muc_duong_dan = cau_hinh["duong_dan"]
        thu_muc_du_lieu = goc / muc_duong_dan.get("du_lieu", "data")
        tep_bang_tho = goc / muc_duong_dan.get("interim", "data/interim/bang_tho.csv")
    except (KeyError, TypeError):
        thu_muc_du_lieu = goc / "data"
        tep_bang_tho = thu_muc_du_lieu / "interim/bang_tho.csv"

    logger.info("Bắt đầu giai đoạn nạp dữ liệu từ %s", thu_muc_du_lieu)
    bo_nap = BoNapDuLieu.tu_cau_hinh(thu_muc_du_lieu, cau_hinh)
    df_raw = bo_nap.doc_tat_ca()

    _luu_csv(df_raw, tep_bang_tho)
    logger.info(
        "Hoàn thành giai đoạn nạp: %d dòng, đã lưu tại %s",
        len(df_raw),
        tep_bang_tho,
    )
    return df_raw
    
    
        


def chay_lam_sach(cau_hinh: CauHinh) -> pd.DataFrame:
    """Chạy giai đoạn làm sạch.

    Tham số:
        cau_hinh: Đối tượng CauHinh dùng chung.

    Trả về:
        DataFrame sạch.

    Ngoại lệ:
        DoAnError: Khi giai đoạn không hoàn thành; main xử lý ở ranh giới CLI.
    """
    if not isinstance(cau_hinh, CauHinh):
        raise DuLieuKhongHopLeError("Cấu hình không hợp lệ")

    goc = Path(__file__).resolve().parent

    # 1. Lấy các đường dẫn từ cấu hình
    muc_duong_dan = cau_hinh["duong_dan"]
    tep_bang_tho = goc / muc_duong_dan["interim"]
    tep_bang_sach = goc / muc_duong_dan["bang_sach"]
    tep_dau_tho = goc / muc_duong_dan["dau_tho"]
    tep_thanh_pham = goc / muc_duong_dan["thanh_pham"]
    tep_audit = goc / muc_duong_dan["audit"]

    # 2. Đọc bảng thô
    if not tep_bang_tho.is_file():
        raise DoAnError(f"Không tìm thấy bảng thô: {tep_bang_tho}")

    logger.info("Bắt đầu giai đoạn làm sạch")

    try:
        df_tho = pd.read_csv(tep_bang_tho, dtype=str, keep_default_na=False)
    except (OSError, ValueError) as err:
        raise DoAnError(f"Lỗi khi đọc bảng thô: {err}") from err

    # 3. Khởi tạo bộ ghép và bộ làm sạch
    bo_ghep = GhepDuLieu(cau_hinh)
    bo_lam_sach = LamSachDuLieu(cau_hinh, bo_ghep)

    # 4. Chạy quy trình làm sạch
    df_sach, thong_ke, audit = bo_lam_sach.bao_cao_lam_sach(df_tho)

    # 5. Sử dụng BangGia để kiểm tra và phân chia bảng
    bang_gia = BangGia(df_sach, cau_hinh)

    df_sach = bang_gia.lay_tat_ca()
    df_dau_tho = bang_gia.lay_gia_dau_tho()
    df_thanh_pham = bang_gia.lay_gia_thanh_pham()

    # 6. Kiểm tra số dòng sau khi phân chia
    if len(df_dau_tho) + len(df_thanh_pham) != len(df_sach):
        raise DuLieuKhongHopLeError("Số dòng hai bảng chuyên biệt không khớp bảng sạch chung")

    # 7. Lưu các bảng kết quả
    _luu_csv(df_sach, tep_bang_sach)
    _luu_csv(df_dau_tho, tep_dau_tho)
    _luu_csv(df_thanh_pham, tep_thanh_pham)
    _luu_csv(audit, tep_audit)

    # 8. Ghi nhật ký
    logger.info("Số dòng bảng thô: %d", len(df_tho))
    logger.info("Số dòng bảng sạch: %d", len(df_sach))
    logger.info("Số dòng bảng dầu thô: %d", len(df_dau_tho))
    logger.info("Số dòng bảng thành phẩm: %d", len(df_thanh_pham))
    logger.info("Thống kê làm sạch: %s", thong_ke)
    logger.info("Hoàn thành giai đoạn làm sạch")

    return df_sach


def _tao_phan_tich(cau_hinh: CauHinh) -> PhanTichGia:
    """Tạo đối tượng phân tích từ bảng sạch.

    Tham số:
        cau_hinh: Đối tượng CauHinh dùng chung.

    Trả về:
        Đối tượng PhanTichGia.

    Ngoại lệ:
        DoAnError: Khi giai đoạn không hoàn thành; main xử lý ở ranh giới CLI.

    """
    tep = Path(__file__).resolve().parent / cau_hinh["duong_dan"]["bang_sach"]
    try:
        df = pd.read_csv(tep)
        # Phuc hoi kieu so; BangGia se phuc hoi kieu ngay
        for cot in [
            "gia_goc", "ty_gia", "gia_vnd_lit", "gpr",
            "vix", "stringency", "so_quoc_gia", "nam"
        ]:
            if cot in df:
                df[cot] = pd.to_numeric(df[cot])
    except (OSError, ValueError) as loi:
        raise DoAnError(f"Không đọc được bảng sạch {tep}: {loi}") from loi
    return PhanTichGia(BangGia(df, cau_hinh), cau_hinh)


def chay_phan_tich(cau_hinh: CauHinh) -> dict[str, object]:
    """Chạy giai đoạn phân tích.

    Tham số:
        cau_hinh: Đối tượng CauHinh dùng chung.

    Trả về:
        Dict kết quả phân tích.

    Ngoại lệ:
        DoAnError: Khi giai đoạn không hoàn thành; main xử lý ở ranh giới CLI.

    Gợi ý triển khai:
        Gọi các phép Q1–Q5; lưu bảng b1–b6 theo tên tệp trong bang_ket_qua của YAML (b6 là
            tuong_quan_bat_on()), lấy kết quả scalar.
    """
    phan_tich = _tao_phan_tich(cau_hinh)
    thu_muc = Path(__file__).resolve().parent / cau_hinh["duong_dan"]["bang_ket_qua"]
    ten_tep = cau_hinh["bang_ket_qua"]
    # Anh xa ten bang voi phuong thuc phan tich tuong ung
    cac_ham = {
        "mo_ta": lambda: phan_tich.thong_ke_mo_ta(
            cau_hinh["phan_tich"]["nhom_mo_ta"]
        ),
        "bien_dong": phan_tich.bien_dong_theo_su_kien,
        "ty_so": phan_tich.tinh_ty_so_bien_dong,
        "tuong_quan_gia": phan_tich.tuong_quan_gia,
        "tuong_quan_boi_canh": phan_tich.tuong_quan_boi_canh,
        "bat_on": phan_tich.tuong_quan_bat_on
    }
    cac_bang = {}
    for ten, ham in cac_ham.items():
        bang = ham()
        if not isinstance(bang, pd.DataFrame) or bang.empty:
            raise DoAnError(f"Chưa có bảng kết quả hợp lệ: {ten_tep[ten]}")
        cac_bang[ten] = bang
    ket_qua = phan_tich.tra_loi_cau_hoi()
    if not isinstance(ket_qua, dict) or len(ket_qua) < 3:
        raise DoAnError("Chưa có kết quả tổng hợp Q1–Q5 hợp lệ")
    # Chi luu khi da tinh xong ca sau bang va ket qua tong hop
    for ten, bang in cac_bang.items():
        _luu_csv(bang, thu_muc / ten_tep[ten])

    return ket_qua


def chay_bieu_do(cau_hinh: CauHinh) -> list[Path]:
    """Chạy giai đoạn vẽ.

    Tham số:
        cau_hinh: Đối tượng CauHinh dùng chung.

    Trả về:
        Danh sách Path.

    Ngoại lệ:
        DoAnError: Khi giai đoạn không hoàn thành; main xử lý ở ranh giới CLI.

    Gợi ý triển khai:
        Tạo VeBieuDo từ đối tượng phân tích; lưu năm hình theo cấu hình.
    """
    pass


def _chay_giai_doan(ten: str, cau_hinh: CauHinh) -> object:
    """Điều phối một giai đoạn.

    Tham số:
        ten: Mã nguồn hoặc tên giai đoạn.
        cau_hinh: Đối tượng CauHinh dùng chung.

    Trả về:
        Kết quả của giai đoạn.

    Ngoại lệ:
        DoAnError: Khi giai đoạn không hoàn thành; main xử lý ở ranh giới CLI.
    """
    cac_ham = {
        "nap": chay_nap,
        "lam-sach": chay_lam_sach,
        "phan-tich": chay_phan_tich,
        "bieu-do": chay_bieu_do
    }
    if ten not in cac_ham:
        raise DoAnError(f"Giai đoạn không hợp lệ: {ten}")
    bat_dau = time.perf_counter()
    logger.info("Bắt đầu giai đoạn %s", ten)
    ket_qua = cac_ham[ten](cau_hinh)
    # Khong bao thanh cong neu giai doan chua co ket qua
    if ket_qua is None:
        raise DoAnError(f"Giai đoạn {ten} chưa triển khai hoặc không có kết quả")
    logger.info(
        "Hoàn thành %s: %d phần tử, %.2f giây",
        ten,
        len(ket_qua),
        time.perf_counter() - bat_dau
    )
    print(f"[xong] {ten}")
    return ket_qua


def chay_tat_ca(cau_hinh: CauHinh) -> None:
    """Chạy toàn bộ pipeline offline.

    Tham số:
        cau_hinh: Đối tượng CauHinh dùng chung.

    Trả về:
        Không trả về giá trị.

    Ngoại lệ:
        DoAnError: Khi giai đoạn không hoàn thành; main xử lý ở ranh giới CLI.
    """
    bat_dau = time.perf_counter()
    goc = Path(__file__).resolve().parent
    duong_dan = cau_hinh["duong_dan"]
    # Chay lan luot cac giai doan voi cung mot cau hinh
    df_tho = _chay_giai_doan("nap", cau_hinh)
    df_sach = _chay_giai_doan("lam-sach", cau_hinh)
    ket_qua = _chay_giai_doan("phan-tich", cau_hinh)
    hinh = _chay_giai_doan("bieu-do", cau_hinh)
    # Tinh thong ke lam sach tu du lieu cua lan chay hien tai
    df_raw = pd.read_csv(goc / duong_dan["interim"],dtype=str,keep_default_na=False)
    thong_ke = LamSachDuLieu(cau_hinh, GhepDuLieu(cau_hinh)).thong_ke_lam_sach(df_raw, df_sach)
    # Chuyen kieu NumPy sang kieu Python de ghi JSON
    ket_qua = {
        k: v.item() if isinstance(v, np.generic) else v
        for k, v in ket_qua.items()
    }
    # JSON khong chap nhan NaN va Infinity theo hop dong dau ra
    ket_qua = {
        k: "khong_du_du_lieu"
        if v is None or (isinstance(v, float) and not np.isfinite(v))
        else v
        for k, v in ket_qua.items()
    }
    if any(not isinstance(v, (int, float, str)) for v in ket_qua.values()):
        raise DoAnError("Kết quả tóm tắt phải là giá trị vô hướng")

    # Tong hop dung 13 khoa theo hop dong cua project
    tom_tat = {
        "nhom": cau_hinh["nhom"],
        "thanh_vien": cau_hinh["thanh_vien"],
        "cau_hoi": cau_hinh["cau_hoi"],
        "nguon_du_lieu": list(cau_hinh["nguon"]),
        "so_dong_tho": len(df_tho),
        "so_dong_sach": len(df_sach),
        "thong_ke_lam_sach": {
            k: int(thong_ke[k])
            for k in cau_hinh["schema"]["audit"]
        },
        "ket_qua": ket_qua,
        "hinh": [
            str(Path(p).resolve().relative_to(goc))
            for p in hinh
        ],
        "bang": [
            str(Path(duong_dan["bang_ket_qua"]) / ten)
            for ten in cau_hinh["bang_ket_qua"].values()
        ] + [duong_dan["audit"]],
        "seed": cau_hinh.seed,
        "phien_ban_python": sys.version.split()[0],
        "thoi_gian_chay_giay": round(time.perf_counter() - bat_dau, 3)
    }

    tep = goc / duong_dan["tom_tat"]

    try:
        noi_dung = json.dumps(
            tom_tat,
            ensure_ascii=False,
            allow_nan=False,
            indent=2
        )

        tep.parent.mkdir(parents=True, exist_ok=True)
        tep.write_text(noi_dung + "\n", encoding="utf-8")

    except (OSError, ValueError, TypeError) as loi:
        raise DoAnError(f"Không lưu được tóm tắt {tep}: {loi}") from loi

    logger.info("Đã lưu tóm tắt tại %s", tep)
    


def main() -> int:
    """Điểm vào CLI, điều phối giai đoạn và xử lý ngoạ lệ."""
    bo_tham_so = argparse.ArgumentParser(description="Phân tích biến động giá xăng dầu")
    bo_tham_so.add_argument(
        "--giai-doan",
        choices=["nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"],
        default="tat-ca"
    )
    bo_tham_so.add_argument("--cau-hinh", default="cau_hinh.yaml")
    tham_so = bo_tham_so.parse_args()
    goc = Path(__file__).resolve().parent
    try:
        # 1. Doc cau hinh
        tep_cau_hinh = goc / tham_so.cau_hinh
        cau_hinh = CauHinh.tu_tep(tep_cau_hinh)
        # 2. Thiet lap logging
        tep_log = goc / cau_hinh["duong_dan"]["nhat_ky"]
        tep_log.parent.mkdir(parents=True, exist_ok=True)
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s - %(levelname)s - %(message)s",
            handlers=[
                logging.FileHandler(tep_log, encoding="utf-8"),
                logging.StreamHandler()
            ]
        )
        # 3. Chay giai doan tuong ung
        if tham_so.giai_doan == "tat-ca":
            chay_tat_ca(cau_hinh)
            print("[xong] tat-ca")
        else:
            _chay_giai_doan(tham_so.giai_doan, cau_hinh)
        return 0
    
    except DoAnError as err:
        logger.error("%s", err)
        return 1
    except Exception as err:
        logger.error("Lỗi không dự kiến: %s", err)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
