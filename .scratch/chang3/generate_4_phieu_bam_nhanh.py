"""
Sinh 4 Phiếu Bấm Siêu Tốc 20 Phút (C1-C8) riêng cho từng thành viên Nhóm 06
khi làm trực tiếp trên https://odoo.tramhuongthanhhang.me (KHÔNG cần cài Docker).
Xuất đồng thời .md và .docx sạch, Zero-Leak tại huong_dan_ca_nhan_web/.
"""

import os
import re
import zipfile
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_DIR = os.path.join(ROOT, "huong_dan_ca_nhan_web")
ENV_PATH = os.path.join(ROOT, ".env")

COLOR_PRIMARY = RGBColor(0x8F, 0x1D, 0x18)
COLOR_BLUE = RGBColor(0x23, 0x57, 0x89)
COLOR_TEXT = RGBColor(0x1F, 0x1F, 0x1F)
COLOR_MUTED = RGBColor(0x55, 0x55, 0x55)

MEMBERS = [
    {
        "slug": "24521546_LaViNhanTai",
        "name": "La Vi Nhân Tài",
        "mssv": "24521546",
        "email": "24521546@gm.uit.edu.vn",
        "team": "Đội Kinh Doanh Sỉ & B2B",
        "alias": "24521546+si@gm.uit.edu.vn",
        "companies": [
            ("Công ty Quà Tặng An Nhiên", "annhien", "0901546001", "TP. Hồ Chí Minh",
             [("Trần Minh Khôi", "Giám đốc mua hàng", "khoi.tm", "0901546101"),
              ("Lê Thảo Linh", "Chuyên viên đối ngoại", "linh.lt", "0901546102")]),
            ("Trà Đạo Tĩnh Tâm", "tinhtam", "0901546002", "Đà Nẵng",
             [("Phạm Quang Huy", "Chủ chuỗi trà đạo", "huy.pq", "0901546103"),
              ("Võ Ngọc Ánh", "Quản lý cửa hàng", "anh.vn", "0901546104")]),
            ("Khách sạn Sen Việt", "senviet", "0901546003", "Hà Nội",
             [("Nguyễn Tuấn Kiệt", "Trưởng phòng thu mua", "kiet.nt", "0901546105"),
              ("Đặng Mỹ Duyên", "Trợ lý điều hành", "duyen.dm", "0901546106")]),
        ],
        "leads": [
            ("Đặt sỉ 30 hộp nhang trầm sạch", "Nguyễn Thành Đạt", "dat.nt", "0901546201", "Facebook"),
            ("Combo quà Tết vòng trầm 108 hạt", "Trần Bảo Châu", "chau.tb", "0901546202", "Website WordPress"),
            ("Cung cấp lư điện xông trầm cho spa", "Lý Hoàng Minh", "minh.lh", "0901546203", "Facebook"),
            ("Đặt cảnh gỗ trầm trưng bày sảnh", "Huỳnh Gia Hân", "han.hg", "0901546204", "Website WordPress"),
            ("Hỏi mua tượng Phật trầm kích thước lớn", "Bùi Quốc Việt", "viet.bq", "0901546205", "Facebook"),
            ("Tìm hiểu trầm hút thuốc biếu đối tác", "Đoàn Thanh Tùng", "tung.dt", "0901546206", "Website WordPress"),
        ],
        "c3_skus": "SP-NT-001 (Nhang cây trầm 100 g) + SP-CH-004 (Chuỗi trầm mẫu 108 hạt 6 mm)",
        "c5_upsell": ("Lư Điện Xông Trầm 1", "SP-LX-002"),
        "c6_issue": "Hướng dẫn chỉnh nhiệt và vệ sinh lư điện xông trầm",
    },
    {
        "slug": "24520499_NguyenChiHieu",
        "name": "Nguyễn Chí Hiếu",
        "mssv": "24520499",
        "email": "24520499@gm.uit.edu.vn",
        "team": "Đội Tư Vấn Khách Lẻ & VIP",
        "alias": "24521546+le@gm.uit.edu.vn",
        "companies": [
            ("Nội thất Gỗ Xanh", "goxanh", "0902499001", "TP. Hồ Chí Minh",
             [("Ngô Gia Bảo", "Giám đốc thiết kế", "bao.ng", "0902499101"),
              ("Trương Mỹ Hạnh", "Quản lý showroom", "hanh.tm", "0902499102")]),
            ("Thiền Viện Hoa Sen", "hoasen", "0902499002", "Bình Dương",
             [("Hoàng Đức Thịnh", "Đại diện ban quản lý", "thinh.hd", "0902499103"),
              ("Phan Thu Trang", "Phụ trách hậu cần", "trang.pt", "0902499104")]),
            ("Studio Kiến Trúc Mộc Gia", "mocgia", "0902499003", "Cần Thơ",
             [("Đỗ Văn Tùng", "Kiến trúc sư trưởng", "tung.dv", "0902499105"),
              ("Mai Quỳnh Như", "Điều phối dự án", "nhu.mq", "0902499106")]),
        ],
        "leads": [
            ("Mua vòng tay trầm nam bọc vàng", "Lê Văn Sơn", "son.lv", "0902499201", "Facebook"),
            ("Đặt nhang không tăm hộp gỗ biếu sếp", "Nguyễn Hải Yến", "yen.nh", "0902499202", "Website WordPress"),
            ("Mua bộ lư xông đồng và nụ trầm", "Trần Quốc Bảo", "bao.tq", "0902499203", "Facebook"),
            ("Tìm chuỗi gỗ sưa đỏ đeo tay 12mm", "Phạm Minh Thư", "thu.pm", "0902499204", "Website WordPress"),
            ("Tư vấn cảnh gỗ trầm để bàn làm việc", "Vũ Đức Mạnh", "manh.vd", "0902499205", "Facebook"),
            ("Hỏi giá nhang vòng trầm 24h", "Đinh Ngọc Hân", "han.dn", "0902499206", "Website WordPress"),
        ],
        "c3_skus": "SP-CH-010 (Vòng Tay Trầm Nam Bọc Vàng 18K) + SP-NT-002 (Nhang không tăm hộp gỗ)",
        "c5_upsell": ("Cảnh gỗ trầm trưng bày 20 cm", "SP-CC-001"),
        "c6_issue": "Hướng dẫn bảo quản vòng tay trầm bọc vàng tránh nước",
    },
    {
        "slug": "24520038_ChuHuynhKhanhAn",
        "name": "Chu Huỳnh Khánh An",
        "mssv": "24520038",
        "email": "24520038@gm.uit.edu.vn",
        "team": "Đội Tư Vấn Khách Lẻ & VIP",
        "alias": "24521546+le@gm.uit.edu.vn",
        "companies": [
            ("Spa Dưỡng Sinh Hương Mộc", "huongmoc", "0903038001", "TP. Hồ Chí Minh",
             [("Lâm Ngọc Trinh", "Chủ hệ thống spa", "trinh.ln", "0903038101"),
              ("Nguyễn Hoàng Phúc", "Quản lý vận hành", "phuc.nh", "0903038102")]),
            ("Phòng Trà An Lạc", "anlac", "0903038002", "Đồng Nai",
             [("Tạ Minh Tuấn", "Chủ phòng trà", "tuan.tm", "0903038103"),
              ("Dương Thanh Tâm", "Quản lý kho trà", "tam.dt", "0903038104")]),
            ("Công ty Sự Kiện Minh Châu", "minhchau", "0903038003", "Vũng Tàu",
             [("Vương Quốc Khánh", "Trưởng nhóm sự kiện", "khanh.vq", "0903038105"),
              ("Bùi Thị Kim Ngân", "Nhân viên mua hàng", "ngan.btk", "0903038106")]),
        ],
        "leads": [
            ("Mua nụ trầm tháp xông phòng yoga", "Trần Thu Thủy", "thuy.tt", "0903038201", "Facebook"),
            ("Đặt chuỗi tử đàn 108 hạt làm quà", "Nguyễn Duy Khang", "khang.nd", "0903038202", "Website WordPress"),
            ("Tìm mua lư gốm men ngọc xông trầm", "Lê Hoàng Anh", "anh.lh", "0903038203", "Facebook"),
            ("Combo nhang sạch thờ cúng gia tiên", "Phạm Thị Lan", "lan.pt", "0903038204", "Website WordPress"),
            ("Hỏi vòng trầm nữ hạt nhỏ 6mm", "Đỗ Bảo Ngọc", "ngoc.db", "0903038205", "Facebook"),
            ("Đặt hộp quà trầm hương tri ân khách", "Cao Minh Trí", "tri.cm", "0903038206", "Website WordPress"),
        ],
        "c3_skus": "SP-NT-003 (Nhang nụ trầm tháp) + SP-LX-001 (Lư xông trầm gốm)",
        "c5_upsell": ("Chuỗi trầm mẫu 108 hạt 6 mm", "SP-CH-004"),
        "c6_issue": "Hướng dẫn đốt nhang nụ không bị tắt giữa chừng",
    },
    {
        "slug": "24521383_NguyTrongPhuc",
        "name": "Ngụy Trọng Phúc",
        "mssv": "24521383",
        "email": "24521383@gm.uit.edu.vn",
        "team": "Đội Kinh Doanh Sỉ & B2B",
        "alias": "24521546+si@gm.uit.edu.vn",
        "companies": [
            ("Công ty Thương Mại Phương Nam", "phuongnam", "0904383001", "TP. Hồ Chí Minh",
             [("Trịnh Công Sơn", "Giám đốc kinh doanh", "son.tc", "0904383101"),
              ("Lê Ngọc Bích", "Trưởng nhóm thu mua", "bich.ln", "0904383102")]),
            ("Chuỗi Cửa Hàng Phong Thủy Lộc Phát", "locphat", "0904383002", "Bình Phước",
             [("Nguyễn Văn Bình", "Chủ cửa hàng", "binh.nv", "0904383103"),
              ("Huỳnh Kim Oanh", "Kế toán mua hàng", "oanh.hk", "0904383104")]),
            ("Tập đoàn Quà Doanh Nghiệp Hoàng Gia", "hoanggia", "0904383003", "Hà Nội",
             [("Phạm Thanh Long", "Giám đốc cung ứng", "long.pt", "0904383105"),
              ("Đặng Thu Hà", "Chuyên viên quà tặng", "ha.dt", "0904383106")]),
        ],
        "leads": [
            ("Đặt sỉ 20 chuỗi gỗ sưa đỏ cho đại lý", "Nguyễn Hữu Nghĩa", "nghia.nh", "0904383201", "Facebook"),
            ("Mua 15 bộ lư điện và nhang trầm", "Trần Thị Mai", "mai.tt", "0904383202", "Website WordPress"),
            ("Đặt tượng Phật trầm biếu khai trương", "Lê Quang Vinh", "vinh.lq", "0904383203", "Facebook"),
            ("Tìm nguồn nhang trầm không tăm sỉ", "Võ Thành Nhân", "nhan.vt", "0904383204", "Website WordPress"),
            ("Tư vấn vòng trầm tốc Indo cho nhóm", "Bùi Khánh Linh", "linh.bk", "0904383205", "Facebook"),
            ("Hỏi báo giá hộp trầm hút thuốc cao cấp", "Đoàn Văn Hậu", "hau.dv", "0904383206", "Website WordPress"),
        ],
        "c3_skus": "SP-CH-001 (Vòng trầm tự nhiên) + SP-TP-001 (Tượng Phật gỗ trầm 15 cm)",
        "c5_upsell": ("Nhang cây trầm 100 g", "SP-NT-001"),
        "c6_issue": "Xác nhận chứng từ và hướng dẫn trưng bày tượng trầm",
    },
]


def build_member_md(m):
    ms = m["mssv"]
    lines = [
        f"# Phiếu Bấm Siêu Tốc Phần Cá Nhân (`C1–C8`) — {m['name']} (`{ms}`)",
        "",
        "> **Không cần cài Docker hay xuất file gì hết!** Bạn chỉ cần mở trình duyệt Chrome/Edge vào đúng địa chỉ **`https://odoo.tramhuongthanhhang.me`**, đăng nhập bằng tài khoản trường của bạn và tự tay bấm lần lượt từ `C1` đến `C8` theo dữ liệu gợi ý sẵn bên dưới (~20–25 phút là xong trọn 10 điểm).",
        "",
        "## Thông Tin Của Bạn",
        "| Mục | Giá trị cần dùng đúng |",
        "| :--- | :--- |",
        f"| Địa chỉ Odoo | `https://odoo.tramhuongthanhhang.me` |",
        f"| Email đăng nhập | `{m['email']}` |",
        f"| Đội kinh doanh | `{m['team']}` |",
        f"| Email Alias (dùng ở C2 bước 2) | `{m['alias']}` |",
        f"| Hậu tố bắt buộc cuối mọi tên | ` - {ms}` |",
        f"| Miền email khách hàng | `@{ms}.example.com` |",
        "",
        "---",
        "",
        "## C1 · Hồ sơ cá nhân & 3 Công ty + 6 Người liên hệ (`1,00đ`)",
        f"1. **Hồ sơ (`0,15đ`):** Bấm ảnh đại diện góc trên phải -> **My Preferences** -> kiểm tra có **Avatar**, đặt **Timezone = `Asia/Ho_Chi_Minh`**, điền **Email Signature** có tên `{m['name']} - {ms}` -> **Save**.",
        "2. **Tạo 3 Công ty (`0,50đ`):** Vào **Contacts -> New**, tick **Company**, nhập đủ 3 công ty sau *(vào tab **Sales & Purchase** chọn **Salesperson = chính bạn** cho cả 3 công ty)*:",
        "",
        "| Công ty (chọn loại Company) | Email | Phone | City |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for cname, cslug, cphone, ccity, _ in m["companies"]:
        lines.append(f"| `{cname} - {ms}` | `info.{cslug}@{ms}.example.com` | `{cphone}` | `{ccity}` |")

    lines += [
        "",
        "3. **Thêm 2 Người liên hệ cho mỗi công ty (`0,35đ`):** Mở từng công ty ở trên -> tab **Contacts & Addresses** -> bấm **Add** (chọn **Contact**):",
        "",
        "| Thuộc Công ty | Họ tên Contact | Chức vụ (Job Position) | Email | Phone |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for cname, _, _, _, people in m["companies"]:
        for pname, role, pslug, pphone in people:
            lines.append(f"| {cname} - {ms} | `{pname} - {ms}` | `{role}` | `{pslug}@{ms}.example.com` | `{pphone}` |")

    lines += [
        "",
        "---",
        "",
        "## C2 · Tiếp nhận và đánh giá 6 Lead + 1 Email Alias (`1,70đ`)",
        "1. **Tạo 6 Lead bằng tay (`0,50đ`):** Vào **CRM -> Leads -> New**, nhập đúng 6 dòng sau *(nhớ chọn **Source**, gắn **>= 1 Tag** và **Salesperson = chính bạn**)*:",
        "",
        "| STT | Tên Lead | Contact Name | Email | Phone | Source |",
        "| :---: | :--- | :--- | :--- | :--- | :--- |",
    ]
    for idx, (ltitle, lcname, lslug, lphone, lsrc) in enumerate(m["leads"], 1):
        lines.append(f"| {idx} | `{ltitle} - {ms}` | `{lcname} - {ms}` | `{lslug}@{ms}.example.com` | `{lphone}` | `{lsrc}` |")

    lines += [
        "",
        f"2. **Gửi 1 Email tới Alias (`0,35đ`):** Mở hộp thư thật của bạn (`{m['email']}` hoặc Gmail cá nhân), gửi 1 thư tới **`{m['alias']}`**, tiêu đề ghi đúng: **`Hỏi tư vấn trầm hương qua email - {ms}`**. Chờ ~1 phút (hoặc báo nhóm trưởng bấm Fetch Now) -> vào **CRM -> Leads** mở Lead vừa tự tạo và đặt **Salesperson = chính bạn**.",
        "3. **Lên lịch 6 Activity Call (`0,15đ`):** Mở từng Lead từ STT 1 đến 6 -> bấm **Schedule Activity** -> loại **`Call`** -> **Schedule**.",
        f"4. **Chuyển 4 Lead (STT 1 -> 4) thành Cơ hội (`0,35đ`):** Mở từng Lead -> bấm **Convert to Opportunity**:",
        f"   - Lead STT 1: chọn **Link to an existing customer** -> chọn công ty **`{m['companies'][0][0]} - {ms}`**.",
        "   - Lead STT 2, 3, 4: chọn **Create a new customer** -> **Create Opportunity**.",
        "5. **Đánh dấu Lost 2 Lead còn lại (STT 5 & 6) (`0,35đ`):** Mở từng Lead (khi còn ở dạng Lead) -> bấm **Lost** -> chọn 1 **Lost Reason** -> **Submit**.",
        "",
        "---",
        "",
        "## C3 · Bán hàng thành công — làm đủ 9 bước cho CẢ 2 CƠ HỘI (STT 1 & STT 2) (`2,50đ`)",
        "1. Mở cơ hội: nhập **`Expected Revenue > 0`** (vd `4500000`), **`Expected Closing`** chọn ngày **sau `15/12/2026`**, bật **`Priority >= 1 sao`**, kiểm tra **`Salesperson = bạn`** và có **Sales Team**.",
        "2. Vào **CRM -> Pipeline**: kéo thả cơ hội qua **>= 3 cột giai đoạn khác nhau** (`Mới tiếp nhận` -> `Đang tư vấn` -> `Đã gửi báo giá` -> `Thương lượng`).",
        "3. Bấm nút **Meeting** ở đầu form cơ hội -> tạo 1 lịch hẹn -> thêm người liên hệ khách vào **Attendees** -> **Save**.",
        "4. Ở cột Chatter bên phải: viết **>= 1 Log note** và bấm **Send message** gửi **>= 1 tin nhắn**.",
        "5. Bấm **Mark Done** trên Activity đã tạo -> **BẮT BUỘC nhập nội dung vào ô Feedback** trước khi bấm **Done**.",
        f"6. Bấm **New Quotation**: thêm **>= 2 dòng sản phẩm** (gợi ý: `{m['c3_skus']}`), nhập **`Discount % = 5`** ở ít nhất 1 dòng -> bấm **Send by Email** (bấm Send gửi đi).",
        "7. Bấm **Confirm** thành Đơn bán -> bấm **Create Invoice** (Regular invoice) -> bấm **Confirm** trên hóa đơn thành **Posted**.",
        "8. Trên hóa đơn `Posted`, bấm **Register Payment** -> **Create Payment** (thành **Paid / In Payment**).",
        "9. Quay lại cơ hội gốc -> bấm nút xanh **Won**.",
        "",
        "---",
        "",
        "## C4 · Cơ hội thất bại & Nuôi dưỡng lại — làm trên CƠ HỘI STT 3 (`1,00đ`)",
        "1. Mở cơ hội STT 3 -> bấm **New Quotation** -> thêm 1 sản phẩm -> bấm **Send by Email**.",
        "2. Quay lại cơ hội -> bấm **Lost** -> chọn **Lost Reason** và nhập **Closing Note** (vd `Khách hẹn dịp Tết âm lịch`) -> **Submit**.",
        "3. Vào **CRM -> Pipeline** -> ở thanh tìm kiếm chọn lọc **Lost** -> mở lại cơ hội STT 3 -> bấm **Restore**.",
        f"4. Bấm **Schedule Activity**: ô **Summary** gõ chính xác **`Liên hệ lại - {ms}`**, ô **Due Date** chọn ngày cách hôm nay **>= 30 ngày** (vd `15/01/2027`) -> **Schedule**.",
        "",
        "---",
        "",
        "## C5 · Bán thêm (Upsell) cho khách đã mua ở C3 (`1,00đ`)",
        f"1. Vào **CRM -> Pipeline -> New**, chọn **Customer** là công ty **`{m['companies'][0][0]} - {ms}`** (khách đã mua ở C3 STT 1).",
        f"2. Tên cơ hội: **`Bán thêm {m['c5_upsell'][0]} - {ms}`**; ô **Tags** gõ và chọn/tạo Tag tên **`Upsell`**; chọn **Expected Closing** sau `15/12/2026`.",
        f"3. Bấm **New Quotation** -> chọn sản phẩm **`{m['c5_upsell'][1]}`** (sản phẩm khách CHƯA mua ở đơn C3) -> bấm **Confirm**.",
        "4. Quay lại cơ hội -> bấm **Won**.",
        "",
        "---",
        "",
        "## C6 · Chăm sóc sau bán — Tương đương Helpdesk bằng Project (`1,00đ`)",
        "1. Vào menu góc trái trên -> **Project** -> mở bảng **`Helpdesk - Chăm sóc sau bán`** -> bấm **New**.",
        f"2. Tiêu đề Task: **`{m['c6_issue']} - {ms}`** -> bấm mở chi tiết: chọn **Customer** là **`{m['companies'][0][0]} - {ms}`** (khách đã mua ở C3), chọn **Assignees = chính bạn**.",
        "3. Ở khung Chatter bên phải: bấm **Send message** soạn câu trả lời hướng dẫn cho khách.",
        "4. Kéo Task sang cột **`Đã giải quyết (Solved)`**.",
        "",
        "---",
        "",
        "## C7 · Tự động hóa bằng Automation Rule (`1,00đ`)",
        "1. Bật Developer Mode: vào **Settings** -> cuộn xuống cuối trang bấm **Activate the developer mode**.",
        "2. Vào **Settings -> Technical -> Automation -> Automation Rules -> New**:",
        f"   - **Name:** `Nhắc gọi lead mới - {ms}`",
        "   - **Model:** `Lead/Opportunity`",
        "   - **Trigger:** `On create`",
        f"   - **Apply on (Domain):** bấm *Edit Domain* -> chọn **`Name`** `contains` **`{ms}`**",
        f"   - **Actions To Do:** bấm *Add an action* -> chọn **`Create Activity`** *(KHÔNG dùng Execute Code)*: Type `Call`, Summary `Gọi lead mới - {ms}`, Due In `1 Days`, Specific User = **chính bạn** -> **Save & Close** -> **Save**.",
        f"3. **Test Rule:** Vào **CRM -> Leads -> New** tạo 1 Lead mới tên **`Khách kiểm tra tự động - {ms}`** -> bấm Save và kiểm tra cột Chatter tự động xuất hiện Activity **`Gọi lead mới - {ms}`**.",
        "",
        "---",
        "",
        "## C8 · Lưu 2 Favorite cá nhân (`0,80đ`)",
        f"1. Vào **CRM -> Pipeline**: giữ bộ lọc **My Pipeline**, bấm **Group By -> Stage** -> bấm mũi tên cạnh ô tìm kiếm -> **Favorites -> Save current search** -> đặt tên **`Pipeline của tôi - {ms}`** -> **KHÔNG tick Shared** -> **Save**.",
        f"2. Vào **Sales -> Reporting -> Sales**: chọn dạng **Pivot**, lọc **Salesperson = chính bạn**, nhóm dòng **Customer** -> **Favorites -> Save current search** -> đặt tên **`Doanh số theo khách hàng - {ms}`** -> **KHÔNG tick Shared** -> **Save**.",
        "",
        "> **Lưu ý cuối cùng trước khi đóng máy:** Không xóa bất kỳ bản ghi nào bạn vừa tạo; mở lại các cơ hội đang mở của bạn xem có chấm đỏ (Activity quá hạn) nào không thì bấm Mark Done (có Feedback) hoặc dời hạn sang sau `15/12/2026`, rồi nhắn nhóm trưởng chạy lệnh kiểm tra tự động!",
    ]
    return "\n".join(lines) + "\n"


INLINE_RE = re.compile(r"(\*\*.*?\*\*|\*[^*]+?\*|`[^`]+?`)")


def set_run_font(run, size_pt=12.5, bold=False, italic=False, color=COLOR_TEXT):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ["w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"]:
        rFonts.set(qn(attr), "Times New Roman")


def add_runs(p, text, sz=12.5, bold=False, italic=False, color=COLOR_TEXT):
    pos = 0
    for m in INLINE_RE.finditer(text):
        if m.start() > pos:
            r = p.add_run(text[pos:m.start()])
            set_run_font(r, sz, bold, italic, color)
        tok = m.group(0)
        if tok.startswith("**"):
            inner = tok[2:-2]
            if "`" in inner:
                add_runs(p, inner, sz, True, italic, color)
            else:
                set_run_font(p.add_run(inner), sz, True, italic, color)
        elif tok.startswith("`"):
            set_run_font(p.add_run(tok[1:-1]), sz, bold, italic, COLOR_BLUE)
        elif tok.startswith("*"):
            set_run_font(p.add_run(tok[1:-1]), sz, bold, True, color)
        pos = m.end()
    if pos < len(text):
        set_run_font(p.add_run(text[pos:]), sz, bold, italic, color)


def render_md_to_docx(md_text, out_docx):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin, sec.right_margin = Cm(2.0), Cm(1.8)
    sec.top_margin, sec.bottom_margin = Cm(1.8), Cm(1.8)
    doc.styles["Normal"].font.name = "Times New Roman"
    doc.styles["Normal"].font.size = Pt(12.5)

    lines = md_text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s or s == "---":
            i += 1
            continue
        if line.startswith("# "):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(6)
            add_runs(p, line[2:].strip().upper(), sz=15, bold=True, color=COLOR_PRIMARY)
            i += 1
            continue
        if line.startswith("## "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            add_runs(p, line[3:].strip(), sz=13.5, bold=True, color=COLOR_PRIMARY)
            p._p.get_or_add_pPr().append(
                parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="3" w:color="8F1D18"/></w:pBdr>')
            )
            i += 1
            continue
        if s.startswith("|"):
            t_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                t_lines.append(lines[i])
                i += 1
            rows = []
            for idx, tl in enumerate(t_lines):
                cells = [c.strip() for c in tl.strip().strip("|").split("|")]
                if idx == 1 and all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    continue
                rows.append(cells)
            tbl = doc.add_table(rows=len(rows), cols=len(rows[0]))
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            tbl._tbl.tblPr.append(
                parse_xml(
                    f'<w:tblBorders {nsdecls("w")}>'
                    f'<w:top w:val="single" w:sz="6" w:color="8F1D18"/>'
                    f'<w:bottom w:val="single" w:sz="6" w:color="8F1D18"/>'
                    f'<w:left w:val="single" w:sz="4" w:color="D6C7C4"/>'
                    f'<w:right w:val="single" w:sz="4" w:color="D6C7C4"/>'
                    f'<w:insideH w:val="single" w:sz="4" w:color="E5DCDA"/>'
                    f'<w:insideV w:val="single" w:sz="4" w:color="E5DCDA"/>'
                    f'</w:tblBorders>'
                )
            )
            for ri, rv in enumerate(rows):
                row = tbl.rows[ri]
                row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
                if ri == 0:
                    row._tr.get_or_add_trPr().append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
                for ci, val in enumerate(rv):
                    cell = row.cells[ci]
                    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                    cell._tc.get_or_add_tcPr().append(
                        parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="60" w:type="dxa"/><w:bottom w:w="60" w:type="dxa"/><w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tcMar>')
                    )
                    p = cell.paragraphs[0]
                    p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(0)
                    p.paragraph_format.line_spacing = 1.15
                    if ri == 0:
                        cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="8F1D18"/>'))
                        add_runs(p, val, sz=10.5, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
                    else:
                        if ri % 2 == 0:
                            cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="FAF7F5"/>'))
                        add_runs(p, val, sz=10.5)
            doc.add_paragraph().paragraph_format.space_after = Pt(2)
            continue
        if s.startswith(">"):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.35)
            p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(4)
            p._p.get_or_add_pPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="FAF8F7"/>'))
            p._p.get_or_add_pPr().append(
                parse_xml(f'<w:pBdr {nsdecls("w")}><w:left w:val="single" w:sz="20" w:space="8" w:color="8F1D18"/></w:pBdr>')
            )
            add_runs(p, s[1:].strip(), sz=11.5)
            i += 1
            continue
        m_sub = re.match(r"^\s{2,}[-*]\s+(.*)$", line)
        if m_sub:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(1.1)
            p.paragraph_format.first_line_indent = Cm(-0.3)
            p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(1.5)
            add_runs(p, "◦ " + m_sub.group(1), sz=12)
            i += 1
            continue
        m_num = re.match(r"^(\d+\.)\s+(.*)$", s)
        if m_num:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.65)
            p.paragraph_format.first_line_indent = Cm(-0.4)
            p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(2)
            set_run_font(p.add_run(m_num.group(1) + " "), 12.5, True, False, COLOR_PRIMARY)
            add_runs(p, m_num.group(2), sz=12.5)
            i += 1
            continue
        p = doc.add_paragraph()
        p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(2)
        add_runs(p, s, sz=12.5)
        i += 1

    doc.save(out_docx)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    env_secrets = []
    if os.path.exists(ENV_PATH):
        for l in open(ENV_PATH, encoding="utf-8"):
            s = l.strip()
            if not s or s.startswith("#") or "=" not in s:
                continue
            k, v = s.split("=", 1)
            v = v.strip().strip('"').strip("'")
            if any(t in k.upper() for t in ["PASS", "SECRET", "KEY", "TOKEN"]) and len(v) >= 6:
                env_secrets.append((k.strip(), v))

    for m in MEMBERS:
        md = build_member_md(m)
        md_path = os.path.join(OUT_DIR, f"PHIEU_{m['slug']}.md")
        docx_path = os.path.join(OUT_DIR, f"PHIEU_{m['slug']}.docx")
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(md)
        render_md_to_docx(md, docx_path)

        # Zero-Leak check on both MD and DOCX XML
        with zipfile.ZipFile(docx_path) as z:
            xml = "".join(z.read(n).decode("utf-8", errors="ignore") for n in z.namelist() if n.startswith("word/") and n.endswith(".xml"))
        for k, v in env_secrets:
            assert v not in md and v not in xml, f"SECRET LEAK {k} in {m['slug']}"
        print(f"Generated & verified Zero-Leak: PHIEU_{m['slug']}.md + .docx ({os.path.getsize(docx_path)} bytes)")


if __name__ == "__main__":
    main()
