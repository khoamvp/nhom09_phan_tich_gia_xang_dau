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
        """Khởi tạo đối tượng và lưu các phụ thuộc."""
        if not isinstance(du_lieu, dict):
            raise DuLieuKhongHopLeError("Cấu hình phải là một dictionary")
        
        self._du_lieu = du_lieu
        self.kiem_tra()

    @classmethod
    def tu_tep(cls, duong_dan: str | Path) -> "CauHinh":
        """Đọc YAML và tạo đối tượng cấu hình."""
        try:
            with Path(duong_dan).open(encoding="utf-8") as tep:
                du_lieu = yaml.safe_load(tep)
        except (OSError, yaml.YAMLError) as loi:
            raise DoAnError(f"Không đọc được cấu hình {duong_dan}: {loi}") from loi
        if not isinstance(du_lieu, dict):
            raise DuLieuKhongHopLeError("Cấu hình phải là một dictionary")
        return cls(du_lieu)


    def kiem_tra(self) -> None:
        """Kiểm tra tính hợp lệ của cấu hình."""

        # 1. Kiểm tra khóa và kiểu dữ liệu
        cac_khoa = {
            "seed": int,
            "duong_dan": dict,
            "nguon": dict,
            "schema": dict,
            "thoi_gian": dict,
            "su_kien": dict,
            "phan_tich": dict,
            "quy_doi": dict,
            "bieu_do": dict
        }

        for khoa, kieu in cac_khoa.items():
            if khoa not in self._du_lieu:
                raise DuLieuKhongHopLeError(f"Thiếu khóa: {khoa}")

            if type(self._du_lieu[khoa]) is not kieu:
                raise DuLieuKhongHopLeError(f"Sai kiểu dữ liệu: {khoa}")

        # 2. Kiểm tra ngưỡng phân tích chính
        for khoa in ["so_phien_nam", "cua_so_truot", "min_cap_thang"]:
            gia_tri = self._du_lieu["phan_tich"].get(khoa)

            if type(gia_tri) is not int or gia_tri <= 0:
                raise DuLieuKhongHopLeError(f"Ngưỡng không hợp lệ: {khoa}")

        # 3. Kiểm tra đường dẫn tương đối
        for khoa, duong_dan in self["duong_dan"].items():
            if not isinstance(duong_dan, str) or not duong_dan.strip():
                raise DuLieuKhongHopLeError(f"Đường dẫn không hợp lệ: {khoa}")

            if Path(duong_dan).is_absolute():
                raise DuLieuKhongHopLeError(f"Đường dẫn phải tương đối: {khoa}")



    def __getitem__(self, khoa: str) -> object:
        """Đọc một mục cấu hình qua cú pháp đối tượng[khoa]."""

        if khoa not in self._du_lieu:
            raise DuLieuKhongHopLeError(f"Thiếu khóa cấu hình: {khoa}")
        return self._du_lieu[khoa]

    @property
    def seed(self) -> int:
        """Cung cấp seed cố định của project."""
        return self._du_lieu["seed"]



