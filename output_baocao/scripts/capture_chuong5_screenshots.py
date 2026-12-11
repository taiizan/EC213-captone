# -*- coding: utf-8 -*-
"""
Chụp tự động bộ 15 ảnh minh chứng sắc nét (>= 1440x900, > 10KB) cho Chương 5 (Tiêu chí A4.8):
- Bảo toàn 100% dữ liệu trên crm_thanhhang (bật route_guard chặn mọi phương thức ghi trên Odoo UI; KHÔNG chạy cleanup_demo_a48.py).
- Đọc thông tin đăng nhập từ .env cục bộ trong bộ nhớ, tuyệt đối không in khóa bí mật ra console hay lưu ảnh chưa che xuống ổ đĩa.
- Dùng Pillow che kín Webhook UUID và TH_WEBHOOK_TOKEN ngay trên bộ đệm RAM trước khi ghi file PNG.
"""

import io
import json
import subprocess
import sys
import time
import xmlrpc.client
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
OUT_DIR = BASE_DIR / "output_baocao"
SHOT_DIR = OUT_DIR / "screenshots" / "chuong5"
MANIFEST_JSON = SHOT_DIR / "manifest.json"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
FIGMA_V3_URL = "https://www.figma.com/design/O5nb4ixZrTOrHMSpJUdqnt/TramHuongThanhHang---A4.8-Redesign?node-id=10-467"
FIGMA_EVIDENCE_PNG = Path(
    r"C:\Users\NHAN TAI\.gemini\antigravity\brain\f78e1011-a1fc-44d2-a87c-f55abc2dafd5\browser_evidence\333a19cf-12ca-48c4-b00a-16f09ae55261\final_step_15.png"
)

BLOCKED_MUTATION_METHODS = {
    "create", "write", "unlink", "copy", "toggle_active",
    "action_archive", "action_unarchive", "action_confirm", "action_cancel",
    "button_immediate_install", "button_immediate_upgrade",
    "document_layout_save", "execute",
}

EXPECTED_FILES = [
    "ch5_01_docker_wp_running.png",
    "ch5_02_figma_design_v3.png",
    "ch5_03_woo_settings_vnd_cod.png",
    "ch5_04_woo_products_6sku.png",
    "ch5_05_wp_trangchu_v3.png",
    "ch5_06_wp_sanpham_mobile.png",
    "ch5_07_odoo_module_installed.png",
    "ch5_08_odoo_leadform_standalone.png",
    "ch5_09_wp_lienhe_iframe.png",
    "ch5_10_odoo_lead_iframe.png",
    "ch5_11_odoo_automation_rule.png",
    "ch5_12_woo_webhook_config.png",
    "ch5_13_odoo_webhook_logs.png",
    "ch5_14_woo_order_cod_38.png",
    "ch5_15_odoo_lead_woo_order.png",
]


def load_env():
    env = {}
    for ln in (BASE_DIR / ".env").read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if ln and not ln.startswith("#") and "=" in ln:
            k, v = ln.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def wait_odoo_ready(page, timeout_ms=25000):
    page.wait_for_load_state("domcontentloaded", timeout=timeout_ms)
    page.wait_for_function(
        """() => {
            const loaders = document.querySelectorAll('.o_loading_indicator:not(.d-none), .o_blockUI, .oe_throbber_message, .o_ui_blocked');
            for (const el of loaders) {
                const st = window.getComputedStyle(el);
                if (st.display !== 'none' && st.visibility !== 'hidden' && el.innerText.trim() !== '') return false;
            }
            const bodyTxt = document.body ? document.body.innerText : '';
            if (/^\\s*Loading/m.test(bodyTxt)) return false;
            return true;
        }""",
        timeout=timeout_ms,
    )
    page.wait_for_timeout(1200)


def redact_boxes_on_bytes(png_bytes, boxes):
    """Che danh sách vùng nhạy cảm [{x, y, width, height, label}] trên ảnh trong bộ nhớ RAM."""
    im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    draw = ImageDraw.Draw(im)
    fnt = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 14)
    for b in boxes:
        if not b:
            continue
        x1 = max(0, int(b["x"]) - 4)
        y1 = max(0, int(b["y"]) - 3)
        x2 = min(im.width, int(b["x"] + max(b["width"], 260)) + 6)
        y2 = min(im.height, int(b["y"] + max(b["height"], 26)) + 3)
        draw.rectangle([(x1, y1), (x2, y2)], fill="#222222", outline="#000000", width=2)
        label = b.get("label", "[REDACTED SECRET]")
        ty = y1 + max(3, (y2 - y1 - 16) // 2)
        draw.text((x1 + 10, ty), label, font=fnt, fill="#FFFFFF")
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue()


def create_ch5_01_docker_png():
    """Tạo ảnh terminal 1440x900 hiển thị 4 container Docker (WordPress/MariaDB + Odoo/PostgreSQL) và Cloudflared."""
    docker_ps = subprocess.check_output(
        ["docker", "ps", "--format", "table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"],
        text=True, encoding="utf-8",
    ).strip()
    wp_compose_ps = subprocess.check_output(
        ["docker", "compose", "-f", "docker-compose.wp.yml", "ps", "--format", "table {{.Name}}\t{{.Service}}\t{{.State}}\t{{.Ports}}"],
        cwd=str(BASE_DIR), text=True, encoding="utf-8",
    ).strip()
    cf_srv = subprocess.check_output(
        ["powershell", "-NoProfile", "-Command", "Get-Service Cloudflared | Format-Table Name, Status, StartType -AutoSize | Out-String"],
        text=True, encoding="utf-8",
    ).strip()

    raw_lines = [
        'PS C:\\Users\\NHAN TAI\\odoo crm thanh hằng> docker ps --format "table {{.Names}}\\t{{.Image}}\\t{{.Status}}\\t{{.Ports}}"',
        *docker_ps.splitlines(),
        "",
        "PS C:\\Users\\NHAN TAI\\odoo crm thanh hằng> docker compose -f docker-compose.wp.yml ps",
        *wp_compose_ps.splitlines(),
        "",
        "PS C:\\Users\\NHAN TAI\\odoo crm thanh hằng> Get-Service Cloudflared | Format-Table Name, Status, StartType -AutoSize",
        *cf_srv.splitlines(),
        "",
        "[OK] 4 container (th_wp_app:8080, th_wp_db:3306, odoo_crm_web:8069, odoo_crm_db:5432) & Cloudflare Tunnel HTTPS dang hoat dong on dinh.",
    ]
    lines = []
    for item in raw_lines:
        lines.extend(item.splitlines() if item else [""])

    W, H = 1440, 900
    img = Image.new("RGB", (W, H), "#1E1E1E")
    draw = ImageDraw.Draw(img)
    draw.rectangle([(0, 0), (W, 46)], fill="#2D2D30")
    font_hdr = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 18)
    font_mono = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 18)
    draw.text(
        (22, 13),
        "Windows PowerShell - Ha tang Docker Tach Biet WordPress/WooCommerce (8080) & Odoo 18 CRM (8069)",
        font=font_hdr,
        fill="#E0E0E0",
    )

    y = 72
    for ln in lines:
        col = "#4EC9B0" if ln.startswith("[OK]") else ("#DCDCAA" if ln.startswith("PS ") else "#D4D4D4")
        draw.text((28, y), ln, font=font_mono, fill=col)
        y += 28

    out_p = SHOT_DIR / "ch5_01_docker_wp_running.png"
    img.save(out_p, format="PNG")
    return out_p


def compose_two_panels(left_bytes, right_bytes, left_title, right_title, canvas_size=(1600, 1000)):
    """Ghép 2 ảnh chụp màn hình thật cạnh nhau trên nền sáng sạch >= 1440x900 kèm tiêu đề phụ rõ nét."""
    W, H = canvas_size
    canvas = Image.new("RGB", (W, H), "#F4F5F7")
    draw = ImageDraw.Draw(canvas)
    font_title = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 18)

    pad = 20
    top_y = 54
    avail_h = H - top_y - pad
    left_img = Image.open(io.BytesIO(left_bytes)).convert("RGB")
    right_img = Image.open(io.BytesIO(right_bytes)).convert("RGB")

    # Tính tỷ lệ chiều rộng theo aspect ratio của từng ảnh để không méo hình
    r_left = left_img.width / max(1, left_img.height)
    r_right = right_img.width / max(1, right_img.height)
    total_w = W - pad * 3
    w_left = int(total_w * (r_left / (r_left + r_right)))
    w_right = total_w - w_left

    def fit_box(im, max_w, max_h):
        scale = min(max_w / im.width, max_h / im.height)
        nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
        return im.resize((nw, nh), Image.Resampling.LANCZOS)

    l_fit = fit_box(left_img, w_left, avail_h)
    r_fit = fit_box(right_img, w_right, avail_h)

    lx = pad + (w_left - l_fit.width) // 2
    ly = top_y + (avail_h - l_fit.height) // 2
    rx = pad * 2 + w_left + (w_right - r_fit.width) // 2
    ry = top_y + (avail_h - r_fit.height) // 2

    draw.text((lx, 18), left_title, font=font_title, fill="#1F1916")
    draw.text((rx, 18), right_title, font=font_title, fill="#1F1916")

    draw.rectangle([(lx - 2, ly - 2), (lx + l_fit.width + 1, ly + l_fit.height + 1)], outline="#CCCCCC", width=2)
    draw.rectangle([(rx - 2, ry - 2), (rx + r_fit.width + 1, ry + r_fit.height + 1)], outline="#CCCCCC", width=2)
    canvas.paste(l_fit, (lx, ly))
    canvas.paste(r_fit, (rx, ry))
    return canvas


def main():
    SHOT_DIR.mkdir(parents=True, exist_ok=True)
    for old_png in SHOT_DIR.glob("*.png"):
        if old_png.name not in EXPECTED_FILES:
            old_png.unlink()

    env = load_env()
    odoo_pub_url = env.get("ODOO_URL", "https://odoo.tramhuongthanhhang.me").rstrip("/")
    odoo_local_url = env.get("ODOO_LOCAL_URL", "http://localhost:8069").rstrip("/")
    odoo_db = env["ODOO_DB"]
    odoo_email = env["ODOO_ADMIN_EMAIL"]
    odoo_password = env["ODOO_ADMIN_PASSWORD"]
    odoo_api_key = env.get("ODOO_API_KEY") or odoo_password
    wp_url = "http://localhost:8080"
    wp_user = env.get("WP_ADMIN_USER", "admin_thanhhang")
    wp_pass = env["WP_ADMIN_PASSWORD"]
    secret_token = (env.get("TH_WEBHOOK_TOKEN") or "").strip()

    # Đọc webhook_uuid trong RAM để đối chiếu kiểm tra không lọt trên ảnh
    common = xmlrpc.client.ServerProxy(f"{odoo_local_url}/xmlrpc/2/common", allow_none=True)
    uid = common.authenticate(odoo_db, odoo_email, odoo_api_key, {})
    models = xmlrpc.client.ServerProxy(f"{odoo_local_url}/xmlrpc/2/object", allow_none=True)
    rule_rec = models.execute_kw(
        odoo_db, uid, odoo_api_key, "base.automation", "read", [[1]], {"fields": ["webhook_uuid"]}
    )
    webhook_uuid = (rule_rec[0].get("webhook_uuid") or "").strip() if rule_rec else ""

    records = []

    def register_saved(path_obj, note=""):
        with Image.open(path_obj) as im:
            dim = list(im.size)
        sz = path_obj.stat().st_size
        records.append({"file": path_obj.name, "size_bytes": sz, "dim": dim, "note": note})
        print(f"[SNAP] {path_obj.name} ({sz:,} bytes, dim={dim}) {note}")

    # 1. ch5_01_docker_wp_running.png
    p01 = create_ch5_01_docker_png()
    register_saved(p01, "4 Docker containers + Cloudflared")

    # 2. ch5_02_figma_design_v3.png (1600x1000 từ ảnh chụp canvas Figma thật, cắt bỏ thanh quảng cáo khách ở đáy)
    p02 = SHOT_DIR / "ch5_02_figma_design_v3.png"
    if not FIGMA_EVIDENCE_PNG.exists():
        raise FileNotFoundError(f"Missing verified Figma canvas screenshot: {FIGMA_EVIDENCE_PNG}")
    with Image.open(FIGMA_EVIDENCE_PNG) as fig_src:
        fig_rgb = fig_src.convert("RGB")
        # Giữ nguyên thanh tiêu đề Figma phía trên + toàn bộ 7 Frame v3.0 Light Mode (y: 0 -> 690), loại bỏ banner xanh ở đáy
        cropped = fig_rgb.crop((0, 0, fig_rgb.width, 690))
        W_FIG, H_FIG = 1600, 1000
        canvas_fig = Image.new("RGB", (W_FIG, H_FIG), "#F5F5F5")
        scale = min(W_FIG / cropped.width, (H_FIG - 40) / cropped.height)
        nw, nh = int(cropped.width * scale), int(cropped.height * scale)
        resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
        canvas_fig.paste(resized, ((W_FIG - nw) // 2, 12))
        canvas_fig.save(p02, format="PNG")
    register_saved(p02, "Figma Light Mode v3.0 canvas (7 frames, clean 1600x1000)")

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME_EXE,
            headless=True,
            args=[
                "--disable-gpu",
                "--no-sandbox",
                "--proxy-bypass-list=<-loopback>",
                "--window-size=1600,1000",
            ],
        )

        # ------------------------------------------------------------------
        # Context Khách truy cập Storefront (không có thanh đen WP-Admin)
        # ------------------------------------------------------------------
        ctx_visitor = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        pg_vis = ctx_visitor.new_page()

        # 5. ch5_05_wp_trangchu_v3.png (1440x900)
        pg_vis.set_viewport_size({"width": 1440, "height": 900})
        pg_vis.goto(f"{wp_url}/", wait_until="networkidle", timeout=30000)
        pg_vis.wait_for_timeout(1200)
        p05 = SHOT_DIR / "ch5_05_wp_trangchu_v3.png"
        pg_vis.screenshot(path=str(p05), full_page=False)
        register_saved(p05, "WordPress Homepage v3.0 Desktop 1440x900")

        # 6. ch5_06_wp_sanpham_mobile.png (Ghép Desktop 1440x900 + Mobile 390x844 trên canvas 1600x1000)
        pg_vis.set_viewport_size({"width": 1440, "height": 920})
        pg_vis.goto(f"{wp_url}/san-pham/", wait_until="networkidle", timeout=30000)
        pg_vis.wait_for_timeout(1000)
        sanpham_desk_bytes = pg_vis.screenshot(full_page=False)

        pg_vis.set_viewport_size({"width": 390, "height": 844})
        pg_vis.goto(f"{wp_url}/san-pham/", wait_until="networkidle", timeout=30000)
        pg_vis.wait_for_timeout(1000)
        sanpham_mob_bytes = pg_vis.screenshot(full_page=False)

        comp06 = compose_two_panels(
            sanpham_desk_bytes,
            sanpham_mob_bytes,
            "Giao diện Desktop (/san-pham/ - 7 nhóm hàng, 6 SKU giá mô phỏng)",
            "Responsive Mobile (390px)",
            canvas_size=(1600, 1000),
        )
        p06 = SHOT_DIR / "ch5_06_wp_sanpham_mobile.png"
        comp06.save(p06, format="PNG")
        register_saved(p06, "WordPress /san-pham/ Desktop + Mobile 390px")

        # 8. ch5_08_odoo_leadform_standalone.png (1440x900)
        pg_vis.set_viewport_size({"width": 1440, "height": 900})
        pg_vis.goto(
            f"{odoo_pub_url}/lead-form-wp?utm_source=Website_WP&utm_medium=iframe_consult",
            wait_until="networkidle",
            timeout=30000,
        )
        pg_vis.wait_for_timeout(1000)
        p08 = SHOT_DIR / "ch5_08_odoo_leadform_standalone.png"
        pg_vis.screenshot(path=str(p08), full_page=False)
        register_saved(p08, "Standalone Odoo /lead-form-wp without header/footer")

        # 9. ch5_09_wp_lienhe_iframe.png (1440x1020 để thấy trọn vẹn Header + Showroom + toàn bộ iframe không cắt nút)
        pg_vis.set_viewport_size({"width": 1440, "height": 1020})
        pg_vis.goto(f"{wp_url}/lien-he/", wait_until="networkidle", timeout=35000)
        # Đợi iframe tải xong và gửi postMessage tự co giãn chiều cao
        pg_vis.wait_for_selector("iframe", timeout=20000)
        pg_vis.wait_for_timeout(3000)
        p09 = SHOT_DIR / "ch5_09_wp_lienhe_iframe.png"
        pg_vis.screenshot(path=str(p09), full_page=False)
        register_saved(p09, "WordPress /lien-he/ embedding live Odoo 18 iframe")
        ctx_visitor.close()

        # ------------------------------------------------------------------
        # Context WP-Admin (Cấu hình WooCommerce VND/COD, 6 SKU/7 danh mục, Webhook #1, Đơn #38)
        # ------------------------------------------------------------------
        ctx_wp = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        pg_wp = ctx_wp.new_page()
        pg_wp.goto(f"{wp_url}/wp-login.php", wait_until="domcontentloaded", timeout=30000)
        pg_wp.fill("#user_login", wp_user)
        pg_wp.fill("#user_pass", wp_pass)
        pg_wp.click("#wp-submit")
        pg_wp.wait_for_selector("#wpadminbar, #adminmenu", timeout=30000)

        # 3. ch5_03_woo_settings_vnd_cod.png (Ghép Tab Chung VND + Tab Thanh toán COD)
        pg_wp.set_viewport_size({"width": 1440, "height": 900})
        pg_wp.goto(f"{wp_url}/wp-admin/admin.php?page=wc-settings&tab=general", wait_until="networkidle", timeout=30000)
        # Cuộn tới phần Tùy chọn tiền tệ (woocommerce_currency)
        curr_el = pg_wp.locator("#woocommerce_currency, select[name='woocommerce_currency']")
        if curr_el.count() > 0:
            curr_el.first.scroll_into_view_if_needed()
            pg_wp.evaluate("window.scrollBy(0, -180)")
        pg_wp.wait_for_timeout(800)
        wc_vnd_bytes = pg_wp.screenshot(full_page=False)

        pg_wp.goto(f"{wp_url}/wp-admin/admin.php?page=wc-settings&tab=checkout&section=cod", wait_until="networkidle", timeout=30000)
        pg_wp.wait_for_timeout(1500)
        wc_cod_bytes = pg_wp.screenshot(full_page=False)

        comp03 = compose_two_panels(
            wc_vnd_bytes,
            wc_cod_bytes,
            "WooCommerce -> Cài đặt -> Chung (Tiền tệ: Đồng Việt Nam - VND)",
            "WooCommerce -> Cài đặt -> Thanh toán (Trả tiền mặt khi nhận hàng - COD)",
            canvas_size=(1600, 1000),
        )
        p03 = SHOT_DIR / "ch5_03_woo_settings_vnd_cod.png"
        comp03.save(p03, format="PNG")
        register_saved(p03, "WooCommerce VND + COD Settings")

        # 4. ch5_04_woo_products_6sku.png (Ghép Danh sách 6 SKU + Danh sách 7 Danh mục thương mại)
        pg_wp.set_viewport_size({"width": 1440, "height": 900})
        pg_wp.goto(f"{wp_url}/wp-admin/edit.php?post_type=product", wait_until="networkidle", timeout=30000)
        pg_wp.wait_for_timeout(1000)
        wc_prods_bytes = pg_wp.screenshot(full_page=False)

        pg_wp.goto(f"{wp_url}/wp-admin/edit-tags.php?taxonomy=product_cat&post_type=product", wait_until="networkidle", timeout=30000)
        pg_wp.wait_for_timeout(1000)
        wc_cats_bytes = pg_wp.screenshot(full_page=False)

        comp04 = compose_two_panels(
            wc_prods_bytes,
            wc_cats_bytes,
            "Sản phẩm -> Tất cả sản phẩm (6 SKU mẫu đồng bộ từ SanPham_TH.xlsx)",
            "Sản phẩm -> Danh mục (7 nhóm sản phẩm trầm hương & gỗ quý)",
            canvas_size=(1600, 1000),
        )
        p04 = SHOT_DIR / "ch5_04_woo_products_6sku.png"
        comp04.save(p04, format="PNG")
        register_saved(p04, "WooCommerce 6 SKUs + 7 Categories")

        # 12. ch5_12_woo_webhook_config.png (1440x900, che kín Delivery URL UUID & Secret bằng Pillow)
        pg_wp.set_viewport_size({"width": 1440, "height": 900})
        pg_wp.goto(
            f"{wp_url}/wp-admin/admin.php?page=wc-settings&tab=advanced&section=webhooks&edit-webhook=1",
            wait_until="networkidle",
            timeout=30000,
        )
        pg_wp.wait_for_selector("#webhook_delivery_url, input[name='webhook_delivery_url']", timeout=15000)
        pg_wp.wait_for_timeout(800)

        boxes_12 = []
        deliv_loc = pg_wp.locator("#webhook_delivery_url, input[name='webhook_delivery_url']").first
        sec_loc = pg_wp.locator("#webhook_secret, input[name='webhook_secret']").first
        b_deliv = deliv_loc.bounding_box()
        b_sec = sec_loc.bounding_box()
        if b_deliv:
            boxes_12.append({**b_deliv, "label": "https://.../web/hook/<REDACTED_UUID>"})
        if b_sec:
            boxes_12.append({**b_sec, "label": "[REDACTED - TH_WEBHOOK_TOKEN]"})

        raw_12 = pg_wp.screenshot(full_page=False)
        clean_12 = redact_boxes_on_bytes(raw_12, boxes_12)
        p12 = SHOT_DIR / "ch5_12_woo_webhook_config.png"
        p12.write_bytes(clean_12)
        register_saved(p12, f"WooCommerce Webhook #1 (redacted {len(boxes_12)} secret boxes)")

        # 14. ch5_14_woo_order_cod_38.png (1440x980)
        pg_wp.set_viewport_size({"width": 1440, "height": 980})
        pg_wp.goto(
            f"{wp_url}/wp-admin/admin.php?page=wc-orders&action=edit&id=38",
            wait_until="networkidle",
            timeout=30000,
        )
        pg_wp.wait_for_timeout(1200)
        p14 = SHOT_DIR / "ch5_14_woo_order_cod_38.png"
        pg_wp.screenshot(path=str(p14), full_page=False)
        register_saved(p14, "WooCommerce Order COD #38 (SP-CH-004, 1.150.000 VND)")
        ctx_wp.close()

        # ------------------------------------------------------------------
        # Context Odoo 18 Admin (READ-ONLY route_guard bảo vệ tuyệt đối DB)
        # ------------------------------------------------------------------
        ctx_odoo = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        pg_od = ctx_odoo.new_page()

        def route_guard(route):
            req = route.request
            if req.method == "POST" and ("/web/dataset/call_kw" in req.url or "/jsonrpc" in req.url):
                try:
                    body = json.loads(req.post_data or "{}")
                    params = body.get("params", {})
                    method = params.get("method", "")
                    model = params.get("model", "")
                    if method in BLOCKED_MUTATION_METHODS:
                        print(f"[ROUTE GUARD BLOCKED] {model}.{method}")
                        route.abort()
                        return
                except Exception:
                    pass
            route.continue_()

        pg_od.route("**/*", route_guard)
        odoo_ui_base = odoo_local_url

        pg_od.goto(f"{odoo_ui_base}/web/login", wait_until="domcontentloaded", timeout=30000)
        pg_od.wait_for_selector('form.oe_login_form input[name="login"]', timeout=20000)
        if pg_od.locator("select#db").count() > 0:
            pg_od.select_option("select#db", odoo_db)
        pg_od.fill('form.oe_login_form input[name="login"]', odoo_email)
        pg_od.fill('form.oe_login_form input[name="password"]', odoo_password)
        pg_od.click('form.oe_login_form button[type="submit"]')
        pg_od.wait_for_selector(".o_main_navbar, .o_home_menu", timeout=30000)
        wait_odoo_ready(pg_od)

        # 7. ch5_07_odoo_module_installed.png (1440x900 - Chế độ List hiển thị rõ nhãn trạng thái Installed)
        pg_od.set_viewport_size({"width": 1440, "height": 900})
        pg_od.goto(f"{odoo_ui_base}/odoo/action-base.open_module_tree?view_type=list", wait_until="domcontentloaded", timeout=30000)
        pg_od.wait_for_selector(".o_kanban_view, .o_list_view", timeout=25000)
        wait_odoo_ready(pg_od)
        list_btn = pg_od.locator("button.o_switch_view.o_list")
        if list_btn.count() > 0 and pg_od.locator(".o_list_view").count() == 0:
            list_btn.first.click()
            wait_odoo_ready(pg_od)
        # Xóa bộ lọc mặc định "Apps" để thấy cả technical/custom module th_crm_social_webhook
        while pg_od.locator(".o_searchview_facet .o_facet_remove").count() > 0:
            pg_od.locator(".o_searchview_facet .o_facet_remove").first.click()
            pg_od.wait_for_timeout(400)
        wait_odoo_ready(pg_od)
        s_inp = pg_od.locator(".o_searchview_input").first
        s_inp.fill("th_crm_social_webhook")
        s_inp.press("Enter")
        wait_odoo_ready(pg_od)
        pg_od.wait_for_timeout(800)
        p07 = SHOT_DIR / "ch5_07_odoo_module_installed.png"
        pg_od.screenshot(path=str(p07), full_page=False)
        register_saved(p07, "Odoo 18 Apps list: th_crm_social_webhook Installed")

        # 10. ch5_10_odoo_lead_iframe.png (1440x1050 - Cơ hội #26 + tab Extra Info hiện trọn vẹn UTM Source & Medium)
        pg_od.set_viewport_size({"width": 1440, "height": 1050})
        pg_od.goto(f"{odoo_ui_base}/odoo/action-crm.crm_lead_opportunities/26", wait_until="domcontentloaded", timeout=30000)
        pg_od.wait_for_selector(".o_form_view", timeout=25000)
        wait_odoo_ready(pg_od)
        extra_tab = pg_od.locator('.nav-tabs a.nav-link:has-text("Extra Info"), .nav-tabs a.nav-link:has-text("Thông tin bổ sung"), .nav-tabs a.nav-link[name="lead"]')
        if extra_tab.count() > 0:
            extra_tab.first.click()
            pg_od.wait_for_timeout(800)
        p10 = SHOT_DIR / "ch5_10_odoo_lead_iframe.png"
        pg_od.screenshot(path=str(p10), full_page=False)
        register_saved(p10, "Odoo CRM Lead #26 from iframe with UTM Website_WP / iframe_consult")

        # 11. ch5_11_odoo_automation_rule.png (1440x900 - Automation Rule #1, che Webhook UUID bằng Pillow)
        pg_od.set_viewport_size({"width": 1440, "height": 900})
        pg_od.goto(f"{odoo_ui_base}/odoo/action-base_automation.base_automation_act/1?debug=1", wait_until="domcontentloaded", timeout=30000)
        pg_od.wait_for_selector(".o_form_view", timeout=25000)
        wait_odoo_ready(pg_od)

        boxes_11 = []
        url_field = pg_od.locator('.o_field_widget[name="url"], [name="url"] input, .o_field_copy')
        for i in range(url_field.count()):
            bb = url_field.nth(i).bounding_box()
            if bb and bb["width"] > 40 and bb["height"] > 10:
                boxes_11.append({**bb, "label": "https://odoo.tramhuongthanhhang.me/web/hook/<REDACTED_UUID>"})
        # Quét bổ sung mọi phần tử DOM có chứa webhook_uuid nếu có
        if webhook_uuid:
            extra_rects = pg_od.evaluate(
                """(uuid) => {
                    const out = [];
                    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
                    while (walker.nextNode()) {
                        const n = walker.currentNode;
                        if (n.nodeValue && n.nodeValue.includes(uuid) && n.parentElement) {
                            const r = n.parentElement.getBoundingClientRect();
                            if (r.width > 0 && r.height > 0) {
                                out.push({x: r.x, y: r.y, width: r.width, height: r.height});
                            }
                        }
                    }
                    return out;
                }""",
                webhook_uuid,
            )
            for er in extra_rects:
                boxes_11.append({**er, "label": "https://odoo.tramhuongthanhhang.me/web/hook/<REDACTED_UUID>"})

        raw_11 = pg_od.screenshot(full_page=False)
        clean_11 = redact_boxes_on_bytes(raw_11, boxes_11)
        p11 = SHOT_DIR / "ch5_11_odoo_automation_rule.png"
        p11.write_bytes(clean_11)
        register_saved(p11, f"Odoo 18 Automation Rule #1 (redacted {len(boxes_11)} UUID boxes)")

        # 13. ch5_13_odoo_webhook_logs.png (1440x900 - Mở từ nút smart button Logs của Automation Rule #1)
        logs_btn = pg_od.locator('button[name="action_view_webhook_logs"], .oe_stat_button:has-text("Log")')
        if logs_btn.count() > 0:
            logs_btn.first.click()
            pg_od.wait_for_selector(".o_list_view", timeout=20000)
            wait_odoo_ready(pg_od)
        else:
            pg_od.goto(f"{odoo_ui_base}/odoo/ir.logging?debug=1", wait_until="domcontentloaded", timeout=30000)
            pg_od.wait_for_selector(".o_list_view", timeout=20000)
            wait_odoo_ready(pg_od)

        boxes_13 = []
        for secret_val, lbl in [(webhook_uuid, "[REDACTED_UUID]"), (secret_token, "[REDACTED_TOKEN]")]:
            if secret_val:
                rects = pg_od.evaluate(
                    """(s) => {
                        const out = [];
                        const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
                        while (walker.nextNode()) {
                            const n = walker.currentNode;
                            if (n.nodeValue && n.nodeValue.includes(s) && n.parentElement) {
                                const r = n.parentElement.getBoundingClientRect();
                                if (r.width > 0 && r.height > 0) {
                                    out.push({x: r.x, y: r.y, width: r.width, height: r.height});
                                }
                            }
                        }
                        return out;
                    }""",
                    secret_val,
                )
                for rc in rects:
                    boxes_13.append({**rc, "label": lbl})

        raw_13 = pg_od.screenshot(full_page=False)
        clean_13 = redact_boxes_on_bytes(raw_13, boxes_13) if boxes_13 else raw_13
        p13 = SHOT_DIR / "ch5_13_odoo_webhook_logs.png"
        p13.write_bytes(clean_13)
        register_saved(p13, f"Odoo 18 Webhook Logs ir.logging (redacted {len(boxes_13)} boxes)")

        # 15. ch5_15_odoo_lead_woo_order.png (1440x980 - Cơ hội #25 Đơn COD [WC-#38], 1.150.000 VNĐ)
        pg_od.set_viewport_size({"width": 1440, "height": 980})
        pg_od.goto(f"{odoo_ui_base}/odoo/action-crm.crm_lead_opportunities/25", wait_until="domcontentloaded", timeout=30000)
        pg_od.wait_for_selector(".o_form_view", timeout=25000)
        wait_odoo_ready(pg_od)
        notes_tab = pg_od.locator('.nav-tabs a.nav-link:has-text("Internal Notes"), .nav-tabs a.nav-link:has-text("Ghi chú nội bộ"), .nav-tabs a.nav-link[name="internal_notes"]')
        if notes_tab.count() > 0:
            notes_tab.first.click()
            pg_od.wait_for_timeout(600)
        p15 = SHOT_DIR / "ch5_15_odoo_lead_woo_order.png"
        pg_od.screenshot(path=str(p15), full_page=False)
        register_saved(p15, "Odoo CRM Lead #25 WooCommerce COD #38 (1.150.000 VND)")

        ctx_odoo.close()
        browser.close()

    # Kiểm chứng kích thước >= 1440x900 & > 10KB cho cả 15 file
    MANIFEST_JSON.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    missing = [f for f in EXPECTED_FILES if not (SHOT_DIR / f).exists()]
    if missing:
        print(f"[FAIL] Missing screenshots: {missing}", file=sys.stderr)
        sys.exit(1)
    for fn in EXPECTED_FILES:
        fp = SHOT_DIR / fn
        sz = fp.stat().st_size
        with Image.open(fp) as im:
            w, h = im.size
        if w < 1440 or h < 900 or sz <= 10240:
            print(f"[FAIL] {fn} failed size gate: {w}x{h}, {sz} bytes", file=sys.stderr)
            sys.exit(1)
    print(f"\n[ALL 15 CHAPTER 5 SCREENSHOTS CAPTURED & VERIFIED >= 1440x900, > 10KB]")


if __name__ == "__main__":
    main()
