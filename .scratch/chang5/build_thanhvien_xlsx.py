# -*- coding: utf-8 -*-
"""Tạo Nhom06_ThanhVien.xlsx chuẩn đề 2026 & skill xlsx (Times New Roman, công thức Excel thật)."""

import shutil
import subprocess
from pathlib import Path

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
OUT_NOP = BASE_DIR / "output_nopbai" / "Nhom06_ThanhVien.xlsx"
OUT_BC = BASE_DIR / "output_baocao" / "Nhom06_ThanhVien.xlsx"

CONTAINER_PY = r'''
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

wb = Workbook()
ws = wb.active
ws.title = "ThanhVien_Nhom06"

font_title = Font(name="Times New Roman", size=14, bold=True, color="8F1D18")
font_hdr = Font(name="Times New Roman", size=11, bold=True, color="FFFFFF")
font_lbl = Font(name="Times New Roman", size=11, bold=True, color="000000")
font_val = Font(name="Times New Roman", size=11, bold=False, color="000000")
font_blue = Font(name="Times New Roman", size=11, bold=False, color="0000FF")

fill_hdr = PatternFill("solid", fgColor="8F1D18")
fill_sub = PatternFill("solid", fgColor="F5F7FA")
thin = Side(border_style="thin", color="BFBFBF")
border = Border(left=thin, right=thin, top=thin, bottom=thin)

ws.merge_cells("A1:G1")
ws["A1"] = "DANH SÁCH THÀNH VIÊN & PHÂN CÔNG ĐỒ ÁN MÔN HỌC CRM (NHÓM 06)"
ws["A1"].font = font_title
ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
ws.row_dimensions[1].height = 26

meta = [
    ("Môn học:", "Quản trị Quan hệ Khách hàng và Nhà cung cấp (CRM) - Lớp EC213.R12", "Giảng viên:", "ThS. Văn Đức Sơn Hà"),
    ("Doanh nghiệp:", "Cơ sở Kinh doanh Trầm Hương Thanh Hằng", "Nhóm:", "Nhóm 06"),
    ("URL database:", "https://odoo.tramhuongthanhhang.me", "Quy đổi hệ số:", "A = 1,0 | B = 0,8 | C = 0,5 | D = 0"),
]
for idx, (l1, v1, l2, v2) in enumerate(meta, start=2):
    ws.cell(idx, 1, l1).font = font_lbl
    ws.merge_cells(start_row=idx, start_column=2, end_row=idx, end_column=4)
    c1 = ws.cell(idx, 2, v1)
    c1.font = font_blue if "https://" in v1 else font_val
    ws.cell(idx, 5, l2).font = font_lbl
    ws.merge_cells(start_row=idx, start_column=6, end_row=idx, end_column=7)
    ws.cell(idx, 6, v2).font = font_val
    ws.row_dimensions[idx].height = 20

ws.row_dimensions[5].height = 10

headers = [
    "STT",
    "MSSV",
    "Họ và tên",
    "User Odoo (Email trường)",
    "Trách nhiệm trong phần nhóm",
    "Mức tham gia (A/B/C/D)",
    "Hệ số tham gia",
]
hdr_row = 6
ws.row_dimensions[hdr_row].height = 26
for c_i, h in enumerate(headers, start=1):
    cell = ws.cell(hdr_row, c_i, h)
    cell.font = font_hdr
    cell.fill = fill_hdr
    cell.border = border
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

members = [
    (1, "24521546", "La Vi Nhân Tài", "24521546@gm.uit.edu.vn", "Nhóm trưởng; quản trị Odoo 18 Docker/HTTPS, phân quyền A1-A3, tích hợp Postman JSON-RPC, Webhook n8n-Telegram (B5) và AI Agent (B10).", "A"),
    (2, "24520499", "Nguyễn Chí Hiếu", "24520499@gm.uit.edu.vn", "Quản trị danh mục 36 SKU sản phẩm, chuẩn hóa dữ liệu mẫu (A4), đồng bộ WordPress/WooCommerce (B6) và kiểm thử Automation Rules (B9).", "A"),
    (3, "24520038", "Chu Huỳnh Khánh An", "24520038@gm.uit.edu.vn", "Thiết kế quy trình BPMN chuẩn Camunda (B2), vận hành Project chăm sóc sau bán, xây dựng 5 Automation Rules (A7/B9) và module th_crm_social_webhook (B7).", "A"),
    (4, "24521383", "Ngụy Trọng Phúc", "24521383@gm.uit.edu.vn", "Phân tích bảng CLV (B3), cấu hình 6 Shared Favorites (A5/B4) và xây dựng module báo cáo PDF + Dashboard OWL th_crm_social_report (B8).", "A"),
]

for idx, (stt, mssv, name, email, role, level) in enumerate(members, start=7):
    ws.row_dimensions[idx].height = 38
    vals = [stt, mssv, name, email, role, level, f'=IF(F{idx}="A",1,IF(F{idx}="B",0.8,IF(F{idx}="C",0.5,0)))']
    for c_i, v in enumerate(vals, start=1):
        cell = ws.cell(idx, c_i, v)
        cell.border = border
        cell.font = font_val
        if c_i in (1, 2, 6, 7):
            cell.alignment = Alignment(horizontal="center", vertical="center")
        else:
            cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        if c_i == 6:
            cell.font = font_blue
        if c_i == 7:
            cell.number_format = "0.0"

tot_row = 11
ws.row_dimensions[tot_row].height = 24
ws.merge_cells(f"A{tot_row}:E{tot_row}")
ws.cell(tot_row, 1, "Tổng kết nhóm (Công thức tự động)").font = font_lbl
ws.cell(tot_row, 1).alignment = Alignment(horizontal="right", vertical="center")
for c in range(1, 8):
    ws.cell(tot_row, c).border = border
    ws.cell(tot_row, c).fill = fill_sub

c_cnt = ws.cell(tot_row, 6, '=COUNTA(F7:F10)&" TV"')
c_cnt.font = font_lbl
c_cnt.alignment = Alignment(horizontal="center", vertical="center")

c_avg = ws.cell(tot_row, 7, "=AVERAGE(G7:G10)")
c_avg.font = font_lbl
c_avg.alignment = Alignment(horizontal="center", vertical="center")
c_avg.number_format = "0.0"

widths = [7, 13, 24, 28, 52, 18, 16]
for c_i, w in enumerate(widths, start=1):
    ws.column_dimensions[get_column_letter(c_i)].width = w

wb.save("/tmp/Nhom06_ThanhVien.xlsx")
print("[PASS] Built /tmp/Nhom06_ThanhVien.xlsx")
'''


def main():
    OUT_NOP.parent.mkdir(parents=True, exist_ok=True)
    OUT_BC.parent.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(
        ["docker", "exec", "-i", "odoo_crm_web", "python3", "-c", CONTAINER_PY],
        text=True,
        capture_output=True,
        encoding="utf-8",
    )
    if res.returncode != 0:
        raise RuntimeError(res.stderr)
    print(res.stdout.strip())
    subprocess.run(["docker", "cp", "odoo_crm_web:/tmp/Nhom06_ThanhVien.xlsx", str(OUT_NOP)], check=True)
    shutil.copy2(OUT_NOP, OUT_BC)
    print(f"[PASS] Saved {OUT_NOP} ({OUT_NOP.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
