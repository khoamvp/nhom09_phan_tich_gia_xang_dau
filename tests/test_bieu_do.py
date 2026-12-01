"""Khung kiểm thử; bỏ skip khi đã viết đầy đủ kiểm thử."""

import pytest

pytestmark = pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")


def test_ve_bieu_do_tao_png() -> None:
    """Kiểm thử: Dùng tmp_path; kiểm tra danh sách Path, PNG tồn tại và không ghi ngoài thư mục."""
    pass


def test_ve_bieu_do_du_lieu_rong() -> None:
    """Kiểm thử: Truyền bảng rỗng; kiểm tra ngoại lệ của đồ án, không tạo hình sai."""
    pass
