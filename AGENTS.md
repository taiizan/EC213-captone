# AGENTS.md — Chỉ mục Điều phối Phiên Làm việc (Nhóm 06)

## 1. Tài liệu Nguồn Bắt buộc Đọc Đầu Mọi Phiên Chat
1. `CONTEXT.md` — Định danh Nhóm 06, nghiệp vụ Trầm Hương Thanh Hằng, công nghệ Odoo 18 & rào chắn `_Avoid:_`.
2. `DESIGN.md` — Bảng Design Tokens (màu sắc, chữ viết tiếng Việt, lưới, component) cho Figma & Web WordPress.
3. `TASK.md` — Lộ trình tổng thể `TASK 1 -> TASK 8` và đặc tả kỹ thuật cố định của đồ án.
4. `.agent/skills/uit-crm-style/SKILL.md` — Chuẩn văn phong học thuật UIT, bố cục `.docx`, checklist ảnh và cổng kiểm chứng XML.

## 2. Quy trình Thực thi Spec-Driven theo Issue Nhỏ
- Mỗi tính năng lớn đặt tại `.scratch/<feature>/` gồm `PRD.md` và danh sách file tác vụ nhỏ trong `.scratch/<feature>/issues/`.
- Triển khai tuần tự từng file issue (`01-...`, `02-...`), hoàn thành đủ `Acceptance Criteria` rồi mới chuyển sang issue kế tiếp.
- Trước khi sửa `addons/` hoặc ghi dữ liệu thử nghiệm lên Odoo `crm_thanhhang`, kiểm tra điều kiện sao lưu và gắn tiền tố định danh rõ ràng.
- Dọn sạch các bản ghi kiểm thử tạm sau khi chụp xong ảnh minh chứng để bảo toàn bộ dữ liệu gốc.

## 3. Ranh giới Bảo mật & Chống Nhiễm Dữ liệu
- Không bao giờ đưa mật khẩu, `API Key`, `App Password`, `Webhook Token` hay `.env` vào code, ảnh chụp chưa che (`Pillow`), `.docx` hoặc Git.
- Chỉ đọc đúng file mẫu tham khảo được chỉ định cho từng Task; bắt buộc quét Zero-Leak = `0` lỗi trước khi xuất bản tài liệu hoặc commit.

## 4. Bàn giao Ngữ cảnh Sang Phiên Mới (`Handoff`)
- Khi phiên làm việc kết thúc hoặc cần chuyển sang phiên chat mới, ghi tóm tắt trạng thái vào `.scratch/handoff.md`:
  - Các issue/task đã hoàn tất và danh sách file đã tạo hoặc chỉnh sửa.
  - Kết quả chạy các lệnh kiểm chứng gần nhất và những điểm cần lưu ý.
  - Bước hành động cụ thể tiếp theo cho phiên kế tiếp.
