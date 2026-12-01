"""Các ngoại lệ và giao diện trừu tượng dùng chung."""


from __future__ import annotations


from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


class DoAnError(Exception):
    """Ngoại lệ gốc của đồ án. Dùng cho lỗi đọc tệp, cấu hình hoặc lỗi nghiệp vụ cần báo rõ khi
    chạy CLI.
    """
    pass


class ThieuCotError(DoAnError):
    """Báo thiếu cột bắt buộc. Kế thừa DoAnError để CLI xử lý thống nhất."""
    pass


class DuLieuKhongHopLeError(DoAnError):
    """Báo dữ liệu hoặc cấu hình không hợp lệ, ví dụ bảng rỗng, cột bắt buộc toàn thiếu hoặc khóa
    xung đột.
    """
    pass


class NguonDuLieu(ABC):
    """Lớp trừu tượng cho các bộ nạp. Giữ thông tin nguồn, kiểm tra cột và quy định giao diện doc()
    mà các lớp con phải cài đè.
    """

    def __init__(self, ten: str, duong_dan: Path) -> None:
        """Khởi tạo đối tượng và lưu các phụ thuộc.

        Tham số:
            ten: Mã nguồn hoặc tên giai đoạn.
            duong_dan: Đường dẫn tệp hoặc thư mục đầu vào, lấy từ cấu hình hoặc người gọi.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi tham số cần kiểm tra không hợp lệ.

        Gợi ý triển khai:
            Lưu tham số thành thuộc tính; không tải mạng, ghi tệp hoặc chạy cả pipeline trong
                hàm khởi tạo.
        """
        self.ten = ten
        self.duong_dan = Path(duong_dan)

    @abstractmethod
    def doc(self) -> pd.DataFrame:
        """Đọc dữ liệu nguồn theo giao diện chung.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            DataFrame thô gồm bảy cột theo YAML.

        Ngoại lệ:
            DoAnError: Khi không đọc được nguồn; ThieuCotError: Khi thiếu cột.

        Gợi ý triển khai:
            Lớp con cài đè, kiểm tra cột rồi trả đúng schema raw; chưa làm sạch hoặc đổi kiểu
                giá.
        """
        pass

    def kiem_tra_cot(self, df: pd.DataFrame, cac_cot: list[str]) -> None:
        """Kiểm tra các cột bắt buộc.

        Tham số:
            df: DataFrame đầu vào theo hợp đồng của phương thức.
            cac_cot: Danh sách cột bắt buộc.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            ThieuCotError: Khi có cột bắt buộc bị thiếu.

        Gợi ý triển khai:
            So sánh danh sách cột yêu cầu với df.columns; báo tên nguồn và các cột thiếu.
        """
        cot_thieu = [cot for cot in cac_cot if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError(f"{self.ten}: thiếu cột {cot_thieu}")

    def __repr__(self) -> str:
        """Biểu diễn thông tin bộ nạp phục vụ nhật ký.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Chuỗi mô tả đối tượng.

        Ngoại lệ:
            Không có ngoại lệ riêng.

        Gợi ý triển khai:
            Hiển thị tên lớp, mã nguồn và đường dẫn; không để lộ API key.
        """
        return f"{type(self).__name__}(ten={self.ten!r}, duong_dan={str(self.duong_dan)!r})"
