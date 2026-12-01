"""Khung kiểm thử; bỏ skip khi đã viết đầy đủ kiểm thử."""

import pytest

pytestmark = pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")


def test_nap_du_lieu_hop_le() -> None:
    """Kiểm thử: Tạo fixture sáu nguồn nhỏ; kiểm tra đúng bảy cột raw, tổng dòng và giữ token gốc."""
    pass


def test_nap_du_lieu_thieu_tep() -> None:
    """Kiểm thử: Thiếu tệp nguồn đã cấu hình; dùng pytest.raises(DoAnError)."""
    pass


def test_nap_du_lieu_thieu_cot() -> None:
    """Kiểm thử: Tệp có thiếu cột cần đọc; kiểm tra ThieuCotError."""
    pass
