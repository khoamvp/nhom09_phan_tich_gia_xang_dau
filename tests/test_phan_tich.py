"""Khung kiểm thử; bỏ skip khi đã viết đầy đủ kiểm thử."""

import pytest

pytestmark = pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")


def test_tong_hop_hop_le() -> None:
    """Kiểm thử: Nhóm fixture theo cột hợp lệ; đối chiếu count, mean, min, max tính tay."""
    pass


def test_tong_hop_thieu_cot() -> None:
    """Kiểm thử: Truyền cột nhóm không tồn tại; dùng pytest.raises(ThieuCotError)."""
    pass


def test_tra_loi_cau_hoi_hop_le() -> None:
    """Kiểm thử: Fixture đủ quan sát theo cấu hình test; so sánh các chỉ tiêu với đáp số độc lập."""
    pass


def test_tra_loi_cau_hoi_mau_so_bang_0() -> None:
    """Kiểm thử: Tạo trường hợp cực trị Mỹ bằng 0; không được trả Infinity hoặc chia cho 0."""
    pass


def test_tinh_do_bien_dong_tinh_tay() -> None:
    """Kiểm thử: Chuỗi giá nhỏ, tính lợi suất log và std(ddof=1) độc lập để đối chiếu."""
    pass


def test_tuong_quan_gia_thang_bi_khuyet() -> None:
    """Kiểm thử: Bỏ một tháng giữa chuỗi; kiểm tra không tính phần trăm nối qua tháng thiếu."""
    pass


def test_tach_bang_gia() -> None:
    """Kiểm thử: Kiểm tra hai bảng con không giao nhau, tổng dòng bằng bảng chung, giữ schema."""
    pass
