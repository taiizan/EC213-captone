# -*- coding: utf-8 -*-
"""Chụp 11 ảnh sắc nét (>= 1440x900) giao diện thực tế A4.9.1 và A4.9.2 trên Odoo 18."""

from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
SHOT_DIR = BASE_DIR / "output_baocao" / "screenshots" / "a49"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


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
            return true;
        }""",
        timeout=timeout_ms,
    )
    page.wait_for_timeout(1400)


def snap(page, filename):
    out = SHOT_DIR / filename
    page.screenshot(path=str(out), full_page=False)
    with Image.open(out) as im:
        w, h = im.size
    kb = out.stat().st_size / 1024
    print(f"SHOT {filename}: {w}x{h} ({kb:.1f} KB)")
    assert w >= 1440 and h >= 900, f"Kích thước nhỏ hơn 1440x900: {filename}"
    assert kb > 10, f"Ảnh quá nhẹ/trắng: {filename}"


def switch_view(page, view_type):
    # Odoo 18 view switcher buttons: .o_switch_view.o_list / .o_pivot / .o_graph
    btn = page.locator(f"button.o_switch_view.o_{view_type}").first
    btn.wait_for(state="visible", timeout=15000)
    btn.click()
    wait_odoo_ready(page)
    if view_type == "graph":
        page.wait_for_selector("canvas", timeout=15000)
        page.wait_for_timeout(800)


def main():
    SHOT_DIR.mkdir(parents=True, exist_ok=True)
    env = load_env()
    base_url = "http://localhost:8069"
    db_name = env["ODOO_DB"]
    email = env["ODOO_ADMIN_EMAIL"]
    password = env["ODOO_ADMIN_PASSWORD"]

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME_EXE,
            headless=True,
            args=["--disable-gpu", "--no-sandbox", "--window-size=1520,920"],
        )
        context = browser.new_context(viewport={"width": 1520, "height": 920}, device_scale_factor=1)
        page = context.new_page()

        # Đăng nhập Odoo 18
        page.goto(f"{base_url}/web/login", wait_until="domcontentloaded", timeout=30000)
        page.wait_for_selector('form.oe_login_form input[name="login"]', timeout=20000)
        if page.locator("select#db").count() > 0:
            page.select_option("select#db", db_name)
        page.fill('form.oe_login_form input[name="login"]', email)
        page.fill('form.oe_login_form input[name="password"]', password)
        page.click('form.oe_login_form button[type="submit"]')
        page.wait_for_selector(".o_main_navbar, .o_home_menu", timeout=30000)
        wait_odoo_ready(page)

        # --- A4.9.1: Module Info th_crm_social_webhook (id=711) ---
        page.goto(f"{base_url}/odoo/apps/711", wait_until="domcontentloaded", timeout=30000)
        wait_odoo_ready(page)
        snap(page, "a49_1_01_module_info.png")

        # --- A4.9.1: Form View crm.lead (#9 = [CH-008] Won) mở Tab Lịch sử tương tác ---
        page.goto(f"{base_url}/odoo/crm/9", wait_until="domcontentloaded", timeout=30000)
        wait_odoo_ready(page)
        tab = page.locator("a.nav-link:has-text('Lịch sử tương tác')").first
        tab.wait_for(state="visible", timeout=15000)
        tab.click()
        page.wait_for_timeout(800)
        snap(page, "a49_1_02_lead_form_tab_interactions.png")

        # --- A4.9.1: Menu Danh sách Lịch sử tương tác (action=454) ---
        page.goto(f"{base_url}/odoo/action-454", wait_until="domcontentloaded", timeout=30000)
        wait_odoo_ready(page)
        snap(page, "a49_1_03_interaction_list.png")

        # --- A4.9.1: Form View chi tiết 1 lượt tương tác ---
        page.goto(f"{base_url}/odoo/action-454/1", wait_until="domcontentloaded", timeout=30000)
        page.wait_for_selector(".o_form_view", timeout=20000)
        wait_odoo_ready(page)
        snap(page, "a49_1_04_interaction_form.png")

        # --- A4.9.2: Module Info th_crm_social_report (id=712) ---
        page.goto(f"{base_url}/odoo/apps/712", wait_until="domcontentloaded", timeout=30000)
        wait_odoo_ready(page)
        snap(page, "a49_2_00_module_info.png")

        # --- A4.9.2: Báo cáo 1 - Hiệu quả theo Kênh tiếp cận (action=455) ---
        page.goto(f"{base_url}/odoo/action-455", wait_until="domcontentloaded", timeout=30000)
        wait_odoo_ready(page)
        snap(page, "a49_2_01_channel_list.png")

        switch_view(page, "pivot")
        snap(page, "a49_2_02_channel_pivot.png")

        switch_view(page, "graph")
        snap(page, "a49_2_03_channel_graph.png")

        # --- A4.9.2: Báo cáo 2 - Hiệu suất theo Nhân viên tư vấn (action=456) ---
        page.goto(f"{base_url}/odoo/action-456", wait_until="domcontentloaded", timeout=30000)
        wait_odoo_ready(page)
        snap(page, "a49_2_04_salesperson_list.png")

        switch_view(page, "pivot")
        snap(page, "a49_2_05_salesperson_pivot.png")

        switch_view(page, "graph")
        snap(page, "a49_2_06_salesperson_graph.png")

        browser.close()
    print("ALL_11_SCREENSHOTS_OK")


if __name__ == "__main__":
    main()
