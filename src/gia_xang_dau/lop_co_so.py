"""Các ngoại lệ và giao diện trừu tượng dùng chung."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


class DoAnError(Exception):
    """Ngoại lệ gốc của đồ án."""


class ThieuCotError(DoAnError):
    """Ngoại lệ khi dữ liệu thiếu cột bắt buộc."""


class DuLieuKhongHopLeError(DoAnError):
    """Ngoại lệ khi dữ liệu hoặc cấu hình không hợp lệ."""


class NguonDuLieu(ABC):
    """Lớp trừu tượng định nghĩa giao diện chung cho các bộ nạp dữ liệu.

    Tham số:
        ten: Tên nguồn dữ liệu.
        duong_dan: Đường dẫn tệp hoặc thư mục chứa dữ liệu.

    Trả về:
        Đối tượng thuộc lớp con triển khai giao diện nạp dữ liệu.

    Ngoại lệ:
        DuLieuKhongHopLeError: Khi tên nguồn hoặc đường dẫn không hợp lệ.
    """

    def __init__(self, ten: str, duong_dan: Path) -> None:
        """Khởi tạo tên nguồn và đường dẫn dữ liệu.

        Tham số:
            ten: Tên nguồn dữ liệu.
            duong_dan: Đường dẫn tệp hoặc thư mục chứa dữ liệu.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi tên nguồn rỗng, sai kiểu hoặc đường dẫn không phải Path.
        """
        if not isinstance(duong_dan, Path):
            raise DuLieuKhongHopLeError("Đường dẫn không hợp lệ")


        if not isinstance(ten,str):
            raise DuLieuKhongHopLeError(
                f"Nguồn {ten} không tồn tại trong cấu hình"
            )

        self.ten = ten
        self.duong_dan = duong_dan

    @abstractmethod
    def doc(self) -> pd.DataFrame:
        """Đọc dữ liệu nguồn theo giao diện chung.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            DataFrame chứa dữ liệu thô của nguồn.

        Ngoại lệ:
            DoAnError: Khi xảy ra lỗi nạp dữ liệu tại lớp con.
        """

    def kiem_tra_file(self) -> None:
        """Kiểm tra sự tồn tại của tệp dữ liệu.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            DoAnError: Khi đường dẫn không trỏ đến một tệp tồn tại.
        """
        if not self.duong_dan.is_file():
            raise DoAnError(f"Không tìm thấy tệp: {self.duong_dan}")

    def kiem_tra_cot(self, df: pd.DataFrame, cac_cot: list[str]) -> None:
        """Kiểm tra các cột bắt buộc trong DataFrame.

        Tham số:
            df: Bảng dữ liệu cần kiểm tra.
            cac_cot: Danh sách tên các cột bắt buộc.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            ThieuCotError: Khi bảng dữ liệu thiếu ít nhất một cột bắt buộc.
        """
        cot_thieu = [cot for cot in cac_cot if cot not in df.columns]

        if cot_thieu:
            raise ThieuCotError(f"{self.ten}: thiếu cột {cot_thieu}")

    def __repr__(self) -> str:
        """Biểu diễn tên lớp, tên nguồn và đường dẫn dữ liệu."""
        return f"{type(self).__name__}(ten={self.ten}, duong_dan={self.duong_dan})"