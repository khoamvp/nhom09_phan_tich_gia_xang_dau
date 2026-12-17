"""Đọc và quản lý cấu hình YAML."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import yaml

from .lop_co_so import DoAnError, DuLieuKhongHopLeError


class CauHinh:
    """Quản lý và kiểm tra cấu hình YAML của đồ án.

    Tham số:
        du_lieu: Từ điển chứa toàn bộ cấu hình của đồ án.

    Trả về:
        Đối tượng CauHinh cung cấp thông tin cấu hình cho các lớp.

    Ngoại lệ:
        DuLieuKhongHopLeError: Khi dữ liệu cấu hình không hợp lệ.
    """

    def __init__(self, du_lieu: dict[str, object]) -> None:
        """Khởi tạo và kiểm tra dữ liệu cấu hình.

        Tham số:
            du_lieu: Từ điển chứa dữ liệu cấu hình.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu không phải từ điển hoặc cấu hình không hợp lệ.
        """
        if not isinstance(du_lieu, dict):
            raise DuLieuKhongHopLeError("Cấu hình phải là một dictionary")

        self._du_lieu = du_lieu
        self.kiem_tra()

    @classmethod
    def tu_tep(cls, duong_dan: str | Path) -> "CauHinh":
        """Đọc tệp YAML và tạo đối tượng cấu hình.

        Tham số:
            duong_dan: Đường dẫn đến tệp cấu hình YAML.

        Trả về:
            Đối tượng CauHinh đã được kiểm tra.

        Ngoại lệ:
            DoAnError: Khi không đọc được tệp hoặc sai cú pháp YAML.
            DuLieuKhongHopLeError: Khi nội dung cấu hình không hợp lệ.
        """
        try:
            with Path(duong_dan).open(encoding="utf-8") as tep:
                du_lieu = yaml.safe_load(tep)
        except (OSError, yaml.YAMLError) as loi:
            raise DoAnError(f"Không đọc được cấu hình {duong_dan}: {loi}") from loi

        return cls(du_lieu)

    def kiem_tra(self) -> None:
        """Kiểm tra cấu trúc và giá trị của các mục cấu hình.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi thiếu khóa cấp cao nhất, sai kiểu dữ liệu,
                ngưỡng, đường dẫn, hệ số quy đổi hoặc thời gian sự kiện không hợp lệ.
        """
        # 1. Kiểm tra các khóa bắt buộc và kiểu dữ liệu.
        cac_khoa = {
            "seed": int,
            "duong_dan": dict,
            "nguon": dict,
            "schema": dict,
            "thoi_gian": dict,
            "su_kien": dict,
            "phan_tich": dict,
            "quy_doi": dict,
            "bieu_do": dict,
        }

        for khoa, kieu in cac_khoa.items():
            if khoa not in self._du_lieu:
                raise DuLieuKhongHopLeError(f"Thiếu khóa: {khoa}")

            if type(self._du_lieu[khoa]) is not kieu:
                raise DuLieuKhongHopLeError(f"Sai kiểu dữ liệu: {khoa}")

        # 2. Kiểm tra các ngưỡng phân tích.
        for khoa in ["so_phien_nam", "cua_so_truot", "min_cap_thang"]:
            gia_tri = self._du_lieu["phan_tich"].get(khoa)

            if type(gia_tri) is not int or gia_tri <= 0:
                raise DuLieuKhongHopLeError(f"Ngưỡng không hợp lệ: {khoa}")

        # 3. Kiểm tra đường dẫn tương đối.
        for khoa, duong_dan in self["duong_dan"].items():
            if not isinstance(duong_dan, str) or not duong_dan.strip():
                raise DuLieuKhongHopLeError(f"Đường dẫn không hợp lệ: {khoa}")

            if Path(duong_dan).is_absolute():
                raise DuLieuKhongHopLeError(f"Đường dẫn phải tương đối: {khoa}")

        # 4. Kiểm tra hệ số quy đổi và tuổi tối đa của tỷ giá.
        for khoa in ["lit_mot_thung", "lit_mot_gallon_my"]:
            if self._du_lieu["quy_doi"].get(khoa, 0) <= 0:
                raise DuLieuKhongHopLeError(f"Hệ số quy đổi phải lớn hơn 0: {khoa}")

        tuoi_ty_gia = self._du_lieu["nguon"]["treasury"].get("tuoi_ty_gia_toi_da_ngay")

        if type(tuoi_ty_gia) is not int or tuoi_ty_gia <= 0:
            raise DuLieuKhongHopLeError("tuoi_ty_gia_toi_da_ngay phải là số nguyên > 0")

        # 5. Kiểm tra thời gian và sự chồng lấn giữa các sự kiện.
        cac_khoang = []

        for ten, moc in self._du_lieu["su_kien"].items():
            bat_dau = pd.to_datetime(moc["bat_dau"], errors="coerce")
            ket_thuc = pd.to_datetime(moc["ket_thuc"], errors="coerce")

            if pd.isna(bat_dau) or pd.isna(ket_thuc) or bat_dau > ket_thuc:
                raise DuLieuKhongHopLeError(f"Khoảng thời gian sự kiện '{ten}' không hợp lệ")

            cac_khoang.append((bat_dau, ket_thuc))

        cac_khoang.sort()

        for i in range(1, len(cac_khoang)):
            if cac_khoang[i][0] <= cac_khoang[i - 1][1]:
                raise DuLieuKhongHopLeError("Các khoảng thời gian sự kiện bị chồng lấn")

    def __getitem__(self, khoa: str) -> object:
        """Truy cập một mục cấu hình bằng cú pháp doi_tuong[khoa].

        Tham số:
            khoa: Tên khóa cấu hình cần truy cập.

        Trả về:
            Giá trị tương ứng với khóa cấu hình.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi khóa không tồn tại trong cấu hình.
        """
        if khoa not in self._du_lieu:
            raise DuLieuKhongHopLeError(f"Thiếu khóa cấu hình: {khoa}")

        return self._du_lieu[khoa]

    @property
    def seed(self) -> int:
        """Cung cấp giá trị seed cố định của đồ án.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Số nguyên seed được khai báo trong cấu hình.

        Ngoại lệ:
            Không có ngoại lệ riêng khi cấu hình đã được kiểm tra hợp lệ.
        """
        return self._du_lieu["seed"]