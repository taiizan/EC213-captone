# -*- coding: utf-8 -*-
"""
Chụp lại 2 ảnh Odoo 18 cho bản đánh bóng báo cáo:
1. b9_1_rules_list.png (Hình 41): gỡ chip 'Include Archived' để chỉ hiển thị các Automation Rule đang bật.
2. b2_t09_cskh_task.png (Hình 12): cập nhật ảnh Project task #1 hiển thị email HTML chuẩn mới (không còn [B2-T09]).
"""

import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
sys.path.insert(0, str(BASE_DIR / ".scratch" / "chang5"))
from capture_all_b_screenshots import (
    CHROME_EXE,
    PUBLIC_ODOO,
    ensure_user_name_visible,
    goto_odoo,
    load_env,
    save_shot,
    wait_odoo_ready,
)


def main():
    env = load_env()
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
            page.select_option("select#db", env["ODOO_DB"])
        page.fill('form.oe_login_form input[name="login"]', email)
        page.fill('form.oe_login_form input[name="password"]', password)
        page.click('form.oe_login_form button[type="submit"]')
        wait_odoo_ready(page)

        # 1. Automation Rules (gỡ Include Archived nếu có)
        goto_odoo(page, "/odoo/action-452")
        rm_btn = page.locator('.o_searchview_facet:has-text("Archived") .o_facet_remove').first
        if rm_btn.count() > 0 and rm_btn.is_visible():
            rm_btn.click()
            wait_odoo_ready(page)
            ensure_user_name_visible(page)
            page.wait_for_timeout(1200)
            print("[OK] Removed Archived search facet")
        else:
            print("[INFO] No Archived facet found")
        save_shot(page, "b9_1_rules_list.png", f"{PUBLIC_ODOO}/odoo/automation-rules")

        # 2. Project Task #1 (B2-T09 CSKH sau sửa HTML #691)
        goto_odoo(page, "/odoo/action-504/1")
        save_shot(page, "b2_t09_cskh_task.png", f"{PUBLIC_ODOO}/odoo/project-tasks/1")

        ctx.close()
        browser.close()


if __name__ == "__main__":
    main()
