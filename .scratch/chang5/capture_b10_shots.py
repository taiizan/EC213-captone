# -*- coding: utf-8 -*-
import subprocess
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
sys.path.insert(0, str(BASE_DIR / ".scratch" / "chang5"))
from capture_all_b_screenshots import load_env, rpc_public, save_shot

CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def main():
    env = load_env()
    proc = subprocess.Popen(
        ["py", "-3", str(BASE_DIR / "ai_agent" / "demo_web.py")],
        cwd=str(BASE_DIR),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    time.sleep(3)
    try:
        with sync_playwright() as p:
            br = p.chromium.launch(
                executable_path=CHROME_EXE,
                headless=True,
                args=["--disable-gpu", "--no-sandbox", "--proxy-bypass-list=127.0.0.1,localhost"],
            )
            ctx = br.new_context(viewport={"width": 1440, "height": 860}, device_scale_factor=1)
            pg = ctx.new_page()
            pg.goto("http://127.0.0.1:8095/", wait_until="domcontentloaded", timeout=20000)
            pg.wait_for_timeout(1200)

            btn1 = pg.locator("button:has-text('Tư vấn & Tạo Lead')").first
            if btn1.count() > 0:
                btn1.click()
                pg.wait_for_selector("text=Đã tạo Lead", timeout=15000)
                pg.evaluate("() => window.scrollTo(0, document.body.scrollHeight)")
                pg.wait_for_timeout(800)
            save_shot(pg, "b10_1_tuvan_agent.png", "http://127.0.0.1:8095/")

            tab2 = pg.locator("button:has-text('Kiểm tra Pipeline')").first
            if tab2.count() > 0:
                tab2.click()
                pg.wait_for_timeout(600)
            btn2 = pg.locator("button:has-text('Quét & Gửi Báo cáo'), button:has-text('Quét')").last
            if btn2.count() > 0:
                btn2.click()
                pg.wait_for_timeout(5000)
            save_shot(pg, "b10_2_auditor_agent.png", "http://127.0.0.1:8095/")

            ctx.close()
            br.close()
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()

    leads = rpc_public(
        env["ODOO_DB"],
        env["ODOO_API_KEY"],
        "crm.lead",
        "search_read",
        [["|", ("name", "ilike", "AI Agent"), ("email_from", "=", "quocanh.ai@thanhhang.example.com")]],
        {"fields": ["id", "name"], "order": "id desc"},
    )
    if leads:
        print("Cleaning up temp AI Agent demo leads:", leads)
        rpc_public(env["ODOO_DB"], env["ODOO_API_KEY"], "crm.lead", "unlink", [[l["id"] for l in leads]])


if __name__ == "__main__":
    main()
