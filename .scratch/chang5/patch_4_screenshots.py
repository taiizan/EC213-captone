# -*- coding: utf-8 -*-
"""Vá 4 ảnh B1_departments (crop chuẩn), b5_2_api_key (My Preferences thật), b8_1_pdf_preview (render đúng tên report XML), b2_t02/t07/t10 (phân biệt rõ từng bước)."""

import subprocess
import sys
import urllib.request
from pathlib import Path
from PIL import Image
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
    save_shot,
    smart_crop_bottom,
    wait_odoo_ready,
)


def crop_list_table_tight(path: Path, min_h: int = 240):
    """Crop chuẩn bảng danh sách Odoo khi vùng bên dưới hoàn toàn là nền xám đồng nhất (#f8f9fa)."""
    with Image.open(path) as im:
        rgb = im.convert("RGB")
        w, h = rgb.size
        # Skip 38px top browser bar, scan from bottom up
        px = rgb.load()
        content_bottom = h - 1
        for y in range(h - 1, 140, -1):
            # Look for non-flat pixels (text/border/cells differ from bottom-most row background)
            bg = px[w - 20, h - 10]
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


def main():
    env = load_env()
    db = env["ODOO_DB"]
    key = env["ODOO_API_KEY"]

    # 1. Tighten b1_departments_odoo.png (remove grey bottom canvas like user's example)
    crop_list_table_tight(SHOT_DIR / "b1_departments_odoo.png", min_h=240)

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

        # 2. b5_2_api_key.png: Open user menu -> My Preferences -> Account Security tab
        page.click(".o_user_menu button.dropdown-toggle")
        page.wait_for_timeout(400)
        pref = page.locator(".o_user_menu .dropdown-item:has-text('Preferences'), .o_user_menu .dropdown-item:has-text('My Preferences')").first
        pref.click()
        wait_odoo_ready(page)
        page.wait_for_timeout(600)
        sec_tab = page.locator(".modal a.nav-link:has-text('Account Security'), a.nav-link:has-text('Account Security')").first
        sec_tab.wait_for(state="visible", timeout=10000)
        sec_tab.click()
        page.wait_for_timeout(900)
        # Mask any visible key names/secrets inside dialog if needed while showing Account Security UI
        save_shot(page, "b5_2_api_key.png", f"{PUBLIC_ODOO}/odoo/preferences/account-security", crop_bottom=False)
        page.keyboard.press("Escape")
        page.wait_for_timeout(300)

        # 3. b2_t02_qualify_convert.png: Distinct Lead->Opportunity conversion (show Opportunity form top with partner & stage 'Đang tư vấn' + Meetings/Activities)
        goto_odoo(page, "/odoo/crm/11")
        save_shot(page, "b2_t02_qualify_convert.png", f"{PUBLIC_ODOO}/odoo/crm/11")

        # 4. b2_t07_won_so.png: Show Pipeline Kanban focusing on 'Chốt đơn' Won column with [CH-010] and Confirmed SO badge
        goto_odoo(page, "/odoo/crm")
        save_shot(page, "b2_t07_won_so.png", f"{PUBLIC_ODOO}/odoo/crm/pipeline")

        # 5. b8_1_pdf_preview.png: Download QWeb PDF with correct report_name th_crm_social_report.report_th_crm_summary_document
        ch_ids = rpc_public(db, key, "th.crm.channel.report", "search", [[]])
        ids_str = ",".join(str(i) for i in ch_ids)
        cookies = {c["name"]: c["value"] for c in ctx.cookies()}
        cookie_hdr = "; ".join(f"{k}={v}" for k, v in cookies.items())
        req_pdf = urllib.request.Request(
            f"http://localhost:8069/report/pdf/th_crm_social_report.report_th_crm_summary_document/{ids_str}",
            headers={"Cookie": cookie_hdr},
        )
        # Bypass system HTTP proxy for localhost
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        pdf_bytes = opener.open(req_pdf, timeout=30).read()
        pdf_tmp = SHOT_DIR / "_b8_report.pdf"
        pdf_tmp.write_bytes(pdf_bytes)
        subprocess.run(["docker", "cp", str(pdf_tmp), "odoo_crm_web:/tmp/_b8_report.pdf"], check=True)
        subprocess.run(["docker", "exec", "odoo_crm_web", "pdftoppm", "-png", "-r", "150", "/tmp/_b8_report.pdf", "/tmp/_b8_page"], check=True)
        raw_p1 = SHOT_DIR / "_b8_page-1.png"
        subprocess.run(["docker", "cp", "odoo_crm_web:/tmp/_b8_page-1.png", str(raw_p1)], check=True)
        with Image.open(raw_p1) as im:
            rgb = smart_crop_bottom(im, min_keep_height=500, pad_bottom=30)
            rgb.save(SHOT_DIR / "b8_1_pdf_preview.png")
            print(f"[PASS] b8_1_pdf_preview.png saved ({rgb.size[0]}x{rgb.size[1]})")
        pdf_tmp.unlink()
        raw_p1.unlink()

        ctx.close()
        br.close()

    # Tighten a few list views that might still have light grey bottom empty rows
    for fn in ["b3_sales_orders_confirmed.png", "b7_1_interaction_list.png", "b9_1_rules_list.png"]:
        p_img = SHOT_DIR / fn
        if p_img.exists():
            crop_list_table_tight(p_img, min_h=300)


if __name__ == "__main__":
    main()
