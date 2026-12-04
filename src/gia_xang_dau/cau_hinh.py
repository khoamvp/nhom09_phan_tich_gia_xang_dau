"""Đọc và quản lý cấu hình YAML."""


from __future__ import annotations


from pathlib import Path

import yaml

from .lop_co_so import DoAnError, DuLieuKhongHopLeError


class CauHinh:
    """Quản lý cấu hình YAML. Cung cấp đường dẫn, mapping, sự kiện và ngưỡng cho các lớp; không
    chứa logic phân tích.
    """

    def __init__(self, du_lieu: dict[str, object]) -> None:
        """Khởi tạo đối tượng và lưu các phụ thuộc.

        Tham số:
            du_lieu: Dictionary cấu hình đã đọc từ YAML.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi tham số cần kiểm tra không hợp lệ.

        Gợi ý triển khai:
            Lưu tham số thành thuộc tính; không tải mạng, ghi tệp hoặc chạy cả pipeline trong
                hàm khởi tạo.
        """
        self._du_lieu = du_lieu
        self.kiem_tra()

    @classmethod
    def tu_tep(cls, duong_dan: str | Path) -> "CauHinh":
        """Đọc YAML và tạo đối tượng cấu hình.

        Tham số:
            duong_dan: Đường dẫn tệp hoặc thư mục đầu vào, lấy từ cấu hình hoặc người gọi.

        Trả về:
            Đối tượng CauHinh.

        Ngoại lệ:
            DoAnError: Khi đọc hoặc phân tích YAML thất bại.

        Gợi ý triển khai:
            Dùng yaml.safe_load; kiểm tra nội dung là mapping và chuyển lỗi đọc/parse sang ngoại
                lệ của đồ án.
        """
        try:
            with Path(duong_dan).open(encoding="utf-8") as tep:
                du_lieu = yaml.safe_load(tep)
        except (OSError, yaml.YAMLError) as loi:
            raise DoAnError(f"Không đọc được cấu hình {duong_dan}: {loi}") from loi
        if not isinstance(du_lieu, dict):
            raise DuLieuKhongHopLeError("Cấu hình phải là một dictionary")
        return cls(du_lieu)

    def kiem_tra(self) -> None:
        """Kiểm tra tính hợp lệ của cấu hình.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Kiểm tra khóa, kiểu, ngưỡng dương, đường dẫn tương đối, mốc ngày và sự kiện không
                chồng lấn. Chưa yêu cầu có dữ liệu thật.
        """
        pass


    def __getitem__(self, khoa: str) -> object:
        """Đọc một mục cấu hình qua cú pháp đối tượng[khoa].

        Tham số:
            khoa: Tên mục trong cấu hình.

        Trả về:
            Giá trị tương ứng với khóa.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Kiểm tra khóa tồn tại trước khi trả nội dung.
        """
        if khoa not in self._du_lieu:
            raise DuLieuKhongHopLeError(f"Thiếu khóa cấu hình: {khoa}")
        return self._du_lieu[khoa]

    @property
    def seed(self) -> int:
        """Cung cấp seed cố định của project.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Số nguyên seed.

        Ngoại lệ:
            Không có ngoại lệ riêng nếu cấu hình đã hợp lệ.

        Gợi ý triển khai:
            Dùng cho thao tác ngẫu nhiên nếu có và ghi vào JSON kết quả.
        """
        return self._du_lieu["seed"]



