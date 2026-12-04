"""Nạp sáu nguồn dữ liệu cục bộ."""


from __future__ import annotations


from pathlib import Path

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import DoAnError, DuLieuKhongHopLeError, NguonDuLieu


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
        if not isinstance(ten, str) or not ten.strip():
            raise DuLieuKhongHopLeError("Mã nguồn giá Việt Nam không được để trống")
        if not isinstance(cau_hinh, CauHinh):
            raise DuLieuKhongHopLeError("Đối tượng cấu hình không hợp lệ")
        cac_nguon = cau_hinh["nguon"]
        if not isinstance(cac_nguon, dict) or ten not in cac_nguon:
            raise DuLieuKhongHopLeError(f"Nguồn {ten!r} không tồn tại trong cấu hình")
        super().__init__(ten, duong_dan)
        self.cau_hinh = cau_hinh

    def _lay_cau_hinh_nguon(self) -> dict[str, object]:
        """Đọc và xác thực cấu hình riêng của doanh nghiệp Việt Nam."""
        cac_nguon = self.cau_hinh["nguon"]
        if not isinstance(cac_nguon, dict) or self.ten not in cac_nguon:
            raise DuLieuKhongHopLeError(f"Thiếu cấu hình cho nguồn {self.ten!r}")
        cfg_nguon = cac_nguon[self.ten]
        if not isinstance(cfg_nguon, dict):
            raise DuLieuKhongHopLeError(f"Cấu hình nguồn {self.ten!r} phải là dictionary")
        khoa_can_co = ("cot_ngay", "mapping_chuoi", "cot_bat_buoc", "don_vi", "khu_vuc")
        for khoa in khoa_can_co:
            if khoa not in cfg_nguon:
                raise DuLieuKhongHopLeError(f"{self.ten}: thiếu khóa cấu hình {khoa!r}")
        if not isinstance(cfg_nguon["mapping_chuoi"], dict) or not cfg_nguon["mapping_chuoi"]:
            raise DuLieuKhongHopLeError(f"{self.ten}: mapping_chuoi không hợp lệ")
        if not isinstance(cfg_nguon["cot_bat_buoc"], list) or not cfg_nguon["cot_bat_buoc"]:
            raise DuLieuKhongHopLeError(f"{self.ten}: cot_bat_buoc không hợp lệ")
        return cfg_nguon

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
        cfg_nguon = self._lay_cau_hinh_nguon()
        if not self.duong_dan.exists() or not self.duong_dan.is_file():
            raise DoAnError(f"{self.ten}: không tìm thấy tệp dữ liệu {self.duong_dan}")

        try:
            df_tho = pd.read_csv(
                self.duong_dan,
                dtype=str,
                keep_default_na=False,
                encoding="utf-8",
            )
        except pd.errors.EmptyDataError as loi:
            raise DuLieuKhongHopLeError(
                f"{self.ten}: tệp {self.duong_dan} rỗng hoặc thiếu dòng tiêu đề"
            ) from loi
        except (OSError, UnicodeDecodeError, pd.errors.ParserError) as loi:
            raise DoAnError(
                f"{self.ten}: không đọc được tệp CSV {self.duong_dan}: {loi}"
            ) from loi

        cot_ngay = str(cfg_nguon["cot_ngay"])
        mapping_chuoi = dict(cfg_nguon["mapping_chuoi"])  # type: ignore[arg-type]
        cac_cot_gia = [str(cot) for cot in mapping_chuoi.keys()]
        ds_bat_buoc = cfg_nguon["cot_bat_buoc"]
        cot_bat_buoc = [str(cot) for cot in ds_bat_buoc]  # type: ignore[union-attr]

        cot_can_kiem = list(dict.fromkeys([*cot_bat_buoc, cot_ngay, *cac_cot_gia]))
        self.kiem_tra_cot(df_tho, cot_can_kiem)

        if df_tho.empty:
            raise DuLieuKhongHopLeError(
                f"{self.ten}: tệp {self.duong_dan} không có dòng dữ liệu nào"
            )

        df_chon = df_tho[[cot_ngay, *cac_cot_gia]].copy()
        return self._chuyen_dang_doc(df_chon)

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
        if not isinstance(df, pd.DataFrame) or df.empty:
            raise DuLieuKhongHopLeError(
                f"{self.ten}: bảng đầu vào để chuyển dạng dọc không hợp lệ hoặc rỗng"
            )

        cfg_nguon = self._lay_cau_hinh_nguon()
        cot_ngay = str(cfg_nguon["cot_ngay"])
        mapping_chuoi = dict(cfg_nguon["mapping_chuoi"])  # type: ignore[arg-type]
        cac_cot_gia = [str(cot) for cot in mapping_chuoi.keys()]

        cot_thieu = [cot for cot in [cot_ngay, *cac_cot_gia] if cot not in df.columns]
        if cot_thieu:
            raise DuLieuKhongHopLeError(
                f"{self.ten}: bảng chuyển dạng dọc thiếu cột {cot_thieu}"
            )

        schema_cfg = self.cau_hinh["schema"]
        if not isinstance(schema_cfg, dict) or not isinstance(schema_cfg.get("raw"), list):
            raise DuLieuKhongHopLeError("Cấu hình schema.raw không hợp lệ")
        cot_raw = [str(cot) for cot in schema_cfg["raw"]]

        bang_doc = df.melt(
            id_vars=[cot_ngay],
            value_vars=cac_cot_gia,
            var_name="chuoi",
            value_name="gia_tri",
        )
        bang_doc = bang_doc.rename(columns={cot_ngay: "ngay"})
        bang_doc["nguon"] = self.ten
        bang_doc["tep"] = self.duong_dan.name
        bang_doc["don_vi"] = str(cfg_nguon["don_vi"])
        bang_doc["khu_vuc"] = str(cfg_nguon["khu_vuc"])

        if any(cot not in bang_doc.columns for cot in cot_raw):
            raise DuLieuKhongHopLeError(f"{self.ten}: không tạo đủ các cột schema.raw")

        return bang_doc[cot_raw].reset_index(drop=True)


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
