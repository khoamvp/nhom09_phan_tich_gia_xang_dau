"""Nạp sáu nguồn dữ liệu cục bộ."""


from __future__ import annotations


from pathlib import Path

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import NguonDuLieu ,DoAnError, DuLieuKhongHopLeError


class NapEIA(NguonDuLieu):
    """Nạp các trang JSON EIA đã lưu cục bộ. Trả bảng thô bảy cột, giữ token gốc để khâu làm sạch
    kiểm đếm lỗi.
    """

    def __init__(self, duong_dan: Path, cau_hinh: CauHinh) -> None:
        """Khởi tạo đối tượng và lưu các phụ thuộc.

        Tham số:
            duong_dan: Đường dẫn tệp hoặc thư mục đầu vào, lấy từ cấu hình hoặc người gọi.
            cau_hinh: Đối tượng CauHinh dùng chung.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi tham số cần kiểm tra không hợp lệ.

        Gợi ý triển khai:
            Lưu tham số thành thuộc tính; không tải mạng, ghi tệp hoặc chạy cả pipeline trong
                hàm khởi tạo.
        """
        super().__init__('eia', duong_dan)
        self.cau_hinh = cau_hinh

    def doc(self) -> pd.DataFrame:
        """Nạp toàn bộ trang JSON EIA đã tải.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            DataFrame raw của EIA.

        Ngoại lệ:
            DoAnError: Khi không tìm thấy hoặc không đọc được trang; ThieuCotError: Khi thiếu
                cột.

        Gợi ý triển khai:
            Tìm các tệp theo pattern trong YAML, gọi _doc_trang(), nối dọc, giữ mã series và
                ngày gốc. Không gọi API khi chạy offline.
        """
        pass

    def _doc_trang(self, duong_dan: Path) -> pd.DataFrame:
        """Đọc một trang JSON EIA.

        Tham số:
            duong_dan: Đường dẫn tệp hoặc thư mục đầu vào, lấy từ cấu hình hoặc người gọi.

        Trả về:
            DataFrame raw của một trang.

        Ngoại lệ:
            DoAnError: Khi cấu trúc JSON không hợp lệ hoặc không đọc được.

        Gợi ý triển khai:
            Lấy response.data, kiểm tra trường theo YAML, chuyển về bảy cột raw; giữ giá trị
                thiếu.
        """
        pass


class NapGiaVietNam(NguonDuLieu):
    """Nạp một CSV giá bán lẻ PVOIL hoặc Petrolimex. Dùng mapping theo nguồn để chuyển bảng ngang
    thành bảng dọc.
    """

    def __init__(self, ten: str, duong_dan: Path, cau_hinh: CauHinh) -> None:
        """Khởi tạo đối tượng và lưu các phụ thuộc.

        Tham số:
            ten: Mã nguồn hoặc tên giai đoạn.
            duong_dan: Đường dẫn tệp hoặc thư mục đầu vào, lấy từ cấu hình hoặc người gọi.
            cau_hinh: Đối tượng CauHinh dùng chung.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi tham số cần kiểm tra không hợp lệ.

        Gợi ý triển khai:
            Lưu tham số thành thuộc tính; không tải mạng, ghi tệp hoặc chạy cả pipeline trong
                hàm khởi tạo.
        """
        super().__init__(ten, duong_dan)
        self.cau_hinh = cau_hinh

    def doc(self) -> pd.DataFrame:
        """Đọc một CSV giá bán lẻ Việt Nam.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            DataFrame raw của PVOIL hoặc Petrolimex.

        Ngoại lệ:
            DoAnError: Khi đọc tệp lỗi; ThieuCotError: Khi thiếu cột.

        Gợi ý triển khai:
            Chọn cột theo mapping của doanh nghiệp, kiểm tra cột, gọi _chuyen_dang_doc(); giữ
                giá thiếu để đếm lỗi.
        """
        pass

    def _chuyen_dang_doc(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuyển bảng giá ngang thành dạng dọc.

        Tham số:
            df: DataFrame đầu vào theo hợp đồng của phương thức.

        Trả về:
            DataFrame raw dạng dọc.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Dùng melt hoặc cách tương đương; một dòng cho mỗi ngày và sản phẩm, giữ nhãn gốc,
                nguồn, vùng và đơn vị.
        """
        pass


class NapTyGia(NguonDuLieu):
    """Nạp CSV Treasury, chọn tỷ giá VND/USD. Chưa nội suy, ghép hoặc quy đổi giá."""

    def __init__(self, duong_dan: Path, cau_hinh: CauHinh) -> None:
        """Khởi tạo đối tượng và lưu các phụ thuộc.

        Tham số:
            duong_dan: Đường dẫn tệp hoặc thư mục đầu vào, lấy từ cấu hình hoặc người gọi.
            cau_hinh: Đối tượng CauHinh dùng chung.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi tham số cần kiểm tra không hợp lệ.

        """
        super().__init__('treasury', duong_dan)
        self.cau_hinh = cau_hinh

    def doc(self) -> pd.DataFrame:
        """Đọc dữ liệu tỷ giá Treasury.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            DataFrame raw tỷ giá.

        Ngoại lệ:
            DoAnError: Khi đọc tệp lỗi; ThieuCotError: Khi thiếu cột.
        """
        
        if not self.duong_dan.is_file():
            raise DoAnError(f"Không tìm thấy file tỷ giá: {self.duong_dan}")

        try:
            df = pd.read_csv(self.duong_dan, dtype=str, keep_default_na=False)
        except Exception as err:
            raise DoAnError(f"Lỗi khi đọc tệp {self.duong_dan}: {err}") from err

        thong_tin = self.cau_hinh["nguon"][self.ten]
        self.kiem_tra_cot(df, thong_tin["cot_bat_buoc"])

        cot_ngay = thong_tin["cot_ngay"]
        cot_tien_te = thong_tin["cot_tien_te"]
        cot_gia = thong_tin["cot_gia"]
        tien_te = thong_tin["tien_te"]

        df_lay_viet_nam= df[df[cot_tien_te].str.strip() == tien_te]

        ket_qua = pd.DataFrame(
            {
                "nguon": self.ten,
                "tep": self.duong_dan.name,
                "ngay": df_lay_viet_nam[cot_ngay],
                "chuoi": "usd_vnd",
                "gia_tri": df_lay_viet_nam[cot_gia],
                "don_vi": thong_tin["don_vi"],
                "khu_vuc": "",
            }
        )

        cot_chuan = self.cau_hinh["schema"]["raw"]
        return ket_qua[cot_chuan].reset_index(drop=True)
        


class NapGPR(NguonDuLieu):
    """Nạp chỉ số GPR theo ngày từ Excel. Chỉ chọn và đưa cột về schema thô."""

    def __init__(self, duong_dan: Path, cau_hinh: CauHinh) -> None:
        """Khởi tạo đối tượng và lưu các phụ thuộc.

        Tham số:
            duong_dan: Đường dẫn tệp hoặc thư mục đầu vào, lấy từ cấu hình hoặc người gọi.
            cau_hinh: Đối tượng CauHinh dùng chung.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi tham số cần kiểm tra không hợp lệ.

        Gợi ý triển khai:
            Lưu tham số thành thuộc tính; không tải mạng, ghi tệp hoặc chạy cả pipeline trong
                hàm khởi tạo.
        """
        super().__init__('gpr', duong_dan)
        self.cau_hinh = cau_hinh

    def doc(self) -> pd.DataFrame:
        """Đọc Excel chứa GPR theo ngày.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            DataFrame raw GPR.

        Ngoại lệ:
            DoAnError: Khi đọc tệp lỗi; ThieuCotError: Khi thiếu cột.

        Gợi ý triển khai:
            Chọn sheet và cột ngày, chỉ số theo cấu hình; giữ token gốc, chưa tổng hợp tháng.
        """
        pass


class NapOxCGRT(NguonDuLieu):
    """Nạp chỉ số nghiêm ngặt chống dịch theo quốc gia và ngày. Giữ mã quốc gia để tổng hợp sau khi
    làm sạch.
    """

    def __init__(self, duong_dan: Path, cau_hinh: CauHinh) -> None:
        """Khởi tạo đối tượng và lưu các phụ thuộc.

        Tham số:
            duong_dan: Đường dẫn tệp hoặc thư mục đầu vào, lấy từ cấu hình hoặc người gọi.
            cau_hinh: Đối tượng CauHinh dùng chung.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi tham số cần kiểm tra không hợp lệ.

        Gợi ý triển khai:
            Lưu tham số thành thuộc tính; không tải mạng, ghi tệp hoặc chạy cả pipeline trong
                hàm khởi tạo.
        """
        super().__init__('oxcgrt', duong_dan)
        self.cau_hinh = cau_hinh

    def doc(self) -> pd.DataFrame:
        """Đọc CSV OxCGRT cấp quốc gia.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            DataFrame raw OxCGRT.

        Ngoại lệ:
            DoAnError: Khi đọc tệp lỗi; ThieuCotError: Khi thiếu cột.

        Gợi ý triển khai:
            Chọn các cột cần thiết, lọc NAT_TOTAL theo YAML, giữ mã quốc gia trong khu_vuc; chưa
                tính trung bình.
        """
        pass


class BoNapDuLieu:
    """Điều phối danh sách bộ nạp qua giao diện doc(). Nối dọc sáu nguồn thành một bảng thô, không
    xử lý nghiệp vụ làm sạch.
    """

    def __init__(self, cac_nguon: list[NguonDuLieu]) -> None:
        """Khởi tạo đối tượng và lưu các phụ thuộc.

        Tham số:
            cac_nguon: Danh sách các đối tượng NguonDuLieu.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi tham số cần kiểm tra không hợp lệ.

        Gợi ý triển khai:
            Lưu tham số thành thuộc tính; không tải mạng, ghi tệp hoặc chạy cả pipeline trong
                hàm khởi tạo.
        """
        self.cac_nguon = cac_nguon

    @classmethod
    def tu_cau_hinh(
        cls, duong_dan: Path, cau_hinh: CauHinh
    ) -> "BoNapDuLieu":
        """Tạo các bộ nạp từ cấu hình.

        Tham số:
            duong_dan: Đường dẫn tệp hoặc thư mục đầu vào, lấy từ cấu hình hoặc người gọi.
            cau_hinh: Đối tượng CauHinh dùng chung.

        Trả về:
            Đối tượng BoNapDuLieu chứa các bộ nạp.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi dữ liệu hoặc cấu hình không đáp ứng hợp đồng của phương
                thức.

        Gợi ý triển khai:
            Ghép đường dẫn gốc với đường dẫn nguồn; tạo sáu đối tượng, gồm hai đối tượng
                NapGiaVietNam.
        """
        pass

    def doc_tat_ca(self) -> pd.DataFrame:
        """Nạp và nối dọc tất cả nguồn.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            DataFrame raw chung.

        Ngoại lệ:
            DoAnError: Khi một nguồn không đọc được hoặc dữ liệu không hợp lệ.

        Gợi ý triển khai:
            Gọi doc() đa hình cho từng bộ nạp; kiểm tra schema bảy cột, ghi số dòng theo nguồn
                và không loại trùng ở đây.
        """
        pass


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nạp tất cả nguồn qua giao diện bắt buộc.

    Tham số:
        duong_dan: Đường dẫn tệp hoặc thư mục đầu vào, lấy từ cấu hình hoặc người gọi.

    Trả về:
        DataFrame raw chung.

    Ngoại lệ:
        DoAnError: Khi đầu vào, cấu hình hoặc thao tác không hợp lệ.

    Gợi ý triển khai:
        Tạo BoNapDuLieu với đường dẫn và cấu hình, gọi doc_tat_ca(); không ghi tệp. Wrapper chỉ
            tạo đối tượng và gọi phương thức, không chứa thuật toán.
    """
    pass
