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

    MAU_MY = "#257de0"
    MAU_VN = "#f47230"
    MAU_PHU = "#808080"

    def _luu_hinh(self, fig, thu_muc_ra: Path, ma_hinh: str) -> Path:
        """Lưu PNG theo cấu hình và luôn đóng hình sau khi lưu."""
        try:
            cfg = self.cau_hinh["bieu_do"]
            tep = Path(thu_muc_ra) / cfg["ten_tep"][ma_hinh]
            tep.parent.mkdir(parents=True, exist_ok=True)
            fig.savefig(tep, dpi=max(150, int(cfg["dpi"])), bbox_inches="tight")
            return tep
        except OSError as loi:
            raise DoAnError(f"Không lưu được biểu đồ {ma_hinh}: {loi}") from loi
        finally:
            plt.close(fig)

    @staticmethod
    def _kiem_tra_bang(bang: pd.DataFrame, ten: str, hinh: str, cot_can: list[str]) -> None:
        """Kiểm tra bảng trước khi tạo hình, giữ thứ tự các cột thiếu."""
        if bang.empty:
            raise DuLieuKhongHopLeError(f"Bảng {ten} rỗng, không vẽ được {hinh}")
        thieu = [cot for cot in cot_can if cot not in bang.columns]
        if thieu:
            raise ThieuCotError(f"Bảng {ten} thiếu cột {thieu}")

    @staticmethod
    def _dinh_dang_bieu_do_cot(o, tieu_de: str, ghi_chu: str) -> None:
        """Dùng chung lưới, tiêu đề, chú thích và lề của H2 và H3."""
        o.grid(axis="y", color="#dddddd", linewidth=0.6)
        o.set_axisbelow(True)
        o.set_title(tieu_de, fontsize=12, fontweight="bold")
        o.figure.text(0.5, 0.005, ghi_chu, ha="center", fontsize=8.5, color="#555555")
        o.figure.tight_layout(rect=(0, 0.03, 1, 1))

    @staticmethod
    def _nhan_brent(dong, doi_chung: str, nguong: int) -> str:
        """Ghi tỷ số cho sự kiện đủ dữ liệu và đánh dấu mẫu nhỏ."""
        if pd.isna(dong.volatility_pct):
            return "không đủ dữ liệu"
        chu = f"{dong.volatility_pct:.1f}%"
        if dong.su_kien != doi_chung and pd.notna(dong.so_lan):
            chu += f"\n× {dong.so_lan:.2f}"
        chu += f"\nn = {int(dong.so_loi_suat)}"
        if dong.so_loi_suat < 2 * nguong:
            chu += " (mẫu nhỏ)"
        return chu.replace(".", ",")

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
        nguon_vn = self.cau_hinh["phan_tich"]["nguon_vn_chinh"]
        df = df[(df["thi_truong"] != "viet_nam") | (df["nguon"] == nguon_vn)]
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
        b2 = self.phan_tich.bien_dong_theo_su_kien()
        self._kiem_tra_bang(b2, "b2", "H2", [
            "su_kien", "so_loi_suat", "volatility_pct", "so_lan", "trang_thai"
        ])
        cfg = self.cau_hinh["phan_tich"]
        doi_chung = cfg["ma_doi_chung"]
        nguong = cfg["min_loi_suat_su_kien"]
        x = np.arange(len(b2))
        gia_tri = b2["volatility_pct"]
        la_doi_chung = b2["su_kien"] == doi_chung
        mau = np.where(la_doi_chung, self.MAU_VN, self.MAU_MY)
        nhan = b2["su_kien"].str.replace("_", " ").mask(la_doi_chung, "Đối chứng")

        fig, o = plt.subplots(figsize=(11, 5.5))
        o.bar(x, gia_tri, 0.6, color=mau)
        moc = gia_tri[la_doi_chung]
        if not moc.empty and pd.notna(moc.iloc[0]):
            o.axhline(moc.iloc[0], color=self.MAU_PHU, linestyle="--", linewidth=1)

        for k, dong in enumerate(b2.itertuples(index=False)):
            y = 0 if pd.isna(dong.volatility_pct) else dong.volatility_pct
            o.text(k, y, self._nhan_brent(dong, doi_chung, nguong),
                   ha="center", va="bottom", fontsize=8.5)

        o.set_xticks(x, nhan, fontsize=9)
        o.set_ylabel("Độ biến động quy năm (%)")
        o.set_ylim(0, np.nanmax([gia_tri.max(), 1.0]) * 1.3)
        self._dinh_dang_bieu_do_cot(
            o, "H2. Độ biến động giá dầu Brent trong các sự kiện so với giai đoạn đối chứng",
            "Độ biến động = độ lệch chuẩn lợi suất log ngày × √252. "
            "× = số lần so với đối chứng (đường nét đứt). n = số lợi suất hợp lệ.",
        )
        return self._luu_hinh(fig, thu_muc_ra, "brent")

    @staticmethod
    def _ve_nhom_pearson(o, x, rong, he_so, so_cap, mau, nhan) -> None:
        """Vẽ một nhóm cột H3 và đặt nhãn theo dấu của hệ số."""
        o.bar(x, he_so, rong, color=mau, label=nhan)
        for vi_tri, r, n in zip(x, he_so, so_cap):
            if pd.isna(r):
                chu, y = "không đủ\ndữ liệu", 0.0
            else:
                chu, y = f"{r:.2f}\nn = {int(n)}", r
            o.text(vi_tri, y, chu.replace(".", ","), ha="center",
                   va="bottom" if y >= 0 else "top", fontsize=8.5)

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
        b5 = self.phan_tich.tuong_quan_boi_canh()
        self._kiem_tra_bang(b5, "b5", "H3", [
            "chi_so", "pearson_r", "pearson_bo_covid", "so_cap_thang", "so_cap_thang_bo_covid"
        ])
        thang_bo = ", ".join(self.cau_hinh["phan_tich"]["thang_kiem_tra_do_vung"] or [])
        ten = {"gpr": "GPR (địa chính trị)", "vix": "VIX (tài chính)",
               "stringency": "OxCGRT Stringency (dịch bệnh)"}
        x = np.arange(len(b5))
        rong = 0.36
        fig, o = plt.subplots(figsize=(10, 5.5))
        self._ve_nhom_pearson(o, x - rong / 2, rong, b5["pearson_r"],
                              b5["so_cap_thang"], self.MAU_MY, "Toàn kỳ")
        self._ve_nhom_pearson(o, x + rong / 2, rong, b5["pearson_bo_covid"],
                              b5["so_cap_thang_bo_covid"], self.MAU_VN, f"Bỏ tháng {thang_bo}")
        o.axhline(0, color="#382E2E", linewidth=0.8)
        o.set_xticks(x, [ten.get(ma, ma) for ma in b5["chi_so"]], fontsize=9.5)
        o.set_ylim(-1, 1)
        o.set_ylabel("Hệ số tương quan Pearson r")
        o.legend(loc="upper right", frameon=False)
        self._dinh_dang_bieu_do_cot(
            o, "H3. Tương quan theo tháng giữa chỉ số bất ổn và độ biến động Brent",
            "n = số cặp tháng có đủ dữ liệu cả hai biến. Tương quan không "
            "chứng minh quan hệ nhân quả.",
        )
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

                o.bar(x - rong / 2, dong["muc_my_pct"], rong, color=self.MAU_MY,
                      label="Mỹ: giá giao ngay NY Harbor (TB 7 phiên)")
                o.bar(x + rong / 2, dong["muc_vn_pct"], rong, color=self.MAU_VN,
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

        return self._luu_hinh(fig, thu_muc_ra, "ty_so")

    MAU_MY_NHAT = "#a8cbf3"
    MAU_VN_NHAT = "#f9c3a6"

    def ve_bat_on_bien_dong_gia(self, thu_muc_ra: Path) -> Path:
        """Vẽ biến động giá Mỹ, VN ở tháng bất ổn cao và tháng bình thường (H5, Q5).

        Ba ô: GPR (địa chính trị), VIX (tài chính), Stringency (phong tỏa COVID). Mỗi ô có
        xăng và diesel, mỗi nhiên liệu bốn cột: Mỹ bình thường, Mỹ cao, VN bình thường, VN cao.
        Trên mỗi nhiên liệu ghi tỷ số VN / Mỹ của tháng bình thường -> tháng bất ổn cao.

        Tham số:
            thu_muc_ra: Thư mục được phép ghi biểu đồ.

        Trả về:
            Path của hình đã lưu.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi bảng b7 rỗng.
            ThieuCotError: Khi bảng b7 thiếu cột cần vẽ.
            DoAnError: Khi không thể lưu hình.
        """
        b7 = self.phan_tich.so_sanh_thang_bat_on_cao()
        self._kiem_tra_bang(b7, "b7", "H5", [
            "chi_so", "nhom_nhien_lieu", "nhom_thang", "so_thang_my", "so_thang_vn",
            "bien_dong_my_pct", "bien_dong_vn_pct", "ty_so_vn_my", "trang_thai",
        ])
        ten_chi_so = {
            "gpr": "GPR: bất ổn địa chính trị",
            "vix": "VIX: bất ổn tài chính",
            "stringency": "Stringency: phong tỏa COVID",
        }
        ten_nhien_lieu = {"xang": "Xăng", "diesel": "Diesel"}
        # Thứ tự 4 cột trong một nhiên liệu: (thị trường, nhóm tháng, màu, nhãn chú giải)
        cac_cot = [
            ("my", "binh_thuong", self.MAU_MY_NHAT, "Mỹ: tháng bình thường"),
            ("my", "cao", self.MAU_MY, "Mỹ: tháng bất ổn cao"),
            ("vn", "binh_thuong", self.MAU_VN_NHAT, "VN: tháng bình thường"),
            ("vn", "cao", self.MAU_VN, "VN: tháng bất ổn cao"),
        ]
        rong = 0.2
        cac_chi_so = list(dict.fromkeys(b7["chi_so"]))
        fig, cac_o = plt.subplots(1, len(cac_chi_so), figsize=(13, 5.2), sharey=True)
        cac_o = np.atleast_1d(cac_o)

        for o, chi_so in zip(cac_o, cac_chi_so):
            bang = b7[b7["chi_so"] == chi_so].set_index(["nhom_nhien_lieu", "nhom_thang"])
            cac_nhien_lieu = list(dict.fromkeys(b7.loc[b7["chi_so"] == chi_so,
                                                       "nhom_nhien_lieu"]))
            for vi_tri, nhien_lieu in enumerate(cac_nhien_lieu):
                # Vẽ 4 cột quanh vị trí của nhiên liệu, ghi giá trị trên đầu cột
                for k, (thi_truong, nhom_thang, mau, nhan) in enumerate(cac_cot):
                    gia_tri = bang.loc[(nhien_lieu, nhom_thang), f"bien_dong_{thi_truong}_pct"]
                    x = vi_tri + (k - 1.5) * rong
                    o.bar(x, 0 if pd.isna(gia_tri) else gia_tri, rong, color=mau,
                          label=nhan if vi_tri == 0 else None)
                    if pd.notna(gia_tri):
                        o.text(x, gia_tri, f"{gia_tri:.1f}".replace(".", ","),
                               ha="center", va="bottom", fontsize=7.5)

                # Nhãn tổng hợp của nhiên liệu: tỷ số VN / Mỹ hoặc lý do không có tỷ số
                binh_thuong = bang.loc[(nhien_lieu, "binh_thuong")]
                cao = bang.loc[(nhien_lieu, "cao")]
                if pd.notna(binh_thuong["ty_so_vn_my"]) and pd.notna(cao["ty_so_vn_my"]):
                    mui_ten = "↑" if cao["ty_so_vn_my"] > binh_thuong["ty_so_vn_my"] else "↓"
                    chu = (f"VN/Mỹ {binh_thuong['ty_so_vn_my']:.2f} → "
                           f"{cao['ty_so_vn_my']:.2f} {mui_ten}").replace(".", ",")
                elif cao["trang_thai"] == "thang_cao_khac_nhau":
                    chu = "Tháng cao của Mỹ và VN\nkhác nhau: không chia"
                else:
                    chu = "không đủ dữ liệu"
                chu += f"\nn cao = {int(cao['so_thang_my'])}"
                o.text(vi_tri, 0.97, chu, transform=o.get_xaxis_transform(), ha="center",
                       va="top", fontsize=8.5, fontweight="bold")

            o.set_xticks(range(len(cac_nhien_lieu)),
                         [ten_nhien_lieu.get(ma, ma) for ma in cac_nhien_lieu])
            o.set_title(ten_chi_so.get(chi_so, chi_so), fontsize=10.5)
            o.grid(axis="y", color="#dddddd", linewidth=0.6)
            o.set_axisbelow(True)

        cac_o[0].set_ylabel("Biến động giá trung bình tháng (%)")
        tran = np.nanmax(b7[["bien_dong_my_pct", "bien_dong_vn_pct"]].to_numpy(dtype=float),
                         initial=0.0)
        cac_o[0].set_ylim(0, max(tran, 1.0) * 1.35)
        fig.suptitle("H5. Khi bất ổn tăng cao, giá xăng dầu Việt Nam biến động bằng bao nhiêu "
                     "phần giá Mỹ?", fontsize=12, fontweight="bold")
        fig.legend(*cac_o[0].get_legend_handles_labels(), loc="upper center", ncol=4,
                   frameon=False, bbox_to_anchor=(0.5, 0.955), fontsize=9)
        phan_vi = self.cau_hinh["phan_tich"]["phan_vi_bat_on"]
        fig.text(0.5, 0.005,
                 f"Tháng bất ổn cao = chỉ số trên phân vị {phan_vi * 100:.0f} của chính thị "
                 "trường đó; n cao = số tháng bất ổn cao. Biến động = |% thay đổi giá trung bình "
                 "tháng|.\nVN/Mỹ = biến động VN / biến động Mỹ (tháng bình thường → tháng bất ổn "
                 "cao). So sánh theo nhóm tháng, không chứng minh quan hệ nhân quả.",
                 ha="center", fontsize=8.5, color="#555555")
        fig.tight_layout(rect=(0, 0.06, 1, 0.91))
        return self._luu_hinh(fig, thu_muc_ra, "bat_on_cao")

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
        try:
            thu_muc = Path(thu_muc_ra)
            thu_muc.mkdir(parents=True, exist_ok=True)

            return [
                self.ve_dien_bien_gia(thu_muc),
                self.ve_bien_dong_brent(thu_muc),
                self.ve_tuong_quan_boi_canh(thu_muc),
                self.ve_ty_so_bien_dong(thu_muc),
                self.ve_bat_on_bien_dong_gia(thu_muc),
            ]
        except DoAnError:
            raise
        except Exception as loi:
            raise DoAnError(f"Không thể tạo đầy đủ năm biểu đồ: {loi}") from loi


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
    cau_hinh = CauHinh.tu_tep(Path(__file__).resolve().parents[2] / "cau_hinh.yaml")
    bang_gia = BangGia(df, cau_hinh)
    phan_tich = PhanTichGia(bang_gia, cau_hinh)
    bieu_do = VeBieuDo(phan_tich, cau_hinh)
    return bieu_do.ve_tat_ca(Path(thu_muc_ra))
