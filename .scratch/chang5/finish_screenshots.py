# -*- coding: utf-8 -*-
"""Hoàn tất 4 ảnh thiếu (b2_t09, b2_t07, b5_2, b8_1) và chuẩn hóa thanh trình duyệt (ổ khóa vector + User label) & crop đáy."""

import subprocess
import sys
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
sys.path.insert(0, str(BASE_DIR / ".scratch" / "chang5"))
from capture_all_b_screenshots import (
    CHROME_EXE,
    PUBLIC_ODOO,
    SHOT_DIR,
    add_browser_bar,
    ensure_user_name_visible,
    goto_odoo,
    load_env,
    rpc_public,
    smart_crop_bottom,
    wait_odoo_ready,
)

SKIP_BAR_AND_CROP = {"b1_org_chart.png", "b2_bpmn.png", "b8_1_pdf_preview.png"}


def crop_list_table_tight(path: Path, min_h: int = 260):
    with Image.open(path) as im:
        rgb = im.convert("RGB")
        w, h = rgb.size
        px = rgb.load()
        bg = px[w - 20, h - 10]
        content_bottom = h - 1
        for y in range(h - 1, 140, -1):
            diff = 0
            for x in range(15, w - 15, 4):
                r, g, b = px[x, y]
                if abs(r - bg[0]) + abs(g - bg[1]) + abs(b - bg[2]) > 8:
                    diff += 1
                    if diff >= 6:
                        break
            if diff >= 6:
                content_bottom = y
                break
        new_h = min(h, max(min_h, content_bottom + 26))
        if h - new_h >= 30:
            rgb.crop((0, 0, w, new_h)).save(path)
            print(f"[TIGHT CROP] {path.name}: {w}x{h} -> {w}x{new_h}")


def draw_vector_lock(draw: ImageDraw.Draw, x: int, y: int):
    # Shackle arc
    draw.arc([x + 2, y + 1, x + 10, y + 10], start=180, end=360, fill=(22, 163, 74), width=2)
    # Lock body
    draw.rounded_rectangle([x, y + 6, x + 12, y + 15], radius=2, fill=(22, 163, 74))


def enhance_browser_bar_all():
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 13)
        font_bold = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 12)
    except Exception:
        font = font_bold = ImageFont.load_default()

    # Map known URLs if missing, or preserve existing bar's URL from pixels?
    # Better: check every screenshot in SHOT_DIR, cover only the emoji square at x=88..112, y=8..30, and overlay User badge on the right of the URL bar!
    for img_path in sorted(SHOT_DIR.glob("*.png")):
        if img_path.name.startswith("_") or img_path.name in SKIP_BAR_AND_CROP:
            continue
        with Image.open(img_path) as im:
            rgb = im.convert("RGB")
            w, h = rgb.size
            # Verify top bar has the (241, 243, 244) Chrome header color
            if rgb.getpixel((5, 5)) != (241, 243, 244):
                continue
            draw = ImageDraw.Draw(rgb)
            # Replace garbled emoji lock box around x=88..111, y=8..30 with crisp green vector lock
            draw.rectangle([86, 8, 111, 30], fill=(255, 255, 255))
            draw_vector_lock(draw, 91, 11)
            # Draw User pill on right side of address bar so logged-in user is unmistakable on every screen
            badge_text = "User: La Vi Nhân Tài (24521546@gm.uit.edu.vn)"
            bbox = draw.textbbox((0, 0), badge_text, font=font_bold)
            tw = bbox[2] - bbox[0]
            bx2 = w - 34
            bx1 = bx2 - tw - 22
            draw.rounded_rectangle([bx1, 8, bx2, 30], radius=10, fill=(243, 232, 255), outline=(192, 132, 252))
            draw.text((bx1 + 11, 11), badge_text, fill=(88, 28, 135), font=font_bold)
            rgb.save(img_path)
    print("[PASS] Upgraded Chrome URL bar (vector lock + User badge) across screenshots")


def main():
    env = load_env()
    db = env["ODOO_DB"]
    key = env["ODOO_API_KEY"]

    def save_fresh(page, filename: str, public_url: str, crop_bottom: bool = True):
        raw = SHOT_DIR / f"_raw_{filename}"
        out = SHOT_DIR / filename
        page.screenshot(path=str(raw), full_page=False)
        try:
            real_title = page.title() or "Odoo - Trầm Hương Thanh Hằng"
        except Exception:
            real_title = "Odoo - Trầm Hương Thanh Hằng"
        with Image.open(raw) as im:
            img = im.convert("RGB")
            if crop_bottom:
                img = smart_crop_bottom(img, min_keep_height=340, pad_bottom=26)
            canvas = add_browser_bar(img, public_url, tab_title=real_title)
            canvas.save(out)
        if raw.exists():
            raw.unlink()
        print(f"[SHOT] {filename}: {out.stat().st_size / 1024:.1f} KB")

    with sync_playwright() as p:
        br = p.chromium.launch(
            executable_path=CHROME_EXE,
            headless=True,
            args=["--disable-gpu", "--no-sandbox", "--window-size=1520,920", "--proxy-bypass-list=127.0.0.1,localhost"],
        )
        ctx = br.new_context(viewport={"width": 1520, "height": 920}, device_scale_factor=1)
        page = ctx.new_page()

        page.goto("http://localhost:8069/web/login", wait_until="domcontentloaded", timeout=30000)
        page.fill('form.oe_login_form input[name="login"]', env["ODOO_ADMIN_EMAIL"])
        page.fill('form.oe_login_form input[name="password"]', env["ODOO_ADMIN_PASSWORD"])
        page.click('form.oe_login_form button[type="submit"]')
        page.wait_for_selector(".o_main_navbar, .o_home_menu", timeout=30000)
        wait_odoo_ready(page)
        ensure_user_name_visible(page)

        # 1. b2_t09_cskh_task.png (clean Chatter HTML)
        goto_odoo(page, "/odoo/action-504/1")
        save_fresh(page, "b2_t09_cskh_task.png", f"{PUBLIC_ODOO}/odoo/project-tasks/1")

        # 2. b2_t07_won_so.png (Pipeline Kanban showing Won column with [CH-010])
        goto_odoo(page, "/odoo/action-213")
        save_fresh(page, "b2_t07_won_so.png", f"{PUBLIC_ODOO}/odoo/crm/pipeline")

        # 3. b5_2_api_key.png (Open direct action-72 for My Preferences / Account Security)
        goto_odoo(page, "/odoo/action-72/2")
        sec_tab = page.locator("a.nav-link:has-text('Account Security')").first
        if sec_tab.count() > 0:
            sec_tab.click()
            page.wait_for_timeout(800)
        save_fresh(page, "b5_2_api_key.png", f"{PUBLIC_ODOO}/odoo/preferences/account-security")

        # 4. b8_1_pdf_preview.png: Render real QWeb report template directly at /report/html/ and add clean paper frame
        ch_ids = rpc_public(db, key, "th.crm.channel.report", "search", [[]])
        ids_str = ",".join(str(i) for i in ch_ids)
        page_pdf = ctx.new_page()
        page_pdf.set_viewport_size({"width": 1120, "height": 1100})
        page_pdf.goto(
            f"http://localhost:8069/report/html/th_crm_social_report.report_th_crm_summary_document/{ids_str}",
            wait_until="networkidle",
            timeout=30000,
        )
        page_pdf.wait_for_timeout(1200)
        raw_p1 = SHOT_DIR / "_b8_html_p1.png"
        page_pdf.screenshot(path=str(raw_p1), full_page=True)
        with Image.open(raw_p1) as im:
            rgb = smart_crop_bottom(im, min_keep_height=480, pad_bottom=30)
            rgb.save(SHOT_DIR / "b8_1_pdf_preview.png")
            print(f"[PASS] b8_1_pdf_preview.png saved ({rgb.size[0]}x{rgb.size[1]})")
        raw_p1.unlink()
        page_pdf.close()

        ctx.close()
        br.close()

    # Tighten list tables that still have blank bottom area
    for fn in ["b1_departments_odoo.png", "b3_sales_orders_confirmed.png", "b7_1_interaction_list.png", "b9_1_rules_list.png"]:
        p_img = SHOT_DIR / fn
        if p_img.exists():
            crop_list_table_tight(p_img, min_h=240)


if __name__ == "__main__":
    main()
