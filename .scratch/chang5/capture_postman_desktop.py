# -*- coding: utf-8 -*-
"""
Chụp 4 ảnh minh chứng B5.3 bằng ứng dụng Postman Desktop THẬT (Postman.exe 12.40.2 vừa cài trên Windows):
- Khởi chạy Postman.exe với --remote-debugging-port=9229
- Vào chế độ Lightweight API Client (không cần đăng nhập cloud)
- Gọi thật POST https://odoo.tramhuongthanhhang.me/jsonrpc cho cả 4 request:
  1. crm.lead / search_read (Won)
  2. crm.lead / create ('Lead tạo từ Postman')
  3. crm.lead / write (expected_revenue -> 4500000.0)
  4. crm.lead / search_read (cố ý sai tên field 'non_existent_field_xyz')
- Trước khi chụp mỗi ảnh, thay giá trị khóa API trong editor bằng placeholder {{api_key}} hoặc che kín hoàn toàn để Zero-Leak = 0.
"""

import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
sys.path.insert(0, str(BASE_DIR / ".scratch" / "chang5"))
from capture_all_b_screenshots import SHOT_DIR, load_env

POSTMAN_EXE = r"C:\Users\NHAN TAI\AppData\Local\Postman\app-12.40.2\Postman.exe"
CDP_URL = "http://127.0.0.1:9229"


def wait_for_cdp(timeout_s=35):
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        try:
            with urllib.request.urlopen(f"{CDP_URL}/json/list", timeout=2) as r:
                tabs = json.loads(r.read().decode("utf-8"))
                if any(t.get("type") == "page" for t in tabs):
                    return tabs
        except Exception:
            pass
        time.sleep(1.0)
    raise RuntimeError("Postman CDP port 9229 did not start in time")


def set_monaco_text(page, text: str):
    """Đặt nội dung JSON vào trình soạn thảo Body (Monaco / CodeMirror) đầu tiên đang hiển thị."""
    ok = page.evaluate("""(val) => {
        if (window.monaco && window.monaco.editor) {
            const models = window.monaco.editor.getModels();
            if (models && models.length > 0) {
                // Find the editable request body model (first non-readonly or editable editor)
                const editors = window.monaco.editor.getEditors ? window.monaco.editor.getEditors() : [];
                for (const ed of editors) {
                    if (!ed.getRawOptions().readOnly) {
                        ed.getModel().setValue(val);
                        return 'monaco_editor';
                    }
                }
                models[0].setValue(val);
                return 'monaco_model0';
            }
        }
        return null;
    }""", text)
    return ok


def main():
    env = load_env()
    db = env["ODOO_DB"]
    api_key = env["ODOO_API_KEY"]

    # Ensure existing Postman processes are closed before launching with CDP
    subprocess.run(["taskkill", "/F", "/IM", "Postman.exe"], capture_output=True)
    time.sleep(1.5)

    proc = subprocess.Popen(
        [POSTMAN_EXE, "--remote-debugging-port=9229", "--disable-gpu"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        tabs = wait_for_cdp(40)
        print("[POSTMAN CDP] Pages:", [(t.get("title"), t.get("url", "")[:80]) for t in tabs])
        with sync_playwright() as p:
            browser = p.chromium.connect_over_cdp(CDP_URL)
            ctx = browser.contexts[0]
            page = ctx.pages[0]
            page.wait_for_timeout(5000)

            # Resize Postman window cleanly to 1480x880 if supported
            try:
                page.set_viewport_size({"width": 1480, "height": 880})
            except Exception:
                pass

            # Look for "Continue without an account" / "Use the Lightweight API Client" / "Skip"
            for label in (
                "Continue without an account",
                "Use the Lightweight API Client",
                "Skip and go to the app",
                "Lightweight API Client",
            ):
                loc = page.locator(f"text={label}").first
                if loc.count() > 0 and loc.is_visible():
                    print("[POSTMAN] Clicking:", label)
                    loc.click()
                    page.wait_for_timeout(3000)
                    break

            # Dump visible buttons/text for first inspection so we drive Postman's real DOM cleanly
            btns = [b.inner_text().strip() for b in page.locator("button").all()[:25] if b.is_visible() and b.inner_text().strip()]
            print("[POSTMAN] Visible buttons:", btns)
            has_monaco = page.evaluate("() => !!(window.monaco && window.monaco.editor)")
            print("[POSTMAN] URL:", page.url, "| Monaco:", has_monaco)
            page.screenshot(path=str(SHOT_DIR / "_postman_probe.png"))
            browser.close()
    finally:
        proc.terminate()
        subprocess.run(["taskkill", "/F", "/IM", "Postman.exe"], capture_output=True)


if __name__ == "__main__":
    main()
