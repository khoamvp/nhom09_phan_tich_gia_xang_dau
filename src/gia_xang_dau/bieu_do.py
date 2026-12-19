"""Vẽ năm biểu đồ PNG từ các bảng kết quả của PhanTichGia."""
from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import DoAnError, DuLieuKhongHopLeError, ThieuCotError
from .phan_tich import BangGia, PhanTichGia


class VeBieuDo:
    """Vẽ H1–H5 theo cấu hình, dùng số liệu do lớp phân tích cung cấp."""

    MAU_MY = "#257de0"
    MAU_VN = "#f47230"
    MAU_PHU = "#808080"

    def __init__(self, phan_tich: PhanTichGia, cau_hinh: CauHinh) -> None:
        """Lưu các phụ thuộc dùng chung cho năm biểu đồ.

        Tham số:
            phan_tich: Đối tượng cung cấp bảng giá và kết quả.
            cau_hinh: Cấu hình của dự án.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            Không có; chỉ lưu tham chiếu, dữ liệu được kiểm tra khi vẽ từng hình.
        """
        self.phan_tich = phan_tich
        self.cau_hinh = cau_hinh

    # Màu dùng chung cho mọi hình: Mỹ xanh, Việt Nam cam (giống H4), Brent xám
    MAU_MY = "#257de0"
    MAU_VN = "#f47230"
    MAU_PHU = "#8c8c8c"

    def _luu_hinh(self, fig: plt.Figure, thu_muc_ra: Path, khoa_ten_tep: str) -> Path:
        """Lưu hình vào thư mục được truyền theo tên tệp và dpi trong YAML, luôn đóng figure.

        Tham số:
            fig: Figure đã vẽ xong.
            thu_muc_ra: Thư mục được phép ghi biểu đồ.
            khoa_ten_tep: Khóa trong bieu_do.ten_tep của YAML, vd "dien_bien".

        Trả về:
            Path của hình đã lưu.

        Ngoại lệ:
            DoAnError: Khi không lưu được hình.
        """
        thu_muc_ra = Path(thu_muc_ra)
        duong_dan = thu_muc_ra / self.cau_hinh["bieu_do"]["ten_tep"][khoa_ten_tep]
        try:
            thu_muc_ra.mkdir(parents=True, exist_ok=True)
            fig.savefig(duong_dan, dpi=self.cau_hinh["bieu_do"]["dpi"], bbox_inches="tight")
        except OSError as loi:
            raise DoAnError(f"Không lưu được biểu đồ vào {duong_dan}: {loi}") from loi
        finally:
            plt.close(fig)
        return duong_dan

    def _to_nen_su_kien(self, o: plt.Axes) -> None:
        """Tô nền xám nhạt các cửa sổ sự kiện khai báo trong YAML."""
        for moc in self.cau_hinh["su_kien"].values():
            o.axvspan(pd.Timestamp(moc["bat_dau"]), pd.Timestamp(moc["ket_thuc"]),
                      color="#bbbbbb", alpha=0.25, linewidth=0)

    def ve_dien_bien_gia(self, thu_muc_ra: Path) -> Path:
        """Vẽ diễn biến năm loại giá (H1), cùng đơn vị VND/lít.

        Tham số:
            thu_muc_ra: Thư mục được phép ghi biểu đồ.

        Trả về:
            Path của hình đã lưu.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi không có dòng giá nào trong phạm vi nghiên cứu.
            DoAnError: Khi không thể lưu hình.
        """
        # ===== 1. Lấy bảng sạch trong phạm vi nghiên cứu (bảng dài: mỗi dòng một giá) =====
        bang_gia = self.phan_tich.bang_gia
        df = bang_gia.lay_trong_pham_vi(bang_gia.lay_tat_ca())
        if df.empty:
            raise DuLieuKhongHopLeError("Không có giá trong phạm vi nghiên cứu để vẽ H1")

        def lay_chuoi(ma_chuoi: str) -> pd.DataFrame:
            """Lọc một chuỗi giá theo ma_chuoi, sắp theo ngày."""
            return df[df["ma_chuoi"] == ma_chuoi].sort_values("ngay")

        # ===== 2. Hai ô: xăng và diesel; mỗi ô có Mỹ, VN và Brent làm nền tham chiếu =====
        cap_so_sanh = self.cau_hinh["phan_tich"]["cap_so_sanh"]
        ten_nhom = {"xang": "Xăng (Mỹ: gasoline NY Harbor, VN: E5 RON92)",
                    "diesel": "Diesel (Mỹ: ULSD NY Harbor, VN: diesel 0,05S)"}
        brent = lay_chuoi("brent")
        fig, cac_o = plt.subplots(2, 1, figsize=(12, 8), sharex=True)

        for o, (nhom, (ma_my, ma_vn)) in zip(cac_o, cap_so_sanh.items()):
            self._to_nen_su_kien(o)
            o.plot(brent["ngay"], brent["gia_vnd_lit"], color=self.MAU_PHU, linewidth=0.8,
                   label="Dầu thô Brent (quy đổi)")
            my = lay_chuoi(ma_my)
            o.plot(my["ngay"], my["gia_vnd_lit"], color=self.MAU_MY, linewidth=1.0,
                   label="Mỹ: giá giao ngay")
            # Giá VN là giá điều hành giữ nguyên tới kỳ điều chỉnh sau -> vẽ dạng bậc thang
            vn = lay_chuoi(ma_vn)
            o.step(vn["ngay"], vn["gia_vnd_lit"], where="post", color=self.MAU_VN,
                   linewidth=1.6, label="Việt Nam: giá bán lẻ PVOIL")
            o.set_title(ten_nhom.get(nhom, nhom), fontsize=11)
            o.set_ylabel("VND/lít")
            o.grid(axis="y", color="#dddddd", linewidth=0.6)
            o.legend(loc="upper left", fontsize=9, frameon=False)

        cac_o[-1].set_xlim(pd.Timestamp(self.cau_hinh["thoi_gian"]["bat_dau"]),
                           pd.Timestamp(self.cau_hinh["thoi_gian"]["ket_thuc"]))
        fig.suptitle("H1. Diễn biến giá dầu thô và xăng dầu Mỹ – Việt Nam (VND/lít)",
                     fontsize=13, fontweight="bold")
        fig.text(0.5, 0.005, "Nền xám: các cửa sổ sự kiện trong cau_hinh.yaml. Giá Mỹ là giá "
                 "giao ngay chưa thuế, phí; giá VN là giá bán lẻ đã gồm thuế, phí.",
                 ha="center", fontsize=8.5, color="#555555")
        fig.tight_layout(rect=(0, 0.02, 1, 0.97))
        return self._luu_hinh(fig, thu_muc_ra, "dien_bien")

    def ve_bien_dong_brent(self, thu_muc_ra: Path) -> Path:
        """Vẽ độ biến động Brent theo sự kiện so với nhóm đối chứng (H2, Q1).

        Tham số:
            thu_muc_ra: Thư mục được phép ghi biểu đồ.

        Trả về:
            Path của hình đã lưu.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi bảng b2 rỗng.
            ThieuCotError: Khi bảng b2 thiếu cột cần vẽ.
            DoAnError: Khi không thể lưu hình.
        """
        # ===== 1. Lấy bảng b2 của Q1 (không tính lại công thức ở đây) =====
        b2 = self.phan_tich.bien_dong_theo_su_kien()
        if b2.empty:
            raise DuLieuKhongHopLeError("Bảng b2 rỗng, không vẽ được H2")
        cot_can = ["su_kien", "so_loi_suat", "volatility_pct", "so_lan", "trang_thai"]
        thieu = [cot for cot in cot_can if cot not in b2.columns]
        if thieu:
            raise ThieuCotError(f"Bảng b2 thiếu cột {thieu}")

        # ===== 2. Một cột mỗi nhóm; nhóm đối chứng màu xám, sự kiện màu xanh =====
        ma_doi_chung = self.cau_hinh["phan_tich"]["ma_doi_chung"]
        nguong = self.cau_hinh["phan_tich"]["min_loi_suat_su_kien"]
        x = np.arange(len(b2))
        mau = [self.MAU_PHU if ten == ma_doi_chung else self.MAU_MY for ten in b2["su_kien"]]
        nhan = ["Đối chứng" if ten == ma_doi_chung else ten.replace("_", " ")
                for ten in b2["su_kien"]]

        fig, o = plt.subplots(figsize=(11, 5.5))
        o.bar(x, b2["volatility_pct"], 0.6, color=mau)

        # Đường ngang = mức đối chứng, để so "gấp bao nhiêu lần" bằng mắt
        vol_doi_chung = b2.loc[b2["su_kien"] == ma_doi_chung, "volatility_pct"]
        if not vol_doi_chung.empty and pd.notna(vol_doi_chung.iloc[0]):
            o.axhline(vol_doi_chung.iloc[0], color=self.MAU_PHU, linestyle="--", linewidth=1)

        # Ghi số lần so với đối chứng và số lợi suất (n) trên đầu cột
        for k, (_, d) in enumerate(b2.iterrows()):
            if pd.isna(d["volatility_pct"]):
                o.text(x[k], 0, "không đủ dữ liệu", ha="center", va="bottom", fontsize=8.5)
                continue
            chu = f"{d['volatility_pct']:.1f}%"
            if d["su_kien"] != ma_doi_chung and pd.notna(d["so_lan"]):
                chu += f"\n× {d['so_lan']:.2f}"
            chu += f"\nn = {int(d['so_loi_suat'])}"
            if d["so_loi_suat"] < 2 * nguong:
                chu += " (mẫu nhỏ)"
            o.text(x[k], d["volatility_pct"], chu.replace(".", ","), ha="center",
                   va="bottom", fontsize=8.5)

        o.set_xticks(x, nhan, fontsize=9)
        o.set_ylabel("Độ biến động quy năm (%)")
        o.set_ylim(0, np.nanmax([b2["volatility_pct"].max(), 1.0]) * 1.3)
        o.grid(axis="y", color="#dddddd", linewidth=0.6)
        o.set_axisbelow(True)
        o.set_title("H2. Độ biến động giá dầu Brent trong các sự kiện so với giai đoạn đối chứng",
                    fontsize=12, fontweight="bold")
        fig.text(0.5, 0.005, "Độ biến động = độ lệch chuẩn lợi suất log ngày × √252. "
                 "× = số lần so với đối chứng (đường nét đứt). n = số lợi suất hợp lệ.",
                 ha="center", fontsize=8.5, color="#555555")
        fig.tight_layout(rect=(0, 0.03, 1, 1))
        return self._luu_hinh(fig, thu_muc_ra, "brent")

    def ve_tuong_quan_boi_canh(self, thu_muc_ra: Path) -> Path:
        """Vẽ hệ số Pearson của GPR, VIX, OxCGRT với độ biến động Brent (H3, Q2–Q3).

        Tham số:
            thu_muc_ra: Thư mục được phép ghi biểu đồ.

        Trả về:
            Path của hình đã lưu.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi bảng b5 rỗng.
            ThieuCotError: Khi bảng b5 thiếu cột cần vẽ.
            DoAnError: Khi không thể lưu hình.
        """
        # ===== 1. Lấy bảng b5 của Q2–Q3 =====
        b5 = self.phan_tich.tuong_quan_boi_canh()
        if b5.empty:
            raise DuLieuKhongHopLeError("Bảng b5 rỗng, không vẽ được H3")
        cot_can = ["chi_so", "pearson_r", "pearson_bo_covid", "so_cap_thang",
                   "so_cap_thang_bo_covid"]
        thieu = [cot for cot in cot_can if cot not in b5.columns]
        if thieu:
            raise ThieuCotError(f"Bảng b5 thiếu cột {thieu}")

        # ===== 2. Hai cột mỗi chỉ số: toàn kỳ và sau khi bỏ các tháng sốc COVID =====
        thang_bo = ", ".join(self.cau_hinh["phan_tich"]["thang_kiem_tra_do_vung"] or [])
        ten_chi_so = {"gpr": "GPR (địa chính trị)", "vix": "VIX (tài chính)",
                      "stringency": "OxCGRT Stringency (dịch bệnh)"}
        x = np.arange(len(b5))
        rong = 0.36
        hai_nhom = [("pearson_r", "so_cap_thang", "Toàn kỳ", self.MAU_MY, -rong / 2),
                    ("pearson_bo_covid", "so_cap_thang_bo_covid", f"Bỏ tháng {thang_bo}",
                     self.MAU_PHU, rong / 2)]

        fig, o = plt.subplots(figsize=(10, 5.5))
        for cot_r, cot_n, nhan, mau, lech in hai_nhom:
            o.bar(x + lech, b5[cot_r], rong, color=mau, label=nhan)
            for k, (_, d) in enumerate(b5.iterrows()):
                if pd.isna(d[cot_r]):
                    chu, y = "không đủ\ndữ liệu", 0.0
                else:
                    chu, y = f"{d[cot_r]:.2f}\nn = {int(d[cot_n])}", d[cot_r]
                # Cột dương ghi phía trên, cột âm ghi phía dưới
                o.text(x[k] + lech, y, chu.replace(".", ","), ha="center",
                       va="bottom" if y >= 0 else "top", fontsize=8.5)

        o.axhline(0, color="#333333", linewidth=0.8)
        o.set_xticks(x, [ten_chi_so.get(ten, ten) for ten in b5["chi_so"]], fontsize=9.5)
        o.set_ylim(-1, 1)
        o.set_ylabel("Hệ số tương quan Pearson r")
        o.grid(axis="y", color="#dddddd", linewidth=0.6)
        o.set_axisbelow(True)
        o.legend(loc="upper right", frameon=False)
        o.set_title("H3. Tương quan theo tháng giữa chỉ số bất ổn và độ biến động Brent",
                    fontsize=12, fontweight="bold")
        fig.text(0.5, 0.005, "n = số cặp tháng có đủ dữ liệu cả hai biến. Tương quan không "
                 "chứng minh quan hệ nhân quả.", ha="center", fontsize=8.5, color="#555555")
        fig.tight_layout(rect=(0, 0.03, 1, 1))
        return self._luu_hinh(fig, thu_muc_ra, "boi_canh")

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
        b3 = self.phan_tich.tinh_ty_so_bien_dong()
        if b3.empty:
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

        nguong = self.cau_hinh["phan_tich"]["min_muc_my_pct"]
        ghi_chu = {"mau_so_bang_0": "Mỹ = 0", "mau_so_qua_nho": f"Mỹ < {nguong:g}%",
                   "khong_du_du_lieu": "không đủ dữ liệu"}
        cac_huong = [("tang", "mức tăng lớn nhất"), ("giam", "mức giảm lớn nhất")]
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
        return self._luu_hinh(fig, thu_muc_ra, "ty_so")

    def ve_tuong_quan_gia(self, thu_muc_ra: Path) -> Path:
        """Vẽ heatmap mức phản ứng của giá VN và Mỹ với bất ổn (Q5).

        Tham số:
            thu_muc_ra: Thư mục được phép ghi biểu đồ.

        Trả về:
            Path của hình đã lưu.

        Ngoại lệ:
            DoAnError: Khi không thể tạo hoặc lưu hình.
        """
        b6 = self.phan_tich.tuong_quan_bat_on()
        b4 = self.phan_tich.tuong_quan_gia()
        if b6.empty:
            raise DoAnError("Bảng tương quan bất ổn (b6) rỗng, không thể vẽ heatmap.")

        # Sắp xếp ma trận 3 dòng x 4 cột theo đúng thứ tự yêu cầu
        bang_xoay = b6.pivot_table(
            index="chi_so",
            columns=["nhom_nhien_lieu", "thi_truong"],
            values="pearson_r",
            aggfunc="first",
        )
        thu_tu_dong = ["gpr", "vix", "stringency"]
        thu_tu_cot = [
            ("xang", "my"),
            ("xang", "viet_nam"),
            ("diesel", "my"),
            ("diesel", "viet_nam"),
        ]
        ma_tran = bang_xoay.reindex(index=thu_tu_dong, columns=thu_tu_cot).to_numpy(
            dtype=float
        )

        if np.isnan(ma_tran).all():
            raise DoAnError("Không có giá trị tương quan hợp lệ để vẽ heatmap.")

        fig, ax = plt.subplots(figsize=(8, 5))

        # Thang màu cố định [-1, 1]; ô NaN tự động để trống, không điền 0
        im = ax.imshow(ma_tran, cmap="RdBu_r", vmin=-1.0, vmax=1.0, aspect="auto")
        cbar = fig.colorbar(im, ax=ax)
        cbar.set_label("Hệ số tương quan Pearson (r)")

        # Ghi giá trị r vào từng ô có dữ liệu
        for i in range(ma_tran.shape[0]):
            for j in range(ma_tran.shape[1]):
                gia_tri = ma_tran[i, j]
                if not np.isnan(gia_tri):
                    mau_chu = "white" if abs(gia_tri) > 0.55 else "black"
                    ax.text(
                        j,
                        i,
                        f"{gia_tri:.2f}",
                        ha="center",
                        va="center",
                        color=mau_chu,
                        fontsize=10,
                        fontweight="bold",
                    )

        # Đường kẻ phân tách nhóm Xăng và nhóm Diesel
        ax.axvline(1.5, color="black", linewidth=1.5)

        ax.set_xticks(range(4))
        ax.set_xticklabels(["Xăng Mỹ", "Xăng VN", "Diesel Mỹ", "Diesel VN"])
        ax.set_yticks(range(3))
        ax.set_yticklabels(["GPR", "VIX", "Stringency"])
        ax.set_title("Mức phản ứng biến động giá Mỹ & VN với bất ổn (Q5)")

        # Ghi chú thêm r cùng tháng và r trễ 1 tháng từ b4
        if not b4.empty:
            cac_ghi_chu = []
            for _, dong in b4.iterrows():
                r_cung = dong.get("pearson_r")
                r_tre = dong.get("pearson_tre_1_thang")
                s_cung = f"{r_cung:.2f}" if pd.notna(r_cung) else "N/A"
                s_tre = f"{r_tre:.2f}" if pd.notna(r_tre) else "N/A"
                cac_ghi_chu.append(
                    f"{dong['chuoi_my']}–{dong['chuoi_vn']}: r={s_cung}, trễ 1T={s_tre}"
                )
            ax.set_xlabel(
                "Tương quan giá Mỹ–VN (b4): " + " | ".join(cac_ghi_chu),
                fontsize=9,
            )

        return self._luu_hinh(fig, thu_muc_ra, "tuong_quan_gia")

    def ve_tat_ca(self, thu_muc_ra: Path) -> list[Path]:
        """Điều phối tạo năm biểu đồ.

        Tham số:
            thu_muc_ra: Thư mục được phép ghi biểu đồ.

        Trả về:
            Danh sách Path của các hình PNG.

        Ngoại lệ:
            DoAnError: Khi một biểu đồ không tạo được.
        """
        # Mỗi hàm vẽ tự tạo thư mục khi lưu và tự báo DoAnError nếu không lưu được
        return [
            self.ve_dien_bien_gia(thu_muc_ra),
            self.ve_bien_dong_brent(thu_muc_ra),
            self.ve_tuong_quan_boi_canh(thu_muc_ra),
            self.ve_ty_so_bien_dong(thu_muc_ra),
            self.ve_tuong_quan_gia(thu_muc_ra),
        ]


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Vẽ biểu đồ qua giao diện bắt buộc.

    Tham số:
        df: DataFrame đầu vào theo hợp đồng của phương thức.
        thu_muc_ra: Thư mục được phép ghi biểu đồ.

    Trả về:
        Danh sách Path.

    Ngoại lệ:
        DoAnError: Khi đầu vào, cấu hình hoặc thao tác không hợp lệ.
    """
    cau_hinh = CauHinh.tu_tep(Path(__file__).resolve().parents[2] / "cau_hinh.yaml")
    phan_tich = PhanTichGia(BangGia(df, cau_hinh), cau_hinh)
    bieu_do = VeBieuDo(phan_tich, cau_hinh)
    return bieu_do.ve_tat_ca(Path(thu_muc_ra))
