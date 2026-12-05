"""Các ngoại lệ và giao diện trừu tượng dùng chung."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


class DoAnError(Exception):
    """Ngoại lệ gốc của đồ án."""
    pass


class ThieuCotError(DoAnError):
    """Báo thiếu cột bắt buộc."""
    pass


class DuLieuKhongHopLeError(DoAnError):
    """Báo dữ liệu hoặc cấu hình không hợp lệ."""
    pass


class NguonDuLieu(ABC):
    """Lớp trừu tượng dùng chung cho các bộ nạp dữ liệu."""

    def __init__(self, ten: str, duong_dan: Path) -> None:
        """Khởi tạo tên nguồn và đường dẫn."""

        if not isinstance(ten, str) or not ten.strip():
            raise DuLieuKhongHopLeError("Tên nguồn không hợp lệ")

        if not isinstance(duong_dan, Path):
            raise DuLieuKhongHopLeError("Đường dẫn phải là Path")

        self.ten = ten
        self.duong_dan = duong_dan

    @abstractmethod
    def doc(self) -> pd.DataFrame:
        """Đọc dữ liệu nguồn theo giao diện chung."""
        pass
    
    
    def kiem_tra_tep(self) -> None:
        """Kiểm tra tệp nguồn có tồn tại và là tệp hợp lệ hay không.

        Ngoại lệ:
            DocAnError: Khi không tìm thấy tệp tại đường dẫn 
        """
        if not self.duong_dan.is_file():
            raise DoAnError(f"Không tìm thấy tệp dữ liệu ({self.ten}): {self.duong_dan}")
        

    def kiem_tra_file(self) -> None:
        """Kiểm tra tệp có tồn tại hay không."""
        if not self.duong_dan.is_file():
            raise DoAnError(f"Không tìm thấy tệp: {self.duong_dan}")

    def kiem_tra_cot(self, df: pd.DataFrame, cac_cot: list[str]) -> None:
        """Kiểm tra các cột bắt buộc trong DataFrame."""

        cot_thieu = []

        for cot in cac_cot:
            if cot not in df.columns:
                cot_thieu.append(cot)

        if len(cot_thieu) > 0:
            raise ThieuCotError(f"{self.ten}: thiếu cột {cot_thieu}")

    def __repr__(self) -> str:
        """Biểu diễn thông tin của đối tượng bộ nạp."""

        return f"{type(self).__name__}(ten={self.ten}, duong_dan={self.duong_dan})"