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
        """Lấy các dòng giá bán lẻ Việt Nam, giữ hai nguồn riêng.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            DataFrame chứa các dòng thuộc thị trường viet_nam.

        Ngoại lệ:
            Không có ngoại lệ riêng.
        """
        loc = self.df["thi_truong"] == "viet_nam"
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

    def thong_ke_mo_ta(self, theo: list[str]) -> pd.DataFrame:
        """Tổng hợp thống kê mô tả theo cột nhóm.

        Tham số:
            theo: Danh sách tên cột dùng để nhóm.

        Trả về:
            DataFrame một dòng mỗi nhóm.

        Ngoại lệ:
            ThieuCotError: Khi cột nhóm không tồn tại.

        Gợi ý triển khai:
            Kiểm tra cột theo, lọc phạm vi; tính count, mean, median, min, max, std trên giá
                đúng đơn vị.
        """
        pass

    def tinh_loi_suat_log(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tính lợi suất log của Brent theo phiên.

        Tham số:
            df: DataFrame đầu vào theo hợp đồng của phương thức.

        Trả về:
            DataFrame có cột log_return.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Sắp xếp theo ngày; dùng log(Pt/Pt-1) trên giá USD gốc dương, không nối qua marker
                phiên lỗi; tính trước khi chia nhóm sự kiện.
        """
        pass

    def tinh_do_bien_dong(self, loi_suat: pd.Series) -> float:
        """Tính độ biến động quy năm từ lợi suất.

        Tham số:
            loi_suat: Series lợi suất log hợp lệ.

        Trả về:
            Số thực phần trăm; NaN nếu không đủ lợi suất hợp lệ.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Dùng std(ddof=1) × sqrt(số phiên/năm) × 100; ngưỡng số mẫu theo mục đích do phương
                thức gọi kiểm tra.
        """
        pass

    def bien_dong_theo_su_kien(self) -> pd.DataFrame:
        """Trả lời Q1: độ biến động Brent theo sự kiện.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Bảng volatility, số lợi suất và tỷ số theo sự kiện.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Tính lợi suất toàn chuỗi, lọc phạm vi, nhóm sự kiện và đối chứng; so tỷ số với đối
                chứng nếu mẫu số hợp lệ.
        """
        pass

    def do_bien_dong_theo_thang(self) -> pd.DataFrame:
        """Tổng hợp độ biến động Brent theo tháng.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Bảng tháng, độ biến động, số lợi suất và chỉ số bối cảnh.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Dùng lợi suất đã tính, nhóm tháng; áp ngưỡng số lợi suất và tính GPR/Stringency
                trung bình trên ngày có Brent.
        """
        pass

    def tuong_quan_boi_canh(self) -> pd.DataFrame:
        """Trả lời Q2 và Q3 bằng hệ số Pearson.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Bảng hệ số tương quan, số cặp tháng và chỉ số.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Dùng bảng tháng; ghép cặp hợp lệ riêng cho GPR và OxCGRT, kiểm tra ngưỡng mẫu và
                chuỗi hằng; không suy ra nhân quả.
        """
        pass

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

    def tinh_cuc_tri(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tìm mức tăng và giảm lớn nhất theo từng sự kiện.

        Tham số:
            df: DataFrame đầu vào theo hợp đồng của phương thức.

        Trả về:
            Bảng cực trị theo sự kiện, chuỗi và hướng biến động.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Chọn giá hợp lệ trước sự kiện theo ngưỡng độ cũ, tính phần trăm, lấy cực trị cùng
                hướng và ghi ngày mốc, ngày cực trị.
        """
        pass

    def tinh_ty_so_bien_dong(self) -> pd.DataFrame:
        """Trả lời Q4: tỷ số tăng/giảm VN so với Mỹ.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Bảng cực trị Mỹ/VN, mốc, tỷ số và số quan sát.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Chọn nguồn VN chính, tính rolling và cực trị; ghép theo sự kiện, nhóm nhiên liệu,
                hướng; mẫu số 0 hoặc thiếu thì không tính.
        """
        pass

    def gia_trung_binh_thang(self) -> pd.DataFrame:
        """Tính giá thành phẩm trung bình từng tháng.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Bảng giá trung bình theo tháng và chuỗi.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Chọn nguồn VN chính; nhóm theo tháng và chuỗi, dùng VND/lít; giữ đủ lịch tháng.
        """
        pass

    def thay_doi_gia_theo_thang(self) -> pd.DataFrame:
        """Tính phần trăm thay đổi giá giữa hai tháng liền nhau.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Bảng phần trăm thay đổi theo tháng.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Sắp xếp và reindex lịch tháng đầy đủ; pct_change(fill_method=None); bỏ tháng biên
                không trọn theo quy tắc README.
        """
        pass

    def tuong_quan_gia(self) -> pd.DataFrame:
        """Trả lời Q5: tương quan thay đổi giá Mỹ–VN.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            Bảng tương quan, số cặp tháng và dữ liệu cần cho heatmap.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Tính Pearson trên cặp tháng hợp lệ cho từng nhóm xăng/diesel, kiểm tra số mẫu và
                chuỗi hằng.
        """
        pass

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
        """
        pass


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tổng hợp qua giao diện bắt buộc.

    Tham số:
        df: DataFrame đầu vào theo hợp đồng của phương thức.
        theo: Danh sách tên cột dùng để nhóm.

    Trả về:
        DataFrame thống kê.

    Ngoại lệ:
        DoAnError: Khi đầu vào, cấu hình hoặc thao tác không hợp lệ.

    Gợi ý triển khai:
        Tạo BangGia và PhanTichGia, gọi thong_ke_mo_ta(theo). Wrapper chỉ tạo đối tượng và gọi
            phương thức, không chứa thuật toán.
    """
    pass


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
    pass
