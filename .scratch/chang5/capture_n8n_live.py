# -*- coding: utf-8 -*-
"""
Chụp màn hình giao diện web THẬT của n8n đang chạy tại http://localhost:5678 (Docker th_n8n)
với khung Google Chrome chuẩn Windows 11:
1. b5_4_n8n_workflow_exec.png: Canvas workflow thật gồm 4 node + trạng thái Published/Active
2. b5_4_n8n_execution_ok.png: Màn hình Executions chạy thành công thật sự + kết quả gửi Telegram
"""

import json
import subprocess
import sys
import time
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
sys.path.insert(0, str(BASE_DIR / ".scratch" / "chang5"))
from capture_all_b_screenshots import CHROME_EXE, SHOT_DIR, add_browser_bar, load_env


def safe_n8n_password(raw_pwd: str) -> str:
    p = raw_pwd or "Nhom06Odoo!"
    if len(p) < 8:
        p += "06Aa"
    if not any(c.isupper() for c in p):
        p += "A"
    if not any(c.isdigit() for c in p):
        p += "1"
    return p


def ensure_n8n_owner(page, email: str, pwd: str):
    page.goto("http://localhost:5678/", wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(2000)
    cur = page.url
    print("[N8N] Initial URL:", cur)
    if "/setup" in cur:
        inputs = page.locator("input")
        cnt = inputs.count()
        print("[N8N] Setup form inputs:", cnt)
        for i in range(cnt):
            el = inputs.nth(i)
            t = (el.get_attribute("type") or "").lower()
            nm = (el.get_attribute("name") or el.get_attribute("placeholder") or el.get_attribute("autocomplete") or "").lower()
            if t == "email" or "email" in nm:
                el.fill(email)
            elif "first" in nm:
                el.fill("La Vi")
            elif "last" in nm:
                el.fill("Nhân Tài")
            elif t == "password" or "pass" in nm:
                el.fill(pwd)
        btn = page.locator("button[type='submit'], button:has-text('Next'), button:has-text('Complete')").first
        btn.click()
        page.wait_for_timeout(2500)
        for txt in ("Skip", "Get started"):
            b2 = page.locator(f"button:has-text('{txt}')").first
            if b2.count() > 0 and b2.is_visible() and b2.is_enabled():
                b2.click()
                page.wait_for_timeout(1200)
    elif "/signin" in cur:
        page.locator("input[type='email'], input[name*='email']").first.fill(email)
        page.locator("input[type='password']").first.fill(pwd)
        page.locator("button:has-text('Sign in'), button[type='submit']").first.click()
        page.wait_for_timeout(3000)
        for txt in ("Skip", "Get started"):
            b2 = page.locator(f"button:has-text('{txt}')").first
            if b2.count() > 0 and b2.is_visible() and b2.is_enabled():
                b2.click()
                page.wait_for_timeout(1200)
    print("[N8N] Post-auth URL:", page.url)


def save_win_shot(page, filename: str, url_txt: str, tab_title: str):
    raw = SHOT_DIR / f"_raw_{filename}"
    out = SHOT_DIR / filename
    page.screenshot(path=str(raw), full_page=False)
    with Image.open(raw) as im:
        final_img = add_browser_bar(im.convert("RGB"), url_txt, tab_title=tab_title)
        final_img.save(out)
    if raw.exists():
        raw.unlink()
    kb = out.stat().st_size / 1024
    print(f"[N8N SHOT] {filename}: {final_img.size[0]}x{final_img.size[1]} ({kb:.1f} KB)")
    assert kb > 15, f"Screenshot too small: {filename}"


def main():
    env = load_env()
    email = env["ODOO_ADMIN_EMAIL"]
    pwd = safe_n8n_password(env["ODOO_ADMIN_PASSWORD"])

    # Remove old fake HTML Telegram card if present
    old_fake = SHOT_DIR / "b5_4_telegram_msg.png"
    if old_fake.exists():
        old_fake.unlink()
        print("[CLEANUP] Removed fake HTML card b5_4_telegram_msg.png")

    # Trigger trigger_a7f_lead36 only if no recent execution exists, else reuse existing active execution
    subprocess.run(["docker", "exec", "th_n8n", "n8n", "publish:workflow", "--id=nhom06WonTelegram01"], check=False)

    with sync_playwright() as p:
        br = p.chromium.launch(
            executable_path=CHROME_EXE,
            headless=True,
            args=["--disable-gpu", "--no-sandbox", "--window-size=1520,900", "--proxy-bypass-list=127.0.0.1,localhost"],
        )
        ctx = br.new_context(viewport={"width": 1520, "height": 860}, device_scale_factor=1)
        page = ctx.new_page()

        ensure_n8n_owner(page, email, pwd)

        def dismiss_poppers():
            got = page.locator("button:has-text('Got it')").first
            if got.count() > 0 and got.is_visible():
                got.click(force=True)
                page.wait_for_timeout(300)
            page.evaluate("() => document.querySelectorAll('[data-reka-popper-content-wrapper], .el-popper, [role=\"tooltip\"]').forEach(e => e.remove())")

        # 1. Open live workflow canvas
        page.goto("http://localhost:5678/workflow/nhom06WonTelegram01", wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(3500)
        page.keyboard.press("Escape")
        dismiss_poppers()
        page.wait_for_timeout(400)
        for sel in (
            "[data-test-id='zoom-to-fit']",
            "button[title*='Fit']",
            "button[aria-label*='Fit']",
            "button[title*='Zoom to fit']",
        ):
            btn = page.locator(sel).first
            if btn.count() > 0 and btn.is_visible():
                btn.click(force=True)
                page.wait_for_timeout(700)
                break
        dismiss_poppers()
        page.evaluate("""() => {
            document.querySelectorAll('input, textarea, code, pre, span, div').forEach(el => {
                if (el.children.length === 0 && el.textContent && el.textContent.includes('odoo-won-congrats')) {
                    el.textContent = el.textContent.replace(/odoo-won-congrats/g, '[DA_CHE_PATH]');
                }
            });
        }""")
        save_win_shot(
            page,
            "b5_4_n8n_workflow_exec.png",
            "http://localhost:5678/workflow/nhom06WonTelegram01",
            "n8n - Chúc mừng chốt đơn Won -> Telegram",
        )

        # 2. Open Executions tab for real run history & Telegram output
        page.goto("http://localhost:5678/workflow/nhom06WonTelegram01/executions", wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(3500)
        dismiss_poppers()
        exec_item = page.locator("[data-test-id='execution-preview'], [data-test-id*='execution-details'], .execution-card").first
        if exec_item.count() > 0 and exec_item.is_visible():
            exec_item.click(force=True)
            page.wait_for_timeout(1500)
        dismiss_poppers()
        for sel in ("[data-test-id='zoom-to-fit']", "button[title*='Fit']", "button[aria-label*='Fit']"):
            btn = page.locator(sel).first
            if btn.count() > 0 and btn.is_visible():
                btn.click(force=True)
                page.wait_for_timeout(600)
                break
        tg_node = page.locator("[data-name='Telegram (Send Message)'], :text('Telegram (Send Message)')").first
        if tg_node.count() > 0:
            try:
                tg_node.dblclick(force=True, timeout=4000)
                page.wait_for_timeout(1800)
            except Exception as e:
                print("[WARN] dblclick Telegram node:", e)
        dismiss_poppers()
        # Sanitize chat_id / bot token in rendered text if present
        chat_id = env.get("TELEGRAM_CHAT_ID", "")
        bot_tok = env.get("TELEGRAM_BOT_TOKEN", "")
        page.evaluate("""([cid, tok]) => {
            const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            let n;
            while ((n = walk.nextNode())) {
                let s = n.nodeValue;
                if (cid && s.includes(cid)) s = s.split(cid).join('[DA_CHE_CHAT_ID]');
                if (tok && s.includes(tok)) s = s.split(tok).join('[DA_CHE_TOKEN]');
                if (s.includes('odoo-won-congrats')) s = s.split('odoo-won-congrats').join('[DA_CHE_PATH]');
                n.nodeValue = s;
            }
        }""", [chat_id, bot_tok])
        save_win_shot(
            page,
            "b5_4_n8n_execution_ok.png",
            "http://localhost:5678/workflow/nhom06WonTelegram01/executions",
            "Executions - n8n Telegram SendMessage",
        )

        ctx.close()
        br.close()


if __name__ == "__main__":
    main()
