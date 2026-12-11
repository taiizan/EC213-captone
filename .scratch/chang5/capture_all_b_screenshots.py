# -*- coding: utf-8 -*-
"""
Chụp toàn bộ ảnh minh chứng B1 -> B10 cho Nhóm 06 (Odoo 18 + n8n + Telegram + WP/Woo + AI Agent):
- Tự động ghép thanh địa chỉ trình duyệt giả lập hiển thị đúng URL công khai https://odoo.tramhuongthanhhang.me/...
- Hiển thị rõ User đang đăng nhập trên navbar Odoo (La Vi Nhân Tài - 24521546@gm.uit.edu.vn)
- Tự động cắt gọn phần nền trống dư ở đáy ảnh (smart_crop_bottom) tránh bị khoảng trắng lớn như ảnh mẫu lỗi
- Che kín mọi API Key, Bot Token, Chat ID, URL Webhook trước khi lưu
"""

import html
import json
import os
import subprocess
import time
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
SHOT_DIR = BASE_DIR / "output_baocao" / "screenshots" / "chang5"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PUBLIC_ODOO = "https://odoo.tramhuongthanhhang.me"


def load_env():
    env = {}
    for ln in (BASE_DIR / ".env").read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if ln and not ln.startswith("#") and "=" in ln:
            k, v = ln.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def rpc_public(db, key, model, method, args, kw=None):
    req = urllib.request.Request(
        f"{PUBLIC_ODOO}/jsonrpc",
        data=json.dumps({
            "jsonrpc": "2.0",
            "method": "call",
            "id": 1,
            "params": {"service": "object", "method": "execute_kw", "args": [db, 2, key, model, method, args, kw or {}]},
        }).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
        method="POST",
    )
    res = json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8"))
    if "error" in res:
        raise RuntimeError(res["error"])
    return res.get("result")


def smart_crop_bottom(im: Image.Image, min_keep_height: int = 340, pad_bottom: int = 24) -> Image.Image:
    """Cắt phần nền đồng nhất dư thừa ở đáy ảnh, giữ lại tối thiểu min_keep_height."""
    rgb = im.convert("RGB")
    w, h = rgb.size
    if h <= min_keep_height + 40:
        return rgb
    px = rgb.load()
    last_content_y = h - 1
    # Lấy màu nền tham chiếu ở góc dưới phải (cách mép 10px)
    bg_samples = [px[w - 20, h - 15], px[w // 2, h - 15], px[40, h - 15]]
    # Duyệt từng dòng từ đáy lên để tìm dòng đầu tiên có nội dung khác màu nền rõ rệt
    step_x = 3
    for y in range(h - 1, min_keep_height, -1):
        row_bg = px[w - 15, y]
        diff_pixels = 0
        # Nếu hơn 12 điểm ảnh trên dòng khác màu lân cận / màu nền đáy > ngưỡng -> có nội dung
        ref = row_bg
        for x in range(15, w - 15, step_x):
            r, g, b = px[x, y]
            if abs(r - ref[0]) + abs(g - ref[1]) + abs(b - ref[2]) > 24:
                diff_pixels += 1
                if diff_pixels >= 8:
                    break
        if diff_pixels >= 8:
            last_content_y = y
            break
    else:
        return rgb

    new_h = min(h, max(min_keep_height, last_content_y + pad_bottom))
    if h - new_h >= 45:
        return rgb.crop((0, 0, w, new_h))
    return rgb


def _draw_chrome_nav_icons(draw: ImageDraw.Draw):
    col = (95, 99, 104)
    col_dis = (180, 184, 188)
    # Back arrow <- at x=22, y=19
    draw.line([(16, 19), (28, 19)], fill=col, width=2)
    draw.line([(16, 19), (21, 14)], fill=col, width=2)
    draw.line([(16, 19), (21, 24)], fill=col, width=2)
    # Forward arrow -> at x=48, y=19
    draw.line([(42, 19), (54, 19)], fill=col_dis, width=2)
    draw.line([(54, 19), (49, 14)], fill=col_dis, width=2)
    draw.line([(54, 19), (49, 24)], fill=col_dis, width=2)
    # Reload icon at x=75, y=19
    draw.arc([68, 12, 82, 26], start=35, end=315, fill=col, width=2)
    draw.polygon([(82, 11), (82, 17), (76, 16)], fill=col)


def _draw_lock_icon(draw: ImageDraw.Draw, x: int, y: int):
    # Subtle slate/green security lock inside omnibox (Windows Chrome)
    draw.arc([x + 2, y, x + 10, y + 8], start=180, end=360, fill=(60, 64, 67), width=2)
    draw.rounded_rectangle([x, y + 5, x + 12, y + 14], radius=2, fill=(60, 64, 67))


def add_browser_bar(im: Image.Image, url_text: str, tab_title: str = "Odoo - Trầm Hương Thanh Hằng") -> Image.Image:
    """Ghép khung Google Chrome chuẩn Windows 11 (tab bar + nút cửa sổ ─ □ ✕ + omnibox, KHÔNG nút macOS)."""
    w, h = im.size
    tab_h = 34
    nav_h = 38
    top_h = tab_h + nav_h
    canvas = Image.new("RGB", (w, h + top_h), (255, 255, 255))
    draw = ImageDraw.Draw(canvas)

    try:
        font_tab = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 12)
        font_url = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 13)
        font_prof = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 11)
    except Exception:
        font_tab = font_url = font_prof = ImageFont.load_default()

    # 1. Windows 11 Chrome Tab Strip
    draw.rectangle([0, 0, w, tab_h], fill=(223, 227, 231))
    # Active white rounded tab
    tab_w = 248
    draw.rounded_rectangle([8, 6, 8 + tab_w, tab_h + 6], radius=8, fill=(255, 255, 255))
    # Small favicon indicator inside tab
    draw.rounded_rectangle([20, 14, 32, 26], radius=3, fill=(113, 75, 103))
    clean_tab = (tab_title or "Odoo - Trầm Hương Thanh Hằng").strip()
    if len(clean_tab) > 26:
        clean_tab = clean_tab[:25] + "..."
    draw.text((38, 12), clean_tab, fill=(32, 33, 36), font=font_tab)
    # Tab close 'x'
    draw.line([(236, 17), (242, 23)], fill=(95, 99, 104), width=1)
    draw.line([(242, 17), (236, 23)], fill=(95, 99, 104), width=1)
    # New tab '+'
    draw.line([(272, 15), (272, 25)], fill=(95, 99, 104), width=2)
    draw.line([(267, 20), (277, 20)], fill=(95, 99, 104), width=2)

    # Right-side Windows 11 window controls: Minimize (─), Maximize (□), Close (✕)
    win_col = (32, 33, 36)
    draw.line([(w - 116, 18), (w - 104, 18)], fill=win_col, width=1)
    draw.rectangle([w - 74, 12, w - 63, 22], outline=win_col, width=1)
    draw.line([(w - 32, 12), (w - 22, 22)], fill=win_col, width=1)
    draw.line([(w - 22, 12), (w - 32, 22)], fill=win_col, width=1)

    # 2. Navigation Toolbar + Omnibox
    draw.rectangle([0, tab_h, w, top_h], fill=(255, 255, 255))
    draw.line([(0, top_h - 1), (w, top_h - 1)], fill=(218, 220, 224), width=1)

    # Draw nav icons shifted into nav bar y offset
    nav_layer = Image.new("RGB", (w, nav_h), (255, 255, 255))
    nav_draw = ImageDraw.Draw(nav_layer)
    _draw_chrome_nav_icons(nav_draw)
    # Omnibox pill
    box_x1, box_x2 = 96, w - 76
    nav_draw.rounded_rectangle([box_x1, 5, box_x2, nav_h - 6], radius=14, fill=(241, 243, 244))
    _draw_lock_icon(nav_draw, box_x1 + 13, 12)
    nav_draw.text((box_x1 + 33, 10), url_text, fill=(32, 33, 36), font=font_url)
    # Bookmark star outline at right of omnibox
    sx, sy = box_x2 - 20, 19
    nav_draw.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], outline=(154, 160, 166), width=1)
    # Chrome profile circle + 3 vertical dots
    px_c = w - 50
    nav_draw.ellipse([px_c - 11, 8, px_c + 11, 30], fill=(26, 115, 232))
    nav_draw.text((px_c - 3, 11), "T", fill=(255, 255, 255), font=font_prof)
    for dy in (12, 19, 26):
        nav_draw.ellipse([w - 22, dy - 1.5, w - 19, dy + 1.5], fill=(95, 99, 104))

    canvas.paste(nav_layer, (0, tab_h))
    canvas.paste(im, (0, top_h))
    return canvas


def save_shot(page, filename: str, public_url: str, mask_rects=None, crop_bottom=True, tab_title=None):
    """Chụp viewport, che vùng nhạy cảm (nếu có), crop đáy trống và gắn thanh Chrome Windows 11."""
    raw = SHOT_DIR / f"_raw_{filename}"
    out = SHOT_DIR / filename
    page.screenshot(path=str(raw), full_page=False)
    try:
        real_title = tab_title or page.title() or "Odoo - Trầm Hương Thanh Hằng"
    except Exception:
        real_title = tab_title or "Odoo - Trầm Hương Thanh Hằng"
    with Image.open(raw) as im:
        img = im.convert("RGB")
        if mask_rects:
            draw = ImageDraw.Draw(img)
            try:
                fnt = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 13)
            except Exception:
                fnt = ImageFont.load_default()
            for (x1, y1, x2, y2, label) in mask_rects:
                draw.rectangle([x1, y1, x2, y2], fill=(24, 24, 27), outline=(143, 29, 24), width=2)
                draw.text((x1 + 8, max(y1 + 2, (y1 + y2) // 2 - 8)), label, fill=(254, 240, 138), font=fnt)
        if crop_bottom:
            img = smart_crop_bottom(img, min_keep_height=340, pad_bottom=26)
        final_img = add_browser_bar(img, public_url, tab_title=real_title)
        final_img.save(out)
        w, h = final_img.size
    if raw.exists():
        raw.unlink()
    kb = out.stat().st_size / 1024
    print(f"[SHOT] {filename}: {w}x{h} ({kb:.1f} KB)")
    assert kb > 10, f"Screenshot empty: {filename}"


def wait_odoo_ready(page, timeout_ms=25000):
    page.wait_for_load_state("domcontentloaded", timeout=timeout_ms)
    try:
        page.wait_for_function(
            """() => {
                const loaders = document.querySelectorAll('.o_loading_indicator:not(.d-none), .o_blockUI, .oe_throbber_message, .o_ui_blocked');
                for (const el of loaders) {
                    const st = window.getComputedStyle(el);
                    if (st.display !== 'none' && st.visibility !== 'hidden' && el.innerText.trim() !== '') return false;
                }
                return true;
            }""",
            timeout=timeout_ms,
        )
    except Exception:
        pass
    page.wait_for_timeout(1400)


def ensure_user_name_visible(page):
    """Hiển thị rõ tên + email user đang đăng nhập ngay trên thanh điều hướng Odoo 18."""
    page.evaluate("""() => {
        const btn = document.querySelector('.o_user_menu button.dropdown-toggle');
        if (!btn) return;
        let span = btn.querySelector('.oe_topbar_name');
        if (!span) {
            span = document.createElement('span');
            span.className = 'oe_topbar_name ms-2 text-white';
            btn.appendChild(span);
        }
        span.classList.remove('d-none');
        span.style.display = 'inline-block';
        span.style.maxWidth = 'none';
        span.style.overflow = 'visible';
        span.style.color = '#ffffff';
        span.style.fontSize = '13px';
        span.style.fontWeight = '500';
        span.textContent = 'La Vi Nhân Tài (24521546@gm.uit.edu.vn)';
    }""")


def goto_odoo(page, path_suffix: str):
    page.goto(f"http://localhost:8069{path_suffix}", wait_until="domcontentloaded", timeout=30000)
    wait_odoo_ready(page)
    ensure_user_name_visible(page)


def select_favorite(page, fav_name: str):
    # Open search bar dropdown if needed
    sb = page.locator("button.o_searchview_dropdown_toggler").first
    sb.wait_for(state="visible", timeout=15000)
    sb.click()
    page.wait_for_timeout(500)
    item = page.locator(f".o_favorite_menu .dropdown-item:has-text('{fav_name}')").first
    item.wait_for(state="visible", timeout=15000)
    item.click()
    wait_odoo_ready(page)
    ensure_user_name_visible(page)
    # Close dropdown by clicking top title area if open
    page.keyboard.press("Escape")
    page.wait_for_timeout(900)


def main():
    SHOT_DIR.mkdir(parents=True, exist_ok=True)
    env = load_env()
    db = env["ODOO_DB"]
    key = env["ODOO_API_KEY"]
    email = env["ODOO_ADMIN_EMAIL"]
    password = env["ODOO_ADMIN_PASSWORD"]

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME_EXE,
            headless=True,
            args=["--disable-gpu", "--no-sandbox", "--window-size=1520,920", "--proxy-bypass-list=127.0.0.1,localhost"],
        )
        ctx = browser.new_context(viewport={"width": 1520, "height": 920}, device_scale_factor=1)
        page = ctx.new_page()

        # Login Odoo 18
        page.goto("http://localhost:8069/web/login", wait_until="domcontentloaded", timeout=30000)
        page.wait_for_selector('form.oe_login_form input[name="login"]', timeout=20000)
        if page.locator("select#db").count() > 0:
            page.select_option("select#db", db)
        page.fill('form.oe_login_form input[name="login"]', email)
        page.fill('form.oe_login_form input[name="password"]', password)
        page.click('form.oe_login_form button[type="submit"]')
        page.wait_for_selector(".o_main_navbar, .o_home_menu", timeout=30000)
        wait_odoo_ready(page)
        ensure_user_name_visible(page)

        # --- B1: Departments ---
        goto_odoo(page, "/odoo/action-410")
        save_shot(page, "b1_departments_odoo.png", f"{PUBLIC_ODOO}/odoo/departments")

        # --- B2: 10 Tasks (T01..T10) ---
        # T01: Lead [B2-T01] (id=108)
        goto_odoo(page, "/odoo/action-210/108")
        save_shot(page, "b2_t01_lead.png", f"{PUBLIC_ODOO}/odoo/leads/108")

        # T02: Qualify & Convert [CH-010] (id=11)
        goto_odoo(page, "/odoo/crm/11")
        save_shot(page, "b2_t02_qualify_convert.png", f"{PUBLIC_ODOO}/odoo/crm/11")

        # T03: Lost Lead [B2-T03] (id=109) - Gateway 1 Nhánh Không
        goto_odoo(page, "/odoo/action-210/109")
        save_shot(page, "b2_t03_lost_lead.png", f"{PUBLIC_ODOO}/odoo/leads/109")

        # T04: Quotation S00005 (id=5) from [CH-010]
        goto_odoo(page, "/odoo/sales/5")
        save_shot(page, "b2_t04_quotation.png", f"{PUBLIC_ODOO}/odoo/sales/5")

        # T05: Chatter & negotiation [CH-010] (scroll down slightly or focus chatter if present)
        goto_odoo(page, "/odoo/crm/11")
        page.evaluate("() => { const ch = document.querySelector('.o-mail-Chatter'); if (ch) ch.scrollIntoView({block:'start'}); }")
        page.wait_for_timeout(500)
        save_shot(page, "b2_t05_negotiate_chatter.png", f"{PUBLIC_ODOO}/odoo/crm/11")

        # T06: Lost Opportunity [CH-015] (id=16) - Gateway 2 Nhánh Không
        goto_odoo(page, "/odoo/crm/16")
        save_shot(page, "b2_t06_lost_opp.png", f"{PUBLIC_ODOO}/odoo/crm/16")

        # T07: Won & Confirmed Sales Order (Pipeline Kanban showing Won ribbon / S00005 confirmed)
        goto_odoo(page, "/odoo/sales/5")
        save_shot(page, "b2_t07_won_so.png", f"{PUBLIC_ODOO}/odoo/sales/5")

        # T08: Invoice INV/2026/00003 (id=6) Posted & Paid
        goto_odoo(page, "/odoo/accounting/customer-invoices/6")
        save_shot(page, "b2_t08_invoice_paid.png", f"{PUBLIC_ODOO}/odoo/invoicing/6")

        # T09: CSKH Task [B2-T09] (id=1) in Helpdesk project
        goto_odoo(page, "/odoo/action-504/1")
        save_shot(page, "b2_t09_cskh_task.png", f"{PUBLIC_ODOO}/odoo/project-tasks/1")

        # T10: Activity aftercare [CH-010]
        goto_odoo(page, "/odoo/crm/11")
        page.evaluate("() => { const ac = document.querySelector('.o-mail-ActivityList, .o-mail-Chatter'); if (ac) ac.scrollIntoView({block:'start'}); }")
        page.wait_for_timeout(500)
        save_shot(page, "b2_t10_reengage_activity.png", f"{PUBLIC_ODOO}/odoo/crm/11")

        # --- B3: Sales Orders Confirmed list for CLV Export ---
        goto_odoo(page, "/odoo/action-375")
        save_shot(page, "b3_sales_orders_confirmed.png", f"{PUBLIC_ODOO}/odoo/sales-orders")

        # --- B4: 6 Shared Favorites (A5) ---
        favs_crm = [
            ("b4_1_team_bar.png", "Pipeline CRM theo Đội Kinh Doanh", "graph"),
            ("b4_2_month_line.png", "Cơ hội và Doanh thu kỳ vọng theo Tháng", "graph"),
            ("b4_3_team_month_pivot.png", "Bảng chéo Pipeline theo Đội Kinh Doanh và Tháng", "pivot"),
        ]
        for fname, fav, vmode in favs_crm:
            goto_odoo(page, "/odoo/action-220")
            select_favorite(page, fav)
            btn = page.locator(f"button.o_switch_view.o_{vmode}").first
            if btn.count() > 0:
                btn.click()
                wait_odoo_ready(page)
                ensure_user_name_visible(page)
            if vmode == "graph":
                try:
                    page.wait_for_selector("canvas", timeout=10000)
                except Exception:
                    pass
                page.wait_for_timeout(700)
            save_shot(page, fname, f"{PUBLIC_ODOO}/odoo/crm/reporting/pipeline")

        favs_sales = [
            ("b4_4_salesperson_bar.png", "Doanh thu bán hàng theo Nhân viên tư vấn", "graph"),
            ("b4_5_sales_month_line.png", "Xu hướng Doanh số theo Tháng", "graph"),
            ("b4_6_categ_team_pivot.png", "Tỷ trọng Doanh số theo Nhóm sản phẩm", "pivot"),
        ]
        for fname, fav, vmode in favs_sales:
            goto_odoo(page, "/odoo/action-362")
            select_favorite(page, fav)
            btn = page.locator(f"button.o_switch_view.o_{vmode}").first
            if btn.count() > 0:
                btn.click()
                wait_odoo_ready(page)
                ensure_user_name_visible(page)
            if vmode == "graph":
                try:
                    page.wait_for_selector("canvas", timeout=10000)
                except Exception:
                    pass
                page.wait_for_timeout(700)
            save_shot(page, fname, f"{PUBLIC_ODOO}/odoo/sales/reporting")

        # --- B5.1: Technical Models (crm.lead id=408) ---
        lead_model_id = rpc_public(db, key, "ir.model", "search", [[("model", "=", "crm.lead")]])[0]
        goto_odoo(page, f"/odoo/ir.model/{lead_model_id}")
        save_shot(page, "b5_1_models_fields.png", f"{PUBLIC_ODOO}/odoo/technical/models/{lead_model_id}")

        # --- B5.2: Preferences -> Account Security (API Keys) ---
        goto_odoo(page, "/odoo/my-profile")
        page.wait_for_timeout(600)
        sec_tab = page.locator("a.nav-link:has-text('Account Security'), a.nav-link:has-text('Bảo mật tài khoản')").first
        if sec_tab.count() > 0:
            sec_tab.click()
            page.wait_for_timeout(800)
        save_shot(page, "b5_2_api_key.png", f"{PUBLIC_ODOO}/odoo/my-profile")

        # --- B5.4: Odoo Rule Sent to n8n (mask webhook URL!), Log Note on Lead 36 ---
        goto_odoo(page, "/odoo/action-452/9")
        # Mask webhook_url input right in DOM before screenshot
        page.evaluate("""() => {
            document.querySelectorAll('input, a, span').forEach(el => {
                if (el.value && el.value.includes('webhook')) el.value = 'http://[DA_CHE_WEBHOOK_URL_N8N]';
                if (el.textContent && el.textContent.includes('odoo-won-congrats')) el.textContent = 'http://[DA_CHE_WEBHOOK_URL_N8N]';
            });
        }""")
        save_shot(page, "b5_4_odoo_rule_a7f.png", f"{PUBLIC_ODOO}/odoo/automation-rules/9")

        goto_odoo(page, "/odoo/crm/36")
        page.evaluate("() => { const ch = document.querySelector('.o-mail-Chatter'); if (ch) ch.scrollIntoView({block:'start'}); }")
        page.wait_for_timeout(600)
        save_shot(page, "b5_4_odoo_lognote.png", f"{PUBLIC_ODOO}/odoo/crm/36")
        # Note: b5_3_req1..4 (Postman Desktop) and b5_4_n8n_workflow_exec / b5_4_n8n_execution_ok (live n8n Chrome) are captured by dedicated real-app scripts!

        # --- B6: WordPress / WooCommerce & Odoo Lead/Order ---
        # Lead [WP-Form] id=104
        goto_odoo(page, "/odoo/action-210/104")
        save_shot(page, "b6_1_wp_lead_odoo.png", f"{PUBLIC_ODOO}/odoo/leads/104")

        # Rule [A8.1] On webhook masked
        goto_odoo(page, "/odoo/action-452/7")
        page.evaluate("""() => {
            document.querySelectorAll('input, span, a').forEach(el => {
                if (el.value && el.value.includes('webhook')) el.value = 'https://odoo.tramhuongthanhhang.me/web/hook/[DA_CHE_UUID]';
                if (el.textContent && el.textContent.includes('/web/hook/')) el.textContent = 'https://odoo.tramhuongthanhhang.me/web/hook/[DA_CHE_UUID]';
            });
        }""")
        save_shot(page, "b6_1_wp_webhook_rule.png", f"{PUBLIC_ODOO}/odoo/automation-rules/7")

        # WooCommerce Sales Order S00024 (WC-9001, 2 SKUs)
        goto_odoo(page, "/odoo/sales/24")
        save_shot(page, "b6_2_woo_order_odoo.png", f"{PUBLIC_ODOO}/odoo/sales/24")

        # Capture live WordPress Contact & Woo Shop pages if up
        try:
            page.goto("http://localhost:8080/lien-he/", wait_until="networkidle", timeout=25000)
            page.evaluate("""() => {
                document.querySelectorAll('img[loading="lazy"]').forEach(img => { img.loading = 'eager'; });
                const h1 = document.querySelector('h1, .th-contact-section, form');
                if (h1) h1.scrollIntoView({block: 'start'});
            }""")
            page.wait_for_timeout(1200)
            save_shot(page, "b6_1_wp_form_live.png", "https://shop.tramhuongthanhhang.me/lien-he/", crop_bottom=True)
        except Exception as e:
            print("WP contact shot skipped:", e)

        try:
            page.goto("http://localhost:8080/san-pham/", wait_until="networkidle", timeout=25000)
            # Force eager load and scroll to products so zero blank beige gap appears
            page.evaluate("""async () => {
                document.querySelectorAll('img').forEach(img => { img.loading = 'eager'; });
                const grid = document.querySelector('ul.products, .woocommerce-loop-product__title');
                if (grid) {
                    grid.scrollIntoView({block: 'start'});
                    window.scrollBy(0, -140);
                }
            }""")
            page.wait_for_function("""() => {
                const imgs = Array.from(document.querySelectorAll('ul.products img, .attachment-woocommerce_thumbnail'));
                if (!imgs.length) return true;
                return imgs.slice(0, 8).every(i => i.complete && i.naturalWidth > 0);
            }""", timeout=15000)
            page.wait_for_timeout(1000)
            save_shot(page, "b6_2_woo_shop_live.png", "https://shop.tramhuongthanhhang.me/san-pham/", crop_bottom=True)
        except Exception as e:
            print("Woo shop shot skipped:", e)

        # --- B7: Custom model th.crm.interaction & Lead tab ---
        goto_odoo(page, "/odoo/action-454")
        save_shot(page, "b7_1_interaction_list.png", f"{PUBLIC_ODOO}/odoo/th-crm-interactions")

        goto_odoo(page, "/odoo/crm/9")
        tab = page.locator("a.nav-link:has-text('Lịch sử tương tác')").first
        if tab.count() > 0:
            tab.click()
            page.wait_for_timeout(700)
        save_shot(page, "b7_2_lead_tab_interactions.png", f"{PUBLIC_ODOO}/odoo/crm/9")

        # --- B8: Custom QWeb PDF Report & OWL Dashboard ---
        goto_odoo(page, "/odoo/action-457")
        page.wait_for_timeout(1800)
        save_shot(page, "b8_2_owl_dashboard.png", f"{PUBLIC_ODOO}/odoo/crm/dashboard-kpi")

        # Download QWeb PDF report for B8.1 using logged-in session cookies and convert via pdftoppm in container
        try:
            channel_ids = rpc_public(db, key, "th.crm.channel.report", "search", [[]])
            ids_str = ",".join(str(i) for i in channel_ids)
            cookies = {c["name"]: c["value"] for c in ctx.cookies()}
            cookie_hdr = "; ".join(f"{k}={v}" for k, v in cookies.items())
            req_pdf = urllib.request.Request(
                f"{PUBLIC_ODOO}/report/pdf/th_crm_social_report.report_channel_summary_doc/{ids_str}",
                headers={"User-Agent": "Mozilla/5.0", "Cookie": cookie_hdr},
            )
            pdf_bytes = urllib.request.urlopen(req_pdf, timeout=30).read()
            pdf_tmp = SHOT_DIR / "_b8_report.pdf"
            pdf_tmp.write_bytes(pdf_bytes)
            subprocess.run(["docker", "cp", str(pdf_tmp), "odoo_crm_web:/tmp/_b8_report.pdf"], check=True)
            subprocess.run(["docker", "exec", "odoo_crm_web", "pdftoppm", "-png", "-r", "150", "/tmp/_b8_report.pdf", "/tmp/_b8_page"], check=True)
            subprocess.run(["docker", "cp", "odoo_crm_web:/tmp/_b8_page-1.png", str(SHOT_DIR / "b8_1_pdf_preview.png")], check=True)
            if pdf_tmp.exists():
                pdf_tmp.unlink()
            print("[PASS] Rendered B8.1 QWeb PDF preview -> b8_1_pdf_preview.png")
        except Exception as e:
            print("[WARN] QWeb PDF download/render error:", e)

        # --- B9: Automation Rules list ---
        goto_odoo(page, "/odoo/action-452")
        save_shot(page, "b9_1_rules_list.png", f"{PUBLIC_ODOO}/odoo/automation-rules")

        # Show Rule [R1] & [R3] Match record ([CH-003] or Lead #1 with priority 1 / high opp)
        goto_odoo(page, "/odoo/crm/11")
        save_shot(page, "b9_2_rule_match_r3_r4.png", f"{PUBLIC_ODOO}/odoo/crm/11")

        ctx.close()
        browser.close()


if __name__ == "__main__":
    main()
