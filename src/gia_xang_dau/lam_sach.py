"""Làm sạch từng nguồn và hợp nhất bảng giá."""


from __future__ import annotations

from pathlib import Path

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import DoAnError, DuLieuKhongHopLeError, ThieuCotError


class GhepDuLieu:
    """Hợp nhất các bảng đã sạch: nối ba nguồn giá, ghép tỷ giá và hai chỉ số bối cảnh, quy đổi,
    phân loại và gắn sự kiện. Không ghi tệp.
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
        if not isinstance(cau_hinh, CauHinh):
            raise DuLieuKhongHopLeError("Đối tượng cấu hình không hợp lệ")
        self.cau_hinh = cau_hinh
        
                   
    def noi_bang_gia(self, cac_bang_gia: list[pd.DataFrame]) -> pd.DataFrame:
        """Nối ba bảng giá đã làm sạch.

        Tham số:
            cac_bang_gia: Danh sách bảng giá đã làm sạch, cùng schema.

        Trả về:
            DataFrame giá chung trước khi ghép bảng tra cứu.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        """
         # Kiểm tra df truyền vào có chứa nguồn đang xét không
        nguon_ky_vong = {"eia","pvoil","petrolimex"}
        cac_bang_hop_le = []
        nguon_da_thay = set()

        for i, bang in enumerate(cac_bang_gia):
            cac_nguon = set(bang["nguon"].dropna().astype(str).unique())
            ten_nguon = next(iter(cac_nguon))
            if ten_nguon not in nguon_ky_vong:
                raise DuLieuKhongHopLeError(f"Nguồn không hợp lệ: {ten_nguon}")
            if ten_nguon in nguon_da_thay:
                raise DuLieuKhongHopLeError(
                    f"Nguồn bị trùng lặp giữa các bảng đầu vào: {ten_nguon}"
                )
            bang_sao = bang.copy()
            nguon_da_thay.add(ten_nguon)
            cac_bang_hop_le.append(bang_sao)
            
        if nguon_da_thay != nguon_ky_vong:
            raise DuLieuKhongHopLeError("Thiếu nguồn giá bắt buộc")
        
        # thực hiện nối 3 bảng gia lại với nhau va doi ten gia tri thanh gia goc
        tong_dong_ky_vong = sum(len(bang) for bang in cac_bang_hop_le)
        df_gia = pd.concat(cac_bang_hop_le, ignore_index=True)
        df_gia.rename(columns={"gia_tri": "gia_goc","chuoi":"ma_chuoi"})

        if len(df_gia) != tong_dong_ky_vong:
            raise DuLieuKhongHopLeError(
                f"Tổng số dòng sau concat ({len(df_gia)}) không khớp tổng đầu vào ({tong_dong_ky_vong})"
            )
        return df_gia
    
    
    def tong_hop_oxcgrt(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tổng hợp Stringency Index theo ngày.

        Tham số:
            df: DataFrame đầu vào theo hợp đồng của phương thức.

        Trả về:
            Bảng ngay, stringency, so_quoc_gia; một dòng mỗi ngày.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        """
        # Kiểm tra df truyền vào có chứa nguồn đang xét không
        if not isinstance(df, pd.DataFrame) or df.empty:
            raise DuLieuKhongHopLeError(f"Bảng bang_gia[{df}] không hợp lệ hoặc đang rỗng")
        
        cac_nguon = set(df["nguon"].dropna().astype(str).unique())
        if cac_nguon != {"oxcgrt"}:
            raise DuLieuKhongHopLeError(f"Dữ liệu đầu vào phải thuộc đúng nguồn 'oxcgrt'"  )
        
        
        # thực hiện tình tủng bình oxcgrt cho các quốc gia trong cùng 1 ngày
        df_ox=df.copy()
        df_hop_le = df_ox.dropna(subset=["gia_tri"])
        if df_hop_le.empty:
            raise DuLieuKhongHopLeError("Dữ liệu OxCGRT không có giá trị Stringency hợp lệ")

        df_ket_qua = df_hop_le.groupby("ngay", as_index=False).agg(
            stringency=("gia_tri", "mean"),
            so_quoc_gia=("gia_tri", "count"),
        )

        return df_ket_qua[["ngay", "stringency", "so_quoc_gia"]]

    def ghep_ty_gia(self, gia: pd.DataFrame, ty_gia: pd.DataFrame) -> pd.DataFrame:
        """Ghép tỷ giá vào toàn bộ bảng giá.

        Tham số:
            gia: Bảng giá cần xử lý hoặc ghép.
            ty_gia: Bảng tỷ giá có khóa ngày hiệu lực duy nhất.

        Trả về:
            Bảng giá có thêm ngay_ty_gia, ty_gia.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        """
        # kiểm tra df truyền vào
        if not isinstance(gia, pd.DataFrame) or gia.empty:
            raise DuLieuKhongHopLeError("Bảng giá không hợp lệ hoặc đang rỗng")

        if not isinstance(ty_gia, pd.DataFrame) or ty_gia.empty:
            raise DuLieuKhongHopLeError("Bảng tỷ giá không hợp lệ hoặc đang rỗng")

        cac_nguon = set(ty_gia["nguon"].dropna().astype(str).unique())
        if cac_nguon != {"treasury"}:
            raise DuLieuKhongHopLeError( f"Dữ liệu tỷ giá phải thuộc đúng nguồn 'treasury'")
            
        #sắp ngày k merge_asof backward
        df_gia = gia.copy().sort_values("ngay", kind="mergesort").reset_index(drop=True)

        df_ty_gia = (ty_gia[["ngay", "gia_tri"]].copy()
            .rename(columns={"ngay": "ngay_ty_gia", "gia_tri": "ty_gia"})
            .sort_values("ngay_ty_gia", kind="mergesort")
            .reset_index(drop=True)
        )

        df_ket_qua = pd.merge_asof(
            df_gia,
            df_ty_gia,
            left_on="ngay",
            right_on="ngay_ty_gia",
            direction="backward",
        )

        return df_ket_qua
        

    def ghep_boi_canh(self, gia: pd.DataFrame, gpr: pd.DataFrame, oxcgrt: pd.DataFrame) -> pd.DataFrame:
        """Ghép GPR và OxCGRT vào cả hai thị trường.

        Tham số:
            gia: Bảng giá cần xử lý hoặc ghép.
            gpr: Bảng GPR theo ngày, khóa ngày duy nhất.
            oxcgrt: Bảng OxCGRT đã tổng hợp theo ngày.

        Trả về:
            Bảng giá có gpr, stringency, so_quoc_gia.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        """
        # kiểm tra df truyền vào
        if not isinstance(gia, pd.DataFrame) or gia.empty:
            raise DuLieuKhongHopLeError("Bảng giá không hợp lệ hoặc đang rỗng")

        if not isinstance(gpr, pd.DataFrame) or gpr.empty:
            raise DuLieuKhongHopLeError("Bảng GPR không hợp lệ hoặc đang rỗng")
        
        if not isinstance(oxcgrt, pd.DataFrame) or oxcgrt.empty:
            raise DuLieuKhongHopLeError("Bảng OxCGRT không hợp lệ hoặc đang rỗng")

        cac_nguon_gpr = set(gpr["nguon"].dropna().astype(str).unique())
        if cac_nguon_gpr != {"gpr"}:
            raise DuLieuKhongHopLeError("Dữ liệu GPR phải thuộc đúng nguồn 'gpr'")

        

        # Tạo bản sao, chọn cột cần thiết 
        df_gia = gia.copy()

        df_gpr = gpr[["ngay", "gia_tri"]].copy().rename(columns={"gia_tri": "gpr"})
        
        df_ox = oxcgrt[["ngay", "stringency", "so_quoc_gia"]].copy()
       
        #  Left merge theo ngày
        df_ket_qua = pd.merge(
            df_gia,
            df_gpr,
            on="ngay",
            how="left",
            validate="many_to_one",
        )
        df_ket_qua = pd.merge(
            df_ket_qua,
            df_ox,
            on="ngay",
            how="left",
            validate="many_to_one",
        )

        if len(df_ket_qua) != len(df_gia):
            raise DuLieuKhongHopLeError(f"Số dòng sau ghép bối cảnh ({len(df_ket_qua)}) không khớp bảng giá ({len(df_gia)})")

        return df_ket_qua
        

    def quy_doi(self, df: pd.DataFrame) -> pd.DataFrame:
        """Quy đổi giá về VND/lít.

        Tham số:
            df: DataFrame đầu vào theo hợp đồng của phương thức

        Trả về:
            DataFrame có gia_vnd_lit; thiếu tỷ giá thì giá quy đổi thiếu
        """
        if not isinstance(df, pd.DataFrame) or df.empty:
            raise DuLieuKhongHopLeError("Bảng giá không hợp lệ hoặc đang rỗng")
        
        df_gia=df.copy()
        thung=self.cau_hinh["quy_doi"]["lit_mot_thung"]
        gallon=self.cau_hinh["quy_doi"]["lit_mot_gallon_my"]
        if thung <= 0 or gallon <= 0:
            raise DuLieuKhongHopLeError("Hệ số quy đổi thể tích phải lớn hơn 0")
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
        
        if not isinstance(df, pd.DataFrame) or df.empty:
            raise DuLieuKhongHopLeError("Bảng giá không hợp lệ hoặc đang rỗng")

        bang_phan_loai = self.cau_hinh["phan_loai"]
        ma_hien_co = set(df["ma_chuoi"].astype(str).unique())
        ma_la = ma_hien_co - set(bang_phan_loai.keys())
        if ma_la:
            raise DuLieuKhongHopLeError(
                f"Phát hiện mã chuỗi lạ chưa khai báo trong cấu hình"
            )

        df_gia = df.copy()
        cac_cot_phan_loai = bang_phan_loai["brent"].keys()
        for ten_cot in cac_cot_phan_loai:
            for ma,thong_tin in bang_phan_loai.items():
                anh_xa = {ma: thong_tin[ten_cot]}
                df_gia[ten_cot] = df_gia["ma_chuoi"].map(anh_xa)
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
        if not isinstance(df, pd.DataFrame) or df.empty:
            raise DuLieuKhongHopLeError("Bảng giá không hợp lệ hoặc đang rỗng")


        cau_hinh_su_kien = self.cau_hinh.get("su_kien")
        df_gia = df.copy()
        ngay=df["ngay"]
        cac_khoang = []
        for ten_su_kien, moc in cau_hinh_su_kien.items():
            bat_dau = pd.to_datetime(moc["bat_dau"], errors="coerce")
            ket_thuc = pd.to_datetime(moc["ket_thuc"], errors="coerce")
            if pd.isna(bat_dau) or pd.isna(ket_thuc) or bat_dau > ket_thuc:
                raise DuLieuKhongHopLeError(f"Khoảng thời gian sự kiện '{ten_su_kien}' không hợp lệ")
            cac_khoang.append((bat_dau, ket_thuc, ten_su_kien))

        cac_khoang.sort(key=lambda x: x[0])
        for i in range(1, len(cac_khoang)):
            if cac_khoang[i][0] <= cac_khoang[i - 1][1]:
                raise DuLieuKhongHopLeError("Các khoảng thời gian sự kiện bị chồng lấn")

        df_gia["su_kien"] = None
        df_gia["nam"] = ngay.dt.year
        df_gia["thang"] = ngay.dt.month

        for bat_dau, ket_thuc, ten_su_kien in cac_khoang:
            thuoc_su_kien = (ngay >= bat_dau) & (ngay<= ket_thuc)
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
        du_nguon = self.cau_hinh["nguon"].keys()
        if not isinstance(cac_bang, dict) or not du_nguon.issubset(cac_bang.keys()):
            raise DuLieuKhongHopLeError("Thiếu nguồn dữ liệu trong cac_bang")

        df_gia = self.noi_bang_gia(
            [cac_bang["eia"], cac_bang["pvoil"], cac_bang["petrolimex"]]
        )
        df_oxcgrt = self.tong_hop_oxcgrt(cac_bang["oxcgrt"])
        
        df_gia = self.ghep_ty_gia(df_gia, cac_bang["treasury"])
        df_gia = self.ghep_boi_canh(df_gia, cac_bang["gpr"], df_oxcgrt)
        df_gia = self.phan_loai(df_gia)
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

        Gợi ý triển khai:
            Lưu tham số thành thuộc tính; không tải mạng, ghi tệp hoặc chạy cả pipeline trong
                hàm khởi tạo.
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

        Gợi ý triển khai:
            Kiểm tra schema raw, bảng rỗng và mã nguồn; sao chép từng bảng để không sửa input.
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

    def chuyen_kieu(self, df: pd.DataFrame, nguon: str) -> tuple[pd.DataFrame, int]:
        """Chuẩn hóa kiểu ngày và số theo nguồn.

        Tham số:
            df: DataFrame đầu vào theo hợp đồng của phương thức.
            nguon: Mã nguồn dùng để chọn quy tắc làm sạch.

        Trả về:
            Tuple gồm bảng đã đổi kiểu và số ô sai kiểu đã xử lý.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Dùng định dạng đã khảo sát; đếm token sai kiểu, không đếm ô thiếu gốc hoặc chuyển
                kiểu hợp lệ là lỗi.
        """
        pass

    def xu_ly_thieu(self, df: pd.DataFrame, nguon: str) -> tuple[pd.DataFrame, int]:
        """Xử lý giá trị thiếu theo trường áp dụng.

        Tham số:
            df: DataFrame đầu vào theo hợp đồng của phương thức.
            nguon: Mã nguồn dùng để chọn quy tắc làm sạch.

        Trả về:
            Tuple gồm bảng sau xử lý và số ô thiếu gốc đã xử lý.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Nhận diện NA gốc trước parse; loại quan sát không hợp lệ khi cần, giữ marker phiên
                EIA đã xác định. Không dropna toàn bảng.
        """
        pass

    def chuan_hoa(self, df: pd.DataFrame, nguon: str) -> tuple[pd.DataFrame, int]:
        """Chuẩn hóa danh mục và đơn vị.

        Tham số:
            df: DataFrame đầu vào theo hợp đồng của phương thức.
            nguon: Mã nguồn dùng để chọn quy tắc làm sạch.

        Trả về:
            Tuple gồm bảng chuẩn hóa và số ô danh mục đã xử lý.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Dùng mapping YAML cho nhãn sản phẩm, đơn vị, vùng; đếm nhãn cần sửa thực sự và kiểm
                tra mã không nhận diện.
        """
        pass

    def bo_trung(self, df: pd.DataFrame, nguon: str) -> tuple[pd.DataFrame, int]:
        """Xử lý bản ghi trùng theo khóa của từng nguồn.

        Tham số: so_ngay_do_cu = self.cau_hinh["..."]["..."]  # <-- Thay bằng đúng tên khóa trong YAML của bạn
        if not isinstance(so_ngay_do_cu, (int, float)) or so_ngay_do_cu <= 0:
            raise DuLieuKhongHopLeError("Ngưỡng độ cũ tỷ giá trong cấu hình phải lớn hơn 0")

        # 4. Tạo bản sao, đổi tên cột tỷ giá và sắp tăng dần theo ngày
        df_gia_sap = gia.copy().sort_values("ngay", kind="mergesort").reset_index(drop=True)

        df_ty_gia_sap = df_ty_gia_goc[["ngay", "gia_tri"]].copy()
        df_ty_gia_sap = df_ty_gia_sap.rename(
            columns={"ngay": "ngay_ty_gia", "gia_tri": "ty_gia"}
        )
        df_ty_gia_sap = df_ty_gia_sap.sort_values("ngay_ty_gia").reset_index(drop=True)

        # 5. Ghép lùi (backward) tìm tỷ giá hiệu lực gần nhất không vượt quá ngưỡng độ cũ
        df_ket_qua = pd.merge_asof(
            df_gia_sap,
            df_ty_gia_sap,
            left_on="ngay",
            right_on="ngay_ty_gia",
            direction="backward",
            tolerance=pd.Timedelta(days=so_ngay_do_cu),
        )

        if len(df_ket_qua) != len(df_gia_sap):
            raise DuLieuKhongHopLeError(
                f"Số dòng sau ghép tỷ giá ({len(df_ket_qua)}) không khớp bảng giá ({len(df_gia_sap)})"
            )

        return df_ket_qua

            df: DataFrame đầu vào theo hợp đồng của phương thức.
            nguon: Mã nguồn dùng để chọn quy tắc làm sạch.

        Trả về:
            Tuple gồm bảng sau bỏ trùng và số dòng trùng đã xử lý.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Bỏ bản sao giống nhau; kiểm tra khóa có giá mâu thuẫn, không tự lấy trung bình; ghi
                số dòng loại.
        """
        pass

    def lam_sach_tung_nguon(self, df: pd.DataFrame, nguon: str) -> tuple[pd.DataFrame, dict[str, int]]:
        """Điều phối làm sạch một nguồn.

        Tham số:
            df: DataFrame đầu vào theo hợp đồng của phương thức.
            nguon: Mã nguồn dùng để chọn quy tắc làm sạch.

        Trả về:
            Tuple gồm bảng sạch nguồn và dictionary bốn số thống kê.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Nhận diện thiếu gốc, đổi kiểu, chuẩn hóa, bỏ trùng và xử lý dòng lỗi theo quy tắc
                README; tránh đếm hai lần.
        """
        bang, thong_ke, _ = self._lam_sach_tung_nguon_co_audit(df, nguon)
        return bang, thong_ke

    def _lam_sach_tung_nguon_co_audit(self, df: pd.DataFrame, nguon: str) -> tuple[pd.DataFrame, dict[str, int], list[dict[str, object]]]:
        """Dùng chung bốn thao tác làm sạch và ghi audit ngay sau từng bước."""
        bang = df.copy()
        thong_ke = {
            "gia_tri_thieu": 0,
            "ban_ghi_trung": 0,
            "kieu_sai": 0,
            "danh_muc_chuan_hoa": 0
        }
        cac_dong_audit = []

        cac_buoc = [
            ("xu_ly_thieu", "gia_tri_thieu", self.xu_ly_thieu, "Xu ly gia tri thieu goc"),
            ("chuyen_kieu", "kieu_sai", self.chuyen_kieu, "Xu ly o sai kieu"),
            ("chuan_hoa", "danh_muc_chuan_hoa", self.chuan_hoa, "Chuan hoa danh muc va don vi"),
            ("bo_trung", "ban_ghi_trung", self.bo_trung, "Loai ban ghi trung")
        ]

        for buoc, khoa, thao_tac, ly_do in cac_buoc:
            so_dong_vao = len(bang)
            bang, so_loi = thao_tac(bang, nguon)
            thong_ke[khoa] = int(so_loi)
            so_dong_ra = len(bang)

            cac_dong_audit.append({
                "nguon": nguon,
                "buoc": buoc,
                "so_dong_vao": so_dong_vao,
                "so_dong_ra": so_dong_ra,
                "so_dong_loai": so_dong_vao - so_dong_ra,
                "so_o_xu_ly": 0 if khoa == "ban_ghi_trung" else int(so_loi),
                "ly_do": ly_do
            })

        return bang, thong_ke, cac_dong_audit

    def _chay_co_thong_ke(self, df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int], pd.DataFrame]:
        """Chạy quy trình làm sạch kèm thống kê chi tiết.

        Tham số:
            df: DataFrame đầu vào theo hợp đồng của phương thức.

        Trả về:
            Tuple: bảng sạch, dict bốn khóa, DataFrame nhật ký làm sạch.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Tách sáu nguồn, clean từng nguồn, cộng số lỗi, gọi bộ ghép; lưu số dòng trước/sau và
                lý do cho từng bước.
        """
        cac_bang = self.tach_nguon(df)
        cac_bang_sach = {}
        cac_dong_audit = []

        tong_thong_ke = {
            "gia_tri_thieu": 0,
            "ban_ghi_trung": 0,
            "kieu_sai": 0,
            "danh_muc_chuan_hoa": 0
        }

        for nguon, bang in cac_bang.items():
            bang_sach, thong_ke, audit_nguon = self._lam_sach_tung_nguon_co_audit(bang, nguon)
            cac_bang_sach[nguon] = bang_sach
            cac_dong_audit.extend(audit_nguon)

            cac_dong_audit.append({
                "nguon": nguon,
                "buoc": "tong_hop_lam_sach",
                "so_dong_vao": len(bang),
                "so_dong_ra": len(bang_sach),
                "so_dong_loai": len(bang) - len(bang_sach),
                "so_o_xu_ly": thong_ke["gia_tri_thieu"] + thong_ke["kieu_sai"] + thong_ke["danh_muc_chuan_hoa"],
                "ly_do": "Tong hop lam sach tung nguon"
            })

            for khoa in tong_thong_ke:
                tong_thong_ke[khoa] += thong_ke[khoa]

        # Chỉ ba nguồn giá được nối thành bảng giá chung.
        so_dong_gia = sum(len(cac_bang_sach[nguon]) for nguon in ("eia", "pvoil", "petrolimex"))
        df_sach = self.bo_ghep.ghep_tat_ca(cac_bang_sach)
        if len(df_sach) != so_dong_gia:
            raise DuLieuKhongHopLeError("So dong bang gia thay doi sau khi ghep")

        # Audit tra cứu từ kết quả ghép; không cộng vào bốn số lỗi raw.
        # Không khớp mốc tỷ giá gồm cả trường hợp không có mốc trong ngưỡng cho phép.
        cac_khong_khop = {
            "treasury": df_sach["ngay_ty_gia"].isna(),
            "gpr": ~df_sach["ngay"].isin(cac_bang_sach["gpr"]["ngay"]),
            "oxcgrt": ~df_sach["ngay"].isin(cac_bang_sach["oxcgrt"].loc[cac_bang_sach["oxcgrt"]["stringency"].notna(), "ngay"])
        }
        cac_cot_tra_cuu = {"treasury": "ty_gia", "gpr": "gpr", "oxcgrt": "stringency"}
        for nguon, khong_khop in cac_khong_khop.items():
            so_khong_khop = int(khong_khop.sum())
            so_thieu_tra_cuu = int(df_sach[cac_cot_tra_cuu[nguon]].isna().sum())
            cac_dong_audit.append({
                "nguon": nguon,
                "buoc": "ghep_tra_cuu",
                "so_dong_vao": so_dong_gia,
                "so_dong_ra": len(df_sach),
                "so_dong_loai": 0,
                "so_o_xu_ly": 0,
                "ly_do": f"So dong khong khop: {so_khong_khop}; so dong thieu gia tri tra cuu: {so_thieu_tra_cuu}"
            })

        audit = pd.DataFrame(cac_dong_audit)
        return df_sach, tong_thong_ke, audit

    def bao_cao_lam_sach(self, df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int], pd.DataFrame]:
        """Cung cấp dữ liệu sạch và thống kê cho CLI.

        Tham số:
            df: DataFrame đầu vào theo hợp đồng của phương thức.

        Trả về:
            Tuple: bảng sạch, dict bốn khóa và bảng nhật ký.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Dùng chung _chay_co_thong_ke(), để CLI tự ghi tệp. Không gọi phương thức private từ
                ngoài lớp.
        """
        # bao_cao_lam_sach là phương thức public, nhưng _chay_co_thong_ke là private.
        # việc này cung cấp giao diện công khai cho bên ngoài sử dụng ở file chay.py thay vì truy cập vào  logic nội bộ
        return self._chay_co_thong_ke(df)

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Trả bảng sạch chung từ bảng thô.

        Tham số:
            df: DataFrame đầu vào theo hợp đồng của phương thức.

        Trả về:
            DataFrame sạch chung.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Dùng cùng quy trình làm sạch có thống kê; trả bảng sạch duy nhất, không sửa input
                hay ghi tệp.
        """
        # Mục đích chỉ cung câp giao diện public, nhưng trong chay.py chỉ cần dùng bao_cao_lam_sach để lấy thống kê
        df_sach, _, _ = self._chay_co_thong_ke(df)
        return df_sach

    def thong_ke_lam_sach(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Đếm bốn loại khuyết tật đã xử lý.

        Tham số:
            truoc: Bảng thô trước khi làm sạch.
            sau: Bảng sau khi làm sạch để đối chiếu.

        Trả về:
            Dict đúng bốn khóa gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa; giá
                trị int.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Tái sử dụng quy tắc từ bảng trước và đối chiếu bảng sau; không chỉ trừ số dòng,
                không phụ thuộc trạng thái lần chạy trước.
        """
        # Hàm này giúp kiểm tra xem bảng sau có thực sự được tạo ra từ bảng truoc theo đúng quy tắc làm sạch.
        if not isinstance(sau, pd.DataFrame):
            raise DuLieuKhongHopLeError("Bảng sau phải là DataFrame")

        df_sach, thong_ke, _ = self._chay_co_thong_ke(truoc)
        khoa = ["ngay", "ma_chuoi", "nguon", "khu_vuc"]

        try:
            bang_1 = df_sach.sort_values(khoa).reset_index(drop=True)
            bang_2 = sau.sort_values(khoa).reset_index(drop=True)
            #check_dtype False: không kiểm tra kiểu dữ liệu, chỉ kiểm tra giá trị
            #check_like True: không quan tâm đến thứ tự cột, chỉ quan tâm đến giá trị trong các cột
            pd.testing.assert_frame_equal(bang_1, bang_2, check_dtype=False, check_like=True)
        except (AssertionError, KeyError, TypeError, ValueError) as err:
            raise DuLieuKhongHopLeError("Bảng sau không khớp kết quả làm sạch") from err

        return thong_ke

# 2 Hàm ngoài hổ trợ người dùng gọi trực tiếp, không cần khai báo LamSachDuLieu hay GhepDuLieu.
def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Làm sạch qua giao diện bắt buộc.

    Tham số:
        df: DataFrame đầu vào theo hợp đồng của phương thức.

    Trả về:
        DataFrame sạch.

    Ngoại lệ:
        DoAnError: Khi đầu vào, cấu hình hoặc thao tác không hợp lệ.

    Gợi ý triển khai:
        Tạo LamSachDuLieu và GhepDuLieu, gọi lam_sach(); không sửa input. Wrapper chỉ tạo đối
            tượng và gọi phương thức, không chứa thuật toán.
    """
    goc = Path(__file__).resolve().parents[2]
    cau_hinh = CauHinh.tu_tep(goc / "cau_hinh.yaml")
    bo_ghep = GhepDuLieu(cau_hinh)
    bo_lam_sach = LamSachDuLieu(cau_hinh, bo_ghep)
    return bo_lam_sach.lam_sach(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Thống kê lỗi qua giao diện bắt buộc.

    Tham số:
        truoc: Bảng thô trước khi làm sạch.
        sau: Bảng sau khi làm sạch để đối chiếu.

    Trả về:
        Dict đúng bốn khóa số nguyên.

    Ngoại lệ:
        DoAnError: Khi đầu vào, cấu hình hoặc thao tác không hợp lệ.

    Gợi ý triển khai:
        Tạo bộ làm sạch, gọi thong_ke_lam_sach(truoc, sau); không dựa vào biến toàn cục. Wrapper
            chỉ tạo đối tượng và gọi phương thức, không chứa thuật toán.
    """
    goc = Path(__file__).resolve().parents[2]
    cau_hinh = CauHinh.tu_tep(goc / "cau_hinh.yaml")
    bo_ghep = GhepDuLieu(cau_hinh)
    bo_lam_sach = LamSachDuLieu(cau_hinh, bo_ghep)
    return bo_lam_sach.thong_ke_lam_sach(truoc, sau)
