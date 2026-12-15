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
        fig = None
        try:
            thu_muc_ra = Path(thu_muc_ra)
            thu_muc_ra.mkdir(parents=True, exist_ok=True)

            bieu_do_ch = self.cau_hinh["bieu_do"]
            thoi_gian_ch = self.cau_hinh["thoi_gian"]
            nguon_ch = self.cau_hinh["nguon"]
            su_kien_ch = self.cau_hinh["su_kien"]

            dpi = max(int(bieu_do_ch.get("dpi", 150)), 150)
            ten_tep = bieu_do_ch.get("h1", "h1_dien_bien_gia.png")
            nguon_vn_chinh = nguon_ch.get("vn_chinh", "pvoil")

            # Lấy bảng sạch từ PhanTichGia
            df = self.phan_tich.bang_gia.df.copy()
            if df.empty:
                raise DoAnError("Dữ liệu rỗng, không thể vẽ biểu đồ diễn biến giá.")

            df["ngay"] = pd.to_datetime(df["ngay"])

            # Lọc phạm vi thời gian theo YAML
            ngay_dau = pd.to_datetime(thoi_gian_ch["bat_dau"])
            ngay_cuoi = pd.to_datetime(thoi_gian_ch["ket_thuc"])
            df = df[(df["ngay"] >= ngay_dau) & (df["ngay"] <= ngay_cuoi)].sort_values("ngay")

            df_my = df[df["thi_truong"] == "my"]
            df_vn = df[df["thi_truong"] == "viet_nam"]
            if "nguon" in df_vn.columns:
                df_vn = df_vn[df_vn["nguon"] == nguon_vn_chinh]

            fig, ax = plt.subplots(figsize=(12, 6))

            # Tô nền các cửa sổ sự kiện từ YAML
            for ten_sk, thong_tin in su_kien_ch.items():
                if isinstance(thong_tin, dict) and "bat_dau" in thong_tin and "ket_thuc" in thong_tin:
                    sk_dau = pd.to_datetime(thong_tin["bat_dau"])
                    sk_cuoi = pd.to_datetime(thong_tin["ket_thuc"])
                    ax.axvspan(sk_dau, sk_cuoi, color="gray", alpha=0.15)

            # Vẽ 2 chuỗi giá Mỹ (nét đứt)
            cac_chuoi_my = [
                ("gasoline_us", "Xăng Mỹ (Gasoline US)"),
                ("diesel_us", "Dầu diesel Mỹ (Diesel US)"),
            ]
            for cot, nhan in cac_chuoi_my:
                if cot in df_my.columns:
                    sub = df_my[["ngay", cot]].dropna()
                    ax.plot(sub["ngay"], sub[cot], linestyle="--", linewidth=1.3, label=nhan)

            # Vẽ 3 chuỗi giá Việt Nam (nét liền)
            cac_chuoi_vn = [
                ("e5_ron92", "Xăng E5 RON 92 (VN)"),
                ("ron95", "Xăng RON 95 (VN)"),
                ("diesel_vn", "Dầu diesel (VN)"),
            ]
            for cot, nhan in cac_chuoi_vn:
                if cot in df_vn.columns:
                    sub = df_vn[["ngay", cot]].dropna()
                    ax.plot(sub["ngay"], sub[cot], linestyle="-", linewidth=1.6, label=nhan)

            ax.set_xlim(ngay_dau, ngay_cuoi)
            ax.set_title("Diễn biến 5 loại giá xăng dầu Mỹ và Việt Nam (VND/lít)")
            ax.set_xlabel("Thời gian")
            ax.set_ylabel("Giá (VND/lít)")
            ax.grid(True, alpha=0.3)
            ax.legend(loc="best")

            duong_dan_ra = thu_muc_ra / ten_tep
            fig.savefig(duong_dan_ra, dpi=dpi, bbox_inches="tight")
            return duong_dan_ra

        except DoAnError:
            raise
        except Exception as loi:
            raise DoAnError(f"Không thể tạo biểu đồ diễn biến giá: {loi}") from loi
        finally:
            if fig is not None:
                plt.close(fig)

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
        fig = None
        try:
            thu_muc_ra = Path(thu_muc_ra)
            thu_muc_ra.mkdir(parents=True, exist_ok=True)

            bieu_do_ch = self.cau_hinh["bieu_do"]
            dpi = max(int(bieu_do_ch.get("dpi", 150)), 150)
            ten_tep_ch = bieu_do_ch.get("ten_tep", {})
            ten_tep = ten_tep_ch.get("tuong_quan_gia", "h5_tuong_quan_gia.png")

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

            duong_dan_ra = thu_muc_ra / ten_tep
            fig.savefig(duong_dan_ra, dpi=dpi, bbox_inches="tight")
            return duong_dan_ra

        except DoAnError:
            raise
        except Exception as loi:
            raise DoAnError(f"Không thể tạo heatmap tương quan giá: {loi}") from loi
        finally:
            if fig is not None:
                plt.close(fig)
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
        try:
            thu_muc = Path(thu_muc_ra)
            thu_muc.mkdir(parents=True, exist_ok=True)

            return [
                self.ve_dien_bien_gia(thu_muc),
                self.ve_bien_dong_brent(thu_muc),
                self.ve_tuong_quan_boi_canh(thu_muc),
                self.ve_ty_so_bien_dong(thu_muc),
                self.ve_tuong_quan_gia(thu_muc),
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
    cau_hinh = CauHinh.tu_tep("cau_hinh.yaml")
    bang_gia = BangGia(df)
    phan_tich = PhanTichGia(bang_gia, cau_hinh)
    bieu_do = VeBieuDo(phan_tich, cau_hinh)
    return bieu_do.ve_tat_ca(Path(thu_muc_ra))
