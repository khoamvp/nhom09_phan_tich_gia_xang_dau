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
        
        
    def kiem_tra_bang(self, df, nguon_cho_phep=None, cot_bat_buoc=None, ten_bang=""):
        """Kiểm tra bảng dữ liệu: không rỗng, đủ cột và thuộc đúng 1 nguồn hợp lệ.

        Tham số:
            df: DataFrame cần kiểm tra.
            nguon_cho_phep: Tập tên nguồn được phép  cả 6 nguồn của dự án
            cot_bat_buoc: Danh sách cột bắt buộc  lấy schema.raw từ cấu hình
            ten_bang: Tên định danh của bảng để báo lỗi cho rõ

        Trả về:
            Cặp (ten_nguon, bang_sao) đã sắp xếp đúng thứ tự cột.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi bảng rỗng, thiếu cột hoặc sai nguồn.
        """
        
        if not isinstance(df, pd.DataFrame) or df.empty:
            raise DuLieuKhongHopLeError(f"Bảng '{ten_bang}' không phải DataFrame hoặc đang rỗng")
        
        if cot_bat_buoc is None:
            cot_bat_buoc = self.cau_hinh["schema"]["raw"]

        if nguon_cho_phep is None:
            nguon_cho_phep = set(self.cau_hinh["nguon"].keys())

        cot_thieu = []
        for cot in cot_bat_buoc:
            if cot not in df.columns:
                cot_thieu.append(cot)
        if cot_thieu:
            raise DuLieuKhongHopLeError(f"Bảng '{ten_bang}' thiếu cột bắt buộc: {cot_thieu}")

        bang_sao = df[cot_bat_buoc].copy()

        cac_nguon = set(bang_sao["nguon"].dropna().astype(str).unique())
        if len(cac_nguon) != 1:
            raise DuLieuKhongHopLeError(
                f"Bảng '{ten_bang}' phải thuộc đúng 1 nguồn riêng biệt"
            )

        ten_nguon = next(iter(cac_nguon))
        if ten_nguon not in nguon_cho_phep:
            raise DuLieuKhongHopLeError(
                f"Nguồn '{ten_nguon}' của bảng '{ten_bang}' không nằm trong {nguon_cho_phep}"
            )

        return ten_nguon, bang_sao
            
            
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
        nguon_ky_vong = {"eia", "pvoil", "petrolimex"}
        cac_bang_hop_le = []
        nguon_da_thay = set()

        for i, bang in enumerate(cac_bang_gia):
            ten_nguon, bang_sao = self.kiem_tra_bang(
                bang,
                nguon_cho_phep=nguon_ky_vong,
                ten_bang=f"bang_gia[{i}]",
            )
            if ten_nguon in nguon_da_thay:
                raise DuLieuKhongHopLeError(
                    f"Nguồn bị trùng lặp giữa các bảng đầu vào: {ten_nguon}"
                )

            nguon_da_thay.add(ten_nguon)
            cac_bang_hop_le.append(bang_sao)

        if nguon_da_thay != nguon_ky_vong:
            raise DuLieuKhongHopLeError(
                f"Thiếu nguồn giá bắt buộc"
            )

        tong_dong_ky_vong = sum(len(bang) for bang in cac_bang_hop_le)
        df_gia = pd.concat(cac_bang_hop_le, ignore_index=True)

        if len(df_gia) != tong_dong_ky_vong:
            raise DuLieuKhongHopLeError(
                f"Tổng số dòng sau concat ({len(df_gia)}) không khớp tổng đầu vào ({tong_dong_ky_vong})"
            )

        khoa_nghiep_vu = ["ngay", "chuoi", "nguon", "khu_vuc"]
        if df_gia[khoa_nghiep_vu].isna().any().any():
            raise DuLieuKhongHopLeError(
                "Khóa nghiệp vụ (ngay, chuoi, nguon, khu_vuc) chứa giá trị rỗng"
            )

        if df_gia.duplicated(subset=khoa_nghiep_vu).any():
            raise DuLieuKhongHopLeError(
                "Phát hiện bản ghi trùng khóa nghiệp vụ (ngay, chuoi, nguon, khu_vuc) sau khi nối bảng giá"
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
        ten_nguon, df_ox = self.kiem_tra_bang(df, nguon_cho_phep={"oxcgrt"}, ten_bang="oxcgrt")
        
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
        pass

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

        Gợi ý triển khai:
            Left merge theo ngày với validate many_to_one; kiểm tra khóa bên phải, số dòng và số
                không khớp. Giữ NaN hợp lệ.
        """
        pass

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

        Tham số:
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
