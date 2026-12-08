# -*- coding: utf-8 -*-
"""
Kiểm chứng toàn diện chuẩn /humanizer + đối chiếu Mục lục Report-Nhom3.docx (Offline 100%):
1. Chạy verify_task1 (Times New Roman, A4, 0 màu brochure, w:updateFields=true, 0 trang trắng).
2. Zero-Leak & AI Cliché Check = 0 cho 46 mẫu cấm (gồm từ khóa mẫu cũ, debug & câu mùi AI).
3. Kiểm tra quy tắc Humanizer: 0 em-dash ('—') trong văn bản chính, chỉ có đúng 1 bảng nội dung (Pipeline Stages).
4. Kiểm tra đủ đề mục Ch1 -> Ch4 khớp Report-Nhom3.docx và đủ 42 hình (35 Ch2 + 7 Ch4).
5. Kiểm tra QuyTrinhTuVanBanHang-Nhom06.docx (Zero-Leak = 0) & QuyTrinhTuVanBanHang-Nhom06.bpmn (XML hợp lệ).
"""

import io
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
OUT_DIR = BASE_DIR / "output_baocao"
DOCX_PATH = OUT_DIR / "Report - Nhóm 06.docx"
BPMN_DOCX = OUT_DIR / "QuyTrinhNhom" / "QuyTrinhTuVanBanHang-Nhom06.docx"
BPMN_XML = OUT_DIR / "QuyTrinhNhom" / "QuyTrinhTuVanBanHang-Nhom06.bpmn"

FORBIDDEN_ALL = [
    "IELTS", "Nhóm 3", "Nhom3", "Nhom 3", "NHÓM: 3",
    "Hoàng Phương Nhật Nam", "Chu Thị Cẩm Tú", "Lê Minh Đức", "Nguyễn Đức Duy",
    "signatureofyouth", "Manufacturing", "EC213.Q12", "Outlook", "Entra", "Exchange Online",
    "BOM", "MRP", "gia công", "xâu chuỗi", "đặt cọc", "học viên", "tuyển sinh", "khóa học",
    "La Vĩ", "cleanup_warnings", "LAB-API", "STRICT READ-ONLY", "STRICT_READ_ONLY",
    "has_custom_avatar", "use_leads_enabled", "UID [", "uid=",
    "external_layout_bold", "Is Won = True", "Chưa chỉ định trưởng nhóm",
    # Mùi AI & câu sáo rỗng (/humanizer)
    "vận hành trơn tru", "đồng bộ tuyệt đối", "phân tách rạch ròi",
    "khác biệt hóa", "mang tính chiến lược", "phương pháp tiếp cận toàn diện",
    "tối ưu hóa sâu", "tinh hoa", "đẳng cấp", "vượt trội",
]


def fail(msg):
    print(f"[FAIL] {msg}")
    sys.exit(1)


def check_docx_clean(docx_path, patterns):
    with zipfile.ZipFile(docx_path, "r") as z:
        hits = []
        for fn in z.namelist():
            if not (fn.endswith(".xml") or fn.endswith(".rels")):
                continue
            raw = z.read(fn).decode("utf-8", errors="ignore")
            target = " ".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", raw)) if fn.startswith("word/") else raw
            for term in patterns:
                if re.search(re.escape(term), target, flags=re.IGNORECASE):
                    hits.append((fn, term))
        if hits:
            fail(f"Clean-Text / Zero-Leak / AI-Phrase violations in {docx_path.name}: {hits}")


def main():
    if not DOCX_PATH.exists():
        fail(f"Missing {DOCX_PATH}")

    sys.path.insert(0, str(OUT_DIR / "scripts"))
    import verify_task1
    verify_task1.main()

    check_docx_clean(DOCX_PATH, FORBIDDEN_ALL)
    print(f"[PASS] Zero-Leak & Humanizer Clean-Text Check on {DOCX_PATH.name}: 0 hits across {len(FORBIDDEN_ALL)} patterns.")

    NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main", "a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
    W_VAL = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val"
    R_EMBED = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"

    with zipfile.ZipFile(DOCX_PATH, "r") as z:
        rels = {el.attrib["Id"]: el.attrib["Target"] for el in ET.fromstring(z.read("word/_rels/document.xml.rels"))}
        body = ET.fromstring(z.read("word/document.xml")).find("w:body", NS)

        in_main = False
        ch = 0
        prose_wc = {1: 0, 2: 0, 3: 0, 4: 0}
        table_count = {1: 0, 2: 0, 3: 0, 4: 0}
        figs = []
        last_media = None
        all_body_paras = []
        em_dashes = []

        for el in body:
            tag = el.tag.split("}")[-1]
            if tag == "p":
                blips = el.findall(".//a:blip", NS)
                if blips:
                    rid = blips[0].attrib.get(R_EMBED)
                    if rid in rels:
                        last_media = rels[rid]
                pPr = el.find("w:pPr", NS)
                pStyle = pPr.find("w:pStyle", NS).attrib.get(W_VAL, "") if (pPr is not None and pPr.find("w:pStyle", NS) is not None) else ""
                txt = "".join(t.text for t in el.findall(".//w:t", NS) if t.text).strip()
                if pStyle == "Heading1" and txt.startswith("CHƯƠNG 1"):
                    in_main = True
                    ch = 1
                elif pStyle == "Heading1" and txt.startswith("CHƯƠNG 2"):
                    ch = 2
                elif pStyle == "Heading1" and txt.startswith("CHƯƠNG 3"):
                    ch = 3
                elif pStyle == "Heading1" and txt.startswith("CHƯƠNG 4"):
                    ch = 4
                if in_main and txt:
                    if "—" in txt:
                        em_dashes.append(txt[:80])
                    all_body_paras.append(txt)
                    if pStyle not in ("Heading1", "Heading2", "Heading3", "Heading4", "Caption"):
                        prose_wc[ch] += len(txt.split())
                    if pStyle == "Caption" and txt.startswith("Hình ") and last_media:
                        data = z.read("word/" + last_media.lstrip("/"))
                        with Image.open(io.BytesIO(data)) as im:
                            figs.append((txt, im.size[0], im.size[1], len(data) / 1024.0))
                        last_media = None
            elif tag == "tbl" and in_main:
                table_count[ch] += 1
                txt = " ".join(t.text for t in el.findall(".//w:t", NS) if t.text)
                all_body_paras.append(txt)

    if em_dashes:
        fail(f"Found em-dashes in main body (violates /humanizer §8): {em_dashes}")

    full_txt = "\n".join(all_body_paras)
    required_headings = [
        "1.1. Lý do chọn đề tài",
        "1.2. Mục tiêu",
        "1.3. Các công cụ",
        "1.4. Giới thiệu công cụ",
        "1.4.1. Odoo là gì?",
        "1.4.2. Ưu điểm của Odoo",
        "1.4.3. Nhược điểm của Odoo",
        "CHƯƠNG 2. CÀI ĐẶT VÀ CẤU HÌNH ODOO",
        "2.1. Hình thức triển khai Odoo",
        "2.1.1. Odoo Online (SaaS)",
        "2.1.2. Odoo.sh (PaaS)",
        "2.1.3. Odoo on-premises – Lựa chọn cho đồ án",
        "2.2. Cài đặt Odoo on-premises",
        "2.2.1. Tổng quan",
        "2.2.1.1. Docker là gì?",
        "2.2.1.2. Container là gì?",
        "2.2.1.3. PostgreSQL là gì?",
        "2.2.2. Cài đặt Odoo Community bằng Docker",
        "2.2.3. Triển khai Odoo Community trên tên miền riêng của doanh nghiệp",
        "2.3. Đơn vị tiền tệ, ngôn ngữ",
        "2.3.1. Đơn vị tiền tệ",
        "2.3.2. Cài đặt ngôn ngữ",
        "2.4. Người dùng, phòng ban và phân quyền",
        "2.4.1. Người dùng",
        "2.4.2. Phòng ban",
        "2.4.3. Phân quyền",
        "2.5. Thay đổi avatar",
        "2.6. Cấu hình gửi mail",
        "2.6.1. Tạo mật khẩu ứng dụng Google (App Password)",
        "2.6.2. Tích hợp vào Odoo",
        "2.7. Cấu hình Sales Team",
        "2.8. Cấu hình pipeline, leads",
        "2.8.1. Kích hoạt và Phân loại Leads (Khách hàng Tiềm năng)",
        "2.8.2. Định nghĩa các Giai đoạn (Stages) trong Pipeline",
        "2.9. Cấu hình nguyên nhân thất bại",
        "2.10. Thay đổi layout của tài liệu",
        "CHƯƠNG 3. QUẢN LÝ CHI PHÍ",
        "3.1. Quản lý Chi phí",
        "3.2. CLV (Customer Lifetime Values)",
        "3.3. ABC (Activity-based Costing)",
        "CHƯƠNG 4. BÁO CÁO",
        "4.1. Báo cáo theo Sales Team",
        "4.2. Báo cáo theo tháng",
        "4.3. Báo cáo theo kênh Marketing (Website, Facebook, Zalo, TikTok…)",
        "4.4. Báo cáo theo lý do thất bại",
    ]
    missing = [x for x in required_headings if x not in full_txt]
    if missing:
        fail(f"Missing headings matching Report-Nhom3.docx: {missing}")

    assert len(figs) == 42, f"Expected 42 figures (35 Ch2 + 7 Ch4), got {len(figs)}"
    # Ch2 có 1 khối code docker-compose.yml (tbl 1x1) + 1 bảng Stages (2.8.2) = 2 w:tbl; Ch1=0, Ch3=0, Ch4=0
    assert table_count == {1: 0, 2: 2, 3: 0, 4: 0}, f"Unexpected table counts: {table_count}"
    print(f"[PASS] TOC Parity & Simplicity verified: 42 figures (35 Ch2 + 7 Ch4), tables={table_count}, 0 em-dashes.")
    print(f"[PASS] Word counts by chapter (prose): Ch1={prose_wc[1]}, Ch2={prose_wc[2]}, Ch3={prose_wc[3]}, Ch4={prose_wc[4]}.")

    # Kiểm chứng bộ QuyTrinhNhom (DOCX + Camunda 7 BPMN XML)
    if not BPMN_DOCX.exists() or not BPMN_XML.exists():
        fail(f"Missing QuyTrinhNhom outputs: {BPMN_DOCX} / {BPMN_XML}")
    check_docx_clean(BPMN_DOCX, FORBIDDEN_ALL)
    bpmn_root = ET.fromstring(BPMN_XML.read_text(encoding="utf-8"))
    ns_b = {"bpmn": "http://www.omg.org/spec/BPMN/20100524/MODEL", "bpmndi": "http://www.omg.org/spec/BPMN/20100524/DI"}
    assert len(bpmn_root.findall(".//bpmn:lane", ns_b)) == 4, "Expected 4 BPMN Lanes"
    assert len(bpmn_root.findall(".//bpmn:exclusiveGateway", ns_b)) == 2, "Expected 2 Exclusive Gateways"
    print(f"[PASS] QuyTrinhNhom verified: {BPMN_DOCX.name} (0 leaks) & {BPMN_XML.name} (Camunda 7, 4 lanes, 2 XOR gateways).")
    print("[SUCCESS] ALL HUMANIZER & NHOM-3 PARITY VERIFICATION CHECKS PASSED 100%.")


if __name__ == "__main__":
    main()
