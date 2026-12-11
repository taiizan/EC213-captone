# -*- coding: utf-8 -*-
"""
Trình điều phối biên soạn Quyển Báo cáo Đồ án CRM Nhóm 06 (Cơ sở kinh doanh Trầm Hương Thanh Hằng).
Kiến trúc tách module theo từng chương để dễ dàng nối tiếp Chương 2, 3, 4, 5 ở các Task tiếp theo:
- front_matter.py : Trang bìa, Lời mở đầu, Nhận xét GV, Mục lục, Danh mục hình ảnh (Section 1)
- ch1_overview.py : Chương 1. Tổng quan đề tài - A4.1 (Section 2, bắt đầu đánh số trang từ 1)
"""

import shutil
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from report_core import (
    LEGACY_DOCX,
    OUTPUT_DOCX,
    TEMPLATE_PATH,
    finalize_docx_package,
    init_academic_document,
    start_main_body_section,
)
from front_matter import build_front_matter
from ch1_overview import build_ch1_overview
from ch2_setup import build_ch2_setup
from ch3_cost_clv_abc import build_ch3_cost_clv_abc
from ch4_reporting import build_ch4_reporting
from ch5_wordpress import build_ch5_wordpress_webhook

# Đăng ký danh sách các hàm dựng từng chương theo đúng thứ tự quyển báo cáo
CHAPTER_BUILDERS = [
    build_ch1_overview,
    build_ch2_setup,
    build_ch3_cost_clv_abc,
    build_ch4_reporting,
    build_ch5_wordpress_webhook,
]


def main():
    OUTPUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc, ctx = init_academic_document(TEMPLATE_PATH)

    # Section 1: Phần đầu sách (không đánh số trang)
    build_front_matter(doc, ctx)

    # Section 2: Phần nội dung các chương (đánh số 1, 2, 3... căn giữa footer)
    start_main_body_section(doc)
    for builder in CHAPTER_BUILDERS:
        builder(doc, ctx)

    doc.save(str(OUTPUT_DOCX))
    finalize_docx_package(OUTPUT_DOCX)
    try:
        shutil.copy2(OUTPUT_DOCX, LEGACY_DOCX)
        print(f"[BUILD OK] Đã xuất quyển báo cáo tại: {OUTPUT_DOCX} (và đồng bộ {LEGACY_DOCX.name})")
    except PermissionError:
        print(f"[BUILD OK] Đã xuất quyển báo cáo tại: {OUTPUT_DOCX} (lưu ý: {LEGACY_DOCX.name} đang mở trong Word nên chưa ghi đè)")


if __name__ == "__main__":
    main()
