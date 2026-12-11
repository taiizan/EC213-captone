#!/usr/bin/env python3
"""
Kiểm chứng toàn diện Chặng 2 (Dashboard B8.2 + QWeb PDF B8.1) bằng Playwright.
- Đọc thông tin đăng nhập từ .env (không in ra màn hình).
- Kiểm tra 0 console/page error, bộ lọc Thời gian & Đội KD hoạt động, xuất PDF thành công (>5 KB).
"""
import os
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_DIR = os.path.join(ROOT, ".scratch", "chang2")


def load_env(path):
    env = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def main():
    env = load_env(os.path.join(ROOT, ".env"))
    base_url = env.get("ODOO_LOCAL_URL") or "http://localhost:8069"
    user = env["ODOO_ADMIN_EMAIL"]
    pwd = env["ODOO_ADMIN_PASSWORD"]

    os.makedirs(OUT_DIR, exist_ok=True)
    errors = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, channel="msedge")
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        page.on("pageerror", lambda e: errors.append(f"PAGEERROR: {e}"))
        page.on("console", lambda m: errors.append(f"CONSOLE_ERR: {m.text}") if m.type == "error" else None)

        # 1. Đăng nhập Odoo 18
        page.goto(f"{base_url}/web/login?db={env['ODOO_DB']}", wait_until="networkidle")
        page.fill('input[name="login"]', user)
        page.fill('input[name="password"]', pwd)
        page.click('form.oe_login_form button[type="submit"]')
        page.wait_for_url("**/odoo**", timeout=20000)
        page.wait_for_timeout(1500)

        # 2. Mở Dashboard Tổng hợp KPI qua menu Reporting trong CRM
        page.goto(f"{base_url}/odoo/crm", wait_until="domcontentloaded")
        reporting_btn = page.get_by_role("button", name="Reporting")
        reporting_btn.wait_for(state="visible", timeout=20000)
        page.wait_for_timeout(800)
        reporting_btn.click()
        page.wait_for_timeout(400)
        dash_item = page.locator("a, .dropdown-item, span").filter(has_text="Dashboard Tổng hợp KPI").first
        dash_item.click()
        page.wait_for_selector("text=Dashboard Tổng Hợp CRM & Sales", timeout=15000)
        page.wait_for_timeout(1200)

        # Chụp ảnh Dashboard đầy đủ (All)
        dash_shot = os.path.join(OUT_DIR, "verify_dashboard_b8.png")
        page.screenshot(path=dash_shot)
        print("Saved Dashboard screenshot:", dash_shot)

        # Kiểm tra 4 KPI card & bộ lọc hoạt động khi đổi Team + Period
        kpi_text_all = page.locator(".o_action").inner_text()
        assert "Tổng Cơ Hội (Pipeline)" in kpi_text_all
        assert "Tỷ Lệ Chốt Đơn (Win Rate)" in kpi_text_all
        assert "Doanh Thu Đơn Đã Xác Nhận" in kpi_text_all
        assert "Tổng Lượt Tương Tác Đa Kênh" in kpi_text_all

        team_sel = page.locator('select[name="teamId"]')
        opts = team_sel.locator("option").count()
        assert opts >= 3, f"Expected >= 3 team options (All + 2 teams), got {opts}"
        team_sel.select_option(index=1)
        page.wait_for_timeout(700)
        period_sel = page.locator('select[name="period"]')
        period_sel.select_option("year")
        page.wait_for_timeout(700)
        team_sel.select_option("")
        period_sel.select_option("all")
        page.wait_for_timeout(500)
        print("Dashboard filter test OK (team options:", opts, ")")

        # 3. Kiểm tra xuất QWeb PDF (B8.1) bằng request có session cookie
        pdf_url = f"{base_url}/report/pdf/th_crm_social_report.report_th_crm_summary_document/1,2,3,4"
        resp = ctx.request.get(pdf_url, timeout=30000)
        assert resp.status == 200, f"PDF HTTP {resp.status}"
        ctype = resp.headers.get("content-type", "")
        assert "application/pdf" in ctype, f"Unexpected PDF content-type: {ctype}"
        pdf_bytes = resp.body()
        assert len(pdf_bytes) > 5000, f"PDF too small: {len(pdf_bytes)} bytes"
        pdf_path = os.path.join(OUT_DIR, "verify_report_b8.pdf")
        with open(pdf_path, "wb") as f:
            f.write(pdf_bytes)
        print(f"Verified QWeb PDF OK: {pdf_path} ({len(pdf_bytes)/1024:.1f} KB)")

        browser.close()

    assert len(errors) == 0, f"Browser errors found: {errors}"
    print("VERIFY CHANG 2: 0 JS/CONSOLE ERRORS — ALL PASSED!")


if __name__ == "__main__":
    main()
