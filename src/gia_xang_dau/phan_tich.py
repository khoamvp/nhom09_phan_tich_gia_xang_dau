"""Quản lý bảng giá và phân tích Q1–Q5."""


from __future__ import annotations

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import DuLieuKhongHopLeError, ThieuCotError




class BangGia:
    """Kiểm tra và cung cấp lát cắt từ bảng sạch chung. Giữ grain một quan sát giá theo ngày, mã
    chuỗi, nguồn, vùng; không ghi tệp.
    """

    def __init__(self, df: pd.DataFrame, cau_hinh: CauHinh) -> None:
        """Khởi tạo đối tượng, phục hồi kiểu ngày và kiểm tra hợp đồng bảng sạch.

        Tham số:
            df: DataFrame bảng giá đã làm sạch theo schema.sach.
            cau_hinh: Đối tượng CauHinh dùng chung.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            ThieuCotError: Khi thiếu cột bắt buộc trong schema.sach.
            DuLieuKhongHopLeError: Khi tham số, kiểu dữ liệu hoặc khóa không hợp lệ.
        """
        if not isinstance(cau_hinh, CauHinh):
            raise DuLieuKhongHopLeError("Đối tượng cấu hình không hợp lệ")
        if not isinstance(df, pd.DataFrame):
            raise DuLieuKhongHopLeError("Dữ liệu đầu vào phải là DataFrame")

        self.cau_hinh = cau_hinh
        self.df = df.copy()
        self._chuan_hoa_kieu_doc_lai()
        self.kiem_tra()

    def _chuan_hoa_kieu_doc_lai(self) -> None:
        """Phục hồi kiểu datetime cho các cột ngày khi đọc lại bảng sạch từ CSV."""
        cot_ngay_sach = self.cau_hinh["schema"].get("cot_ngay_sach", ["ngay"])
        for cot in cot_ngay_sach:
            if cot not in self.df.columns:
                continue
            goc = self.df[cot]
            if not pd.api.types.is_datetime64_any_dtype(goc):
                chuyen = pd.to_datetime(goc, errors="coerce")
                loi_parse = chuyen.isna() & goc.notna()
                if loi_parse.any():
                    so_loi = int(loi_parse.sum())
                    raise DuLieuKhongHopLeError(
                        f"Cột ngày '{cot}' chứa {so_loi} giá trị không hợp lệ"
                    )
                self.df[cot] = chuyen

    def kiem_tra(self) -> None:
        """Kiểm tra hợp đồng bảng giá sạch.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            ThieuCotError: Khi thiếu cột bắt buộc.
            DuLieuKhongHopLeError: Khi bảng rỗng, sai kiểu hoặc khóa không hợp lệ.
        """
        cot_sach = list(self.cau_hinh["schema"]["sach"])
        cot_thieu = [cot for cot in cot_sach if cot not in self.df.columns]
        if cot_thieu:
            raise ThieuCotError(f"Bảng giá sạch thiếu cột: {cot_thieu}")

        if self.df.empty:
            raise DuLieuKhongHopLeError("Bảng giá sạch rỗng")

        if self.df["ngay"].isna().any():
            raise DuLieuKhongHopLeError("Cột 'ngay' trong bảng giá sạch có giá trị thiếu")

        if not pd.api.types.is_numeric_dtype(self.df["gia_goc"]):
            raise DuLieuKhongHopLeError("Cột 'gia_goc' phải có kiểu số")

        if self.df["gia_goc"].isna().all():
            raise DuLieuKhongHopLeError("Cột 'gia_goc' thiếu toàn bộ giá trị")

        cot_khoa = list(self.cau_hinh["schema"]["khoa_gia"])
        if self.df[cot_khoa].isna().any().any():
            raise DuLieuKhongHopLeError(f"Khóa nghiệp vụ {cot_khoa} chứa giá trị thiếu")

        so_trung = int(self.df.duplicated(subset=cot_khoa).sum())
        if so_trung > 0:
            raise DuLieuKhongHopLeError(
                f"Bảng giá sạch có {so_trung} dòng trùng khóa {cot_khoa}"
            )

        phan_loai = self.cau_hinh["phan_loai"]
        loai_hop_le = {muc["loai_san_pham"] for muc in phan_loai.values()}
        thi_truong_hop_le = {muc["thi_truong"] for muc in phan_loai.values()}

        la_loai_la = ~self.df["loai_san_pham"].isin(loai_hop_le)
        if la_loai_la.any():
            loai_la = sorted(
                self.df.loc[la_loai_la, "loai_san_pham"].astype(str).unique()
            )
            raise DuLieuKhongHopLeError(f"Cột 'loai_san_pham' có giá trị lạ: {loai_la}")

        la_tt_la = ~self.df["thi_truong"].isin(thi_truong_hop_le)
        if la_tt_la.any():
            tt_la = sorted(
                self.df.loc[la_tt_la, "thi_truong"].astype(str).unique()
            )
            raise DuLieuKhongHopLeError(f"Cột 'thi_truong' có giá trị lạ: {tt_la}")

    def __len__(self) -> int:
        """Cho phép len(bang_gia) trả số dòng.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Số nguyên số dòng lưu trong bảng giá sạch.

        Ngoại lệ:
            Không có ngoại lệ riêng.
        """
        return len(self.df)

    def lay_tat_ca(self) -> pd.DataFrame:
        """Lấy toàn bộ bảng sạch, gồm cả lịch sử đệm nếu có.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            DataFrame bản sao toàn bộ bảng sạch.

        Ngoại lệ:
            Không có ngoại lệ riêng.
        """
        return self.df.copy()

    def lay_gia_dau_tho(self) -> pd.DataFrame:
        """Lấy các dòng Brent thuộc loại dau_tho, giữ nguyên dữ liệu đệm.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            DataFrame chứa các dòng dầu thô.

        Ngoại lệ:
            Không có ngoại lệ riêng.
        """
        loc = self.df["loai_san_pham"] == "dau_tho"
        return self.df.loc[loc].copy().reset_index(drop=True)

    def lay_gia_thanh_pham(self) -> pd.DataFrame:
        """Lấy các dòng xăng và diesel thuộc loại thanh_pham, giữ nguyên dữ liệu đệm.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            DataFrame chứa các dòng thành phẩm, giữ các nguồn độc lập.

        Ngoại lệ:
            Không có ngoại lệ riêng.
        """
        loc = self.df["loai_san_pham"] == "thanh_pham"
        return self.df.loc[loc].copy().reset_index(drop=True)

    def lay_gia_viet_nam(self) -> pd.DataFrame:
        """Lấy các dòng giá bán lẻ Việt Nam, nguồn PVOIL.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            DataFrame chứa các dòng thuộc thị trường viet_nam.

        Ngoại lệ:
            Không có ngoại lệ riêng.
        """
        loc = self.df["thi_truong"] == "viet_nam"
        return self.df.loc[loc].copy().reset_index(drop=True)
    
    def lay_gia_my(self) -> pd.DataFrame:
            """Lấy các dòng giá ở mỹ, nguồn eia.
    
            Tham số:
                Không có tham số bổ sung.
    
            Trả về:
                DataFrame chứa các dòng thuộc thị trường my
    
            Ngoại lệ:
                Không có ngoại lệ riêng.
            """
            loc = self.df["thi_truong"] == "my"
            return self.df.loc[loc].copy().reset_index(drop=True)

    def lay_gia_the_gioi(self) -> pd.DataFrame:
        """Lấy các dòng Brent và thành phẩm Mỹ.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            DataFrame chứa các dòng ngoài thị trường Việt Nam.

        Ngoại lệ:
            Không có ngoại lệ riêng.
        """
        phan_loai = self.cau_hinh["phan_loai"]
        thi_truong_ngoai = {
            muc["thi_truong"]
            for muc in phan_loai.values()
            if muc["thi_truong"] != "viet_nam"
        }
        loc = self.df["thi_truong"].isin(thi_truong_ngoai)
        return self.df.loc[loc].copy().reset_index(drop=True)

    def lay_trong_pham_vi(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lấy các dòng nằm trong khoảng ngày nghiên cứu theo YAML.

        Chỉ gọi sau khi đã tính lợi suất hoặc rolling cần lịch sử đệm.

        Tham số:
            df: DataFrame đầu vào có cột ngay.

        Trả về:
            DataFrame bản sao đã lọc theo [thoi_gian.bat_dau, thoi_gian.ket_thuc].

        Ngoại lệ:
            ThieuCotError: Khi df thiếu cột ngay.
            DuLieuKhongHopLeError: Khi df không phải DataFrame.
        """
        if not isinstance(df, pd.DataFrame):
            raise DuLieuKhongHopLeError("Dữ liệu đầu vào phải là DataFrame")
        if "ngay" not in df.columns:
            raise ThieuCotError("Bảng cần lọc phạm vi thiếu cột 'ngay'")

        bat_dau = pd.Timestamp(self.cau_hinh["thoi_gian"]["bat_dau"])
        ket_thuc = pd.Timestamp(self.cau_hinh["thoi_gian"]["ket_thuc"])
        cot_ngay = pd.to_datetime(df["ngay"], errors="coerce")
        loc = (cot_ngay >= bat_dau) & (cot_ngay <= ket_thuc)
        return df.loc[loc].copy().reset_index(drop=True)


class PhanTichGia:
    """Tính thống kê mô tả, trả lời Q1–Q5 và đối chiếu nguồn Việt Nam. Dùng chung BangGia và cấu
    hình; không ghi tệp.
    """

    def __init__(self, bang_gia: BangGia, cau_hinh: CauHinh) -> None:
        """Khởi tạo đối tượng và lưu các phụ thuộc.

        Tham số:
            bang_gia: Đối tượng BangGia chứa bảng sạch.
            cau_hinh: Đối tượng CauHinh dùng chung.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi tham số cần kiểm tra không hợp lệ.
        """
        self.bang_gia = bang_gia
        self.cau_hinh = cau_hinh

    def thong_ke_mo_ta(self, theo: list[str] | None = None) -> pd.DataFrame:
        """Tổng hợp thống kê mô tả theo cột nhóm.

        Tham số:
            theo: Các cột nhóm. Nếu bỏ qua, dùng nhom_mo_ta trong cấu hình.

        Trả về:
            DataFrame một dòng mỗi nhóm.

        Ngoại lệ:
            ThieuCotError: Khi cột nhóm không tồn tại.

        """
        if theo is None:
            theo = self.cau_hinh["phan_tich"]["nhom_mo_ta"]
        if not theo:
            raise DuLieuKhongHopLeError("Danh sách cột nhóm không được rỗng")

        df = self.bang_gia.lay_tat_ca()

        cot_thieu = [cot for cot in theo if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError(f"Thiếu cột nhóm: {cot_thieu}")

        df_pham_vi = self.bang_gia.lay_trong_pham_vi(df)
        cac_cot_nhom = list(dict.fromkeys(theo))

        ket_qua = (
            df_pham_vi.groupby(cac_cot_nhom, dropna=False, as_index=False)["gia_vnd_lit"]
            .agg(
                count="count",
                mean="mean",
                median="median",
                min="min",
                max="max",
                std="std",
            )
        )
        return ket_qua

    def tinh_loi_suat_log(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tính lợi suất log của giá dầu Brent theo từng phiên.

        Tham số:
            df: Bảng giá dầu Brent chứa cột ngay và gia_goc.

        Trả về:
            DataFrame được sắp xếp theo ngày và bổ sung cột log_return.

        Ngoại lệ:
            KeyError: Khi bảng dữ liệu thiếu cột ngay hoặc gia_goc.
        """
        bang = df.sort_values("ngay").copy()
        gia = bang["gia_goc"]
        gia = gia.where((gia > 0) & np.isfinite(gia))

        # Giữ NaN để tránh tính lợi suất xuyên qua phiên có giá không hợp lệ.
        bang["log_return"] = np.log(gia / gia.shift(1))

        return bang

    def tinh_do_bien_dong(self, loi_suat: pd.Series) -> float:
        """Tính độ biến động quy năm từ độ lệch chuẩn mẫu của lợi suất log.

        Tham số:
            loi_suat: Chuỗi lợi suất log theo phiên.

        Trả về:
            Độ biến động quy năm theo phần trăm hoặc NaN nếu có dưới hai lợi suất hợp lệ.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi thiếu khóa cấu hình phan_tich.
            KeyError: Khi thiếu khóa so_phien_nam trong cấu hình phân tích.
        """
        if loi_suat.count() < 2:
            return np.nan

        return float(
            loi_suat.std(ddof=1)
            * np.sqrt(self.cau_hinh["phan_tich"]["so_phien_nam"])
            * 100
        )

    def bien_dong_theo_su_kien(self) -> pd.DataFrame:
        """Phân tích độ biến động của giá dầu Brent theo từng sự kiện và nhóm đối chứng.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            DataFrame gồm số lợi suất, độ biến động quy năm, tỷ số so với nhóm đối chứng,
            giá trị trung bình của GPR, VIX, Stringency và trạng thái tính toán.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình phân tích không hợp lệ.
        """
        tham_so = self.cau_hinh["phan_tich"]
        doi_chung = tham_so["ma_doi_chung"]

        # 1. Tính lợi suất trước khi giới hạn phạm vi phân tích.
        brent = self.bang_gia.lay_gia_dau_tho()
        brent = self.bang_gia.lay_trong_pham_vi(self.tinh_loi_suat_log(brent))

        # Các ngày không thuộc sự kiện được xếp vào nhóm đối chứng.
        brent["su_kien"] = brent["su_kien"].fillna(doi_chung)

        # 2. Tính số lợi suất hợp lệ và độ biến động theo sự kiện.
        b2 = brent.groupby("su_kien").agg(
            so_loi_suat=("log_return", "count"),
            volatility_pct=("log_return", self.tinh_do_bien_dong),
        )

        # Bảo đảm đầy đủ các nhóm sự kiện theo thứ tự trong cấu hình YAML.
        b2 = b2.reindex([doi_chung, *self.cau_hinh["su_kien"]])
        b2["so_loi_suat"] = b2["so_loi_suat"].fillna(0).astype(int)

        # Gán NaN cho độ biến động của nhóm không đủ số lợi suất tối thiểu.
        b2.loc[b2["so_loi_suat"]<tham_so["min_loi_suat_su_kien"],"volatility_pct"]=np.nan

        # 3. Tính tỷ số độ biến động so với nhóm đối chứng.
        vol_doi_chung = b2.loc[doi_chung, "volatility_pct"]
        b2["so_lan"] = b2["volatility_pct"] / vol_doi_chung
        # Xác định trạng thái kết quả.
        b2["trang_thai"] = np.where(b2["so_lan"].notna(), "ok", "khong_du_du_lieu")

        # 4. Tính trung bình các chỉ số bối cảnh trên những ngày có giá Brent.
        hop_le = brent.dropna(subset=["gia_goc"])

        boi_canh = hop_le.groupby("su_kien").agg(
            gpr_tb=("gpr", "mean"),
            vix_tb=("vix", "mean"),
            stringency_tb=("stringency", "mean"),
        )

        b2 = b2.join(boi_canh).rename_axis("su_kien").reset_index()
        
        return b2[
            [
                "su_kien",
                "so_loi_suat",
                "volatility_pct",
                "so_lan",
                "gpr_tb",
                "vix_tb",
                "stringency_tb",
                "trang_thai",
            ]
        ]

    def do_bien_dong_theo_thang(self) -> pd.DataFrame:
        """Tổng hợp độ biến động của giá dầu Brent và các chỉ số bối cảnh theo tháng.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            DataFrame có chỉ mục theo tháng, gồm số lợi suất, độ biến động quy năm
            và giá trị trung bình của GPR, VIX, Stringency.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình phân tích không hợp lệ.
        """
        tham_so = self.cau_hinh["phan_tich"]

        # 1. Tính lợi suất theo phiên và xác định tháng tương ứng.
        brent = self.bang_gia.lay_gia_dau_tho()
        brent = self.bang_gia.lay_trong_pham_vi(self.tinh_loi_suat_log(brent))
        brent["thang"] = brent["ngay"].dt.to_period("M")

        # 3. Tính số lợi suất hợp lệ và độ biến động theo tháng.
        bang_thang = brent.groupby("thang").agg(
            so_loi_suat=("log_return", "count"),
            volatility_brent=("log_return", self.tinh_do_bien_dong),
        )

        # Gán NaN cho độ biến động của tháng không đủ số lợi suất tối thiểu.
        bang_thang.loc[
            bang_thang["so_loi_suat"] < tham_so["min_loi_suat_thang"],
            "volatility_brent",
        ] = np.nan

        # 4. Tính trung bình các chỉ số bối cảnh trên những ngày có giá Brent.
        hop_le = brent.dropna(subset=["gia_goc"])

        boi_canh = hop_le.groupby("thang").agg(
            gpr_tb=("gpr", "mean"),
            vix_tb=("vix", "mean"),
            stringency_tb=("stringency", "mean"),
        )

        return bang_thang.join(boi_canh)

    def _pearson(self, x: pd.Series, y: pd.Series) -> tuple[float, pd.DataFrame, str]:
        """Tính hệ số tương quan Pearson trên các cặp dữ liệu hợp lệ theo tháng.

        Tham số:
            x: Chuỗi dữ liệu thứ nhất có chỉ mục theo tháng.
            y: Chuỗi dữ liệu thứ hai có chỉ mục theo tháng.

        Trả về:
            Tuple gồm hệ số Pearson, bảng các cặp dữ liệu hợp lệ và trạng thái tính toán.
            Hệ số nhận giá trị NaN khi không đủ số cặp hoặc một trong hai chuỗi là hằng.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi thiếu khóa cấu hình phan_tich.
            KeyError: Khi thiếu khóa min_cap_thang trong cấu hình phân tích.
        """
        # Ghép theo chỉ mục tháng và chỉ giữ các cặp có đủ hai giá trị.
        cap = pd.DataFrame({"x": x, "y": y}).dropna().sort_index()

        # Kiểm tra số cặp dữ liệu tối thiểu.
        if len(cap) < self.cau_hinh["phan_tich"]["min_cap_thang"]:
            return np.nan, cap, "khong_du_du_lieu"

        # Hệ số Pearson không xác định khi một trong hai chuỗi là hằng.
        if cap["x"].nunique() < 2 or cap["y"].nunique() < 2:
            return np.nan, cap, "chuoi_hang"

        return float(cap["x"].corr(cap["y"])), cap, "ok"

    def tuong_quan_boi_canh(self) -> pd.DataFrame:
        """Tính tương quan Pearson giữa độ biến động Brent và các chỉ số bối cảnh.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            DataFrame gồm hệ số Pearson, số cặp tháng và trạng thái tính toán trước
            và sau khi loại các tháng COVID, kèm thời gian đầu và cuối của mẫu toàn kỳ.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình phân tích không hợp lệ.
        """
        bang_thang = self.do_bien_dong_theo_thang()

        # 1. Loại tháng 03 và 04/2020 để kiểm tra độ vững.
        thang_loai = self.cau_hinh["phan_tich"]["thang_kiem_tra_do_vung"]
        bo_covid = bang_thang.drop(pd.PeriodIndex(thang_loai, freq="M"))

        # 2. Tính tương quan Pearson cho từng chỉ số bối cảnh.
        ket_qua = []

        for chi_so in ("gpr", "vix", "stringency"):
            cot = f"{chi_so}_tb"

            # Tính tương quan trên toàn kỳ và sau khi loại các tháng COVID.
            r, cap, trang_thai = self._pearson(bang_thang["volatility_brent"], bang_thang[cot])
            r_bo_covid, cap_bo_covid, trang_thai_bo_covid = self._pearson(
                bo_covid["volatility_brent"], bo_covid[cot]
            )

            ket_qua.append(
                {
                    "chi_so": chi_so,
                    "pearson_r": r,
                    "pearson_bo_covid": r_bo_covid,
                    "so_cap_thang": len(cap),
                    "so_cap_thang_bo_covid": len(cap_bo_covid),
                    "thang_dau": str(cap.index.min()) if len(cap) else None,
                    "thang_cuoi": str(cap.index.max()) if len(cap) else None,
                    "trang_thai": trang_thai,
                    "trang_thai_bo_covid": trang_thai_bo_covid,
                }
            )

        return pd.DataFrame(ket_qua)

    @staticmethod
    def tinh_phan_tram(gia: pd.Series, gia_goc: float) -> pd.Series:
        """Tính phần trăm thay đổi so với giá mốc.

        Tham số:
            gia: Series giá tại các phiên quan sát.
            gia_goc: Giá mốc trước sự kiện, cùng đơn vị với gia.

        Trả về:
            Series phần trăm thay đổi, giữ index đầu vào.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.
        """
        # =====Kiểm tra đầu vào =====
        # gia phải là Series để tính cả cột một lần (vectorized), không lặp từng dòng.
        if not isinstance(gia, pd.Series):
            raise DuLieuKhongHopLeError("gia phải là pandas Series")
        # Giá mốc là mẫu số của phép chia nên phải là số dương hữu hạn:
        #   - None hoặc NaN  -> không có mốc, không tính được
        #   - 0              -> chia cho 0
        #   - số âm          -> giá âm là vô nghĩa
        # np.isfinite loại luôn cả NaN và vô cực (inf).
        if gia_goc is None or not np.isfinite(gia_goc) or gia_goc <= 0:
            raise DuLieuKhongHopLeError(f"Giá mốc phải là số dương hữu hạn, nhận được {gia_goc}")
        # --- Tính phần trăm thay đổi so với mốc ---
        # Công thức: (giá / giá mốc - 1) x 100
        # Ví dụ mốc 100: giá 110 -> +10%, giá 95 -> -5%, giá 100 -> 0%.
        # Kết quả giữ nguyên index của gia để ghép ngược lại đúng ngày.
        return (gia / gia_goc - 1) * 100

    def trung_binh_truot(self, df: pd.DataFrame) -> pd.DataFrame:
        """Làm mượt giá thành phẩm Mỹ theo số phiên cấu hình.

        Tham số:
            df: DataFrame đầu vào theo hợp đồng của phương thức.

        Trả về:
            DataFrame có giá dùng cho phép so sánh.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.
        """
        # =====Kiểm tra đầu vào=====
        # Bảng rỗng thì không có gì để làm mượt -> báo lỗi rõ ràng thay vì trả bảng rỗng.
        if not isinstance(df, pd.DataFrame) or df.empty:
            raise DuLieuKhongHopLeError("Bảng giá thành phẩm rỗng hoặc không phải DataFrame")
        
        # Bốn cột bắt buộc: ngày (để sắp xếp), mã chuỗi (để tách xăng/diesel),
        # thị trường (để biết dòng nào là Mỹ, dòng nào là VN), giá VND/lít (để tính).
        cot_can = ["ngay", "ma_chuoi", "thi_truong", "gia_vnd_lit"]
        thieu = [cot for cot in cot_can if cot not in df.columns]
        if thieu:
            raise ThieuCotError(f"Bảng giá thành phẩm thiếu cột: {thieu}")

        # =====Đọc số phiên từ cấu hình=====
        # Lấy từ cau_hinh.yaml (phan_tich.cua_so_truot = 7), không hard-code số 7 trong mã,
        # để đổi cửa sổ chỉ cần sửa YAML.
        so_phien = self.cau_hinh["phan_tich"]["cua_so_truot"]
        if not isinstance(so_phien, int) or so_phien <= 0:
            raise DuLieuKhongHopLeError("cua_so_truot trong cấu hình phải là số nguyên > 0")

        # =====Sắp xếp dữ liệu =====
        # rolling tính theo THỨ TỰ DÒNG, nên phải sắp theo từng chuỗi rồi theo ngày tăng dần.
        # sort_values trả về bảng mới -> không làm thay đổi df đầu vào của người gọi.
        # kind="mergesort" là cách sắp ổn định: chạy lại nhiều lần luôn ra cùng thứ tự.
        bang = df.sort_values(["ma_chuoi", "ngay"], kind="mergesort").reset_index(drop=True)

        # Đánh dấu dòng nào là giá Việt Nam (True) và dòng nào là giá Mỹ (False).
        la_vn = bang["thi_truong"] == "viet_nam"
        # Q4 cần giá Mỹ để so sánh; nếu toàn giá VN thì không làm tiếp được.
        if la_vn.all():
            raise DuLieuKhongHopLeError("Không có giá thành phẩm Mỹ để tính trung bình trượt")

        # =====Tạo cột giá dùng để so sánh=====
        # Bước 4.1: mặc định chép giá gốc cho mọi dòng.
        #   -> Dòng VN giữ nguyên giá này: giá VN là giá điều hành, đứng yên nhiều ngày liền,
        #      làm mượt sẽ tạo ra mức giá không có thật.
        bang["gia_so_sanh"] = bang["gia_vnd_lit"]

        # Bước 4.2: với dòng Mỹ, thay bằng trung bình trượt so_phien phiên gần nhất.
        #   -> Giá Mỹ có mỗi ngày giao dịch và nhiễu nhiều; làm mượt để một ngày đột biến
        #      không bị coi là cực trị ở bước sau.
        #   - groupby("ma_chuoi"): tính riêng xăng Mỹ và diesel Mỹ, không trộn hai chuỗi.
        #   - transform: trả kết quả cùng số dòng, cùng index -> gán thẳng lại vào bảng.
        #   - min_periods=so_phien: chưa đủ 7 phiên hợp lệ thì để NaN (không tính thiếu).
        #     Vì vậy 6 phiên đầu mỗi chuỗi là NaN; đó là dữ liệu đệm trước 22/08/2018.
        gia_my = bang.loc[~la_vn]
        bang.loc[~la_vn, "gia_so_sanh"] = gia_my.groupby("ma_chuoi")["gia_vnd_lit"].transform(
            lambda chuoi: chuoi.rolling(window=so_phien, min_periods=so_phien).mean()
        )

        # Trả bảng đã sắp xếp, đủ cột cũ và thêm cột gia_so_sanh cho bước tìm cực trị.
        return bang

    def _cuc_tri_mot_chuoi(self, chuoi: pd.DataFrame, bat_dau: pd.Timestamp,
                           ket_thuc: pd.Timestamp) -> dict[str, object]:
        """Tính giá mốc và mức tăng, giảm lớn nhất của một chuỗi trong một sự kiện.

        Tham số:
            chuoi: Các dòng của một ma_chuoi, đã sắp theo ngày, có cột gia_so_sanh.
            bat_dau: Ngày bắt đầu sự kiện.
            ket_thuc: Ngày kết thúc sự kiện.

        Trả về:
            Dict gồm ngay_moc, gia_moc, so_quan_sat, tang_pct, ngay_cuc_tri_tang, giam_pct,
                ngay_cuc_tri_giam. Không đủ dữ liệu thì các mức để NaN.

        Ngoại lệ:
            Không có ngoại lệ riêng.
        """
        # ===== Ngưỡng lấy từ YAML (không hard-code trong mã) =====
        cfg = self.cau_hinh["phan_tich"]
        la_vn = chuoi["thi_truong"].iloc[0] == "viet_nam"
        # Giá VN đổi thưa (vài ngày một lần) nên cho phép mốc cũ hơn: VN 30 ngày, Mỹ 7 ngày
        tuoi_toi_da = cfg["tuoi_moc_vn_toi_da_ngay"] if la_vn else cfg["tuoi_moc_my_toi_da_ngay"]
        # Giá VN chỉ có dòng ở ngày điều chỉnh (giá bậc thang): 1 lần điều chỉnh trong sự kiện
        # đã là một phản ứng thật -> VN cần 1 quan sát, Mỹ (giá mỗi phiên) cần 2
        min_quan_sat = cfg["min_quan_sat_vn_cuc_tri"] if la_vn else cfg["min_quan_sat_cuc_tri"]

        # Chỉ dùng phiên có giá so sánh (bỏ NaN ở các phiên đầu chưa đủ 7 phiên rolling)
        hop_le = chuoi.dropna(subset=["gia_so_sanh"])

        # ===== 2. Tách phiên trước sự kiện (để tìm mốc) và phiên trong sự kiện =====
        truoc = hop_le[hop_le["ngay"] < bat_dau]
        trong = hop_le[(hop_le["ngay"] >= bat_dau) & (hop_le["ngay"] <= ket_thuc)]

        # Kết quả mặc định = không đủ dữ liệu (NaN / NaT); sẽ điền dần nếu tính được
        ket_qua = {
            "ngay_moc": pd.NaT, "gia_moc": float("nan"), "so_quan_sat": len(trong),
            "tang_pct": float("nan"), "ngay_cuc_tri_tang": pd.NaT,
            "giam_pct": float("nan"), "ngay_cuc_tri_giam": pd.NaT,
        }
        if truoc.empty:
            return ket_qua  # không có phiên nào trước sự kiện -> không có mốc

        # Giá mốc P0 = phiên hợp lệ gần nhất TRƯỚC ngày bắt đầu (dòng cuối của "truoc")
        moc = truoc.iloc[-1]
        ket_qua["ngay_moc"] = moc["ngay"]
        ket_qua["gia_moc"] = moc["gia_so_sanh"]

        # Mốc quá cũ, hoặc trong sự kiện quá ít phiên -> không tính cực trị
        moc_qua_cu = (bat_dau - moc["ngay"]).days > tuoi_toi_da
        if moc_qua_cu or len(trong) < min_quan_sat:
            return ket_qua

        # ===== Đổi giá trong sự kiện thành % so với mốc (dùng hàm tĩnh của bước 1) =====
        phan_tram = self.tinh_phan_tram(trong["gia_so_sanh"], moc["gia_so_sanh"])
        cao_nhat = phan_tram.max()
        thap_nhat = phan_tram.min()

        # ===== Cực trị tăng: U = max(0, % lớn nhất) =====
        # Giá không lúc nào vượt mốc thì mức tăng = 0 và không có ngày cực trị tăng
        ket_qua["tang_pct"] = max(0.0, cao_nhat)
        if cao_nhat > 0:
            ket_qua["ngay_cuc_tri_tang"] = trong.loc[phan_tram.idxmax(), "ngay"]

        # ===== Cực trị giảm: D = max(0, -% nhỏ nhất), ghi thành số dương =====
        ket_qua["giam_pct"] = max(0.0, -thap_nhat)
        if thap_nhat < 0:
            ket_qua["ngay_cuc_tri_giam"] = trong.loc[phan_tram.idxmin(), "ngay"]
        return ket_qua

    def tinh_cuc_tri(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tìm mức tăng và giảm lớn nhất theo từng sự kiện.

        Tham số:
            df: Bảng giá thành phẩm đã qua trung_binh_truot (có cột gia_so_sanh).

        Trả về:
            Bảng cực trị, mỗi dòng là một sự kiện + một chuỗi + một hướng (tang/giam), gồm
                ngay_moc, gia_moc, so_quan_sat, muc_pct, ngay_cuc_tri.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi bảng rỗng hoặc không phải DataFrame.
            ThieuCotError: Khi thiếu cột cần dùng (chưa gọi trung_binh_truot).
        """
        # ===== Kiểm tra đầu vào =====
        if not isinstance(df, pd.DataFrame) or df.empty:
            raise DuLieuKhongHopLeError("Bảng giá đầu vào rỗng hoặc không phải DataFrame")
        cot_can = ["ngay", "ma_chuoi", "nhom_nhien_lieu", "thi_truong", "gia_so_sanh"]
        thieu = [cot for cot in cot_can if cot not in df.columns]
        if thieu:
            raise ThieuCotError(f"Bảng giá thiếu cột {thieu}; cần gọi trung_binh_truot trước")

        # Làm trên bản sao để không sửa df của người gọi; đảm bảo cột ngày là kiểu ngày
        bang = df.copy()
        bang["ngay"] = pd.to_datetime(bang["ngay"])

        # ===== Lặp từng sự kiện (từ YAML) x từng chuỗi giá =====
        cac_dong = []
        for ten_su_kien, khoang in self.cau_hinh["su_kien"].items():
            bat_dau = pd.Timestamp(khoang["bat_dau"])
            ket_thuc = pd.Timestamp(khoang["ket_thuc"])

            for ma_chuoi, chuoi in bang.groupby("ma_chuoi"):
                chuoi = chuoi.sort_values("ngay", kind="mergesort")
                kq = self._cuc_tri_mot_chuoi(chuoi, bat_dau, ket_thuc)

                # Thông tin chung của chuỗi trong sự kiện này
                thong_tin_chung = {
                    "su_kien": ten_su_kien,
                    "ma_chuoi": ma_chuoi,
                    "nhom_nhien_lieu": chuoi["nhom_nhien_lieu"].iloc[0],
                    "thi_truong": chuoi["thi_truong"].iloc[0],
                    "ngay_moc": kq["ngay_moc"],
                    "gia_moc": kq["gia_moc"],
                    "so_quan_sat": kq["so_quan_sat"],
                }

                # ===== Tách thành 2 dòng: hướng tăng và hướng giảm =====
                # Để bước sau ghép Mỹ - VN theo su_kien + nhom_nhien_lieu + huong
                cac_dong.append({**thong_tin_chung, "huong": "tang",
                                 "muc_pct": kq["tang_pct"],
                                 "ngay_cuc_tri": kq["ngay_cuc_tri_tang"]})
                cac_dong.append({**thong_tin_chung, "huong": "giam",
                                 "muc_pct": kq["giam_pct"],
                                 "ngay_cuc_tri": kq["ngay_cuc_tri_giam"]})

        return pd.DataFrame(cac_dong)

    def xac_dinh_huong_chinh(self) -> pd.Series:
        """Xác định hướng chính của Brent (tăng hay giảm) trong từng sự kiện.

        Hướng chính là hướng có mức lớn hơn so với giá Brent ngay trước sự kiện. Q4 dùng nó để
        chọn số trả lời chính, ví dụ COVID là "giam", Nga - Ukraine là "tang".

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Series index là su_kien, giá trị "tang" hoặc "giam". Sự kiện không đủ dữ liệu Brent
                thì không có trong Series.

        Ngoại lệ:
            Không có ngoại lệ riêng; không có Brent thì trả Series rỗng.
        """
        brent = self.bang_gia.lay_gia_dau_tho()
        if brent.empty:
            return pd.Series(dtype="object")

        # Brent dùng giá USD gốc theo phiên (không cần quy đổi vì chỉ so % với mốc)
        brent = brent.assign(ngay=pd.to_datetime(brent["ngay"]), gia_so_sanh=brent["gia_goc"])
        brent = brent.sort_values("ngay", kind="mergesort")

        # Dùng lại đúng hàm tìm mốc và cực trị của Q4 cho từng sự kiện
        huong_chinh = {}
        for ten_su_kien, khoang in self.cau_hinh["su_kien"].items():
            kq = self._cuc_tri_mot_chuoi(brent, pd.Timestamp(khoang["bat_dau"]),
                                         pd.Timestamp(khoang["ket_thuc"]))
            if pd.isna(kq["tang_pct"]) or pd.isna(kq["giam_pct"]):
                continue  # không đủ dữ liệu Brent -> không chọn hướng
            huong_chinh[ten_su_kien] = "tang" if kq["tang_pct"] >= kq["giam_pct"] else "giam"
        return pd.Series(huong_chinh, dtype="object")

    def tinh_ty_so_bien_dong(self) -> pd.DataFrame:
        """Trả lời Q4: tỷ số tăng/giảm giá Việt Nam so với Mỹ theo từng sự kiện.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Bảng b3, mỗi dòng là một sự kiện + nhóm nhiên liệu + hướng, gồm mốc, cực trị,
                mức % của Mỹ và VN, số quan sát, ty_so và trang_thai.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi không có giá VN của nguồn chính hoặc ghép bị lệch dòng.
        """
        # ===== Lấy giá thành phẩm; VN chỉ giữ nguồn chính (PVOIL) khai báo trong YAML =====
        nguon_vn = self.cau_hinh["phan_tich"]["nguon_vn_chinh"]
        gia = self.bang_gia.lay_gia_thanh_pham()
        la_vn = gia["thi_truong"] == "viet_nam"
        gia = gia[~la_vn | (gia["nguon"] == nguon_vn)]
        if not (gia["thi_truong"] == "viet_nam").any():
            raise DuLieuKhongHopLeError(f"Không có giá Việt Nam của nguồn {nguon_vn}")

        # ===== Dùng lại hai bước trước: làm mượt giá Mỹ rồi tìm cực trị =====
        cuc_tri = self.tinh_cuc_tri(self.trung_binh_truot(gia))

        # ===== Tách Mỹ và VN, ghép theo khoá sự kiện + nhóm nhiên liệu + hướng =====
        khoa = ["su_kien", "nhom_nhien_lieu", "huong"]
        cot_lay = khoa + ["ngay_moc", "gia_moc", "ngay_cuc_tri", "muc_pct", "so_quan_sat"]
        my = cuc_tri.loc[cuc_tri["thi_truong"] == "my", cot_lay]
        vn = cuc_tri.loc[cuc_tri["thi_truong"] == "viet_nam", cot_lay]
        # validate="one_to_one": mỗi khoá chỉ có 1 dòng mỗi bên -> ghép không nhân dòng
        bang = my.merge(vn, on=khoa, how="outer", suffixes=("_my", "_vn"),
                        validate="one_to_one")
        if len(bang) != len(my) or len(bang) != len(vn):
            raise DuLieuKhongHopLeError("Ghép cực trị Mỹ - VN bị lệch số dòng")
        bang = bang.rename(columns={"muc_pct_my": "muc_my_pct", "muc_pct_vn": "muc_vn_pct"})

        # ===== Tỷ số = mức VN / mức Mỹ =====
        # Mỹ biến động dưới ngưỡng (kể cả 0) thì không chia: mẫu số quá nhỏ làm tỷ số phóng đại
        # (vd Mỹ 0,26% -> tỷ số 6,69). Ngưỡng min_muc_my_pct lấy từ YAML.
        nguong = self.cau_hinh["phan_tich"]["min_muc_my_pct"]
        mau_so = bang["muc_my_pct"].where(bang["muc_my_pct"] >= nguong)
        bang["ty_so"] = bang["muc_vn_pct"] / mau_so

        # ===== Chênh lệch điểm % = mức VN - mức Mỹ (cột phụ, không có mẫu số) =====
        # Dùng cho các dòng không có tỷ số, vd Mỹ không giảm nhưng VN giảm 8,6% -> +8,6
        bang["gap_pp"] = bang["muc_vn_pct"] - bang["muc_my_pct"]

        # ===== Trạng thái: cho biết vì sao một dòng không có tỷ số =====
        bang["trang_thai"] = "ok"
        bang.loc[bang["muc_my_pct"] < nguong, "trang_thai"] = "mau_so_qua_nho"
        bang.loc[bang["muc_my_pct"] == 0, "trang_thai"] = "mau_so_bang_0"
        # Thiếu cực trị một bên thì ghi đè thành không đủ dữ liệu (ưu tiên cao hơn)
        thieu = bang["muc_my_pct"].isna() | bang["muc_vn_pct"].isna()
        bang.loc[thieu, "trang_thai"] = "khong_du_du_lieu"

        # ===== Đánh dấu hướng chính của Brent: dòng dùng để trả lời câu hỏi chính =====
        # Mỗi sự kiện có 2 dòng mỗi nhiên liệu (tăng, giảm); chỉ dòng cùng hướng với Brent
        # là số chính, dòng còn lại là thông tin phụ
        huong_chinh = self.xac_dinh_huong_chinh()
        bang["la_huong_chinh"] = bang["huong"] == bang["su_kien"].map(huong_chinh)

        # ===== Giữ đúng các cột của bảng b3 theo README =====
        cot_ra = khoa + ["ngay_moc_my", "ngay_moc_vn", "gia_moc_my", "gia_moc_vn",
                         "ngay_cuc_tri_my", "ngay_cuc_tri_vn", "muc_my_pct", "muc_vn_pct",
                         "so_quan_sat_my", "so_quan_sat_vn", "ty_so", "gap_pp", "trang_thai",
                         "la_huong_chinh"]
        return bang[cot_ra].reset_index(drop=True)

    def gia_trung_binh_thang(self) -> pd.DataFrame:
        """Tính giá thành phẩm trung bình từng tháng.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Bảng giá trung bình theo tháng và chuỗi.

        Ngoại lệ:
            ThieuCotError: Khi bảng giá thiếu cột bắt buộc.
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.
        """
        df = self.bang_gia.lay_gia_thanh_pham()
        cap_so_sanh = self.cau_hinh["phan_tich"]["cap_so_sanh"]    
        
        # tạo thứ tự so sánh dưa theo cáu hình
        thu_tu_cot = []
        for ten_nhom in cap_so_sanh:
            for ma_chuoi in cap_so_sanh[ten_nhom]:
                thu_tu_cot.append(ma_chuoi)
                  
        # lấy 2 bảng giá vn và mỹ
        df_my = self.bang_gia.lay_gia_my()
        df_vn = self.bang_gia.lay_gia_viet_nam()
        df_my["ngay"] = pd.to_datetime(df_my["ngay"])
        df_vn["ngay"] = pd.to_datetime(df_vn["ngay"])
                
        #tính giá mỹ 1 tháng bằng trung bình các phiên trong 1 tháng
        df_my["ky_thang"] = df_my["ngay"].dt.to_period("M")
        bang_my = df_my.pivot_table(
            index="ky_thang",
            columns="ma_chuoi",
            values="gia_vnd_lit",
            aggfunc="mean",
        )

        #tính giá Việt Nam (kéo giá ra từng ngày, rồi mới lấy trung bình tháng)
        ngay_cuoi = df["ngay"].max()

        cac_cot_vn = {}                            
        for ma_chuoi in df_vn["ma_chuoi"].unique():
            # Lấy giá của từng loại xăng
            gia_ma = df_vn[df_vn["ma_chuoi"] == ma_chuoi]
            gia_cong_bo = gia_ma.set_index("ngay")["gia_vnd_lit"]

            # lấy giá bán của ngày gần nhất nếu hôm đó không công bố 
            lich_ngay = pd.date_range(start=gia_cong_bo.index.min(), end=ngay_cuoi, freq="D")
            gia_moi_ngay = gia_cong_bo.reindex(lich_ngay).ffill()

            # Gom các ngày theo tháng rồi lấy trung bình
            bang_ngay = gia_moi_ngay.to_frame(name="gia")
            bang_ngay["ky_thang"] = bang_ngay.index.to_period("M")
            cac_cot_vn[ma_chuoi] = bang_ngay.groupby("ky_thang")["gia"].mean()
        bang_vn = pd.DataFrame(cac_cot_vn)

        # ghép bảng Mỹ và bảng VN
        bang_thang = pd.concat([bang_my, bang_vn], axis=1)

        ma_thieu = [ma for ma in thu_tu_cot if ma not in bang_thang.columns]
        if ma_thieu:
            raise DuLieuKhongHopLeError(f"Thiếu mã giá theo cap_so_sanh: {ma_thieu}")
        
        bang_thang = bang_thang[thu_tu_cot]
        lich_thang = pd.period_range(
            start=bang_thang.index.min(), end=bang_thang.index.max(), freq="M"
        )
        # kiểm tra tháng đầu và tháng cuối có đủ thời gian không
        ngay_my = pd.to_datetime(df_my["ngay"]).dropna()
        ngay_vn = pd.to_datetime(df_vn["ngay"]).dropna()

        #  Xét tháng đầu tiên
        thieu_dau_thang = not (
            ngay_my.min().is_month_start and ngay_vn.min().is_month_start
        )
        if thieu_dau_thang or bang_thang.iloc[0].isna().any():
            bang_thang = bang_thang.iloc[1:]

        #  Xét tháng cuối cùng
        chua_het_thang = not (
            ngay_my.max().is_month_end and ngay_vn.max().is_month_end
        )
        if chua_het_thang or bang_thang.iloc[-1].isna().any():
            bang_thang = bang_thang.iloc[:-1]

        if bang_thang.empty:
            raise DuLieuKhongHopLeError(
                "Không còn tháng trọn vẹn nào sau khi loại bỏ tháng biên."
            )
            
        bang_thang = bang_thang.reindex(lich_thang)
        bang_thang.index.name = "thang"
        bang_thang.columns.name = None

        return bang_thang
        
        

    def bang_thay_doi_gia_gia_theo_thang(self) -> pd.DataFrame:
        """Tính phần trăm thay đổi giá giữa hai tháng liền nhau.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Bảng phần trăm thay đổi theo tháng.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        """
        bang_thang = self.gia_trung_binh_thang()
        
        # Tính phần trăm thay đổi giữa hai tháng liền nhau và bỏ tháng đầu (NaN)
        bang_thay_doi_gia = bang_thang.pct_change(fill_method=None).iloc[1:]

        if bang_thay_doi_gia.empty:
            raise DuLieuKhongHopLeError(
                "Không đủ tối thiểu 2 tháng trọn vẹn để tính thay đổi theo tháng."
            )

        bang_thay_doi_gia.index.name = "thang"
        return bang_thay_doi_gia
    
    
    def tuong_quan_gia(self) -> pd.DataFrame:
        """Trả lời Q5: tương quan thay đổi giá Mỹ–VN.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Bảng b4, một dòng mỗi cặp xăng/diesel: chuoi_my, chuoi_vn, pearson_r,
                pearson_tre_1_thang, so_cap_thang, trang_thai.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.
        """
        bang_thay_doi = self.bang_thay_doi_gia_gia_theo_thang()
        cap_so_sanh = self.cau_hinh["phan_tich"]["cap_so_sanh"]
        min_cap_thang = self.cau_hinh["phan_tich"]["min_cap_thang"]

        ket_qua = []

        for chuoi_my, chuoi_vn in cap_so_sanh.values():
            s_my = pd.to_numeric(bang_thay_doi[chuoi_my], errors="coerce")
            s_vn = pd.to_numeric(bang_thay_doi[chuoi_vn], errors="coerce")

            #  Tương quan đồng thời trên các cặp tháng cùng hợp lệ
            cap_dong_thoi = pd.DataFrame({"my": s_my, "vn": s_vn}).dropna()
            so_cap_thang = int(len(cap_dong_thoi))
            # kiểm so số cặp hợp lệ
            if so_cap_thang < min_cap_thang: # nếu số cặp hợp lệ bé hơn quy định
                pearson_r = np.nan
                trang_thai = "khong_du_mau"
                
            elif (
                cap_dong_thoi["my"].nunique() <= 1
                or cap_dong_thoi["vn"].nunique() <= 1
                or np.isclose(cap_dong_thoi["my"].std(ddof=1), 0.0, atol=1e-12)
                or np.isclose(cap_dong_thoi["vn"].std(ddof=1), 0.0, atol=1e-12)
            ):
                pearson_r = np.nan
                trang_thai = "chuoi_hang"
                
            else:
                pearson_r = float(
                    cap_dong_thoi["my"].corr(cap_dong_thoi["vn"], method="pearson")
                )
                trang_thai = "hop_le"

            # Tương quan trễ 1 tháng 
            cap_tre = pd.DataFrame({"my_tre": s_my.shift(1), "vn": s_vn}).dropna()
            if (
                len(cap_tre) < min_cap_thang
                or cap_tre["my_tre"].nunique() <= 1
                or cap_tre["vn"].nunique() <= 1
                or np.isclose(cap_tre["my_tre"].std(ddof=1), 0.0, atol=1e-12)
                or np.isclose(cap_tre["vn"].std(ddof=1), 0.0, atol=1e-12)
            ):
                pearson_tre = np.nan
            else:
                pearson_tre = float(
                    cap_tre["my_tre"].corr(cap_tre["vn"], method="pearson")
                )

            ket_qua.append(
                {
                    "chuoi_my": chuoi_my,
                    "chuoi_vn": chuoi_vn,
                    "pearson_r": pearson_r,
                    "pearson_tre_1_thang": pearson_tre,
                    "so_cap_thang": so_cap_thang,
                    "trang_thai": trang_thai,
                }
            )

        return pd.DataFrame(
            ket_qua,
            columns=[
                "chuoi_my",
                "chuoi_vn",
                "pearson_r",
                "pearson_tre_1_thang",
                "so_cap_thang",
                "trang_thai",
            ],
        )

    def tuong_quan_bat_on(self) -> pd.DataFrame:
        """Trả lời Q5 phần 2: mức phản ứng của giá VN và giá Mỹ khi bất ổn tăng cao.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Bảng b6, một dòng mỗi chỉ số + nhóm nhiên liệu + thị trường: chi_so, nhom_nhien_lieu,
                thi_truong, pearson_r, pearson_bo_covid, bien_dong_tb_pct, so_cap_thang,
                thang_dau, thang_cuoi, trang_thai.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.
        """
        bang_bien_dong = self.bang_thay_doi_gia_gia_theo_thang().abs()
        phan_tich_ch = self.cau_hinh["phan_tich"]
        cap_so_sanh = phan_tich_ch["cap_so_sanh"]
        min_cap_thang = phan_tich_ch["min_cap_thang"]
        thang_do_vung = pd.PeriodIndex(
            phan_tich_ch["thang_kiem_tra_do_vung"] or [], freq="M"
        )

        # Chuẩn bị trung bình tháng cho các chỉ số bất ổn từ dữ liệu gốc
        df = self.bang_gia.lay_tat_ca()
        df.columns = df.columns.str.lower()
        df["thang"] = pd.to_datetime(df["ngay"]).dt.to_period("M")
        df_my = df[df["thi_truong"] == "my"]
        df_vn = df[df["thi_truong"] == "viet_nam"]

        def _trung_binh_thang_chi_so(df_nguon: pd.DataFrame, ten_cot: str) -> pd.Series:
            s = pd.to_numeric(df_nguon[ten_cot], errors="coerce")
            return s.groupby(df_nguon["thang"]).mean()

        # GPR và VIX: trung bình tháng từ các dòng Mỹ, dùng chung cho cả 2 thị trường
        gpr_thang = _trung_binh_thang_chi_so(df_my, "gpr")
        vix_thang = _trung_binh_thang_chi_so(df_my, "vix")

        # Stringency: mỗi thị trường dùng chỉ số của riêng nước đó, không điền 0
        nguon_chi_so = {
            "gpr": {"my": gpr_thang, "viet_nam": gpr_thang},
            "vix": {"my": vix_thang, "viet_nam": vix_thang},
            "stringency": {
                "my": _trung_binh_thang_chi_so(df_my, "stringency"),
                "viet_nam": _trung_binh_thang_chi_so(df_vn, "stringency"),
            },
        }

        def _tinh_pearson(df_cap: pd.DataFrame) -> tuple[float, str]:
            if len(df_cap) < min_cap_thang:
                return np.nan, "khong_du_mau"
            if (
                df_cap["bien_dong"].nunique() <= 1
                or df_cap["chi_so"].nunique() <= 1
                or np.isclose(df_cap["bien_dong"].std(ddof=1), 0.0, atol=1e-12)
                or np.isclose(df_cap["chi_so"].std(ddof=1), 0.0, atol=1e-12)
            ):
                return np.nan, "chuoi_hang"
            return (
                float(df_cap["bien_dong"].corr(df_cap["chi_so"], method="pearson")),
                "hop_le",
            )

        ket_qua = []

        for chi_so, chuoi_theo_tt in nguon_chi_so.items():
            for nhom_nhien_lieu, (chuoi_my, chuoi_vn) in cap_so_sanh.items():
                cot_theo_tt = {"my": chuoi_my, "viet_nam": chuoi_vn}

                for thi_truong in ("my", "viet_nam"):
                    s_bien_dong = pd.to_numeric(
                        bang_bien_dong[cot_theo_tt[thi_truong]], errors="coerce"
                    )
                    s_chi_so = chuoi_theo_tt[thi_truong]

                    cap_thang = (
                        pd.DataFrame({"bien_dong": s_bien_dong, "chi_so": s_chi_so})
                        .dropna()
                        .sort_index()
                    )
                    so_cap_thang = int(len(cap_thang))

                    if so_cap_thang > 0:
                        thang_dau = str(cap_thang.index.min())
                        thang_cuoi = str(cap_thang.index.max())
                        bien_dong_tb_pct = float(cap_thang["bien_dong"].mean())
                    else:
                        thang_dau = None
                        thang_cuoi = None
                        bien_dong_tb_pct = np.nan

                    pearson_r, trang_thai = _tinh_pearson(cap_thang)

                    cap_bo_covid = cap_thang.drop(index=thang_do_vung, errors="ignore")
                    pearson_bo_covid, _ = _tinh_pearson(cap_bo_covid)

                    ket_qua.append(
                        {
                            "chi_so": chi_so,
                            "nhom_nhien_lieu": nhom_nhien_lieu,
                            "thi_truong": thi_truong,
                            "pearson_r": pearson_r,
                            "pearson_bo_covid": pearson_bo_covid,
                            "bien_dong_tb_pct": bien_dong_tb_pct,
                            "so_cap_thang": so_cap_thang,
                            "thang_dau": thang_dau,
                            "thang_cuoi": thang_cuoi,
                            "trang_thai": trang_thai,
                        }
                    )

        return pd.DataFrame(
            ket_qua,
            columns=[
                "chi_so",
                "nhom_nhien_lieu",
                "thi_truong",
                "pearson_r",
                "pearson_bo_covid",
                "bien_dong_tb_pct",
                "so_cap_thang",
                "thang_dau",
                "thang_cuoi",
                "trang_thai",
            ],
        )

    def tra_loi_cau_hoi(self) -> dict[str, object]:
        """Tổng hợp kết quả số trả lời Q1–Q5.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Dict kết quả có ít nhất ba chỉ tiêu vô hướng theo đề bài.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Gọi các phép phân tích dùng chung; lấy scalar từ bảng kết quả, không hardcode số;
                chuyển giá trị không xác định thành None.
            Q1: tỷ số của từng sự kiện (b2). Q2-Q3: pearson_r và pearson_bo_covid từng chỉ số (b5).
            Q4: chỉ lấy các dòng la_huong_chinh == True của b3 (10 dòng); dòng không phải "ok"
                ghi chuỗi trang_thai thay cho số.
            Q5: pearson_r, pearson_tre_1_thang (b4); pearson_r của VN và Mỹ với GPR, VIX và
                tỷ lệ bien_dong_tb_pct VN / Mỹ (b6).
        """
        b2 = self.bien_dong_theo_su_kien()
        b3 = self.tinh_ty_so_bien_dong()
        b4 = self.tuong_quan_gia()
        b5 = self.tuong_quan_boi_canh()
        b6 = self.tuong_quan_bat_on()

        ket_qua: dict[str, object] = {}

        # Q1: Tỷ số từng sự kiện (b2)
        for _, row in b2.iterrows():
            ten_sk = str(row["su_kien"]) if "su_kien" in b2.columns else str(row.iloc[0])
            val = row["so_lan"]
            ket_qua[f"q1_ty_so_{ten_sk}"] = None if pd.isna(val) else float(val)

        # Q2–Q3: pearson_r và pearson_bo_covid từng chỉ số (b5)
        for _, row in b5.iterrows():
            ten_cs = str(row["chi_so"]) if "chi_so" in b5.columns else str(row.iloc[0])
            r_val = row["pearson_r"]
            covid_val = row["pearson_bo_covid"]
            ket_qua[f"q2_q3_{ten_cs}_pearson_r"] = None if pd.isna(r_val) else float(r_val)
            ket_qua[f"q2_q3_{ten_cs}_pearson_bo_covid"] = (
                None if pd.isna(covid_val) else float(covid_val)
            )

        # Q4: Chỉ lấy dòng la_huong_chinh == True của b3 (10 dòng)
        for _, row in b3[b3["la_huong_chinh"] == True].iterrows():
            ten_sk = str(row["su_kien"]) if "su_kien" in b3.columns else str(row.iloc[0])
            ten_nhom = (
                str(row["nhom_nhien_lieu"])
                if "nhom_nhien_lieu" in b3.columns
                else str(row.iloc[1])
            )
            khoa = f"q4_{ten_sk}_{ten_nhom}"
            if row["trang_thai"] == "ok":
                val = row["ty_so"]
                ket_qua[khoa] = None if pd.isna(val) else float(val)
            else:
                ket_qua[khoa] = str(row["trang_thai"])

        # Q5 (b4): pearson_r và pearson_tre_1_thang
        for _, row in b4.iterrows():
            cap = f"{row['chuoi_my']}_{row['chuoi_vn']}"
            r_val = row["pearson_r"]
            tre_val = row["pearson_tre_1_thang"]
            ket_qua[f"q5_{cap}_pearson_r"] = None if pd.isna(r_val) else float(r_val)
            ket_qua[f"q5_{cap}_pearson_tre_1_thang"] = (
                None if pd.isna(tre_val) else float(tre_val)
            )

        # Q5 (b6): pearson_r với GPR, VIX
        for _, row in b6[b6["chi_so"].isin(["gpr", "vix"])].iterrows():
            khoa = f"q5_{row['chi_so']}_{row['nhom_nhien_lieu']}_{row['thi_truong']}_pearson_r"
            val = row["pearson_r"]
            ket_qua[khoa] = None if pd.isna(val) else float(val)

        # Q5 (b6): Tỷ lệ bien_dong_tb_pct VN / Mỹ
        for nhom, nhom_df in b6[b6["chi_so"] == "gpr"].groupby("nhom_nhien_lieu", sort=False):
            vn_val = nhom_df.loc[nhom_df["thi_truong"] == "viet_nam", "bien_dong_tb_pct"].iloc[0]
            my_val = nhom_df.loc[nhom_df["thi_truong"] == "my", "bien_dong_tb_pct"].iloc[0]
            if pd.notna(vn_val) and pd.notna(my_val) and my_val != 0:
                ket_qua[f"q5_ty_le_bien_dong_{nhom}_vn_my"] = float(vn_val / my_val)
            else:
                ket_qua[f"q5_ty_le_bien_dong_{nhom}_vn_my"] = None

        return ket_qua


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tổng hợp qua giao diện bắt buộc.

    Tham số:
        df: DataFrame đầu vào theo hợp đồng của phương thức.
        theo: Các cột dùng để nhóm giá.

    Trả về:
        DataFrame thống kê.

    Ngoại lệ:
        DoAnError: Khi đầu vào, cấu hình hoặc thao tác không hợp lệ.

    Gợi ý triển khai:
        Tạo BangGia và PhanTichGia, gọi thong_ke_mo_ta(theo). Wrapper chỉ tạo đối tượng và gọi
            phương thức, không chứa thuật toán.
    """
    cau_hinh = CauHinh.tu_tep("cau_hinh.yaml")
    bang_gia = BangGia(df, cau_hinh)
    phan_tich = PhanTichGia(bang_gia, cau_hinh)
    return phan_tich.thong_ke_mo_ta(theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Trả lời câu hỏi qua giao diện bắt buộc.

    Tham số:
        df: DataFrame đầu vào theo hợp đồng của phương thức.

    Trả về:
        Dict kết quả.

    Ngoại lệ:
        DoAnError: Khi đầu vào, cấu hình hoặc thao tác không hợp lệ.

    Gợi ý triển khai:
        Tạo BangGia và PhanTichGia, gọi tra_loi_cau_hoi(). Wrapper chỉ tạo đối tượng và gọi
            phương thức, không chứa thuật toán.
    """
    cau_hinh = CauHinh.tu_tep("cau_hinh.yaml")
    bang_gia = BangGia(df, cau_hinh)
    phan_tich = PhanTichGia(bang_gia, cau_hinh)
    return phan_tich.tra_loi_cau_hoi()
