# TASK 1 Implementation Plan — Khung Báo cáo Chuẩn UIT + Chương 1 (`Report-Nhom06.docx`)

> **For agentic workers:** Executed inline using `superpowers:executing-plans` + `superpowers:verification-before-completion`.

**Goal:** Xây dựng kiến trúc sinh báo cáo Word học thuật UIT theo module (`output_baocao/scripts/build_report.py` + `ch1_overview.py`) và xuất hoàn chỉnh Phần đầu sách (5 phần) + **CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI (Tiêu chí A4.1)** ra file `output_baocao/Report-Nhom06.docx` cho Nhóm 06 – Trầm Hương Thanh Hằng.

**Architecture:** 4 module tách bạch trong `output_baocao/scripts/`:
- `report_core.py`: Engine định dạng A4, lề `3.0 / 2.0 / 2.5 / 2.5 cm`, font 100% `Times New Roman`, Section Break, Footer đánh số trang Section 2, bảng trắng-đen tối giản, hình ảnh + trường `SEQ Hình`, bật `w:updateFields`.
- `front_matter.py`: Section 1 gồm 5 trang đầu sách (Trang bìa, Lời mở đầu, Nhận xét giảng viên, Mục lục `TOC \o "1-4" \h \z \u`, Danh mục hình ảnh `TOC \h \z \c "Hình"`).
- `ch1_overview.py`: Section 2 gồm Chương 1 mục `1.1 → 1.4` chuẩn Trầm Hương Thanh Hằng (4 bảng biểu, 2 sơ đồ trắng-đen tối giản).
- `build_report.py`: Trình điều phối chính (`CHAPTER_BUILDERS`) để nối tiếp Chương 2, 3, 4, 5 ở các Task sau.

**Spec:** `TASK.md` (Mục 0, Mục 1 Global Guardrails, Mục 2 `TASK 1`).
