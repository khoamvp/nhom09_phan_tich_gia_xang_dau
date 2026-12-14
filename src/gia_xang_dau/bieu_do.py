"""Tạo biểu đồ từ kết quả phân tích."""


from __future__ import annotations


from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import DoAnError, DuLieuKhongHopLeError, ThieuCotError
from .phan_tich import BangGia, PhanTichGia


class VeBieuDo:
    """Tạo năm biểu đồ PNG từ bảng sạch và kết quả PhanTichGia. Không tính lại công thức theo một
    logic khác; chỉ ghi vào thư mục đầu ra.
    """

    def __init__(self, phan_tich: PhanTichGia, cau_hinh: CauHinh) -> None:
        """Khởi tạo đối tượng và lưu các phụ thuộc.

        Tham số:
            phan_tich: Đối tượng PhanTichGia cung cấp kết quả.
            cau_hinh: Đối tượng CauHinh dùng chung.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi tham số cần kiểm tra không hợp lệ.
        """
        self.phan_tich = phan_tich
        self.cau_hinh = cau_hinh

    def ve_dien_bien_gia(self, thu_muc_ra: Path) -> Path:
        """Vẽ diễn biến năm loại giá.

        Tham số:
            thu_muc_ra: Thư mục được phép ghi biểu đồ.

        Trả về:
            Path của hình đã lưu.

        Ngoại lệ:
            DoAnError: Khi không thể tạo hoặc lưu hình.

        Gợi ý triển khai:
            Dùng giá VND/lít, lọc phạm vi, chọn nguồn VN chính; nhãn rõ các chuỗi và đơn vị. Lưu
                PNG theo YAML, tối thiểu 150 dpi; đóng figure.
        """
        pass

    def ve_bien_dong_brent(self, thu_muc_ra: Path) -> Path:
        """Vẽ độ biến động Brent theo sự kiện (Q1).

        Tham số:
            thu_muc_ra: Thư mục được phép ghi biểu đồ.

        Trả về:
            Path của hình đã lưu.

        Ngoại lệ:
            DoAnError: Khi không thể tạo hoặc lưu hình.

        Gợi ý triển khai:
            Dùng bảng Q1, thể hiện volatility theo sự kiện và đối chứng, ghi đơn vị %. Lưu PNG
                theo YAML, tối thiểu 150 dpi; đóng figure.
        """
        pass

    def ve_tuong_quan_boi_canh(self, thu_muc_ra: Path) -> Path:
        """Vẽ tương quan GPR, VIX, OxCGRT với Brent (Q2–Q3).

        Tham số:
            thu_muc_ra: Thư mục được phép ghi biểu đồ.

        Trả về:
            Path của hình đã lưu.

        Ngoại lệ:
            DoAnError: Khi không thể tạo hoặc lưu hình.

        Gợi ý triển khai:
            Dùng hệ số Pearson từ bảng bối cảnh (b5); một cột mỗi chỉ số GPR, VIX, OxCGRT, đặt
                cạnh cột pearson_bo_covid để thấy ảnh hưởng của 03-04/2020; biểu diễn cả dấu
                âm/dương và số mẫu. Lưu PNG theo YAML, tối thiểu 150 dpi; đóng figure.
        """
        pass

    def ve_ty_so_bien_dong(self, thu_muc_ra: Path) -> Path:
        """Vẽ mức tăng giảm Mỹ–VN (Q4).

        Tham số:
            thu_muc_ra: Thư mục được phép ghi biểu đồ.

        Trả về:
            Path của hình đã lưu.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi bảng b3 rỗng.
            ThieuCotError: Khi bảng b3 thiếu cột cần vẽ.
            DoAnError: Khi không thể lưu hình.
        """
        # ===== 1. Lấy bảng b3 của Q4 (không tính lại công thức ở đây) =====
        b3 = self.phan_tich.tinh_ty_so_bien_dong()
        if not isinstance(b3, pd.DataFrame) or b3.empty:
            raise DuLieuKhongHopLeError("Bảng tỷ số biến động (b3) rỗng, không vẽ được H4")
        cot_can = ["su_kien", "nhom_nhien_lieu", "huong", "muc_my_pct", "muc_vn_pct",
                   "ty_so", "gap_pp", "trang_thai", "la_huong_chinh"]
        thieu = [cot for cot in cot_can if cot not in b3.columns]
        if thieu:
            raise ThieuCotError(f"Bảng b3 thiếu cột {thieu}")

        # ===== 2. Thứ tự sự kiện theo YAML (đúng trình tự thời gian) =====
        # Nhãn lấy từ mã sự kiện, vd "nga_ukraine_2022" -> "Nga Ukraine" xuống dòng "2022"
        cac_su_kien = [ten for ten in self.cau_hinh["su_kien"] if ten in set(b3["su_kien"])]
        nhan_su_kien = []
        for ten in cac_su_kien:
            phan_ten, nam = ten.rsplit("_", 1)
            nhan_su_kien.append(f"{phan_ten.replace('_', ' ').title()}\n{nam}")
        x = np.arange(len(cac_su_kien))
        rong = 0.38  # bề rộng mỗi cột; hai cột Mỹ - VN đứng cạnh nhau trong một nhóm

        # Chữ ghi trên mỗi nhóm cột: tỷ số, hoặc lý do không có tỷ số
        ghi_chu = {"mau_so_bang_0": "Mỹ = 0", "khong_du_du_lieu": "không đủ dữ liệu"}
        nguong = self.cau_hinh["phan_tich"]["min_muc_my_pct"]
        ghi_chu["mau_so_qua_nho"] = f"Mỹ < {nguong:g}%"

        # ===== 3. Lưới 2 x 2: hàng = hướng (tăng, giảm), cột = nhiên liệu (xăng, diesel) =====
        cac_huong = [("tang", "Mức tăng lớn nhất"), ("giam", "Mức giảm lớn nhất")]
        cac_nhom = [("xang", "Xăng"), ("diesel", "Diesel")]
        fig, cac_o = plt.subplots(2, 2, figsize=(13, 8.5))

        for i, (huong, ten_huong) in enumerate(cac_huong):
            for j, (nhom, ten_nhom) in enumerate(cac_nhom):
                o = cac_o[i, j]
                # Một dòng mỗi sự kiện, theo đúng thứ tự trục x (sự kiện thiếu -> NaN)
                dong = b3[(b3["huong"] == huong) & (b3["nhom_nhien_lieu"] == nhom)]
                dong = dong.set_index("su_kien").reindex(cac_su_kien)

                o.bar(x - rong / 2, dong["muc_my_pct"], rong, color="#257de0",
                      label="Mỹ: giá giao ngay NY Harbor (TB 7 phiên)")
                o.bar(x + rong / 2, dong["muc_vn_pct"], rong, color="#f47230",
                      label="Việt Nam: giá bán lẻ PVOIL")

                # Ghi số trên đầu cột; ô thiếu ghi chữ, KHÔNG vẽ thành cột 0
                for k, (_, d) in enumerate(dong.iterrows()):
                    hai_cot = ((-rong / 2, d["muc_my_pct"]), (rong / 2, d["muc_vn_pct"]))
                    for lech, gia_tri in hai_cot:
                        if pd.notna(gia_tri):
                            o.text(x[k] + lech, gia_tri, f"{gia_tri:.1f}".replace(".", ","),
                                   ha="center", va="bottom", fontsize=8)
                    if d["trang_thai"] == "ok":
                        chu = f"tỷ số {d['ty_so']:.2f}".replace(".", ",")
                    elif pd.notna(d["gap_pp"]) and abs(d["gap_pp"]) >= 0.05:
                        # Không có tỷ số nhưng hai bên lệch nhau -> ghi chênh lệch (cột gap_pp)
                        lech = f"{d['gap_pp']:+.1f}".replace(".", ",")
                        chu = f"{ghi_chu.get(d['trang_thai'], '')}\nchênh {lech}"
                    else:
                        chu = ghi_chu.get(d["trang_thai"], "không đủ dữ liệu")
                    # Dòng cùng hướng chính của Brent là số trả lời chính -> đánh dấu ★
                    if pd.notna(d["la_huong_chinh"]) and bool(d["la_huong_chinh"]):
                        chu = "★ " + chu
                    o.annotate(chu, (x[k], 1.0), xycoords=("data", "axes fraction"),
                               xytext=(0, -4), textcoords="offset points",
                               ha="center", va="top", fontsize=8.5, fontweight="bold")

                o.set_title(f"{ten_nhom} — {ten_huong.lower()}", fontsize=11)
                o.set_xticks(x, nhan_su_kien, fontsize=8.5)
                # Trục tung bắt đầu từ 0; chừa 45% phía trên cho số và chữ tỷ số (có thể 2 dòng)
                cao_nhat = np.nanmax([dong["muc_my_pct"].max(), dong["muc_vn_pct"].max(), 1.0])
                o.set_ylim(0, cao_nhat * 1.45)
                o.grid(axis="y", color="#dddddd", linewidth=0.6)
                o.set_axisbelow(True)
                if j == 0:
                    o.set_ylabel("% so với giá mốc trước sự kiện")

        # ===== 4. Tiêu đề, chú giải chung, ghi chú cách đọc =====
        fig.suptitle("H4. Mức tăng, giảm lớn nhất của giá xăng dầu Việt Nam so với Mỹ "
                     "trong các sự kiện", fontsize=13, fontweight="bold")
        tay_cam, nhan = cac_o[0, 0].get_legend_handles_labels()
        fig.legend(tay_cam, nhan, loc="upper center", ncol=2, frameon=False,
                   bbox_to_anchor=(0.5, 0.95))
        fig.text(0.5, 0.005, "Tỷ số = mức VN / mức Mỹ (cùng hướng). Mức = % so với giá mốc "
                 "ngay trước sự kiện. Chênh = mức VN − mức Mỹ (điểm %).\n★ = hướng chính của "
                 "Brent trong sự kiện (số trả lời chính). Giá Mỹ là giá giao ngay chưa thuế nên "
                 "tỷ số thường < 1.",
                 ha="center", fontsize=8.5, color="#555555")
        fig.tight_layout(rect=(0, 0.045, 1, 0.92))

        # ===== 5. Lưu PNG theo tên tệp và dpi trong YAML, luôn đóng figure =====
        thu_muc_ra = Path(thu_muc_ra)
        thu_muc_ra.mkdir(parents=True, exist_ok=True)
        duong_dan = thu_muc_ra / self.cau_hinh["bieu_do"]["ten_tep"]["ty_so"]
        try:
            fig.savefig(duong_dan, dpi=self.cau_hinh["bieu_do"]["dpi"])
        except OSError as loi:
            raise DoAnError(f"Không lưu được biểu đồ H4 vào {duong_dan}: {loi}") from loi
        finally:
            plt.close(fig)
        return duong_dan

    def ve_tuong_quan_gia(self, thu_muc_ra: Path) -> Path:
        """Vẽ heatmap mức phản ứng của giá VN và Mỹ với bất ổn (Q5).

        Tham số:
            thu_muc_ra: Thư mục được phép ghi biểu đồ.

        Trả về:
            Path của hình đã lưu.

        Ngoại lệ:
            DoAnError: Khi không thể tạo hoặc lưu hình.

        Gợi ý triển khai:
            Dùng bảng b6 của tuong_quan_bat_on(): dòng là chỉ số (GPR, VIX, Stringency), cột là
                xăng Mỹ, xăng VN, diesel Mỹ, diesel VN (cột Mỹ và VN của cùng nhiên liệu đứng
                cạnh nhau). Ghi số r trong ô; có thể ghi thêm r cùng tháng và trễ 1 tháng của b4
                ở chú thích. Thang màu từ -1 đến 1, ô thiếu để trống, không điền 0. Lưu PNG theo
                YAML, tối thiểu 150 dpi; đóng figure.
        """
        pass

    def ve_tat_ca(self, thu_muc_ra: Path) -> list[Path]:
        """Điều phối tạo năm biểu đồ.

        Tham số:
            thu_muc_ra: Thư mục được phép ghi biểu đồ.

        Trả về:
            Danh sách Path của các hình PNG.

        Ngoại lệ:
            DoAnError: Khi một biểu đồ không tạo được.

        Gợi ý triển khai:
            Gọi các phương thức vẽ, dùng cùng thư mục đầu ra và cấu hình; không ghi ngoài thư
                mục được truyền.
        """
        pass


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Vẽ biểu đồ qua giao diện bắt buộc.

    Tham số:
        df: DataFrame đầu vào theo hợp đồng của phương thức.
        thu_muc_ra: Thư mục được phép ghi biểu đồ.

    Trả về:
        Danh sách Path.

    Ngoại lệ:
        DoAnError: Khi đầu vào, cấu hình hoặc thao tác không hợp lệ.

    Gợi ý triển khai:
        Tạo BangGia, PhanTichGia, VeBieuDo; gọi ve_tat_ca() và chỉ ghi vào thư mục được truyền.
            Wrapper chỉ tạo đối tượng và gọi phương thức, không chứa thuật toán.
    """
    pass
