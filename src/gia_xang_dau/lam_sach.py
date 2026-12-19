"""Làm sạch từng nguồn và hợp nhất bảng giá."""


from __future__ import annotations

from pathlib import Path

import logging

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import DoAnError, DuLieuKhongHopLeError, ThieuCotError

logger = logging.getLogger(__name__)


class GhepDuLieu:
    """Hợp nhất các bảng đã sạch: nối các nguồn giá, ghép tỷ giá và ba chỉ số bối cảnh (GPR,
    OxCGRT, VIX), quy đổi, phân loại và gắn sự kiện. Không ghi tệp.
    """

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Khởi tạo đối tượng và lưu các phụ thuộc

        Tham số:
            cau_hinh: Đối tượng CauHinh dùng chung

        Trả về:
            Không trả về giá trị

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi tham số cần kiểm tra không hợp lệ.

        """
        self.cau_hinh = cau_hinh

    def cac_nguon_gia(self) -> list[str]:
        """Liệt kê các nguồn giá (nguồn có mapping_chuoi trong YAML), theo thứ tự khai báo.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Danh sách mã nguồn giá, ví dụ ["eia", "pvoil"].

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi YAML không khai báo nguồn giá nào.
        """
        cac_nguon = self.cau_hinh["nguon"]
        ds_nguon = []
        for ten in cac_nguon:
            thong_tin = cac_nguon[ten]
            if "mapping_chuoi" in thong_tin:
                ds_nguon.append(ten)
                
        if not ds_nguon:
            raise DuLieuKhongHopLeError("Cấu hình chưa khai báo nguồn giá nào")
        return ds_nguon

    def noi_bang_gia(self, cac_bang_gia: list[pd.DataFrame]) -> pd.DataFrame:
        """Nối bảng giá đã làm sạch.

        Tham số:
            cac_bang_gia: Danh sách bảng giá đã làm sạch, cùng schema.

        Trả về:
            DataFrame giá chung trước khi ghép bảng tra cứu.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        """
        cac_bang = []
        for bang in cac_bang_gia:
            cac_bang.append(bang.copy())
        df_gia = pd.concat(cac_bang, ignore_index=True)
        return df_gia
    
    def phan_loai(self, df: pd.DataFrame) -> pd.DataFrame:
            """Phân loại từng chuỗi giá.
    
            Tham số:
                df: DataFrame đầu vào theo hợp đồng của phương thức
    
            Trả về:
                Bảng giá có các cột phân loại
    
            Ngoại lệ:
                DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                    thức
            """
            bang_phan_loai = self.cau_hinh["phan_loai"]
            df_gia = df.copy()
            cac_cot_phan_loai = bang_phan_loai["brent"].keys()
            for ten_cot in cac_cot_phan_loai:
                anh_xa = {}
                for ma, thong_tin in bang_phan_loai.items():
                    anh_xa[ma] = thong_tin[ten_cot]
                df_gia[ten_cot] = df_gia["ma_chuoi"].map(anh_xa)
            return df_gia
        
    
    def tong_hop_oxcgrt(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tổng hợp Stringency Index theo ngày và thị trường.

        Tham số:
            df: Bảng OxCGRT đã làm sạch.

        Trả về:
            Bảng tra cứu gồm ngay, thi_truong, stringency, so_quoc_gia.

        Ngoại lệ:
            Không có ngoại lệ riêng; bảng đầu vào đã được kiểm tra cột ở bước làm sạch.
        """
        df_ox = df.copy()
        #  Tính trung bình các quốc gia cho Brent
        df_quoc_te = df_ox.groupby("ngay", as_index=False).agg(
            stringency=("stringency", "mean"),
            so_quoc_gia=("khu_vuc", "nunique"),
        )

        df_quoc_te["thi_truong"] = (self.cau_hinh["phan_loai"]["brent"]["thi_truong"])

        #  Lấy chỉ số riêng của Mỹ và Việt Nam
        mapping = self.cau_hinh["nguon"]["oxcgrt"]["mapping_thi_truong"]

        df_quoc_gia = df_ox[df_ox["khu_vuc"].isin(mapping)].copy()

        df_quoc_gia["thi_truong"] = df_quoc_gia["khu_vuc"].map(mapping)
        df_quoc_gia["so_quoc_gia"] = 1

        #  Nối thành bảng tra cứu chung
        cac_cot = ["ngay", "thi_truong", "stringency", "so_quoc_gia"]

        return pd.concat([df_quoc_te[cac_cot], df_quoc_gia[cac_cot]],ignore_index=True, )

    def ghep_ty_gia(self, gia: pd.DataFrame, ty_gia: pd.DataFrame) -> pd.DataFrame:
        """Ghép tỷ giá vào toàn bộ bảng giá.

        Tham số:
            gia: Bảng giá cần xử lý hoặc ghép.
            ty_gia: Bảng tỷ giá có khóa ngày hiệu lực duy nhất.

        Trả về:
            Bảng giá có thêm ngay_ty_gia, ty_gia (đơn vị VND/USD).

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        """
        # Sắp tăng dần theo ngày vì merge_asof bắt buộc hai bảng đã sắp
        df_gia = gia.copy().sort_values("ngay", kind="mergesort").reset_index(drop=True)

        df_ty_gia = (ty_gia[["ngay_ty_gia", "ty_gia"]].copy()
            .sort_values("ngay_ty_gia", kind="mergesort")
            .reset_index(drop=True)
        )

        so_ngay_do_cu = self.cau_hinh["nguon"]["treasury"]["tuoi_ty_gia_toi_da_ngay"]
        # Ghép lùi: lấy tỷ giá gần nhất KHÔNG sau ngày giá (không dùng thông tin tương lai)
        df_ket_qua = pd.merge_asof(
            df_gia,
            df_ty_gia,
            left_on="ngay",
            right_on="ngay_ty_gia",
            direction="backward",
            tolerance=pd.Timedelta(days=so_ngay_do_cu),
        )

        if len(df_ket_qua) != len(df_gia):
            raise DuLieuKhongHopLeError(
                f"Số dòng sau ghép tỷ giá ({len(df_ket_qua)}) không khớp bảng giá ({len(df_gia)})"
            )
        return df_ket_qua
    
    def _tinh_tb_thang(
        self, df: pd.DataFrame, cot_so: str, theo_thi_truong: bool = False
    ) -> pd.DataFrame:
        """Tính trung bình theo tháng cho một cột chỉ số trên dữ liệu ngày gốc.

        Tham số:
            df: Bảng dữ liệu ngày cần tính (gồm cột ngay kiểu datetime64, cot_so;
                và thi_truong nếu theo_thi_truong=True).
            cot_so: Tên cột số cần lấy trung bình tháng.
            theo_thi_truong: True để gom theo (thi_truong, ky); False chỉ gom theo ky.

        Trả về:
            Bảng gồm cột khóa (ky hoặc thi_truong, ky) và cột {cot_so}_thang.
        """
        tam = df.copy()
        tam["ky"] = tam["ngay"].dt.to_period("M")

        if theo_thi_truong:
            khoa = ["thi_truong", "ky"]
        else:
            khoa = ["ky"]

        cot_moi = f"{cot_so}_thang"
        ket_qua = tam.groupby(khoa, as_index=False)[cot_so].mean()
        ket_qua = ket_qua.rename(columns={cot_so: cot_moi})
        return ket_qua

    def ghep_boi_canh(
        self, gia: pd.DataFrame, gpr: pd.DataFrame, oxcgrt: pd.DataFrame, vix: pd.DataFrame
    ) -> pd.DataFrame:
        """Ghép GPR, OxCGRT và VIX vào cả hai thị trường.

        Tham số:
            gia: Bảng giá cần xử lý hoặc ghép.
            gpr: Bảng GPR theo ngày, khóa ngày duy nhất.
            oxcgrt: Bảng OxCGRT đã tổng hợp theo ngày.
            vix: Bảng VIX theo ngày, khóa ngày duy nhất.

        Trả về:
            Bảng giá có gpr, stringency, so_quoc_gia, vix; ngày không khớp để NaN.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi số dòng bảng giá thay đổi sau khi ghép.
        """
        # Tạo bản sao, chọn cột cần thiết
        df_gia = gia.copy()
        df_gpr = gpr[["ngay", "gpr"]].copy()
        df_ox = oxcgrt[["ngay", "thi_truong", "stringency", "so_quoc_gia"]].copy()
        df_vix = vix[["ngay", "vix"]].copy()

        #  Left merge theo ngày; validate="many_to_one" báo lỗi nếu bảng phải trùng ngày
        df_ket_qua = pd.merge(
            df_gia,
            df_gpr,
            on="ngay",
            how="left",
            validate="many_to_one",
        )
        
        df_ket_qua = pd.merge(
            df_ket_qua,
            df_vix,
            on="ngay",
            how="left",
            validate="many_to_one",
        )
        
        df_ket_qua = pd.merge(
            df_ket_qua,
            df_ox,
            on=["ngay", "thi_truong"],
            how="left",
            validate="many_to_one",
        )
        
        # Tính trung bình tháng 3 giá trị bối cảnh
        gpr_thang = self._tinh_tb_thang(df_gpr, "gpr")
        vix_thang = self._tinh_tb_thang(df_vix, "vix")
        ox_thang = self._tinh_tb_thang(df_ox, "stringency", theo_thi_truong=True)

        # Tạo cột  ky để merge
        df_ket_qua["ky"] = df_ket_qua["ngay"].dt.to_period("M")

        df_ket_qua = pd.merge(
            df_ket_qua, gpr_thang, on="ky", how="left", validate="many_to_one"
        )
        df_ket_qua = pd.merge(
            df_ket_qua, vix_thang, on="ky", how="left", validate="many_to_one"
        )
        df_ket_qua = pd.merge(
            df_ket_qua,
            ox_thang,
            on=["thi_truong", "ky"],
            how="left",
            validate="many_to_one",
        )

        df_ket_qua = df_ket_qua.drop(columns="ky")

        if len(df_ket_qua) != len(df_gia):
            raise DuLieuKhongHopLeError(
                f"Số dòng bảng giá thay đổi sau khi ghép: {len(df_gia)} -> {len(df_ket_qua)}"
            )

        return df_ket_qua
        

    def quy_doi(self, df: pd.DataFrame) -> pd.DataFrame:
        """Quy đổi giá về VND/lít.

        Tham số:
            df: DataFrame đầu vào theo hợp đồng của phương thức

        Trả về:
            DataFrame có gia_vnd_lit; thiếu tỷ giá thì giá quy đổi thiếu

        Ngoại lệ:
            Không có ngoại lệ riêng; đơn vị đã được chuẩn hóa về mã trong mapping_don_vi.
        """
        df_gia=df.copy()
        thung=self.cau_hinh["quy_doi"]["lit_mot_thung"]
        gallon=self.cau_hinh["quy_doi"]["lit_mot_gallon_my"]
        
        #Chọn hệ số theo mã đơn vị chuẩn cấu hình
        dv_thung , dv_gal, dv_vnd = self.cau_hinh["mapping_don_vi"].values()
        df_gia["gia_vnd_lit"] = float("nan")
        la_vnd = df_gia["don_vi"] == dv_vnd
        la_thung = df_gia["don_vi"] == dv_thung
        la_gallon = df_gia["don_vi"] == dv_gal
        
        df_gia.loc[la_vnd, "gia_vnd_lit"] = df_gia.loc[la_vnd, "gia_goc"]
        df_gia.loc[la_thung, "gia_vnd_lit"] = (
            df_gia.loc[la_thung, "gia_goc"] * df_gia.loc[la_thung, "ty_gia"] / thung
        )
        df_gia.loc[la_gallon, "gia_vnd_lit"] = (
            df_gia.loc[la_gallon, "gia_goc"] * df_gia.loc[la_gallon, "ty_gia"] / gallon
        )

        return df_gia
                

    def gan_su_kien(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gắn sự kiện, năm và tháng theo ngày

        Tham số:
            df: DataFrame đầu vào theo hợp đồng của phương thức

        Trả về:
            Bảng giá có su_kien, nam, thang

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức

        """
        df_gia = df.copy()
        ngay = df["ngay"]
        df_gia["su_kien"] = None
        df_gia["nam"] = ngay.dt.year
        df_gia["thang"] = ngay.dt.month
        
        for ten_su_kien, moc in self.cau_hinh["su_kien"].items():
            thuoc_su_kien = (ngay >= moc["bat_dau"]) & (ngay <= moc["ket_thuc"])
            df_gia.loc[thuoc_su_kien, "su_kien"] = ten_su_kien
        
        return df_gia
                
       
        

    def ghep_tat_ca(self, cac_bang: dict[str, pd.DataFrame]) -> pd.DataFrame:
        """Điều phối việc hợp nhất sáu nguồn đã sạch.

        Tham số:
            cac_bang: Dictionary sáu bảng theo mã nguồn.

        Trả về:
            DataFrame sạch chung; không ghi CSV.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.
        """
        du_nguon = set(self.cau_hinh["nguon"].keys())
        df_gia = self.noi_bang_gia( [cac_bang[nguon] for nguon in self.cac_nguon_gia()] )
        df_gia = self.phan_loai(df_gia)
        df_oxcgrt = self.tong_hop_oxcgrt(cac_bang["oxcgrt"])
        df_gia = self.ghep_ty_gia(df_gia, cac_bang["treasury"])
        df_gia = self.ghep_boi_canh(df_gia, cac_bang["gpr"], df_oxcgrt, cac_bang["vix"])
        df_gia = self.quy_doi(df_gia)
        df_gia = self.gan_su_kien(df_gia)

        cot_sach = self.cau_hinh["schema"]["sach"]
        thieu_cot = set(cot_sach) - set(df_gia.columns)
        if thieu_cot:
            raise DuLieuKhongHopLeError(f"Thiếu cột theo schema sạch: {thieu_cot}")

        return df_gia[cot_sach]
        


class LamSachDuLieu:
    """Làm sạch từng nguồn và kiểm đếm bốn nhóm khuyết tật. Dùng GhepDuLieu để tạo bảng sạch chung,
    không sửa bảng đầu vào.
    """

    def __init__(self, cau_hinh: CauHinh, bo_ghep: GhepDuLieu) -> None:
        """Khởi tạo đối tượng và lưu các phụ thuộc.

        Tham số:
            cau_hinh: Đối tượng CauHinh dùng chung.
            bo_ghep: Đối tượng GhepDuLieu được truyền vào.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi tham số cần kiểm tra không hợp lệ.

        """
        self.cau_hinh = cau_hinh
        self.bo_ghep = bo_ghep

    def tach_nguon(self, df: pd.DataFrame) -> dict[str, pd.DataFrame]:
        """Tách bảng thô theo mã nguồn.

        Tham số:
            df: DataFrame đầu vào theo hợp đồng của phương thức.

        Trả về:
            Dictionary mã nguồn → DataFrame.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.
        """
        if not isinstance(df, pd.DataFrame):
            raise DuLieuKhongHopLeError("Đầu vào phải là DataFrame")
        if df.empty:
            raise DuLieuKhongHopLeError("Bảng dữ liệu thô rỗng")

        cac_cot = self.cau_hinh["schema"]["raw"]
        cot_thieu = set(cac_cot) - set(df.columns)
        if cot_thieu:
            raise ThieuCotError(f"Bảng thô thiếu cột: {sorted(cot_thieu)}")

        nguon_hop_le = set(self.cau_hinh["nguon"])
        if not df["nguon"].isin(nguon_hop_le).all():
            raise DuLieuKhongHopLeError("Bảng thô chứa mã nguồn không hợp lệ")

        cac_bang = {}
        for nguon, bang in df.groupby("nguon"):
            cac_bang[nguon] = bang.copy()

        nguon_thieu = nguon_hop_le - set(cac_bang)
        if nguon_thieu:
            raise DuLieuKhongHopLeError(f"Bảng thô thiếu nguồn: {sorted(nguon_thieu)}")

        return cac_bang


    # Ba nguồn tra cứu sau khi chuẩn hóa chỉ còn cột ngày và cột giá trị với tên tương ứng.
    CAU_TRUC_TRA_CUU = {
        "treasury": ("ngay_ty_gia", "ty_gia"),
        "gpr": ("ngay", "gpr"),
        "oxcgrt": ("ngay", "stringency"),
        "vix": ("ngay", "vix"),
    }

    def _la_thieu(self, cot: pd.Series, cfg_nguon: dict[str, object]) -> pd.Series:
        """Đánh dấu các ô thiếu gốc: ô trống thật hoặc token thiếu khai báo trong YAML.

        Tham số:
            cot: Cột cần kiểm tra.
            cfg_nguon: Cấu hình của nguồn, đọc khóa gia_tri_na.

        Trả về:
            Series bool, True ở ô thiếu.

        Ngoại lệ:
            Không có ngoại lệ riêng.
        """
        token_thieu = cfg_nguon.get("gia_tri_na") or [""]
        la_na_that = cot.isna()
        chuoi_da_cat = cot.astype(str).str.strip()
        la_token_thieu = chuoi_da_cat.isin(token_thieu)
        return la_na_that | la_token_thieu

    def _chuan_hoa_nhan(
        self, cot: pd.Series, mapping: dict[str, str], nguon: str, ten_cot: str
    ) -> tuple[pd.Series, int]:
        """Đổi nhãn (tên chuỗi, đơn vị) về mã chuẩn theo mapping YAML.

        Đếm mọi ô thay đổi giá trị sau khi chuẩn hóa từ nhãn gốc (hoặc nhãn viết lệch)
        sang mã chuẩn trong YAML.

        Tham số:
            cot: Cột nhãn cần chuẩn hóa.
            mapping: Dictionary nhãn gốc sang mã chuẩn.
            nguon: Mã nguồn dùng để ghi thông báo lỗi.
            ten_cot: Tên cột dùng để ghi thông báo lỗi.

        Trả về:
            Tuple gồm cột mã chuẩn và số ô nhãn phải sửa.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi gặp nhãn không nhận diện được.
        """
        # Bước 1: Tạo bảng tra cứu không phân biệt hoa/thường và khoảng trắng thừa
        # (casefold(): đưa về chữ thường theo cách triệt để nhất)
        bang_tra = {}
        for ma_chuan in mapping.values():
            bang_tra[str(ma_chuan).strip().casefold()] = ma_chuan
        for nhan_goc, ma_chuan in mapping.items():
            bang_tra[str(nhan_goc).strip().casefold()] = ma_chuan

        # Bước 2: Đưa từng ô về chữ thường, bỏ khoảng trắng rồi ánh xạ sang mã chuẩn
        cot_so_sanh = cot.astype(str).str.strip().str.casefold()
        ket_qua = cot_so_sanh.map(bang_tra)

        # Bước 3: Nếu còn ô nào không khớp bảng tra -> gặp nhãn lạ -> báo lỗi ngay
        la_nhan_la = ket_qua.isna()
        if la_nhan_la.any():
            danh_sach_la = sorted(cot[la_nhan_la].astype(str).unique())
            raise DuLieuKhongHopLeError(f"{nguon}: cột {ten_cot} có nhãn lạ {danh_sach_la}")

        # Bước 4: Đếm số ô đã thay đổi giá trị sau khi chuẩn hóa về mã chuẩn
        o_da_chuan_hoa = cot.astype(str) != ket_qua.astype(str)
        so_sua = int(o_da_chuan_hoa.sum())

        # Bước 5: Ghi nhật ký: N nhãn gốc khác nhau được gom về M mã chuẩn dùng chung,
        # vd "$/BBL", "$/GAL", "VND/lit" -> usd_thung, usd_gallon, vnd_lit để quy đổi theo mã
        logger.info(
            "%s - chuan_hoa %s: %d nhãn gốc %s -> %d mã chuẩn %s, %d ô đổi giá trị",
            nguon, ten_cot, cot.nunique(), sorted(cot.astype(str).unique()),
            ket_qua.nunique(), sorted(ket_qua.astype(str).unique()), so_sua,
        )
        return ket_qua, so_sua

    def _chuan_hoa_khu_vuc(
        self, cot: pd.Series, gia_tri_trong: str | None = "khong_ro"
    ) -> tuple[pd.Series, int]:
        """Bỏ khoảng trắng thừa ở cột khu_vuc; xử lý ô trống tùy theo loại nguồn.

        Tham số:
            cot: Cột khu_vuc cần chuẩn hóa.
            gia_tri_trong: Giá trị điền vào ô trống (mặc định "khong_ro" cho bảng giá;
                truyền None cho OxCGRT để không bị đếm nhầm là một quốc gia).
                
        Trả về:
            Tuple gồm cột khu_vuc đã chuẩn hóa và số ô phải sửa.

        Ngoại lệ:
            Không có ngoại lệ riêng.
        """
        la_na_goc = cot.isna()
        chuoi_goc = cot.fillna("").astype(str)
        chuoi_da_cat = chuoi_goc.str.strip()
        la_o_trong = chuoi_da_cat == ""

        if gia_tri_trong is None:
            # Riêng OxCGRT: ô trống giữ là None để khi đếm so_quoc_gia không bị tính
            # nhầm là 1 quốc gia
            ket_qua = chuoi_da_cat.mask(la_o_trong, None)

            # Chỉ đếm lỗi nếu ô gốc KHÔNG phải NaN nhưng bị thừa khoảng trắng hoặc là chuỗi rỗng ""
            sua_khoang_trang = (~la_na_goc) & (~la_o_trong) & (chuoi_da_cat != chuoi_goc)
            sua_chuoi_rong = (~la_na_goc) & la_o_trong
            so_sua = int((sua_khoang_trang | sua_chuoi_rong).sum())
        else:
            # Các bảng giá: ô trống ghi "khong_ro" (không tự suy diễn thành vùng 1)
            ket_qua = chuoi_da_cat.mask(la_o_trong, gia_tri_trong)
            so_sua = int((ket_qua != chuoi_goc).sum())

        return ket_qua, so_sua

    def _cot_khoa(self, nguon: str, cfg_nguon: dict[str, object]) -> list[str]:
        """Lấy danh sách cột khóa nghiệp vụ của bảng đã chuẩn hóa.

        Tham số:
            nguon: Mã nguồn.
            cfg_nguon: Cấu hình của nguồn.

        Trả về:
            Danh sách tên cột khóa.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi nguồn chưa khai báo cấu trúc bảng sạch.
        """
        if "mapping_chuoi" in cfg_nguon:
            return list(self.cau_hinh["schema"]["khoa_gia"])
        if nguon in self.CAU_TRUC_TRA_CUU:
            cot_ngay = self.CAU_TRUC_TRA_CUU[nguon][0]
            khoa = [cot_ngay]
            if "cot_quoc_gia" in cfg_nguon:
                khoa.append("khu_vuc")
            return khoa
        raise DuLieuKhongHopLeError(f"Chưa khai báo cấu trúc bảng sạch cho nguồn: {nguon}")

    def xu_ly_thieu(self, df: pd.DataFrame, nguon: str) -> tuple[pd.DataFrame, int]:
        """Xử lý giá trị thiếu trên hai cột bắt buộc là ngay và gia_tri.

        Ô thiếu gốc là ô trống hoặc token khai báo trong gia_tri_na của YAML. Dòng thiếu
        ngày hoặc thiếu giá bị loại; riêng nguồn có giu_marker_thieu (EIA) thì dòng thiếu giá
        được giữ làm marker phiên lỗi để không nối lợi suất qua phiên đó. Không dropna toàn
        bảng nên cột chỉ số bối cảnh thiếu không làm mất dòng giá.

        Tham số:
            df: Bảng thô của một nguồn.
            nguon: Mã nguồn dùng để chọn quy tắc làm sạch.

        Trả về:
            Tuple gồm bảng sau xử lý và số ô thiếu gốc đã xử lý.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi bảng rỗng hoặc cột ngày, giá trị thiếu hoàn toàn.
        """
        cfg_nguon = self.cau_hinh["nguon"][nguon]
        bang = df.copy()

        # Bước 1: Đánh dấu các ô thiếu gốc ở cột ngay và gia_tri
        thieu_ngay = self._la_thieu(bang["ngay"], cfg_nguon)
        thieu_gia = self._la_thieu(bang["gia_tri"], cfg_nguon)

        # Bước 2: Chặn sớm trường hợp toàn bộ cột bắt buộc bị thiếu
        if thieu_ngay.all():
            raise DuLieuKhongHopLeError(f"{nguon}: cột ngay thiếu toàn bộ")
        if thieu_gia.all():
            raise DuLieuKhongHopLeError(f"{nguon}: cột gia_tri thiếu toàn bộ")

        # Bước 3: Quy đổi các ô thiếu gốc về None để bước chuyen_kieu không đếm trùng
        # thành lỗi sai kiểu
        so_thieu = int(thieu_ngay.sum() + thieu_gia.sum())
        bang.loc[thieu_ngay, "ngay"] = None
        bang.loc[thieu_gia, "gia_tri"] = None

        # Bước 4: Lọc dòng thiếu
        # Riêng EIA (giu_marker_thieu=True): chỉ bỏ dòng thiếu ngày, giữ dòng thiếu giá
        # làm marker phiên lỗi
        # để khi tính lợi suất không nối liền ngày trước và ngày sau phiên lỗi
        giu_marker = cfg_nguon.get("giu_marker_thieu", False)
        if giu_marker:
            dong_loai = thieu_ngay
        else:
            dong_loai = thieu_ngay | thieu_gia
        bang = bang[~dong_loai].reset_index(drop=True)

        # Bước 5: Kiểm tra bảng rỗng sau khi gộp điều kiện lọc
        # (vd: dòng 1 thiếu ngày, dòng 2 thiếu giá)
        if bang.empty:
            raise DuLieuKhongHopLeError(f"{nguon}: bảng rỗng sau khi loại các dòng thiếu")

        logger.info(
            "%s - xu_ly_thieu: vào %d dòng, ra %d dòng, %d ô thiếu gốc",
            nguon, len(df), len(bang), so_thieu,
        )
        return bang, so_thieu
        
    def chuyen_kieu(self, df: pd.DataFrame, nguon: str) -> tuple[pd.DataFrame, int]:
        """Ép kiểu cột ngay sang datetime64 (YYYY-MM-DD) và cột gia_tri sang số.

        Sai kiểu = ô có giá trị nhưng không ép trực tiếp được sang số/ngày:
        (1) ô không đổi được dù đã làm sạch; (2) ô giá là số lưu dạng chữ có ký tự
        phân cách (vd "26,087.5" của tệp tỷ giá), phải bỏ dấu mới thành số.
        Ngày đúng định dạng khai báo trong YAML (vd 20200401 với %Y%m%d) không tính
        là sai kiểu. Mỗi ô chỉ đếm một lần; chỉ loại các dòng không ép kiểu được.

        Tham số:
            df: Bảng thô của một nguồn, đã qua xu_ly_thieu.
            nguon: Mã nguồn dùng để chọn quy tắc làm sạch.

        Trả về:
            Tuple gồm bảng đã đổi kiểu và số ô sai kiểu đã xử lý.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi bảng rỗng hoặc YAML thiếu định dạng ngày.
        """
        cfg_nguon = self.cau_hinh["nguon"][nguon]
        dinh_dang_ngay = cfg_nguon.get("dinh_dang_ngay")
        if not dinh_dang_ngay:
            raise DuLieuKhongHopLeError(f"{nguon}: YAML chưa khai báo dinh_dang_ngay")

        bang = df.copy()

        # Bước 1: Ép kiểu ngày theo định dạng khai báo trong YAML (vd %Y%m%d cho GPR, OxCGRT)
        ngay_goc = bang["ngay"]
        ngay_chuoi = ngay_goc.astype("string").str.strip()
        ngay_moi = pd.to_datetime(ngay_chuoi, format=dinh_dang_ngay, errors="coerce")
        # Sai kiểu = ô gốc CÓ giá trị nhưng không đổi được (ô thiếu gốc đã đếm ở xu_ly_thieu)
        loi_ngay = ngay_moi.isna() & ngay_goc.notna()

        # Bước 2: Làm sạch ký tự phân tách hàng nghìn / thập phân rồi ép cột gia_tri sang số
        gia_goc = bang["gia_tri"]
        gia_goc_chuoi = gia_goc.astype("string").str.strip()
        gia_chuoi = gia_goc_chuoi
        dau_hang_nghin = cfg_nguon.get("dau_hang_nghin")
        dau_thap_phan = cfg_nguon.get("dau_thap_phan")
        if dau_hang_nghin:
            gia_chuoi = gia_chuoi.str.replace(dau_hang_nghin, "", regex=False)
        if dau_thap_phan and dau_thap_phan != ".":
            gia_chuoi = gia_chuoi.str.replace(dau_thap_phan, ".", regex=False)
        # astype("float64"): đưa về kiểu số thực thường của NumPy (NaN cho ô thiếu). Nếu để
        # kiểu Float64 của pandas thì phép gán số thực ở bước quy đổi có thể báo TypeError.
        gia_moi = pd.to_numeric(gia_chuoi, errors="coerce").astype("float64")
        loi_gia = gia_moi.isna() & gia_goc.notna()
        # Ô đổi được nhưng chỉ sau khi bỏ ký tự phân cách (số lưu dạng chữ, vd "26,087.5")
        gia_dang_chu = gia_moi.notna() & (gia_goc_chuoi != gia_chuoi)
        gia_dang_chu = gia_dang_chu.fillna(False)

        # Bước 3: Cập nhật cột đã ép kiểu, loại dòng sai kiểu (EIA giữ marker phiên lỗi)
        # loi_gia và gia_dang_chu không trùng nhau (một bên NaN, một bên đổi được)
        so_sai_kieu = int(loi_ngay.sum() + loi_gia.sum() + gia_dang_chu.sum())
        bang["ngay"] = ngay_moi
        bang["gia_tri"] = gia_moi

        giu_marker = cfg_nguon.get("giu_marker_thieu", False)
        if giu_marker:
            dong_loai = loi_ngay
        else:
            dong_loai = loi_ngay | loi_gia
        bang = bang[~dong_loai].reset_index(drop=True)

        # Bước 4: Chặn hai ca biên sau khi loại dòng sai kiểu:
        # (1) bảng rỗng; (2) còn dòng nhưng toàn bộ gia_tri là NaN (EIA giữ marker)
        if bang.empty:
            raise DuLieuKhongHopLeError(f"{nguon}: bảng rỗng sau khi loại các dòng sai kiểu")
        if bang["gia_tri"].isna().all():
            raise DuLieuKhongHopLeError(f"{nguon}: toàn bộ gia_tri là NaN sau khi chuyển kiểu")

        logger.info(
            "%s - chuyen_kieu: vào %d dòng, ra %d dòng, %d ô sai kiểu",
            nguon, len(df), len(bang), so_sai_kieu,
        )
        return bang, so_sai_kieu

        
    def chuan_hoa(self, df: pd.DataFrame, nguon: str) -> tuple[pd.DataFrame, int]:
        """Chuẩn hóa danh mục, đơn vị, vùng và đưa về cột của bảng sạch từng nguồn.

        Bảng giá (EIA, PVOIL) có cột ngay, ma_chuoi, nguon, khu_vuc, gia_goc, don_vi.
        Tỷ giá còn ngay_ty_gia, ty_gia; GPR còn ngay, gpr; OxCGRT còn ngay, khu_vuc,
        stringency; VIX còn ngay, vix. Đổi tên cột kỹ thuật không tính vào số lỗi
        (vd chuoi -> ma_chuoi, gia_tri -> gia_goc).

        Tham số:
            df: Bảng của một nguồn, đã qua chuyen_kieu.
            nguon: Mã nguồn dùng để chọn quy tắc làm sạch.

        Trả về:
            Tuple gồm bảng chuẩn hóa và số ô danh mục đã sửa.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi gặp mã chuỗi, đơn vị lạ hoặc nguồn chưa khai báo.
        """
        cfg_nguon = self.cau_hinh["nguon"][nguon]
        bang = df.copy()

        if "mapping_chuoi" in cfg_nguon:
            # Nhóm nguồn giá (EIA, PVOIL): chuẩn hóa tên chuỗi, đơn vị và khu vực
            ma_chuoi, so_chuoi = self._chuan_hoa_nhan(
                bang["chuoi"], cfg_nguon["mapping_chuoi"], nguon, "chuoi"
            )
            don_vi, so_don_vi = self._chuan_hoa_nhan(
                bang["don_vi"], self.cau_hinh["mapping_don_vi"], nguon, "don_vi"
            )
            khu_vuc, so_khu_vuc = self._chuan_hoa_khu_vuc(bang["khu_vuc"], gia_tri_trong="khong_ro")

            ket_qua = pd.DataFrame({
                "ngay": bang["ngay"],
                "ma_chuoi": ma_chuoi,
                "nguon": bang["nguon"],
                "khu_vuc": khu_vuc,
                "gia_goc": bang["gia_tri"],
                "don_vi": don_vi,
            })
            so_sua = so_chuoi + so_don_vi + so_khu_vuc

        elif nguon in self.CAU_TRUC_TRA_CUU:
            # Nhóm nguồn tra cứu (tỷ giá, GPR, OxCGRT, VIX): chỉ giữ cột ngày, giá trị
            # (và khu_vuc nếu có)
            cot_ngay, cot_gia_tri = self.CAU_TRUC_TRA_CUU[nguon]
            ket_qua = pd.DataFrame({cot_ngay: bang["ngay"]})
            so_sua = 0

            if "cot_quoc_gia" in cfg_nguon:
                # Riêng OxCGRT để None ở ô trống để không bị đếm nhầm khi tổng hợp số quốc gia
                gia_tri_trong = None if nguon == "oxcgrt" else "khong_ro"
                khu_vuc, so_sua = self._chuan_hoa_khu_vuc(
                    bang["khu_vuc"], gia_tri_trong=gia_tri_trong
                )
                ket_qua["khu_vuc"] = khu_vuc

            ket_qua[cot_gia_tri] = bang["gia_tri"]

        else:
            raise DuLieuKhongHopLeError(f"Chưa khai báo cấu trúc bảng sạch cho nguồn: {nguon}")

        ket_qua = ket_qua.reset_index(drop=True)
        logger.info("%s - chuan_hoa: %d dòng, %d ô danh mục đã sửa", nguon, len(ket_qua), so_sua)
        return ket_qua, so_sua

    def bo_trung(self, df: pd.DataFrame, nguon: str) -> tuple[pd.DataFrame, int]:
        """Loại bỏ bản ghi trùng theo khóa nghiệp vụ của từng nguồn.

        Chỉ xóa bản sao giống hệt (cùng khóa và cùng giá trị). Cùng khóa nhưng khác giá trị là
        mâu thuẫn nên báo lỗi, không tự lấy trung bình vì sẽ tạo ra mức giá ảo.

        Tham số:
            df: Bảng một nguồn, đã qua chuan_hoa.
            nguon: Mã nguồn dùng để chọn cột khóa trùng.

        Trả về:
            Tuple gồm bảng sau bỏ trùng và số dòng trùng đã loại.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi có khóa trùng nhưng giá trị khác nhau.
        """
        # Bước 1: Lấy cột khóa nghiệp vụ (chuan_hoa ngay trước đã tạo đủ các cột này)
        cot_khoa = self._cot_khoa(nguon, self.cau_hinh["nguon"][nguon])

        # Bước 2: Xóa các dòng trùng giống hệt nhau trên toàn bộ cột và đếm số dòng đã loại
        bang = df.drop_duplicates().reset_index(drop=True)
        so_trung = len(df) - len(bang)

        # Bước 3: Kiểm tra sau khi bỏ trùng hệt còn dòng nào trùng khóa nhưng khác giá trị
        dong_mau_thuan = bang.duplicated(subset=cot_khoa, keep=False)
        so_dong_mau_thuan = int(dong_mau_thuan.sum())
        if so_dong_mau_thuan > 0:
            raise DuLieuKhongHopLeError(
                f"{nguon}: {so_dong_mau_thuan} dòng trùng khóa {cot_khoa} nhưng khác giá trị"
            )

        logger.info(
            "%s - bo_trung theo khóa %s: vào %d dòng, ra %d dòng, %d bản sao đã loại",
            nguon, cot_khoa, len(df), len(bang), so_trung,
        )
        return bang, so_trung

    def lam_sach_tung_nguon(
        self, df: pd.DataFrame, nguon: str
    ) -> tuple[pd.DataFrame, dict[str, int]]:
        """Điều phối quy trình làm sạch dữ liệu của một nguồn.

        Tham số:
            df: Bảng dữ liệu thô của một nguồn.
            nguon: Mã nguồn dùng để lựa chọn quy tắc làm sạch.

        Trả về:
            Tuple gồm bảng dữ liệu sạch và từ điển thống kê bốn loại lỗi đã xử lý.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không hợp lệ.
        """
        bang, thong_ke, _ = self._lam_sach_tung_nguon_co_audit(df, nguon)
        return bang, thong_ke

    def _lam_sach_tung_nguon_co_audit(
        self, df: pd.DataFrame, nguon: str
    ) -> tuple[pd.DataFrame, dict[str, int], list[dict[str, object]]]:
        """Thực hiện bốn bước làm sạch và ghi nhật ký sau từng bước.

        Tham số:
            df: Bảng dữ liệu thô của một nguồn.
            nguon: Mã nguồn dùng để lựa chọn quy tắc làm sạch.

        Trả về:
            Tuple gồm bảng dữ liệu sạch, từ điển thống kê và danh sách nhật ký làm sạch.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không hợp lệ.
        """
        bang = df.copy()
        thong_ke = {
            "gia_tri_thieu": 0,
            "ban_ghi_trung": 0,
            "kieu_sai": 0,
            "danh_muc_chuan_hoa": 0,
        }
        cac_dong_audit = []

        # Khai báo thứ tự và thao tác tương ứng với từng bước làm sạch.
        cac_buoc = [
            ("xu_ly_thieu", "gia_tri_thieu", self.xu_ly_thieu, "Xu ly gia tri thieu goc"),
            ("chuyen_kieu", "kieu_sai", self.chuyen_kieu, "Xu ly o sai kieu"),
            ("chuan_hoa", "danh_muc_chuan_hoa", self.chuan_hoa, "Chuan hoa danh muc va don vi"),
            ("bo_trung", "ban_ghi_trung", self.bo_trung, "Loai ban ghi trung"),
        ]

        for buoc, khoa, thao_tac, ly_do in cac_buoc:
            so_dong_vao = len(bang)
            bang, so_loi = thao_tac(bang, nguon)
            thong_ke[khoa] = int(so_loi)
            so_dong_ra = len(bang)

            # Ghi nhận số dòng thay đổi và số ô được xử lý sau từng bước.
            cac_dong_audit.append(
                {
                    "nguon": nguon,
                    "buoc": buoc,
                    "so_dong_vao": so_dong_vao,
                    "so_dong_ra": so_dong_ra,
                    "so_dong_loai": so_dong_vao - so_dong_ra,
                    "so_o_xu_ly": 0 if khoa == "ban_ghi_trung" else int(so_loi),
                    "ly_do": ly_do,
                }
            )

        return bang, thong_ke, cac_dong_audit

    def bao_cao_lam_sach(
        self, df: pd.DataFrame
    ) -> tuple[pd.DataFrame, dict[str, int], pd.DataFrame]:
        """Làm sạch, hợp nhất dữ liệu và lập báo cáo làm sạch.

        Tham số:
            df: Bảng dữ liệu thô tổng hợp từ các nguồn.

        Trả về:
            Tuple gồm bảng dữ liệu sạch, từ điển thống kê bốn loại lỗi và DataFrame
            nhật ký làm sạch.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không hợp lệ.
        """
        cac_bang = self.tach_nguon(df)
        cac_bang_sach = {}
        cac_dong_audit = []

        tong_thong_ke = {
            "gia_tri_thieu": 0,
            "ban_ghi_trung": 0,
            "kieu_sai": 0,
            "danh_muc_chuan_hoa": 0,
        }

        # 1. Làm sạch và tổng hợp thống kê của từng nguồn.
        for nguon, bang in cac_bang.items():
            bang_sach, thong_ke, audit_nguon = self._lam_sach_tung_nguon_co_audit(bang, nguon)
            cac_bang_sach[nguon] = bang_sach
            cac_dong_audit.extend(audit_nguon)

            cac_dong_audit.append(
                {
                    "nguon": nguon,
                    "buoc": "tong_hop_lam_sach",
                    "so_dong_vao": len(bang),
                    "so_dong_ra": len(bang_sach),
                    "so_dong_loai": len(bang) - len(bang_sach),
                    "so_o_xu_ly": (
                        thong_ke["gia_tri_thieu"]
                        + thong_ke["kieu_sai"]
                        + thong_ke["danh_muc_chuan_hoa"]
                    ),
                    "ly_do": "Tong hop lam sach tung nguon",
                }
            )

            for khoa in tong_thong_ke:
                tong_thong_ke[khoa] += thong_ke[khoa]

        # 2. Hợp nhất các nguồn giá và ghép dữ liệu tra cứu.
        so_dong_gia = sum(len(cac_bang_sach[nguon]) for nguon in self.bo_ghep.cac_nguon_gia())
        df_sach = self.bo_ghep.ghep_tat_ca(cac_bang_sach)

        # 3. Xác định các dòng không khớp khi ghép dữ liệu tra cứu.
        # Các trường hợp này không được cộng vào thống kê lỗi của dữ liệu thô.
        # Tỷ giá không khớp bao gồm trường hợp vượt quá ngưỡng thời gian cho phép.
        cac_khong_khop = {
            "treasury": df_sach["ngay_ty_gia"].isna(),
            "gpr": ~df_sach["ngay"].isin(cac_bang_sach["gpr"]["ngay"]),
            "oxcgrt": df_sach["stringency"].isna(),
            "vix": ~df_sach["ngay"].isin(cac_bang_sach["vix"]["ngay"]),
        }

        # 4. Ghi nhật ký kết quả ghép của từng nguồn tra cứu.
        for nguon, khong_khop in cac_khong_khop.items():
            so_khong_khop = int(khong_khop.sum())
            cot_gia_tri = self.CAU_TRUC_TRA_CUU[nguon][1]
            so_thieu_tra_cuu = int(df_sach[cot_gia_tri].isna().sum())

            logger.info(
                "%s - ghep: %d/%d dòng giá không khớp khóa ngày (để NaN, không điền 0, "
                "không tính vào gia_tri_thieu gốc); %d dòng thiếu giá trị tra cứu",
                nguon,
                so_khong_khop,
                len(df_sach),
                so_thieu_tra_cuu,
            )

            cac_dong_audit.append(
                {
                    "nguon": nguon,
                    "buoc": "ghep_tra_cuu",
                    "so_dong_vao": so_dong_gia,
                    "so_dong_ra": len(df_sach),
                    "so_dong_loai": 0,
                    "so_o_xu_ly": 0,
                    "ly_do": (
                        f"So dong khong khop: {so_khong_khop}; "
                        f"so dong thieu gia tri tra cuu: {so_thieu_tra_cuu}"
                    ),
                }
            )

        audit = pd.DataFrame(cac_dong_audit)
        return df_sach, tong_thong_ke, audit

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Làm sạch và hợp nhất dữ liệu từ các nguồn.

        Tham số:
            df: Bảng dữ liệu thô tổng hợp từ các nguồn.

        Trả về:
            DataFrame chứa dữ liệu đã làm sạch và hợp nhất.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không hợp lệ.
        """
        df_sach, _, _ = self.bao_cao_lam_sach(df)
        return df_sach

    def thong_ke_lam_sach(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Thống kê bốn loại lỗi đã xử lý và đối chiếu kết quả làm sạch.

        Tham số:
            truoc: Bảng dữ liệu thô trước khi làm sạch.
            sau: Bảng dữ liệu sau khi làm sạch cần đối chiếu.

        Trả về:
            Từ điển gồm bốn khóa gia_tri_thieu, ban_ghi_trung, kieu_sai và
            danh_muc_chuan_hoa với giá trị là số nguyên.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi bảng sau không hợp lệ hoặc không khớp với
                kết quả làm sạch từ bảng trước.
        """
        if not isinstance(sau, pd.DataFrame):
            raise DuLieuKhongHopLeError("Bảng sau phải là DataFrame")

        # Tạo lại kết quả làm sạch từ bảng thô để đối chiếu.
        df_sach, thong_ke, _ = self.bao_cao_lam_sach(truoc)
        khoa = ["ngay", "ma_chuoi", "nguon", "khu_vuc"]

        try:
            bang_1 = df_sach.sort_values(khoa).reset_index(drop=True)
            bang_2 = sau.sort_values(khoa).reset_index(drop=True)

            # So sánh dữ liệu, bỏ qua khác biệt về kiểu dữ liệu và thứ tự cột.
            pd.testing.assert_frame_equal(bang_1, bang_2, check_dtype=False, check_like=True)
        except (AssertionError, KeyError, TypeError, ValueError) as err:
            raise DuLieuKhongHopLeError("Bảng sau không khớp kết quả làm sạch") from err

        return thong_ke


# Hai hàm hỗ trợ gọi trực tiếp mà không cần khởi tạo LamSachDuLieu và GhepDuLieu.
def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Làm sạch và hợp nhất dữ liệu theo cấu hình của đồ án.

    Tham số:
        df: Bảng dữ liệu thô tổng hợp từ các nguồn.

    Trả về:
        DataFrame chứa dữ liệu đã làm sạch và hợp nhất.

    Ngoại lệ:
        DoAnError: Khi không đọc được cấu hình hoặc quá trình làm sạch gặp lỗi.
    """
    goc = Path(__file__).resolve().parents[2]
    cau_hinh = CauHinh.tu_tep(goc / "cau_hinh.yaml")
    bo_ghep = GhepDuLieu(cau_hinh)
    bo_lam_sach = LamSachDuLieu(cau_hinh, bo_ghep)

    return bo_lam_sach.lam_sach(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Thống kê các lỗi đã xử lý trong quá trình làm sạch dữ liệu.

    Tham số:
        truoc: Bảng dữ liệu thô trước khi làm sạch.
        sau: Bảng dữ liệu sau khi làm sạch cần đối chiếu.

    Trả về:
        Từ điển gồm bốn khóa gia_tri_thieu, ban_ghi_trung, kieu_sai và
        danh_muc_chuan_hoa với giá trị là số nguyên.

    Ngoại lệ:
        DoAnError: Khi không đọc được cấu hình hoặc quá trình làm sạch gặp lỗi.
        DuLieuKhongHopLeError: Khi bảng sau không khớp với kết quả làm sạch.
    """
    goc = Path(__file__).resolve().parents[2]
    cau_hinh = CauHinh.tu_tep(goc / "cau_hinh.yaml")
    bo_ghep = GhepDuLieu(cau_hinh)
    bo_lam_sach = LamSachDuLieu(cau_hinh, bo_ghep)

    return bo_lam_sach.thong_ke_lam_sach(truoc, sau)
