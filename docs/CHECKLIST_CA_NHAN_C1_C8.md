# Hướng Dẫn Cài Đặt & Làm Bài Cá Nhân (`C1–C8`) — Nhóm 06 (UIT)

Tài liệu này dành cho cả 4 thành viên **Nhóm 06** (Lớp `EC213.R12`, GV hướng dẫn: ThS. Văn Đức Sơn Hà) để tự chạy Odoo 18 Community trên máy cá nhân và thực hiện đầy đủ phần bài làm cá nhân (`C1 -> C8`, chiếm 30% điểm đồ án).

> **Lưu ý quan trọng trước khi bắt đầu:**
> - Toàn bộ dữ liệu sản phẩm (36 mã trầm hương đã có đơn giá), tài khoản 4 thành viên, bảng giai đoạn Pipeline, Đội kinh doanh và Dự án CSKH đã được chuẩn bị sẵn trong file `crm_thanhhang_base_C1_C8.zip`.
> - Bạn **PHẢI tự tay bấm và tạo dữ liệu trên giao diện web Odoo** bằng tài khoản email `@gm.uit.edu.vn` của chính mình. Tuyệt đối không import Excel/CSV, không làm hộ hoặc chép database của bạn khác.

---

## Phần 1 · Thông Tin Tài Khoản & Quy Ước Bắt Buộc

Mỗi thành viên phải dùng đúng **tài khoản đăng nhập**, **hậu tố đặt tên** và **miền email khách hàng** của riêng mình trong bảng sau:

| Thành viên | MSSV | Email đăng nhập Odoo | Mật khẩu khởi điểm | Hậu tố đặt tên bắt buộc | Miền email khách hàng |
| :--- | :--- | :--- | :--- | :--- | :--- |
| La Vi Nhân Tài | `24521546` | `24521546@gm.uit.edu.vn` | `ThanhHang@2026` | ` - 24521546` | `@24521546.example.com` |
| Nguyễn Chí Hiếu | `24520499` | `24520499@gm.uit.edu.vn` | `ThanhHang@2026` | ` - 24520499` | `@24520499.example.com` |
| Chu Huỳnh Khánh An | `24520038` | `24520038@gm.uit.edu.vn` | `ThanhHang@2026` | ` - 24520038` | `@24520038.example.com` |
| Ngụy Trọng Phúc | `24521383` | `24521383@gm.uit.edu.vn` | `ThanhHang@2026` | ` - 24521383` | `@24521383.example.com` |

- **Master Password** (dùng khi Restore / Backup database): `admin123`
- **Địa chỉ quản lý Database**: `http://localhost:8069/web/database/manager`
- **Địa chỉ đăng nhập làm bài**: `http://localhost:8069/web/login`

---

## Phần 2 · Cài Đặt & Bật Odoo 18 Trên Máy Cá Nhân (Không Cần Gõ Lệnh)

### Bước 1: Cài phần mềm Docker Desktop (chỉ làm 1 lần đầu)
1. Tải **Docker Desktop** tại trang chính thức `https://www.docker.com/products/docker-desktop/` (chọn bản **Windows** hoặc **Mac Apple Silicon / Intel** đúng máy của bạn).
2. Mở file vừa tải và bấm **OK / Next** liên tục để cài đặt bình thường (giữ nguyên tùy chọn mặc định *Use WSL 2 instead of Hyper-V* trên Windows).
3. Nếu máy yêu cầu khởi động lại (**Restart**), hãy khởi động lại máy.
4. Mở ứng dụng **Docker Desktop** từ Start Menu (Windows) hoặc Applications (Mac). Đợi khoảng 20–30 giây đến khi góc dưới bên trái hiện chữ **Engine running** màu xanh (biểu tượng con cá voi đứng yên).

### Bước 2: Giải nén bộ bàn giao
1. Tải file `ban_giao_ca_nhan_C1_C8.zip` từ nhóm trưởng.
2. Nhấn chuột phải chọn **Extract All...** (hoặc **Extract Here**) vào một thư mục tên ngắn, không dấu (ví dụ `D:\OdooCaNhan` trên Windows).
3. Kiểm tra bên trong thư mục có đủ các file: `1_BAT_ODOO.bat`, `2_TAT_ODOO.bat`, `crm_thanhhang_base_C1_C8.zip`, `docker-compose.yml` và thư mục `config/`.

### Bước 3: Bấm đúp chạy Odoo 18
- **Trên Windows:** Bấm đúp vào file `1_BAT_ODOO.bat`.
  - Lần chạy đầu tiên sẽ mất khoảng **2 đến 5 phút** để Docker tự tải hệ thống Odoo 18 và PostgreSQL về máy. Từ lần thứ hai trở đi chỉ mất khoảng 5–10 giây.
  - Khi xong, trình duyệt sẽ tự động mở trang `http://localhost:8069/web/database/manager`.
- **Trên macOS:** Bấm đúp vào `start_mac.command`. Nếu máy báo chưa có quyền chạy file, mở Terminal tại thư mục đó gõ đúng 1 dòng `chmod +x start_mac.command` rồi bấm đúp lại.

### Bước 4: Cách tắt máy hôm nay và mở lại hôm sau
- Khi chưa làm xong bài mà muốn tắt máy hoặc giải phóng RAM: bấm đúp file `2_TAT_ODOO.bat`.
- Toàn bộ bài làm của bạn vẫn nằm an toàn trong ổ đĩa Docker. Hôm sau chỉ cần mở **Docker Desktop** rồi bấm đúp lại `1_BAT_ODOO.bat` và vào `http://localhost:8069` làm tiếp (không cần Restore lại).

---

## Phần 3 · Khôi Phục Dữ Liệu Mẫu (`Restore Database`) & Đăng Nhập

Tại trang `http://localhost:8069/web/database/manager`, bấm nút **Restore Database** (nằm phía dưới cùng):

1. **Master Password:** gõ `admin123`
2. **File:** bấm nút **Choose File** -> chọn file `crm_thanhhang_base_C1_C8.zip` nằm ngay trong thư mục vừa giải nén.
3. **Database Name:** gõ `crm_canhan_<MSSV>` (viết liền, không dấu, ví dụ: `crm_canhan_24520499`).
4. **Tick chọn ô:** `This database is a copy` *(bắt buộc)*.
5. Bấm **Continue** và đợi khoảng 15–30 giây (không bấm F5 khi trình duyệt đang xoay).

Khi màn hình chuyển sang trang đăng nhập:
- Nhập **Email**: đúng email `@gm.uit.edu.vn` của bạn trong bảng ở Phần 1.
- Nhập **Password**: `ThanhHang@2026`.
- Bấm **Log in** để bắt đầu làm bài.

---

## Phần 4 · Hướng Dẫn Chi Tiết Từng Mục `C1 -> C8` (Tổng 10,00 Điểm)

> **Quy tắc chung cho toàn bài:** Bất kỳ công ty, người liên hệ, cơ hội, ticket hay automation rule nào do bạn tạo đều phải có đuôi **` - <MSSV>`** (có dấu cách trước và sau dấu gạch ngang) và dùng email khách hàng dạng **`tenkhach@<MSSV>.example.com`**.

### C1 · Chuẩn bị hồ sơ và dữ liệu khách hàng (`1,00 điểm`)
1. **Hồ sơ cá nhân (`0,15đ`):**
   - Bấm vào tên / ảnh đại diện của bạn ở góc trên bên phải -> chọn **My Preferences**.
   - Kiểm tra xem đã có **Avatar** chưa (nếu chưa có thì bấm biểu tượng bút chì trên khung ảnh để tải 1 ảnh đại diện lên).
   - Tại ô **Timezone**, chọn `Asia/Ho_Chi_Minh`.
   - Tại ô **Email Signature**, nhập chữ ký có đầy đủ Họ tên và MSSV của bạn (ví dụ: `Trân trọng, Nguyễn Chí Hiếu - MSSV: 24520499`) -> bấm **Save**.
2. **Tạo 3 công ty khách hàng (`0,35đ + 0,15đ`):**
   - Bấm menu góc trái trên cùng (4 ô vuông) -> **Contacts** -> bấm nút **New**.
   - Ở đầu form, tick chọn **Company**.
   - **Name:** `<Tên công ty> - <MSSV>` (ví dụ: `Công ty Nội thất An Lạc - 24520499`).
   - **Phone:** nhập 1 số điện thoại giả định (ví dụ `0901234501`).
   - **Email:** `lienhe.anlac@<MSSV>.example.com`.
   - **City:** ví dụ `TP. Hồ Chí Minh`.
   - Chuyển xuống tab **Sales & Purchase** -> tại ô **Salesperson**, chọn **chính tên bạn** -> bấm biểu tượng đám mây lưu (**Save**) hoặc quay ra danh sách.
   - Lặp lại đủ **3 công ty** khác nhau (đều có đuôi ` - <MSSV>`).
3. **Thêm 2 người liên hệ cho mỗi công ty (`0,35đ`):**
   - Mở lại từng công ty vừa tạo ở bước 2 -> chọn tab **Contacts & Addresses** -> bấm **Add**.
   - Chọn **Contact** (cá nhân) -> nhập:
     - **Contact Name:** `<Họ tên> - <MSSV>` (ví dụ: `Trần Minh Quân - 24520499`).
     - **Job Position:** ví dụ `Trưởng phòng Mua hàng`.
     - **Email:** `quan.tm@<MSSV>.example.com`.
     - **Phone / Mobile:** nhập 1 số điện thoại bất kỳ.
   - Bấm **Save & New** để thêm người thứ 2 cho công ty đó, rồi **Save & Close**.
   - Làm đủ cho **cả 3 công ty** (tổng cộng 6 người liên hệ).

### C2 · Tiếp nhận và đánh giá Lead (`1,70 điểm`)
1. **Tạo 6 Lead bằng tay (`0,50đ`):**
   - Mở menu **CRM -> Leads -> New** *(nếu chưa thấy mục Leads, vào CRM -> Configuration -> Settings -> tick chọn mục Leads -> Save)*.
   - Nhập đủ thông tin cho từng Lead (tổng cộng **6 Lead**):
     - **Opportunity / Lead Name:** `<Nhu cầu mua trầm> - <MSSV>` (ví dụ: `Đặt hộp quà nhang trầm biếu Tết - 24520499`).
     - **Contact Name:** `<Tên khách> - <MSSV>`.
     - **Email:** `khach1@<MSSV>.example.com`.
     - **Phone:** nhập số điện thoại giả định.
     - **Salesperson:** chọn chính bạn.
     - **Tags:** gắn ít nhất **1 Tag** (ví dụ `Khách lẻ VIP` hoặc `Quà tặng`).
     - Mở tab **Extra Information**, tại ô **Source** chọn nguồn bất kỳ (ví dụ `Facebook`, `Website WordPress`...).
2. **Gửi Email tới Alias tự tạo Lead (`0,35đ`):**
   - Để giữ bảo mật cho nhóm trưởng, database mẫu đã gỡ mật khẩu Gmail khỏi máy chủ mail. Bạn thực hiện kiểm thử nhận email theo 3 bước ngắn sau:
     - *Bước a:* Bật Developer Mode (**Settings** -> kéo xuống cuối trang bấm **Activate the developer mode**).
     - *Bước b:* Vào **Settings -> Technical -> Email -> Incoming Mail Servers** -> mở dòng `Gmail Incoming (Trầm Hương Thanh Hằng)`. Thay **Username** bằng Gmail cá nhân của bạn và nhập **App Password** (16 ký tự tạo trong mục *Bảo mật -> Xác minh 2 bước -> Mật khẩu ứng dụng* của Google Account), tick **Active** -> bấm **Test & Confirm**.
     - *Bước c:* Dùng hộp thư `@gm.uit.edu.vn` gửi 1 email tới chính Gmail bạn vừa điền, đặt **Tiêu đề** dạng `Tư vấn chuỗi trầm - <MSSV>`. Sau đó bấm nút **Fetch Now** trên Odoo -> vào **CRM -> Leads** kiểm tra đã xuất hiện Lead mới -> gán **Salesperson = bạn**.
     - *(Quan trọng)* Sau khi có Lead từ email xong, hãy quay lại Incoming Mail Server vừa chỉnh -> **xóa ô Password**, bỏ tick **Active** và bấm Save để không lưu mật khẩu Gmail cá nhân của bạn vào file nộp bài.
3. **Lên lịch 6 Activity Call (`0,15đ`):**
   - Mở lần lượt cả 6 Lead vừa tạo ở bước 1 -> bấm **Schedule Activity** (ở góc trên cột Chatter bên phải) -> **Activity Type = `Call`**, nhập Summary ngắn -> bấm **Schedule**.
4. **Chuyển 4 Lead thành Cơ hội (`0,35đ`):**
   - Mở **4 Lead** trong số 6 Lead ở bước 1 -> bấm nút **Convert to Opportunity** ở góc trái trên.
   - Với **ít nhất 1 Lead**: ở phần Customer, chọn **Link to an existing customer** -> chọn 1 công ty bạn đã tạo ở **C1**.
   - Với các Lead còn lại: chọn **Create a new customer** -> kiểm tra **Salesperson = bạn** -> bấm **Create Opportunity**.
5. **Đánh dấu Lost 2 Lead còn lại (`0,35đ`):**
   - Mở **2 Lead** còn lại khi chúng vẫn đang ở dạng Lead -> bấm nút **Lost** ở góc trái trên -> chọn 1 **Lost Reason** bất kỳ -> bấm **Submit**.

### C3 · Bán hàng thành công: Từ cơ hội đến thu tiền (`2,50 điểm`)
Chọn **2 cơ hội** bạn vừa chuyển từ Lead ở mục `C2` (bước 4) và làm đầy đủ **9 thao tác** dưới đây cho **CẢ HAI CƠ HỘI**:

1. **Điền thông tin cơ hội (`0,30đ`):** Nhập `Expected Revenue > 0` (ví dụ `5000000`), ở `Expected Closing` chọn ngày **sau `15/12/2026`** (để không bị tính quá hạn), chọn **Priority >= 1 sao**, kiểm tra **Salesperson = bạn** và có **Sales Team**.
2. **Kéo thả qua >= 3 giai đoạn (`0,35đ`):** Vào **CRM -> Pipeline** (giao diện Kanban) -> kéo thả lần lượt từng cơ hội qua ít nhất **3 cột giai đoạn khác nhau** (ví dụ: `Mới tiếp nhận` -> `Đang tư vấn` -> `Đã gửi báo giá` -> `Thương lượng`).
3. **Tạo cuộc hẹn Calendar (`0,15đ`):** Mở cơ hội -> bấm nút thông minh **Meeting** ở góc trên bên phải của form -> bấm tạo lịch hẹn trên màn hình Lịch -> tại ô **Attendees**, thêm người liên hệ của khách hàng -> Save.
4. **Chatter (`0,35đ`):** Quay lại cơ hội, nhìn sang cột Chatter bên phải -> bấm **Log note** viết ít nhất 1 ghi chú nội bộ (`Log`); sau đó bấm **Send message** gửi ít nhất 1 tin nhắn cho khách.
5. **Hoàn thành Activity (`0,35đ`):** Ở phần *Planned Activities* trong Chatter, bấm **Mark Done** trên Activity đã tạo -> **BẮT BUỘC gõ nội dung phản hồi vào ô Feedback** trước khi bấm **Done** (hoặc *Done & Schedule Next* nếu muốn).
6. **Báo giá có chiết khấu & Gửi Email (`0,35đ`):** Bấm nút **New Quotation** ở góc trái trên cơ hội -> tại tab *Order Lines* bấm **Add a product** chọn ít nhất **2 dòng sản phẩm trầm hương** -> nhập **Discount % > 0** (ví dụ `5` hoặc `10`) ở ít nhất 1 dòng -> bấm **Send by Email** (nếu máy chưa điền mật khẩu Gmail ở `Outgoing Mail Servers`, bạn có thể điền App Password tạm để gửi như bước C2 rồi xóa đi, hoặc xác nhận cửa sổ gửi để lưu lịch sử gửi trên Chatter).
7. **Chốt đơn & Xuất hóa đơn (`0,35đ`):** Bấm **Confirm** để chuyển Quotation thành Sales Order -> bấm **Create Invoice** -> chọn *Regular invoice* -> **Create Draft Invoice** -> bấm **Confirm** trên hóa đơn để chuyển sang trạng thái **Posted**.
8. **Ghi nhận thanh toán (`0,30đ`):** Ngay trên hóa đơn đã `Posted`, bấm nút **Register Payment** -> kiểm tra số tiền và bấm **Create Payment** để hóa đơn chuyển thành nhãn **In Payment** hoặc **Paid**.
9. **Đánh dấu Thắng (`0,35đ`):** Bấm vào đường dẫn quay lại cơ hội gốc -> bấm nút màu xanh **Won**.

### C4 · Cơ hội thất bại và nuôi dưỡng lại (`1,00 điểm`)
Chọn **1 cơ hội thứ 3** ở mục `C2` (khác 2 cơ hội vừa làm Won ở C3):
1. Bấm **New Quotation** -> thêm ít nhất 1 sản phẩm -> bấm **Send by Email**.
2. Quay lại cơ hội đó -> bấm **Lost** -> chọn **Lost Reason** và nhập nội dung **Closing Note** giải thích lý do -> **Submit** (`0,35đ`).
3. Vào **CRM -> Pipeline**, ở thanh tìm kiếm chọn bộ lọc **Lost** -> mở lại cơ hội vừa đánh dấu thua -> bấm nút **Restore** (`0,35đ`).
4. Ngay trên cơ hội vừa khôi phục, bấm **Schedule Activity** (`0,30đ`):
   - **Summary:** gõ chính xác **`Liên hệ lại - <MSSV>`** (chỉ thay `<MSSV>` bằng mã của bạn).
   - **Due Date:** chọn ngày cách ngày hiện tại **ít nhất 30 ngày** (ví dụ sang tháng 01/2027) -> bấm **Schedule**.

### C5 · Bán thêm (Upsell) cho khách hàng cũ (`1,00 điểm`)
1. Chọn lại **1 khách hàng đã mua hàng thành công** ở mục `C3`.
2. Vào **CRM -> Pipeline -> New**, tạo **1 cơ hội mới** gắn đúng **Customer** đó (`0,30đ`):
   - **Opportunity:** `Bán thêm <tên sản phẩm> - <MSSV>` (ví dụ: `Bán thêm Lư xông trầm đồng - 24520499`).
   - **Tags:** gõ và chọn/tạo Tag tên chính xác là **`Upsell`**.
   - **Expected Closing:** chọn ngày sau `15/12/2026`.
3. Bấm **New Quotation** từ cơ hội này -> chọn **ít nhất 1 sản phẩm mà khách hàng đó CHƯA từng mua** trong đơn C3 -> bấm **Confirm** (`0,40đ`).
4. Quay lại cơ hội Upsell -> bấm **Won** (`0,30đ`).

### C6 · Chăm sóc sau bán — Tương đương Helpdesk trên Community (`1,00 điểm`)
Vì Odoo 18 Community không có ứng dụng Helpdesk của bản Enterprise, nhóm sử dụng ứng dụng **Project** (dự án `Chăm sóc sau bán & Hỗ trợ khách hàng`) làm Ticket tương đương theo hướng dẫn của giảng viên:
1. Vào menu góc trái trên -> **Project** -> mở dự án **`Chăm sóc sau bán & Hỗ trợ khách hàng`** -> bấm **New** (`0,35đ`):
   - **Task Title:** `<Vấn đề hỗ trợ> - <MSSV>` (ví dụ: `Hướng dẫn bảo quản vòng trầm 108 hạt - 24520499`).
   - Bấm mở chi tiết Task -> tại ô **Customer** chọn khách hàng (hoặc người liên hệ) đã mua ở **C3**; tại ô **Assignees** chọn **chính bạn**.
2. Ở cột Chatter bên phải của Task: bấm **Send message** soạn câu trả lời hướng dẫn cho khách (`0,15đ`).
3. Kéo thả Task sang cột **`Đã giải quyết (Solved)`** (`0,50đ`).

### C7 · Tự động hóa bằng Automation Rule (`1,00 điểm`)
1. Bật Developer Mode (nếu chưa bật): vào **Settings** -> cuộn xuống cuối trang bấm **Activate the developer mode**.
2. Vào **Settings -> Technical -> Automation -> Automation Rules -> New** (`0,35đ`):
   - **Name:** `Nhắc gọi lead mới - <MSSV>`
   - **Model:** chọn `Lead/Opportunity`
   - **Trigger:** `On create`
   - **Apply on:** bấm *Edit Domain* -> thêm điều kiện **`Name` `contains` `<MSSV>`** (chỉ nhập mã số sinh viên của bạn, không nhập dấu ngoặc nhọn).
   - Tại bảng **Actions To Do**, bấm **Add an action** -> chọn **Type = `Create Activity`** (TUYỆT ĐỐI KHÔNG chọn *Execute Code*):
     - **Activity Type:** `Call`
     - **Summary:** `Gọi lead mới - <MSSV>`
     - **Due In:** `1` `Days`
     - **User Type / Responsible:** chọn **Specific User** -> chọn **chính bạn** -> Save & Close.
   - Bấm **Save** lưu Automation Rule.
3. **Kiểm chứng Rule hoạt động (`0,65đ`):** Vào **CRM -> Leads -> New**, tạo thử **1 Lead mới** tên có đuôi ` - <MSSV>` (ví dụ `Khách hỏi vòng trầm 12mm - 24520499`) -> bấm Save và quan sát cột Chatter bên phải: Activity `Gọi lead mới - <MSSV>` phải tự động xuất hiện ngay lập tức.

### C8 · Báo cáo cá nhân — Favorite riêng (`0,80 điểm`)
1. **Favorite Pipeline (`0,40đ`):** Vào **CRM -> Pipeline** -> thanh tìm kiếm giữ bộ lọc **My Pipeline**, bấm **Group By -> Stage** -> bấm mũi tên nhỏ cạnh ô Search chọn **Favorites -> Save current search**:
   - Nhập tên chính xác: **`Pipeline của tôi - <MSSV>`**
   - **KHÔNG tick** ô *Shared* -> bấm **Save**.
2. **Favorite Báo cáo Doanh số (`0,40đ`):** Vào **Sales -> Reporting -> Sales** -> chọn biểu tượng bảng **Pivot** ở góc phải trên -> thanh tìm kiếm bấm **Filters -> Add Custom Filter** lọc `Salesperson = chính bạn` -> bấm **Rows -> Customer** -> bấm mũi tên cạnh ô Search chọn **Favorites -> Save current search**:
   - Nhập tên chính xác: **`Doanh số theo khách hàng - <MSSV>`**
   - **KHÔNG tick** ô *Shared* -> bấm **Save**.

---

## Bảng Tự Kiểm Tra Số Lượng Trước Khi Xuất File

| Mục | Danh sách cần thấy khi lọc tên / `<MSSV>` | Số lượng tối thiểu |
| :--- | :--- | :--- |
| **C1** | Công ty (`Company`) có đuôi ` - <MSSV>` | `3` công ty |
| **C1** | Người liên hệ (`Individual`) dưới 3 công ty trên | `6` người (`2` người/công ty) |
| **C2** | Lead/Cơ hội được tạo + chuyển đổi + email + test C7 | Đủ `4` Opportunity + `2` Lost Lead + `1` Email Lead + `1` Test Lead C7 |
| **C3** | Cơ hội `Won` kèm Báo giá `Confirm`, Hóa đơn `Paid/In Payment`, Meeting, Chatter | `2` bộ hoàn chỉnh |
| **C4** | Cơ hội từng `Lost` có Closing Note -> `Restore` -> Activity `Liên hệ lại - <MSSV>` (>= 30 ngày) | `1` cơ hội |
| **C5** | Cơ hội mới gắn tag `Upsell` -> Đơn bán sản phẩm mới -> `Won` | `1` bộ |
| **C6** | Task trong Project `Chăm sóc sau bán & Hỗ trợ khách hàng` ở cột `Đã giải quyết (Solved)` | `1` task |
| **C7** | Automation Rule `Nhắc gọi lead mới - <MSSV>` (`On create`, không code) | `1` rule |
| **C8** | Private Favorite (không Shared) tại CRM Pipeline & Sales Reporting | `2` favorites |

> **Nhắc lại:** Kiểm tra không còn Activity nào bị chấm đỏ (quá hạn) trên các cơ hội đang mở và chắc chắn đã xóa mọi App Password Gmail cá nhân khỏi `Incoming/Outgoing Mail Server` trước khi sang Phần 5.

---

## Phần 5 · Xuất File Nộp Thầy (`Backup Database`) & Xử Lý 6 Lỗi Thường Gặp

### Cách xuất file `Nhom06_<MSSV>_CaNhan.zip`
1. Mở trình duyệt vào lại địa chỉ: `http://localhost:8069/web/database/manager`.
2. Tìm đúng dòng tên database **`crm_canhan_<MSSV>`** của bạn -> bấm nút **Backup** ở bên phải.
3. Ô **Master Password** gõ `admin123`.
4. Ô **Backup Format** giữ nguyên **`zip (includes filestore)`** -> bấm **Backup**.
5. Chờ trình duyệt tải file `.zip` về (khoảng 9–12 MB), đổi tên file thành **`Nhom06_<MSSV>_CaNhan.zip`** (ví dụ `Nhom06_24520499_CaNhan.zip`) rồi gửi lại cho nhóm trưởng để tổng hợp nộp giảng viên.

### 6 lỗi thường gặp và cách tự sửa
1. **Bấm `1_BAT_ODOO.bat` báo *"Docker Desktop chưa được mở"*:**
   - Mở Docker Desktop trong Start Menu trước, đợi chữ **Engine running** hiện lên góc dưới trái rồi mới bấm đúp lại `1_BAT_ODOO.bat`.
2. **Docker Desktop báo lỗi *WSL 2 installation is incomplete*:**
   - Bấm Start -> gõ `PowerShell` -> chuột phải chọn **Run as administrator** -> gõ `wsl --update` rồi Enter, chờ chạy xong và mở lại Docker Desktop.
3. **Không vào được `localhost:8069` hoặc báo *cổng 8069 đang bị chiếm*:**
   - Kiểm tra xem trước đó bạn có cài sẵn Odoo Windows (bản `.exe`) đang chạy nền không: mở *Services* trên Windows, tìm service tên `odoo-server-18.0` -> Stop nó đi, rồi chạy lại `1_BAT_ODOO.bat`.
4. **Mục Restore Database báo lỗi *Database already exists*:**
   - Vì bạn đã Restore tên `crm_canhan_<MSSV>` trước đó rồi. Nếu muốn làm tiếp bài cũ, chỉ cần vào thẳng `http://localhost:8069/web/login` (không cần Restore lại). Nếu muốn làm lại từ đầu, bấm **Delete** xóa DB cũ (nhập Master Password `admin123`) rồi mới Restore lại.
5. **Không tìm thấy `Settings -> Technical -> Automation Rules` ở mục C7:**
   - Do chưa bật Developer Mode. Vào **Settings** -> cuộn xuống dưới cùng trang bấm chữ xanh **Activate the developer mode**, trang web sẽ tự tải lại và hiện menu **Technical** trên thanh trên cùng.
6. **Tạo Automation Rule ở C7 nhưng khi tạo Lead mới không thấy Activity tự sinh:**
   - Kiểm tra lại ô **Apply on** trong Rule: điều kiện phải là `Name` -> `contains` -> nhập đúng dãy số `<MSSV>` (không được thừa dấu cách hoặc gõ thêm chữ `MSSV:`). Lead mới tạo cũng phải có đúng `<MSSV>` trong tên.
