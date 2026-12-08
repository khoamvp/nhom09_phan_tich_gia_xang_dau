"""Làm sạch từng nguồn và hợp nhất bảng giá."""


from __future__ import annotations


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
        nguon_ky_vong = set(self.cau_hinh["schema"]["nguon_gia"])
        cac_bang_hop_le = []
        nguon_da_thay = set()

        for i, bang in enumerate(cac_bang_gia):
            if not isinstance(bang, pd.DataFrame) or bang.empty:
                raise DuLieuKhongHopLeError(f"Bảng bang_gia[{i}] không hợp lệ hoặc đang rỗng")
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
        
        # thực hiện nối 3 bảng gia lại với nhau
        tong_dong_ky_vong = sum(len(bang) for bang in cac_bang_hop_le)
        df_gia = pd.concat(cac_bang_hop_le, ignore_index=True)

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

        Gợi ý triển khai:
            Kiểm tra khóa ngày–quốc gia; tính trung bình các nước có dữ liệu hợp lệ và số quốc
                gia. Không điền 0 ngoài độ phủ.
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

        Gợi ý triển khai:
            Sắp ngày, dùng merge_asof backward theo mốc hiệu lực; ngưỡng độ cũ lấy YAML. Giữ
                ngày tỷ giá và số dòng giá.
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

        df_ty_gia = (
            ty_gia[["ngay", "gia_tri"]]
            .copy()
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
        

    def ghep_boi_canh(
        self, gia: pd.DataFrame, gpr: pd.DataFrame, oxcgrt: pd.DataFrame
    ) -> pd.DataFrame:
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
            raise DuLieuKhongHopLeError(
                f"Số dòng sau ghép bối cảnh ({len(df_ket_qua)}) không khớp bảng giá ({len(df_gia)})"
            )

        return df_ket_qua
        

    def quy_doi(self, df: pd.DataFrame) -> pd.DataFrame:
        """Quy đổi giá về VND/lít.

        Tham số:
            df: DataFrame đầu vào theo hợp đồng của phương thức.

        Trả về:
            DataFrame có gia_vnd_lit; thiếu tỷ giá thì giá quy đổi thiếu.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Đọc hệ số thùng/gallon từ YAML, nhân tỷ giá cho giá USD; giá VN giữ nguyên. Không
                ghi đè giá gốc.
        """
        pass

    def phan_loai(self, df: pd.DataFrame) -> pd.DataFrame:
        """Phân loại từng chuỗi giá.

        Tham số:
            df: DataFrame đầu vào theo hợp đồng của phương thức.

        Trả về:
            Bảng giá có các cột phân loại.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Dùng mapping YAML để gắn loại sản phẩm, nhóm nhiên liệu, thị trường và đơn vị; báo
                mã lạ.
        """
        pass

    def gan_su_kien(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gắn sự kiện, năm và tháng theo ngày.

        Tham số:
            df: DataFrame đầu vào theo hợp đồng của phương thức.

        Trả về:
            Bảng giá có su_kien, nam, thang.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Đọc cửa sổ sự kiện từ YAML; phân biệt đối chứng và dữ liệu đệm ngoài phạm vi.
        """
        pass

    def ghep_tat_ca(self, cac_bang: dict[str, pd.DataFrame]) -> pd.DataFrame:
        """Điều phối việc hợp nhất sáu nguồn đã sạch.

        Tham số:
            cac_bang: Dictionary sáu bảng theo mã nguồn.

        Trả về:
            DataFrame sạch chung; không ghi CSV.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Nối bảng giá, tổng hợp OxCGRT, ghép ba bảng tra cứu, quy đổi, phân loại, gắn sự kiện
                và kiểm tra schema cuối.
        """
        pass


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


        

    def chuyen_kieu(
        self, df: pd.DataFrame, nguon: str
    ) -> tuple[pd.DataFrame, int]:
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

    def xu_ly_thieu(
        self, df: pd.DataFrame, nguon: str
    ) -> tuple[pd.DataFrame, int]:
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

    def chuan_hoa(
        self, df: pd.DataFrame, nguon: str
    ) -> tuple[pd.DataFrame, int]:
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

    def bo_trung(
        self, df: pd.DataFrame, nguon: str
    ) -> tuple[pd.DataFrame, int]:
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
        bang = df.copy()

        bang, so_thieu = self.xu_ly_thieu(bang, nguon)
        bang, so_sai_kieu = self.chuyen_kieu(bang, nguon)
        bang, so_chuan_hoa = self.chuan_hoa(bang, nguon)
        bang, so_trung = self.bo_trung(bang, nguon)

        thong_ke = {
            "gia_tri_thieu": so_thieu,
            "ban_ghi_trung": so_trung,
            "kieu_sai": so_sai_kieu,
            "danh_muc_chuan_hoa": so_chuan_hoa
        }

        return bang, thong_ke

    def _chay_co_thong_ke(
        self, df: pd.DataFrame
    ) -> tuple[pd.DataFrame, dict[str, int], pd.DataFrame]:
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
        pass

    def bao_cao_lam_sach(
        self, df: pd.DataFrame
    ) -> tuple[pd.DataFrame, dict[str, int], pd.DataFrame]:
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
        pass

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
        pass

    def thong_ke_lam_sach(
        self, truoc: pd.DataFrame, sau: pd.DataFrame
    ) -> dict[str, int]:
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
        pass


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
    pass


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
    pass
