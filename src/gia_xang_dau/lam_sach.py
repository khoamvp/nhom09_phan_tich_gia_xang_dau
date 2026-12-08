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
        """Khởi tạo đối tượng và lưu các phụ thuộc.

        Tham số:
            cau_hinh: Đối tượng CauHinh dùng chung.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi tham số cần kiểm tra không hợp lệ.

        Gợi ý triển khai:
            Lưu tham số thành thuộc tính; không tải mạng, ghi tệp hoặc chạy cả pipeline trong
                hàm khởi tạo.
        """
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

        Gợi ý triển khai:
            Dùng concat cho EIA, PVOIL và Petrolimex; kiểm tra khóa nghiệp vụ và tổng số dòng;
                giữ nguồn riêng.
        """

        pass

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
        pass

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
