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
        """
        self.phan_tich = phan_tich
        self.cau_hinh = cau_hinh

    @staticmethod
    @contextmanager
    def _khung_hinh(kich_thuoc, hang=1, cot=1):
        """Đóng hình ngay cả khi vẽ hoặc lưu bị lỗi."""
        fig = plt.figure(figsize=kich_thuoc)
        try:
            yield fig, fig.subplots(hang, cot)
        finally:
            plt.close(fig)

    def _luu_hinh(self, fig, thu_muc_ra: Path, ma_hinh: str, *, cat_le=False) -> Path:
        """Lưu PNG theo YAML. H1 và H5 cắt lề khi lưu, H2–H4 đã căn lề khi vẽ."""
        cfg = self.cau_hinh["bieu_do"]
        ten_tep = cfg.get("ten_tep", {})
        if ma_hinh == "dien_bien":
            ten = cfg.get("h1", ten_tep.get(ma_hinh, "h1_dien_bien_gia.png"))
        elif ma_hinh == "tuong_quan_gia":
            ten = ten_tep.get(ma_hinh, "h5_tuong_quan_gia.png")
        else:
            ten = ten_tep[ma_hinh]
        tep = Path(thu_muc_ra) / ten
        dpi = cfg.get("dpi", 150)
        try:
            tep.parent.mkdir(parents=True, exist_ok=True)
            if cat_le:
                fig.savefig(tep, dpi=max(150, int(dpi)), bbox_inches="tight")
            else:
                fig.savefig(tep, dpi=dpi)
        except OSError as loi:
            raise DoAnError(f"Không lưu được biểu đồ vào {tep}: {loi}") from loi
        return tep

    @staticmethod
    def _kiem_tra_bang(bang, ten, hinh, cot_can):
        """Kiểm tra bảng trước khi vẽ và báo các cột thiếu theo thứ tự yêu cầu."""
        if not isinstance(bang, pd.DataFrame) or bang.empty:
            mo_ta = "tỷ số biến động (b3)" if ten == "b3" else ten
            raise DuLieuKhongHopLeError(f"Bảng {mo_ta} rỗng, không vẽ được {hinh}")
        thieu = [cot for cot in cot_can if cot not in bang.columns]
        if thieu:
            raise ThieuCotError(f"Bảng {ten} thiếu cột {thieu}")

    @staticmethod
    def _luoi_ngang(o):
        o.grid(axis="y", color="#dddddd", linewidth=0.6)
        o.set_axisbelow(True)

    def _dinh_dang_bieu_do_cot(self, o, tieu_de, ghi_chu):
        """Căn tiêu đề, chú thích và lề cho H2 và H3."""
        self._luoi_ngang(o)
        o.set_title(tieu_de, fontsize=12, fontweight="bold")
        o.figure.text(0.5, 0.005, ghi_chu, ha="center", fontsize=8.5, color="#555555")
        o.figure.tight_layout(rect=(0, 0.03, 1, 1))

    # H1 — Diễn biến giá
    @staticmethod
    def _ve_chuoi_gia(o, bang, cac_chuoi, net, do_day):
        """Lấy giá theo mã chuỗi trong bảng sạch, hoặc theo cột nếu bảng đã xoay."""
        for ma, nhan in cac_chuoi.items():
            if "ma_chuoi" in bang:
                gia = bang.loc[bang["ma_chuoi"] == ma, ["ngay", "gia_vnd_lit"]]
            elif ma in bang:
                gia = bang[["ngay", ma]].rename(columns={ma: "gia_vnd_lit"})
            else:
                continue
            gia = gia.dropna()
            if not gia.empty:
                o.plot(gia["ngay"], gia["gia_vnd_lit"], linestyle=net, linewidth=do_day, label=nhan)

    def ve_dien_bien_gia(self, thu_muc_ra: Path) -> Path:
        """Vẽ diễn biến năm loại giá.

        Tham số:
            thu_muc_ra: Thư mục được phép ghi biểu đồ.

        Trả về:
            Path của hình đã lưu.

        Ngoại lệ:
            DoAnError: Khi không thể tạo hoặc lưu hình.
        """
        try:
            df = self.phan_tich.bang_gia.df.copy()
            if df.empty:
                raise DoAnError("Dữ liệu rỗng, không thể vẽ biểu đồ diễn biến giá.")
            ky = self.cau_hinh["thoi_gian"]
            dau, cuoi = pd.to_datetime(ky["bat_dau"]), pd.to_datetime(ky["ket_thuc"])
            df["ngay"] = pd.to_datetime(df["ngay"])
            df = df[df["ngay"].between(dau, cuoi)].sort_values("ngay")
            quoc_te = df[df["thi_truong"] == "quoc_te"]
            my = df[df["thi_truong"] == "my"]
            vn = df[df["thi_truong"] == "viet_nam"]
            if "nguon" in vn:
                vn = vn[vn["nguon"] == self.cau_hinh["phan_tich"]["nguon_vn_chinh"]]

            with self._khung_hinh((12, 6)) as (fig, o):
                for sk in self.cau_hinh["su_kien"].values():
                    if isinstance(sk, dict) and {"bat_dau", "ket_thuc"} <= sk.keys():
                        o.axvspan(pd.to_datetime(sk["bat_dau"]), pd.to_datetime(sk["ket_thuc"]),
                                  color="gray", alpha=0.15)
                self._ve_chuoi_gia(o, quoc_te, {"brent": "Dầu thô Brent"}, "-", 1.3)
                self._ve_chuoi_gia(o, my, {
                    "gasoline_us": "Xăng Mỹ (Gasoline US)",
                    "diesel_us": "Dầu diesel Mỹ (Diesel US)",
                }, "--", 1.3)
                self._ve_chuoi_gia(o, vn, {
                    "e5_ron92": "Xăng E5 RON 92 (VN)",
                    "diesel_vn": "Dầu diesel (VN)",
                }, "-", 1.6)
                if not o.lines:
                    raise DuLieuKhongHopLeError("Không có giá hợp lệ trong kỳ để vẽ H1")
                o.set_xlim(dau, cuoi)
                o.set_title("Diễn biến giá dầu Brent và giá xăng dầu Mỹ, Việt Nam (VND/lít)")
                o.set_xlabel("Thời gian")
                o.set_ylabel("Giá (VND/lít)")
                o.grid(True, alpha=0.3)
                o.legend(loc="best")
                return self._luu_hinh(fig, thu_muc_ra, "dien_bien", cat_le=True)
        except DoAnError:
            raise
        except Exception as loi:
            raise DoAnError(f"Không thể tạo biểu đồ diễn biến giá: {loi}") from loi

    # H2 — Độ biến động Brent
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
        mau = np.where(la_doi_chung, self.MAU_PHU, self.MAU_MY)
        nhan = b2["su_kien"].str.replace("_", " ").mask(la_doi_chung, "Đối chứng").tolist()

        with self._khung_hinh((11, 5.5)) as (fig, o):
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

    # H3 — Tương quan theo tháng
    @staticmethod
    def _ghi_he_so(o, x, he_so, so_cap):
        """Đặt nhãn phía trên cột dương và phía dưới cột âm."""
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
        nhom = [
            ("pearson_r", "so_cap_thang", "Toàn kỳ", self.MAU_MY, -rong / 2),
            ("pearson_bo_covid", "so_cap_thang_bo_covid", f"Bỏ tháng {thang_bo}",
             self.MAU_PHU, rong / 2),
        ]
        with self._khung_hinh((10, 5.5)) as (fig, o):
            for cot_r, cot_n, nhan, mau, lech in nhom:
                o.bar(x + lech, b5[cot_r], rong, color=mau, label=nhan)
                self._ghi_he_so(o, x + lech, b5[cot_r], b5[cot_n])
            o.axhline(0, color="#333333", linewidth=0.8)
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

    # H4 — So sánh mức tăng, giảm theo sự kiện
    @staticmethod
    def _nhan_ty_so(dong, ghi_chu):
        """Khi không chia được, ghi lý do và chênh lệch nếu đủ lớn để hiển thị."""
        if dong.trang_thai == "ok":
            chu = f"tỷ số {dong.ty_so:.2f}".replace(".", ",")
        elif pd.notna(dong.gap_pp) and abs(dong.gap_pp) >= 0.05:
            lech = f"{dong.gap_pp:+.1f}".replace(".", ",")
            chu = f"{ghi_chu.get(dong.trang_thai, '')}\nchênh {lech}"
        else:
            chu = ghi_chu.get(dong.trang_thai, "không đủ dữ liệu")
        if pd.notna(dong.la_huong_chinh) and dong.la_huong_chinh:
            return "★ " + chu
        return chu

    def _ve_o_ty_so(self, o, bang, nhan, ghi_chu):
        """Vẽ một ô H4 cho một loại nhiên liệu và một chiều biến động."""
        x = np.arange(len(bang))
        rong = 0.38
        o.bar(x - rong / 2, bang["muc_my_pct"], rong, color=self.MAU_MY,
              label="Mỹ: giá giao ngay NY Harbor (TB 7 phiên)")
        o.bar(x + rong / 2, bang["muc_vn_pct"], rong, color=self.MAU_VN,
              label="Việt Nam: giá bán lẻ PVOIL")

        for k, dong in enumerate(bang.itertuples(index=False)):
            for lech, muc in [(-rong / 2, dong.muc_my_pct), (rong / 2, dong.muc_vn_pct)]:
                if pd.notna(muc):
                    o.text(k + lech, muc, f"{muc:.1f}".replace(".", ","),
                           ha="center", va="bottom", fontsize=8)
            o.annotate(self._nhan_ty_so(dong, ghi_chu), (k, 1.0),
                       xycoords=("data", "axes fraction"), xytext=(0, -4),
                       textcoords="offset points", ha="center", va="top",
                       fontsize=8.5, fontweight="bold")

        o.set_xticks(x, nhan, fontsize=8.5)
        cao_nhat = np.nanmax([bang["muc_my_pct"].max(), bang["muc_vn_pct"].max(), 1.0])
        o.set_ylim(0, cao_nhat * 1.45)
        self._luoi_ngang(o)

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
        self._kiem_tra_bang(b3, "b3", "H4", [
            "su_kien", "nhom_nhien_lieu", "huong", "muc_my_pct", "muc_vn_pct",
            "ty_so", "gap_pp", "trang_thai", "la_huong_chinh",
        ])
        # Giữ đúng thứ tự sự kiện trong YAML cho cả bốn ô.
        co_du_lieu = set(b3["su_kien"])
        su_kien = [ma for ma in self.cau_hinh["su_kien"] if ma in co_du_lieu]
        nhan = []
        for ma in su_kien:
            ten, nam = ma.rsplit("_", 1)
            nhan.append(f"{ten.replace('_', ' ').title()}\n{nam}")

        nguong = self.cau_hinh["phan_tich"]["min_muc_my_pct"]
        ghi_chu = {"mau_so_bang_0": "Mỹ = 0", "mau_so_qua_nho": f"Mỹ < {nguong:g}%",
                   "khong_du_du_lieu": "không đủ dữ liệu"}
        cac_huong = [("tang", "mức tăng lớn nhất"), ("giam", "mức giảm lớn nhất")]
        cac_nhom = [("xang", "Xăng"), ("diesel", "Diesel")]
        with self._khung_hinh((13, 8.5), 2, 2) as (fig, cac_o):
            for hang, (huong, ten_huong) in zip(cac_o, cac_huong):
                for o, (nhom, ten_nhom) in zip(hang, cac_nhom):
                    loc = (b3["huong"] == huong) & (b3["nhom_nhien_lieu"] == nhom)
                    bang = b3.loc[loc].set_index("su_kien").reindex(su_kien)
                    self._ve_o_ty_so(o, bang, nhan, ghi_chu)
                    o.set_title(f"{ten_nhom} — {ten_huong}", fontsize=11)
                hang[0].set_ylabel("% so với giá mốc trước sự kiện")

            fig.suptitle("H4. Mức tăng, giảm lớn nhất của giá xăng dầu Việt Nam so với Mỹ "
                         "trong các sự kiện", fontsize=13, fontweight="bold")
            ky_hieu, nhan_chu_giai = cac_o[0, 0].get_legend_handles_labels()
            fig.legend(ky_hieu, nhan_chu_giai, loc="upper center", ncol=2, frameon=False,
                       bbox_to_anchor=(0.5, 0.95))
            fig.text(0.5, 0.005, "Tỷ số = mức VN / mức Mỹ (cùng hướng). Mức = % so với giá mốc "
                     "ngay trước sự kiện. Chênh = mức VN − mức Mỹ (điểm %).\n★ = hướng chính của "
                     "Brent trong sự kiện (số trả lời chính). Giá Mỹ là giá giao ngay chưa thuế "
                     "nên tỷ số thường < 1.",
                     ha="center", fontsize=8.5, color="#555555")
            fig.tight_layout(rect=(0, 0.045, 1, 0.92))
            return self._luu_hinh(fig, thu_muc_ra, "ty_so")

    # H5 — Ma trận tương quan giá và các chỉ số bất ổn
    @staticmethod
    def _ma_tran_tuong_quan(b6):
        """Xếp mỗi cặp Mỹ và Việt Nam cạnh nhau, giữ NaN cho các ô thiếu."""
        if b6.empty:
            raise DoAnError("Bảng tương quan bất ổn (b6) rỗng, không thể vẽ heatmap.")
        cot = [("xang", "my"), ("xang", "viet_nam"), ("diesel", "my"), ("diesel", "viet_nam")]
        bang = b6.pivot_table(index="chi_so", columns=["nhom_nhien_lieu", "thi_truong"],
                              values="pearson_r", aggfunc="first")
        bang = bang.reindex(index=["gpr", "vix", "stringency"], columns=cot)
        ma_tran = bang.to_numpy(dtype=float)
        if np.isnan(ma_tran).all():
            raise DoAnError("Không có giá trị tương quan hợp lệ để vẽ heatmap.")
        return ma_tran

    @staticmethod
    def _ghi_chu_gia(b4):
        """Ghép tương quan cùng tháng và trễ một tháng của mỗi cặp giá."""
        def hien_thi(r):
            return f"{r:.2f}" if pd.notna(r) else "N/A"

        chu = []
        for dong in b4.to_dict("records"):
            cung = hien_thi(dong.get("pearson_r"))
            tre = hien_thi(dong.get("pearson_tre_1_thang"))
            chu.append(f"{dong['chuoi_my']}–{dong['chuoi_vn']}: r={cung}, trễ 1T={tre}")
        return "Tương quan giá Mỹ–VN (b4): " + " | ".join(chu)

    def ve_tuong_quan_gia(self, thu_muc_ra: Path) -> Path:
        """Vẽ heatmap mức phản ứng của giá VN và Mỹ với bất ổn (Q5).

        Tham số:
            thu_muc_ra: Thư mục được phép ghi biểu đồ.

        Trả về:
            Path của hình đã lưu.

        Ngoại lệ:
            DoAnError: Khi không thể tạo hoặc lưu hình.
        """
        try:
            b6 = self.phan_tich.tuong_quan_bat_on()
            b4 = self.phan_tich.tuong_quan_gia()
            ma_tran = self._ma_tran_tuong_quan(b6)
            with self._khung_hinh((8, 5)) as (fig, o):
                anh = o.imshow(ma_tran, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
                fig.colorbar(anh, ax=o).set_label("Hệ số tương quan Pearson (r)")
                for (i, j), r in np.ndenumerate(ma_tran):
                    if not np.isnan(r):
                        mau = "white" if abs(r) > 0.55 else "black"
                        o.text(j, i, f"{r:.2f}", ha="center", va="center", color=mau,
                               fontsize=10, fontweight="bold")

                o.axvline(1.5, color="black", linewidth=1.5)
                o.set_xticks(range(4), ["Xăng Mỹ", "Xăng VN", "Diesel Mỹ", "Diesel VN"])
                o.set_yticks(range(3), ["GPR", "VIX", "Stringency"])
                o.set_title("Mức phản ứng biến động giá Mỹ & VN với bất ổn (Q5)")
                if not b4.empty:
                    o.set_xlabel(self._ghi_chu_gia(b4), fontsize=9)
                return self._luu_hinh(fig, thu_muc_ra, "tuong_quan_gia", cat_le=True)
        except DoAnError:
            raise
        except Exception as loi:
            raise DoAnError(f"Không thể tạo heatmap tương quan giá: {loi}") from loi

    def ve_tat_ca(self, thu_muc_ra: Path) -> list[Path]:
        """Điều phối tạo năm biểu đồ.

        Tham số:
            thu_muc_ra: Thư mục được phép ghi biểu đồ.

        Trả về:
            Danh sách Path của các hình PNG.

        Ngoại lệ:
            DoAnError: Khi một biểu đồ không tạo được.
        """
        try:
            return [
                self.ve_dien_bien_gia(thu_muc_ra),
                self.ve_bien_dong_brent(thu_muc_ra),
                self.ve_tuong_quan_boi_canh(thu_muc_ra),
                self.ve_ty_so_bien_dong(thu_muc_ra),
                self.ve_tuong_quan_gia(thu_muc_ra),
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
    """
    cau_hinh = CauHinh.tu_tep("cau_hinh.yaml")
    bang_gia = BangGia(df, cau_hinh)
    phan_tich = PhanTichGia(bang_gia, cau_hinh)
    return VeBieuDo(phan_tich, cau_hinh).ve_tat_ca(Path(thu_muc_ra))
