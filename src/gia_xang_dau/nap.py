"""Nạp sáu nguồn dữ liệu cục bộ."""

from __future__ import annotations

import json
import logging
from pathlib import Path

import pandas as pd
from python_calamine import CalamineError

from .cau_hinh import CauHinh
from .lop_co_so import DoAnError, DuLieuKhongHopLeError, NguonDuLieu

logger = logging.getLogger(__name__)

class NapEIA(NguonDuLieu):
    """Nạp các trang JSON EIA đã lưu cục bộ."""

    def __init__(self, duong_dan: Path, cau_hinh: CauHinh) -> None:
        """Khởi tạo bộ nạp dữ liệu EIA.

        Tham số:
            duong_dan: Đường dẫn thư mục chứa các trang JSON EIA.
            cau_hinh: Đối tượng cấu hình dùng chung.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi cấu hình là None.
        """
        super().__init__("eia", duong_dan)
        self.cau_hinh = cau_hinh

    def doc(self) -> pd.DataFrame:
        """Đọc và hợp nhất toàn bộ các trang JSON EIA.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            DataFrame dữ liệu thô theo cấu trúc schema.raw.

        Ngoại lệ:
            DoAnError: Khi không tìm thấy hoặc không đọc được tệp JSON.
            DuLieuKhongHopLeError: Khi trang dữ liệu không hợp lệ hoặc rỗng.
            ThieuCotError: Khi thiếu cột bắt buộc.
        """
        pattern = self.cau_hinh["nguon"][self.ten]["pattern"]
        ds_tep = sorted(self.duong_dan.glob(pattern))

        if not ds_tep:
            raise DoAnError(f"Không tìm thấy trang JSON EIA trong {self.duong_dan}")

        ds_df = []
        for tep in ds_tep:
            df_trang = self._doc_trang(tep)
            ds_df.append(df_trang)

        # Các trang đã được kiểm tra và chuẩn hóa theo schema.raw.
        return pd.concat(ds_df, ignore_index=True)

    def _doc_trang(self, duong_dan: Path) -> pd.DataFrame:
        """Đọc một trang JSON EIA và chuẩn hóa cấu trúc cột.

        Tham số:
            duong_dan: Đường dẫn tệp JSON EIA.

        Trả về:
            DataFrame dữ liệu thô của một trang theo cấu trúc schema.raw.

        Ngoại lệ:
            DoAnError: Khi không đọc được tệp hoặc sai cấu trúc JSON.
            DuLieuKhongHopLeError: Khi dữ liệu không phải danh sách hoặc rỗng.
            ThieuCotError: Khi thiếu cột bắt buộc.
        """
        try:
            with duong_dan.open("r", encoding="utf-8") as tep:
                du_lieu = json.load(tep)
                data = du_lieu["response"]["data"]
        except (OSError, ValueError, KeyError, TypeError) as e:
            raise DoAnError(f"Không đọc được JSON từ {duong_dan}") from e

        if not isinstance(data, list) or not data:
            raise DuLieuKhongHopLeError(f"Trang dữ liệu không hợp lệ hoặc rỗng: {duong_dan}")

        df = pd.DataFrame(data)
        thong_tin = self.cau_hinh["nguon"][self.ten]
        self.kiem_tra_cot(df, thong_tin["cot_bat_buoc"])

        # Đổi tên cột gốc của EIA theo cấu hình YAML.
        df = df.rename(
            columns={
                thong_tin["cot_ngay"]: "ngay",
                thong_tin["cot_chuoi"]: "chuoi",
                thong_tin["cot_gia"]: "gia_tri",
                thong_tin["cot_don_vi"]: "don_vi",
            }
        )

        # Giữ ngày và giá trị ở dạng chuỗi để phục vụ bước làm sạch.
        df["ngay"] = df["ngay"].astype("string")
        df["gia_tri"] = df["gia_tri"].astype("string")

        df["nguon"] = self.ten
        df["tep"] = duong_dan.name
        df["khu_vuc"] = df["chuoi"].map(thong_tin["mapping_khu_vuc"])

        cot_chuan = self.cau_hinh["schema"]["raw"]
        return df[cot_chuan]

class NapGiaVietNam(NguonDuLieu):
    """Nạp CSV giá bán lẻ Việt Nam (PVOIL). Dùng mapping theo nguồn để chuyển bảng ngang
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
        """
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
            DataFrame raw giá bán lẻ PVOIL.

        Ngoại lệ:
            DoAnError: Khi đọc tệp lỗi; ThieuCotError: Khi thiếu cột.
        """
        cfg_nguon = self._lay_cau_hinh_nguon()
        self.kiem_tra_file()
        try:
            df_tho = pd.read_csv(
                self.duong_dan,
                dtype=str,
                keep_default_na=False,
                encoding="utf-8-sig",  # bỏ BOM nếu tệp từng được lưu lại bằng Excel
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
    """Nạp CSV tỷ giá theo ngày, giữ giá trị gốc dạng chuỗi. Chưa đảo chiều, ghép hay quy đổi."""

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
        """Đọc tệp tỷ giá theo ngày (phân cách bằng dấu ';').

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            DataFrame raw tỷ giá, mỗi ngày một dòng, giá trị lấy từ cột Close.

        Ngoại lệ:
            DoAnError: Khi đọc tệp lỗi.
            DuLieuKhongHopLeError: Khi tệp không có dòng dữ liệu.
            ThieuCotError: Khi thiếu cột ngày hoặc cột giá.
        """
        self.kiem_tra_file()
        thong_tin = self.cau_hinh["nguon"][self.ten]
        try:
            # utf-8-sig: bỏ ký tự BOM ở đầu tệp, nếu không cột đầu sẽ thành "﻿Date"
            df = pd.read_csv(
                self.duong_dan,
                sep=thong_tin["phan_cach"],
                dtype=str,
                keep_default_na=False,
                encoding="utf-8-sig",
            )
        except (OSError, UnicodeDecodeError, ValueError) as err:
            # ValueError gồm cả lỗi phân tích CSV của pandas (ParserError, EmptyDataError)
            raise DoAnError(f"Lỗi khi đọc tệp {self.duong_dan}: {err}") from err

        self.kiem_tra_cot(df, thong_tin["cot_bat_buoc"])
        if df.empty:
            raise DuLieuKhongHopLeError(f"{self.ten}: tệp {self.duong_dan} không có dòng dữ liệu")

        # Chỉ lấy cột ngày và cột giá đóng cửa; giữ nguyên chuỗi gốc để khâu làm sạch kiểm đếm
        ket_qua = pd.DataFrame(
            {
                "nguon": self.ten,
                "tep": self.duong_dan.name,
                "ngay": df[thong_tin["cot_ngay"]],
                "chuoi": thong_tin["chuoi"],
                "gia_tri": df[thong_tin["cot_gia"]],
                "don_vi": thong_tin["don_vi"],
                "khu_vuc": thong_tin["khu_vuc"],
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

       
        """
        
        self.kiem_tra_file()
        thong_tin = self.cau_hinh["nguon"]["gpr"]
        ten_sheet = thong_tin.get("sheet", 0)
        try:
            df = pd.read_excel(
                self.duong_dan,
                sheet_name=ten_sheet,
                dtype=str,
                keep_default_na=False,
                engine="calamine",  # xlrd đã bị pandas đánh dấu sắp bỏ
            )
        except (OSError, ValueError, CalamineError) as err:
            # CalamineError: tệp .xls hỏng hoặc sai định dạng
            raise DoAnError(f"Lỗi khi đọc tệp {self.duong_dan}: {err}") from err
        self.kiem_tra_cot(df,thong_tin["cot_bat_buoc"])
        ket_qua = pd.DataFrame(
            {
                "nguon": self.ten,
                "tep": self.duong_dan.name,
                "ngay": df[thong_tin["cot_ngay"]].str.strip(),
                "chuoi": thong_tin.get("chuoi", "GPRD"),
                "gia_tri": df[thong_tin["cot_gia"]].str.strip(),
                "don_vi": thong_tin["don_vi"],
                "khu_vuc": thong_tin.get("khu_vuc", "toan_cau"),
            }
        )
        cot_chuan = self.cau_hinh["schema"]["raw"]
        return ket_qua[cot_chuan].reset_index(drop=True)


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
        """
        self.kiem_tra_file()
        try:
            df = pd.read_csv(self.duong_dan, dtype=str, keep_default_na=False)
        except (OSError, UnicodeDecodeError, ValueError) as err:
            # ValueError gồm cả lỗi phân tích CSV của pandas (ParserError, EmptyDataError)
            raise DoAnError(f"Lỗi khi đọc tệp {self.duong_dan}: {err}") from err
        
        thong_tin = self.cau_hinh["nguon"][self.ten]
        self.kiem_tra_cot(df, thong_tin["cot_bat_buoc"])
        
        cot_ngay = thong_tin["cot_ngay"]
        cot_quoc_gia = thong_tin["cot_quoc_gia"]
        cot_gia = thong_tin["cot_gia"]
        cot_jurisdiction = thong_tin["cot_jurisdiction"]

        # Cấp dữ liệu cần lấy (vd NAT_TOTAL = toàn quốc), đọc từ khoá jurisdiction trong YAML
        cap_loc = thong_tin["jurisdiction"]
        df_loc = df[df[cot_jurisdiction].str.strip() == cap_loc]

        ket_qua = pd.DataFrame(
            {
                "nguon": self.ten,
                "tep": self.duong_dan.name,
                "ngay": df_loc[cot_ngay].str.strip(),
                "chuoi": thong_tin.get("chuoi", cot_gia),
                "gia_tri": df_loc[cot_gia].str.strip(),
                "don_vi": thong_tin["don_vi"],
                "khu_vuc": df_loc[cot_quoc_gia].str.strip(),
            }
        )
        
        cot_chuan = self.cau_hinh["schema"]["raw"]
        return ket_qua[cot_chuan].reset_index(drop=True)


class NapFRED(NguonDuLieu):
    """Nạp một chuỗi CSV tải từ FRED (hai cột: ngày và giá trị). Dùng lại được cho mọi mã FRED,
    giữ nguyên token thiếu gốc để khâu làm sạch kiểm đếm.
    """

    def __init__(self, ten: str, duong_dan: Path, cau_hinh: CauHinh) -> None:
        """Khởi tạo đối tượng và lưu các phụ thuộc.

        Tham số:
            ten: Mã nguồn khai báo trong cau_hinh.yaml (ví dụ "vix").
            duong_dan: Đường dẫn tệp CSV của nguồn.
            cau_hinh: Đối tượng CauHinh dùng chung.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi cấu hình không hợp lệ hoặc nguồn chưa khai báo.
        """
        super().__init__(ten, duong_dan)
        self.cau_hinh = cau_hinh

    def doc(self) -> pd.DataFrame:
        """Đọc CSV FRED và đưa về bảy cột schema.raw.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            DataFrame raw, giá trị vẫn là chuỗi gốc (kể cả "." hoặc ô trống).

        Ngoại lệ:
            DoAnError: Khi không đọc được tệp.
            DuLieuKhongHopLeError: Khi tệp rỗng hoặc không có dòng dữ liệu.
            ThieuCotError: Khi thiếu cột bắt buộc.
        """
        self.kiem_tra_file()
        thong_tin = self.cau_hinh["nguon"][self.ten]
        try:
            # utf-8-sig: bỏ ký tự BOM ở đầu tệp nếu có, tránh tên cột đầu bị dính BOM
            df = pd.read_csv(
                self.duong_dan, dtype=str, keep_default_na=False, encoding="utf-8-sig"
            )
        except pd.errors.EmptyDataError as loi:
            raise DuLieuKhongHopLeError(f"{self.ten}: tệp {self.duong_dan} rỗng") from loi
        except (OSError, UnicodeDecodeError, pd.errors.ParserError) as loi:
            raise DoAnError(f"{self.ten}: không đọc được tệp {self.duong_dan}: {loi}") from loi

        self.kiem_tra_cot(df, thong_tin["cot_bat_buoc"])
        if df.empty:
            raise DuLieuKhongHopLeError(f"{self.ten}: tệp {self.duong_dan} không có dòng dữ liệu")

        ket_qua = pd.DataFrame(
            {
                "nguon": self.ten,
                "tep": self.duong_dan.name,
                "ngay": df[thong_tin["cot_ngay"]],
                "chuoi": thong_tin["chuoi"],
                "gia_tri": df[thong_tin["cot_gia"]],
                "don_vi": thong_tin["don_vi"],
                "khu_vuc": thong_tin["khu_vuc"],
            }
        )
        cot_chuan = self.cau_hinh["schema"]["raw"]
        return ket_qua[cot_chuan].reset_index(drop=True)


class BoNapDuLieu:
    """Điều phối các bộ nạp và hợp nhất dữ liệu thô."""

    def __init__(self, cac_nguon: list[NguonDuLieu]) -> None:
        """Khởi tạo và kiểm tra danh sách các bộ nạp dữ liệu.

        Tham số:
            cac_nguon: Danh sách các đối tượng kế thừa NguonDuLieu.

        Trả về:
            Không trả về giá trị.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi danh sách nguồn rỗng, sai kiểu hoặc chứa bộ nạp
                không hợp lệ.
        """
        if not isinstance(cac_nguon, list) or not cac_nguon:
            raise DuLieuKhongHopLeError("Danh sách nguồn không hợp lệ")

        for nguon in cac_nguon:
            if not isinstance(nguon, NguonDuLieu):
                raise DuLieuKhongHopLeError("Bộ nạp không hợp lệ")

        self.cac_nguon = cac_nguon

    @classmethod
    def tu_cau_hinh(cls, duong_dan: Path, cau_hinh: CauHinh) -> "BoNapDuLieu":
        """Khởi tạo sáu bộ nạp dữ liệu từ cấu hình.

        Tham số:
            duong_dan: Đường dẫn thư mục chứa dữ liệu đầu vào.
            cau_hinh: Đối tượng cấu hình dùng chung.

        Trả về:
            Đối tượng BoNapDuLieu chứa sáu bộ nạp dữ liệu.

        Ngoại lệ:
            DuLieuKhongHopLeError: Khi đường dẫn hoặc cấu hình không hợp lệ.
        """
        if not isinstance(duong_dan, Path):
            raise DuLieuKhongHopLeError("Đường dẫn không hợp lệ")

        if not isinstance(cau_hinh, CauHinh):
            raise DuLieuKhongHopLeError("Cấu hình không hợp lệ")

        nguon = cau_hinh["nguon"]

        nap_eia = NapEIA(duong_dan / nguon["eia"]["tep"], cau_hinh)
        nap_pvoil = NapGiaVietNam("pvoil", duong_dan / nguon["pvoil"]["tep"], cau_hinh)
        nap_ty_gia = NapTyGia(duong_dan / nguon["treasury"]["tep"], cau_hinh)
        nap_gpr = NapGPR(duong_dan / nguon["gpr"]["tep"], cau_hinh)
        nap_oxcgrt = NapOxCGRT(duong_dan / nguon["oxcgrt"]["tep"], cau_hinh)
        nap_vix = NapFRED("vix", duong_dan / nguon["vix"]["tep"], cau_hinh)

        cac_nguon = [nap_eia, nap_pvoil, nap_ty_gia, nap_gpr, nap_oxcgrt, nap_vix]
        return cls(cac_nguon)

    def doc_tat_ca(self) -> pd.DataFrame:
        """Đọc và hợp nhất dữ liệu thô từ tất cả các nguồn.

        Tham số:
            Không có tham số bổ sung.

        Trả về:
            DataFrame chứa dữ liệu thô của các nguồn theo cấu trúc schema.raw.

        Ngoại lệ:
            DoAnError: Khi không đọc được dữ liệu nguồn.
            ThieuCotError: Khi dữ liệu nguồn thiếu cột bắt buộc.
            DuLieuKhongHopLeError: Khi dữ liệu nguồn không hợp lệ hoặc rỗng.
        """
        cac_bang = []

        for nguon in self.cac_nguon:
            logger.info("Đang nạp %r", nguon)
            df = nguon.doc()

            # Kiểm tra dữ liệu rỗng cho từng nguồn trước khi hợp nhất.
            if df.empty:
                raise DuLieuKhongHopLeError(f"Nguồn {nguon.ten} không có dữ liệu")

            logger.info("Nguồn %s: %d dòng", nguon.ten, len(df))
            cac_bang.append(df)

        # Nối các bảng dữ liệu thô theo chiều dọc.
        ket_qua = pd.concat(cac_bang, ignore_index=True)
        return ket_qua


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nạp tất cả nguồn qua giao diện bắt buộc.

    Tham số:
        duong_dan: Đường dẫn tệp hoặc thư mục đầu vào, lấy từ cấu hình hoặc người gọi.

    Trả về:
        DataFrame raw chung.

    Ngoại lệ:
        DoAnError: Khi đầu vào, cấu hình hoặc thao tác không hợp lệ.

    """
    # Đường dẫn sai hoặc rỗng sẽ không tìm thấy tệp nguồn -> bộ nạp báo DoAnError
    thu_muc = Path(duong_dan)
    tep_cau_hinh = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"
    cau_hinh = CauHinh.tu_tep(tep_cau_hinh)

    bo_nap = BoNapDuLieu.tu_cau_hinh(thu_muc, cau_hinh)
    return bo_nap.doc_tat_ca()
    
