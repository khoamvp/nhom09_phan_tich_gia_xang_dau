"""Kiểm thử cho mô-đun phan_tich (BangGia và PhanTichGia).

Tệp chia làm bốn mục:
    1. Hàm phụ dùng chung: tạo dòng giá giả cho mọi test bên dưới.
    2. Danh: BangGia và Q4.
    3. Khoa: Q1-Q3.
    4. Đạt: Q5, tổng hợp và trả lời câu hỏi.
Mỗi thành viên chỉ sửa mục của mình.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

THU_MUC_GOC = Path(__file__).resolve().parent.parent
if str(THU_MUC_GOC / "src") not in sys.path:
    sys.path.insert(0, str(THU_MUC_GOC / "src"))

from gia_xang_dau.cau_hinh import CauHinh  # noqa: E402
from gia_xang_dau.lop_co_so import DuLieuKhongHopLeError, ThieuCotError  # noqa: E402
from gia_xang_dau.phan_tich import BangGia, PhanTichGia  # noqa: E402
from gia_xang_dau.phan_tich import tong_hop, tra_loi_cau_hoi  # noqa: E402, F401

# Đọc cấu hình một lần, dùng chung cho mọi test (các test chỉ đọc, không sửa)
CAU_HINH = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")


# =====================================================================================
# 1. HÀM PHỤ DÙNG CHUNG
# =====================================================================================

# Thông tin cố định của từng chuỗi giá:
# ma_chuoi: (nguon, khu_vuc, loai_san_pham, nhom_nhien_lieu, thi_truong)
THONG_TIN_CHUOI = {
    "brent": ("eia", "europe", "dau_tho", "dau_tho", "quoc_te"),
    "gasoline_us": ("eia", "new_york_harbor", "thanh_pham", "xang", "my"),
    "diesel_us": ("eia", "new_york_harbor", "thanh_pham", "diesel", "my"),
    "e5_ron92": ("pvoil", "khong_ro", "thanh_pham", "xang", "viet_nam"),
    "diesel_vn": ("pvoil", "khong_ro", "thanh_pham", "diesel", "viet_nam"),
}


def tao_dong_gia(ngay: str, ma_chuoi: str, gia: float) -> dict:
    """Tạo một dòng giá có đủ các cột của bảng sạch; cột không dùng để trống (None).

    gia_goc và gia_vnd_lit đặt bằng nhau cho dễ tính tay. su_kien, nam, thang gán giống bước
    làm sạch: ngày nằm trong cửa sổ sự kiện của YAML thì ghi tên sự kiện, ngoài ra để trống.
    Muốn thêm gpr, vix, stringency thì gán sau, ví dụ: dong["gpr"] = 150.0
    """
    nguon, khu_vuc, loai, nhom, thi_truong = THONG_TIN_CHUOI[ma_chuoi]
    ngay = pd.Timestamp(ngay)

    dong = {}
    for cot in CAU_HINH["schema"]["sach"]:
        dong[cot] = None

    for ten_su_kien, khoang in CAU_HINH["su_kien"].items():
        if pd.Timestamp(khoang["bat_dau"]) <= ngay <= pd.Timestamp(khoang["ket_thuc"]):
            dong["su_kien"] = ten_su_kien

    dong["ngay"] = ngay
    dong["nam"] = ngay.year
    dong["thang"] = ngay.month
    dong["ma_chuoi"] = ma_chuoi
    dong["nguon"] = nguon
    dong["khu_vuc"] = khu_vuc
    dong["loai_san_pham"] = loai
    dong["nhom_nhien_lieu"] = nhom
    dong["thi_truong"] = thi_truong
    dong["gia_goc"] = gia
    dong["gia_vnd_lit"] = gia
    return dong


def lay_dong(bang: pd.DataFrame, su_kien: str, huong: str) -> pd.Series:
    """Lấy dòng đầu tiên có đúng sự kiện và hướng (tang/giam)."""
    loc = (bang["su_kien"] == su_kien) & (bang["huong"] == huong)
    return bang[loc].iloc[0]


# =====================================================================================
# 2. DANH: BANGGIA VÀ Q4
# =====================================================================================

# Sự kiện dùng cho các test Q4: COVID-19, bắt đầu 30/01/2020 (xem cau_hinh.yaml)
SU_KIEN_Q4 = "covid_2020"


def tao_du_lieu_q4(gia_my: list[float], gia_vn: list[float]) -> list[dict]:
    """Tạo dữ liệu xăng Mỹ và Việt Nam quanh ngày bắt đầu COVID (30/01/2020).

    Mỹ: 7 phiên 23-29/01 giá 100 -> trung bình 7 phiên ở mốc = 100.
        Các giá trong gia_my đặt vào 31/01, 01/02, ...
    VN: mốc 29/01 giá 20.000. Các giá trong gia_vn đặt vào 31/01, 01/02, ...
    """
    ngay_trong_su_kien = ["2020-01-31", "2020-02-01", "2020-02-02"]
    cac_dong = []

    for ngay in pd.date_range("2020-01-23", "2020-01-29"):
        cac_dong.append(tao_dong_gia(ngay, "gasoline_us", 100.0))
    for i in range(len(gia_my)):
        cac_dong.append(tao_dong_gia(ngay_trong_su_kien[i], "gasoline_us", gia_my[i]))

    cac_dong.append(tao_dong_gia("2020-01-29", "e5_ron92", 20000.0))
    for i in range(len(gia_vn)):
        cac_dong.append(tao_dong_gia(ngay_trong_su_kien[i], "e5_ron92", gia_vn[i]))

    return cac_dong


def test_tach_bang_gia() -> None:
    """BangGia tách đúng dầu thô/thành phẩm, VN/thế giới; giữ dữ liệu đệm; báo lỗi ca biên."""
    cac_dong = [
        tao_dong_gia("2018-08-15", "brent", 70.0),  # trước phạm vi: dữ liệu đệm
        tao_dong_gia("2022-02-24", "brent", 100.0),
        tao_dong_gia("2022-02-24", "gasoline_us", 2.8),
        tao_dong_gia("2022-03-01", "e5_ron92", 25000.0),
    ]
    df = pd.DataFrame(cac_dong)
    bang_gia = BangGia(df, CAU_HINH)

    # Dầu thô và thành phẩm tách rời, cộng lại đủ 4 dòng, giữ nguyên các cột
    dau_tho = bang_gia.lay_gia_dau_tho()
    thanh_pham = bang_gia.lay_gia_thanh_pham()
    assert len(dau_tho) == 2
    assert len(thanh_pham) == 2
    assert (dau_tho["loai_san_pham"] == "dau_tho").all()
    assert (thanh_pham["loai_san_pham"] == "thanh_pham").all()
    assert list(dau_tho.columns) == list(bang_gia.lay_tat_ca().columns)

    # Việt Nam 1 dòng, thế giới 3 dòng
    assert len(bang_gia.lay_gia_viet_nam()) == 1
    assert len(bang_gia.lay_gia_the_gioi()) == 3

    # Dữ liệu đệm vẫn giữ; chỉ bị lọc khi gọi lay_trong_pham_vi()
    assert len(bang_gia.lay_trong_pham_vi(dau_tho)) == 1

    # Ca biên: thiếu cột -> ThieuCotError; trùng khóa -> DuLieuKhongHopLeError
    with pytest.raises(ThieuCotError):
        BangGia(df.drop(columns=["gia_goc"]), CAU_HINH)
    with pytest.raises(DuLieuKhongHopLeError):
        BangGia(pd.concat([df, df.head(1)]), CAU_HINH)


def test_tinh_phan_tram() -> None:
    """Mốc 100: 110 -> +10%, 80 -> -20%. Mốc 0, âm, NaN phải báo lỗi."""
    gia = pd.Series([100.0, 110.0, 80.0])
    ket_qua = PhanTichGia.tinh_phan_tram(gia, 100.0)
    assert list(ket_qua) == pytest.approx([0.0, 10.0, -20.0])

    # Ca biên: mốc không hợp lệ thì không được chia
    for moc_sai in [0.0, -5.0, float("nan")]:
        with pytest.raises(DuLieuKhongHopLeError):
            PhanTichGia.tinh_phan_tram(gia, moc_sai)


def test_tinh_cuc_tri_tinh_tay() -> None:
    """Mỹ: mốc 100, trong sự kiện 110, 80, 100 -> tăng 10%, giảm 20%.
    VN: chỉ 1 lần điều chỉnh trong sự kiện vẫn tính được (giá bậc thang)."""
    phan_tich = PhanTichGia(None, CAU_HINH)  # tinh_cuc_tri không dùng bang_gia

    # --- Mỹ: 1 phiên trước sự kiện làm mốc + 3 phiên trong sự kiện ---
    df_my = pd.DataFrame({
        "ngay": pd.to_datetime(["2020-01-29", "2020-01-30", "2020-01-31", "2020-02-01"]),
        "ma_chuoi": "gasoline_us",
        "nhom_nhien_lieu": "xang",
        "thi_truong": "my",
        "gia_so_sanh": [100.0, 110.0, 80.0, 100.0],
    })
    cuc_tri = phan_tich.tinh_cuc_tri(df_my)
    tang = lay_dong(cuc_tri, SU_KIEN_Q4, "tang")
    giam = lay_dong(cuc_tri, SU_KIEN_Q4, "giam")

    assert tang["gia_moc"] == 100.0
    assert tang["ngay_moc"] == pd.Timestamp("2020-01-29")
    assert tang["muc_pct"] == pytest.approx(10.0)
    assert tang["ngay_cuc_tri"] == pd.Timestamp("2020-01-30")
    assert giam["muc_pct"] == pytest.approx(20.0)
    assert giam["ngay_cuc_tri"] == pd.Timestamp("2020-01-31")

    # Bất biến: không sửa bảng đầu vào
    assert "su_kien" not in df_my.columns

    # --- VN: mốc 20.000, trong sự kiện chỉ 1 lần lên 21.000 (+5%) ---
    df_vn = pd.DataFrame({
        "ngay": pd.to_datetime(["2020-01-27", "2020-02-04"]),
        "ma_chuoi": "e5_ron92",
        "nhom_nhien_lieu": "xang",
        "thi_truong": "viet_nam",
        "gia_so_sanh": [20000.0, 21000.0],
    })
    tang_vn = lay_dong(phan_tich.tinh_cuc_tri(df_vn), SU_KIEN_Q4, "tang")
    assert tang_vn["so_quan_sat"] == 1
    assert tang_vn["muc_pct"] == pytest.approx(5.0)

    # Ca biên: thiếu cột gia_so_sanh -> ThieuCotError
    with pytest.raises(ThieuCotError):
        phan_tich.tinh_cuc_tri(df_my.drop(columns=["gia_so_sanh"]))


def test_tinh_ty_so_bien_dong_mau_so_bang_0() -> None:
    """Mỹ chỉ tăng 3% (không giảm); VN tăng 3%, giảm 5%.
    -> hướng tăng tỷ số 1; hướng giảm Mỹ = 0 nên không chia, ghi mau_so_bang_0."""
    # Mỹ 107, 114 -> trung bình 7 phiên = 101, 103 -> tăng lớn nhất 3%
    # VN 20.600 (+3%), 19.000 (-5%)
    cac_dong = tao_du_lieu_q4([107.0, 114.0], [20600.0, 19000.0])
    bang_gia = BangGia(pd.DataFrame(cac_dong), CAU_HINH)
    b3 = PhanTichGia(bang_gia, CAU_HINH).tinh_ty_so_bien_dong()

    tang = lay_dong(b3, SU_KIEN_Q4, "tang")
    assert tang["muc_my_pct"] == pytest.approx(3.0)
    assert tang["muc_vn_pct"] == pytest.approx(3.0)
    assert tang["ty_so"] == pytest.approx(1.0)
    assert tang["trang_thai"] == "ok"

    giam = lay_dong(b3, SU_KIEN_Q4, "giam")
    assert giam["muc_my_pct"] == 0.0
    assert pd.isna(giam["ty_so"])
    assert giam["trang_thai"] == "mau_so_bang_0"

    # Không có tỷ số vô cực ở bất kỳ dòng nào
    assert not (b3["ty_so"].abs() == float("inf")).any()

    # Các sự kiện không có dữ liệu vẫn có dòng, trạng thái khong_du_du_lieu
    su_kien_khac = b3[b3["su_kien"] != SU_KIEN_Q4]
    assert (su_kien_khac["trang_thai"] == "khong_du_du_lieu").all()


def test_tinh_ty_so_bien_dong_mau_so_qua_nho() -> None:
    """Mỹ chỉ tăng 0,5% (dưới ngưỡng 2% trong YAML) -> không tính tỷ số, ghi mau_so_qua_nho."""
    # Mỹ 101,75 hai phiên -> trung bình 7 phiên = 100,25 rồi 100,5 -> tăng 0,5%
    # VN 20.200 -> tăng 1%
    cac_dong = tao_du_lieu_q4([101.75, 101.75], [20200.0])
    bang_gia = BangGia(pd.DataFrame(cac_dong), CAU_HINH)
    b3 = PhanTichGia(bang_gia, CAU_HINH).tinh_ty_so_bien_dong()

    tang = lay_dong(b3, SU_KIEN_Q4, "tang")
    assert tang["muc_my_pct"] == pytest.approx(0.5)
    assert tang["muc_vn_pct"] == pytest.approx(1.0)
    assert pd.isna(tang["ty_so"])  # không ra 1 / 0,5 = 2 (phóng đại)
    assert tang["trang_thai"] == "mau_so_qua_nho"


def test_tinh_ty_so_bien_dong_gap_va_huong_chinh() -> None:
    """gap_pp = mức VN - mức Mỹ; chỉ dòng cùng hướng chính của Brent được đánh dấu."""
    # Mỹ 107 hai phiên -> trung bình 7 phiên = 101 rồi 102 -> tăng 2%, không giảm
    # VN 19.000 -> giảm 5%, không tăng
    cac_dong = tao_du_lieu_q4([107.0, 107.0], [19000.0])

    # Brent: mốc 80; trong sự kiện 84 (+5%) và 70 (-12,5%) -> hướng chính là giảm
    cac_dong.append(tao_dong_gia("2020-01-29", "brent", 80.0))
    cac_dong.append(tao_dong_gia("2020-01-31", "brent", 84.0))
    cac_dong.append(tao_dong_gia("2020-02-01", "brent", 70.0))

    phan_tich = PhanTichGia(BangGia(pd.DataFrame(cac_dong), CAU_HINH), CAU_HINH)
    assert phan_tich.xac_dinh_huong_chinh()[SU_KIEN_Q4] == "giam"

    b3 = phan_tich.tinh_ty_so_bien_dong()
    tang = lay_dong(b3, SU_KIEN_Q4, "tang")
    giam = lay_dong(b3, SU_KIEN_Q4, "giam")

    # Tăng: VN 0 - Mỹ 2 = -2 điểm %; giảm: VN 5 - Mỹ 0 = +5 điểm %
    assert tang["gap_pp"] == pytest.approx(-2.0)
    assert giam["gap_pp"] == pytest.approx(5.0)

    # Dòng giảm không có tỷ số (Mỹ = 0) nhưng vẫn là hướng chính
    assert giam["trang_thai"] == "mau_so_bang_0"
    assert bool(giam["la_huong_chinh"]) is True
    assert bool(tang["la_huong_chinh"]) is False


# =====================================================================================
# 3. KHOA: Q1-Q3
# =====================================================================================

def test_tinh_do_bien_dong_tinh_tay() -> None:
    """Log Return và Volatility quy năm khớp kết quả tính tay."""
    phan_tich = PhanTichGia(None, CAU_HINH)
    df = pd.DataFrame({
        "ngay": pd.to_datetime(["2022-01-03", "2022-01-04", "2022-01-05"]),
        "gia_goc": [100.0, 110.0, 99.0]
    })
    loi_suat = phan_tich.tinh_loi_suat_log(df)["log_return"]
    assert pd.isna(loi_suat.iloc[0])
    assert loi_suat.iloc[1] == pytest.approx(math.log(1.1))
    assert loi_suat.iloc[2] == pytest.approx(math.log(0.9))

    # Giá lỗi không được nối với phiên hợp lệ kế tiếp.
    df_loi = pd.DataFrame({
        "ngay": pd.date_range("2022-01-03", periods=4),
        "gia_goc": [100.0, 110.0, 0.0, 121.0]
    })
    loi_suat_loi = phan_tich.tinh_loi_suat_log(df_loi)["log_return"]
    assert pd.isna(loi_suat_loi.iloc[2]) and pd.isna(loi_suat_loi.iloc[3])

    # Phương sai mẫu = 0,00025; Volatility = std mẫu × căn số phiên năm × 100.
    mau = pd.Series([0.01, -0.01, 0.02, 0.0, -0.02])
    ky_vong = math.sqrt(0.00025) * math.sqrt(CAU_HINH["phan_tich"]["so_phien_nam"]) * 100
    assert phan_tich.tinh_do_bien_dong(mau) == pytest.approx(ky_vong)
    assert math.isnan(phan_tich.tinh_do_bien_dong(pd.Series([0.01])))


def test_bien_dong_theo_su_kien_ty_so() -> None:
    """COVID có lợi suất gấp đôi đối chứng; kiểm tra tỷ số và GPR trung bình."""
    a, gia, ngay = 0.01, 100.0, pd.Timestamp("2019-03-04")
    cac_dong = []

    # Nhóm đối chứng: 6 lợi suất luân phiên +a, -a.
    dong = tao_dong_gia(ngay, "brent", gia)
    dong["gpr"] = 100.0
    cac_dong.append(dong)
    for r in [a, -a, a, -a, a, -a]:
        ngay += pd.Timedelta(days=1)
        gia *= math.exp(r)
        dong = tao_dong_gia(ngay, "brent", gia)
        dong["gpr"] = 100.0
        cac_dong.append(dong)

    # COVID: 6 lợi suất luân phiên +2a, -2a.
    ngay = pd.Timestamp("2020-02-02")
    for r in [2*a, -2*a, 2*a, -2*a, 2*a, -2*a]:
        ngay += pd.Timedelta(days=1)
        gia *= math.exp(r)
        dong = tao_dong_gia(ngay, "brent", gia)
        dong["gpr"] = 300.0
        cac_dong.append(dong)

    bang_gia = BangGia(pd.DataFrame(cac_dong), CAU_HINH)
    b2 = PhanTichGia(bang_gia, CAU_HINH).bien_dong_theo_su_kien()
    ma_doi_chung = CAU_HINH["phan_tich"]["ma_doi_chung"]
    doi_chung = b2[b2["su_kien"] == ma_doi_chung].iloc[0]
    covid = b2[b2["su_kien"] == "covid_2020"].iloc[0]

    vol_doi_chung = (
        math.sqrt(6 * a**2 / 5)
        * math.sqrt(CAU_HINH["phan_tich"]["so_phien_nam"])
        * 100
    )
    assert doi_chung["volatility_pct"] == pytest.approx(vol_doi_chung)
    assert covid["volatility_pct"] == pytest.approx(2 * vol_doi_chung)
    assert covid["so_loi_suat"] == 6 and covid["so_lan"] == pytest.approx(2.0)
    assert covid["gpr_tb"] == pytest.approx(300.0)
    assert doi_chung["gpr_tb"] == pytest.approx(100.0)

    # Sự kiện không có dữ liệu vẫn phải có dòng và không có tỷ số.
    israel_iran = b2[b2["su_kien"] == "israel_iran_2025"].iloc[0]
    assert israel_iran["so_loi_suat"] == 0
    assert pd.isna(israel_iran["so_lan"])
    assert israel_iran["trang_thai"] != "ok"


# Bảng tháng giả Q2-Q3: 24 tháng; OxCGRT chỉ có dữ liệu trong năm 2020.
# Dùng PeriodIndex và tên cột giống đầu ra do_bien_dong_theo_thang().
BANG_THANG_Q2 = pd.DataFrame(
    {
        "volatility_brent": [
            20, 22, 18, 25, 19, 23, 21, 24, 20, 26, 22, 25,
            18, 25, 90, 120, 40, 30, 26, 24, 22, 21, 23, 25
        ],
        "gpr_tb": [
            100, 120, 110, 105, 115, 130, 125, 118, 140, 135, 128, 150,
            110, 105, 90, 85, 115, 130, 125, 118, 140, 135, 128, 150
        ],
        "vix_tb": [
            14, 15, 16, 20, 18, 22, 21, 19, 23, 25, 22, 24,
            16, 20, 60, 45, 30, 28, 25, 24, 27, 30, 22, 21
        ],
        "stringency_tb": [np.nan] * 12 + [10, 20, 70, 80, 70, 60, 55, 60, 65, 70, 72, 75]
    },
    index=pd.period_range("2019-01", "2020-12", freq="M")
)


class PhanTichThangMau(PhanTichGia):
    """Dùng bảng tháng dựng sẵn để kiểm thử riêng phép tính Pearson."""

    def do_bien_dong_theo_thang(self) -> pd.DataFrame:
        return BANG_THANG_Q2.copy()


def test_tuong_quan_boi_canh_bo_covid() -> None:
    """Pearson khớp pandas; kiểm tra bỏ 02–06/2020 và ngưỡng mẫu OxCGRT."""
    b5 = PhanTichThangMau(None, CAU_HINH).tuong_quan_boi_canh()
    bang = BANG_THANG_Q2
    bang_bo_covid = bang.drop(pd.period_range("2020-02", "2020-06", freq="M"), errors="ignore")

    # GPR và VIX có 24 cặp toàn kỳ, còn 19 cặp sau khi bỏ 5 tháng COVID.
    for chi_so, cot in [("gpr", "gpr_tb"), ("vix", "vix_tb")]:
        dong = b5[b5["chi_so"] == chi_so].iloc[0]
        assert dong["so_cap_thang"] == 24
        assert dong["so_cap_thang_bo_covid"] == 19
        assert dong["pearson_r"] == pytest.approx(bang["volatility_brent"].corr(bang[cot]))
        assert dong["pearson_bo_covid"] == pytest.approx(
            bang_bo_covid["volatility_brent"].corr(bang_bo_covid[cot])
        )

    # OxCGRT chỉ có 12 tháng; sau khi bỏ COVID còn 7 cặp, dưới ngưỡng 12.
    stringency = b5[b5["chi_so"] == "stringency"].iloc[0]
    assert stringency["so_cap_thang"] == 12
    assert stringency["so_cap_thang_bo_covid"] == 7
    assert stringency["pearson_r"] == pytest.approx(
        bang["volatility_brent"].corr(bang["stringency_tb"])
    )
    assert pd.isna(stringency["pearson_bo_covid"])
    assert stringency["trang_thai_bo_covid"] == "khong_du_du_lieu"


# =====================================================================================
# 4. ĐẠT: Q5, TỔNG HỢP VÀ TRẢ LỜI CÂU HỎI
# =====================================================================================

@pytest.mark.skip(reason="Đạt chưa cài đặt tong_hop")
def test_tong_hop() -> None:
    """Đạt: thống kê mô tả đúng số tính tay; cột nhóm không tồn tại báo lỗi."""
    pass


@pytest.mark.skip(reason="Đạt chưa cài đặt Q5")
def test_gia_trung_binh_thang_theo_ngay_hieu_luc() -> None:
    """Đạt: giá VN trung bình tháng theo số ngày hiệu lực; giá Mỹ trung bình các phiên."""
    pass


@pytest.mark.skip(reason="Đạt chưa cài đặt Q5")
def test_thay_doi_gia_theo_thang_bi_khuyet() -> None:
    """Đạt: tháng thiếu giá thì không tính % nối qua tháng đó."""
    pass


@pytest.mark.skip(reason="Đạt chưa cài đặt Q5")
def test_tuong_quan_gia() -> None:
    """Đạt: Pearson Mỹ - VN cùng tháng và trễ 1 tháng đúng số tính tay."""
    pass


@pytest.mark.skip(reason="Đạt chưa cài đặt Q5")
def test_tuong_quan_bat_on() -> None:
    """Đạt: Pearson |%| với GPR, VIX; Stringency thiếu tháng thì khong_du_du_lieu."""
    pass


@pytest.mark.skip(reason="Đạt chưa cài đặt tra_loi_cau_hoi")
def test_tra_loi_cau_hoi() -> None:
    """Đạt: dict chỉ gồm giá trị vô hướng, không có vô cực, chạy lại cho cùng kết quả."""
    pass
