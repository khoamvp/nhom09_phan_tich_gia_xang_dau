"""Điểm vào CLI; điều phối và lưu kết quả, không chứa thuật toán phân tích."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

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

    Gợi ý triển khai:
        Đọc interim đúng kiểu raw, gọi bao_cao_lam_sach(); lưu bảng chung, hai bảng chuyên biệt
            và bảng thống kê.
    """
def chay_lam_sach(cau_hinh: CauHinh) -> pd.DataFrame:
    """Chạy giai đoạn làm sạch."""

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

    Gợi ý triển khai:
        Đọc processed đúng kiểu ngày/số và truyền chung cấu hình; không đọc mạng.
    """
    pass


def chay_phan_tich(cau_hinh: CauHinh) -> dict[str, object]:
    """Chạy giai đoạn phân tích.

    Tham số:
        cau_hinh: Đối tượng CauHinh dùng chung.

    Trả về:
        Dict kết quả phân tích.

    Ngoại lệ:
        DoAnError: Khi giai đoạn không hoàn thành; main xử lý ở ranh giới CLI.

    Gợi ý triển khai:
        Gọi các phép Q1–Q5 và đối chiếu; lưu bảng b1–b6, lấy kết quả scalar.
    """
    pass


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

    Gợi ý triển khai:
        Chọn hàm tương ứng, ghi log thời điểm và số dòng; chỉ in [xong] khi thực sự thành công.
    """
    pass


def chay_tat_ca(cau_hinh: CauHinh) -> None:
    """Chạy toàn bộ pipeline offline.

    Tham số:
        cau_hinh: Đối tượng CauHinh dùng chung.

    Trả về:
        Không trả về giá trị.

    Ngoại lệ:
        DoAnError: Khi giai đoạn không hoàn thành; main xử lý ở ranh giới CLI.

    Gợi ý triển khai:
        Dùng chung cấu hình, chạy các giai đoạn theo thứ tự, tổng hợp tom_tat.json đúng 13 khóa,
            không dùng kết quả cũ khi lỗi.
    """
    pass


def main() -> int:
    """Điểm vào CLI, điều phối giai đoạn và xử lý ngoại lệ."""

    bo_tham_so = argparse.ArgumentParser(
        description="Phân tích biến động giá xăng dầu"
    )

    bo_tham_so.add_argument(
        "--giai-doan",
        choices=["nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"],
        default="tat-ca",
    )

    bo_tham_so.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml"
    )

    tham_so = bo_tham_so.parse_args()

    goc = Path(__file__).resolve().parent

    try:
        # 1. Kiểm tra giai đoạn đã triển khai
        if tham_so.giai_doan not in ("nap", "lam-sach"):
            raise DoAnError(
                f"Chưa triển khai giai đoạn: {tham_so.giai_doan}"
            )

        # 2. Đọc cấu hình
        tep_cau_hinh = goc / tham_so.cau_hinh
        cau_hinh = CauHinh.tu_tep(tep_cau_hinh)

        # 3. Thiết lập logging
        tep_log = goc / "ket_qua" / "nhat_ky.log"
        tep_log.parent.mkdir(parents=True, exist_ok=True)

        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s - %(levelname)s - %(message)s",
            handlers=[
                logging.FileHandler(
                    tep_log,
                    encoding="utf-8"
                ),
                logging.StreamHandler()
            ]
        )

        # 4. Chạy giai đoạn tương ứng
        if tham_so.giai_doan == "nap":
            chay_nap(cau_hinh)

        elif tham_so.giai_doan == "lam-sach":
            chay_lam_sach(cau_hinh)

        # 5. Thông báo thành công
        print(f"[xong] {tham_so.giai_doan}")

        return 0

    except DoAnError as err:
        logger.error("%s", err)
        return 1

    except Exception as err:
        logger.error("Lỗi không dự kiến: %s", err)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
