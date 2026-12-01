"""Khung kiểm thử; bỏ skip khi đã viết đầy đủ kiểm thử."""

import pytest

pytestmark = pytest.mark.skip(reason="Chưa cài đặt nội dung kiểm thử")


def test_lam_sach_hop_le() -> None:
    """Kiểm thử: Fixture hợp lệ có sáu nguồn; kiểm tra schema sạch, đơn vị, khóa và dữ liệu ghép."""
    pass


def test_lam_sach_bang_rong() -> None:
    """Kiểm thử: DataFrame rỗng; kiểm tra DuLieuKhongHopLeError bằng pytest.raises."""
    pass


def test_lam_sach_thieu_cot() -> None:
    """Kiểm thử: Bỏ một cột raw bắt buộc; kiểm tra ThieuCotError."""
    pass


def test_lam_sach_cot_toan_thieu() -> None:
    """Kiểm thử: Cột bắt buộc toàn NA ở nguồn phù hợp; kiểm tra DuLieuKhongHopLeError."""
    pass


def test_lam_sach_khong_sua_input() -> None:
    """Kiểm thử: Sao chép bảng trước khi clean; dùng assert_frame_equal để kiểm tra input không
    đổi.
    """
    pass


def test_lam_sach_tai_lap() -> None:
    """Kiểm thử: Gọi hai lần trên cùng dữ liệu; so sánh hai bảng kết quả."""
    pass


def test_lam_sach_merge_khong_nhan_dong() -> None:
    """Kiểm thử: Fixture OxCGRT nhiều nước/ngày; kiểm tra merge không nhân số dòng giá."""
    pass


def test_thong_ke_lam_sach_tinh_tay() -> None:
    """Kiểm thử: Fixture lỗi biết trước đáp số; đối chiếu đúng bốn khóa và số nguyên tính tay."""
    pass


def test_thong_ke_lam_sach_khong_co_loi() -> None:
    """Kiểm thử: Fixture raw không lỗi; kiểm tra bốn số đếm đều 0, không nhầm NA cấu trúc là lỗi."""
    pass


def test_ghep_ty_gia_khong_dung_tuong_lai() -> None:
    """Kiểm thử: Hai mốc hiệu lực bao quanh ngày giá; chỉ được chọn tỷ giá không sau ngày giá."""
    pass
