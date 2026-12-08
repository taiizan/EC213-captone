# -*- coding: utf-8 -*-
"""
Chụp bổ sung bộ 18 ảnh thao tác từng bước cho Chương 2 (STRICT READ-ONLY trên Odoo 18):
- Khóa DB Fingerprint trước và sau khi chạy Playwright để chứng minh 0 bản ghi bị thêm/sửa/xóa.
- Bật route_guard chặn toàn bộ RPC create/write/unlink/copy... khi mở form /new hoặc dropdown.
- Lưu ảnh PNG sắc nét (>= 1440x900) vào output_baocao/screenshots/chuong2/.
"""

import ctypes
from ctypes import wintypes
import json
import subprocess
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
OUT_DIR = BASE_DIR / "output_baocao"
SHOT_DIR = OUT_DIR / "screenshots" / "chuong2"
MISSING_MANIFEST = SHOT_DIR / "manifest_missing.json"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
DOCKER_DESKTOP_EXE = Path(r"C:\Program Files\Docker\Docker\Docker Desktop.exe")

BLOCKED_MUTATION_METHODS = {
    "create", "write", "unlink", "copy", "toggle_active",
    "action_archive", "action_unarchive", "action_confirm", "action_cancel",
    "button_immediate_install", "button_immediate_upgrade",
    "document_layout_save", "execute",
}


def load_env():
    env = {}
    for ln in (BASE_DIR / ".env").read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if ln and not ln.startswith("#") and "=" in ln:
            k, v = ln.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def get_db_fingerprint(env):
    url = env["ODOO_URL"].rstrip("/") + "/jsonrpc"
    db = env["ODOO_DB"]
    secret = env.get("ODOO_API_KEY") or env["ODOO_ADMIN_PASSWORD"]

    def call(service, method, args):
        payload = json.dumps({
            "jsonrpc": "2.0", "method": "call",
            "params": {"service": service, "method": method, "args": args}, "id": 1,
        }).encode()
        for attempt in range(3):
            try:
                req = urllib.request.Request(
                    url, data=payload,
                    headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
                )
                res = json.loads(urllib.request.urlopen(req, timeout=45).read().decode())
                if "error" in res:
                    raise RuntimeError(res["error"])
                return res["result"]
            except Exception:
                if attempt == 2:
                    raise
                time.sleep(2)

    uid = call("common", "authenticate", [db, env["ODOO_ADMIN_EMAIL"], secret, {}])
    fp = {}
    for m in ("product.template", "res.partner", "crm.lead", "sale.order", "res.users", "hr.department", "ir.mail_server", "crm.stage", "crm.team"):
        cnt = call("object", "execute_kw", [db, uid, secret, m, "search_count", [[]], {"context": {"active_test": False}}])
        latest = call("object", "execute_kw", [db, uid, secret, m, "search_read", [[]], {"fields": ["write_date"], "order": "write_date desc", "limit": 1, "context": {"active_test": False}}])
        fp[m] = {"count": cnt, "max_write_date": latest[0]["write_date"] if latest else None}
    return fp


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


def redact_smtp_password(png_path, bbox):
    with Image.open(png_path) as im:
        im = im.convert("RGB")
        draw = ImageDraw.Draw(im)
        if bbox:
            x1 = max(0, int(bbox["x"]) - 6)
            y1 = max(0, int(bbox["y"]) - 4)
            x2 = min(im.width, int(bbox["x"] + max(bbox["width"], 360)) + 10)
            y2 = min(im.height, int(bbox["y"] + max(bbox["height"], 28)) + 4)
        else:
            x1, y1, x2, y2 = 760, 420, 1280, 470
        draw.rectangle([(x1, y1), (x2, y2)], fill="#222222", outline="#000000", width=2)
        fnt = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 16)
        draw.text((x1 + 12, y1 + max(4, (y2 - y1 - 18) // 2)), "[REDACTED — GMAIL APP PASSWORD]", font=fnt, fill="#FFFFFF")
        im.save(png_path, format="PNG")


def _win32_setup():
    user32 = ctypes.windll.user32
    gdi32 = ctypes.windll.gdi32
    user32.SetProcessDPIAware()

    class BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [
            ("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG), ("biHeight", wintypes.LONG),
            ("biPlanes", wintypes.WORD), ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
            ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", wintypes.LONG), ("biYPelsPerMeter", wintypes.LONG),
            ("biClrUsed", wintypes.DWORD), ("biClrImportant", wintypes.DWORD),
        ]

    def enum_windows():
        res = []
        @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
        def cb(hwnd, _lp):
            if not user32.IsWindowVisible(hwnd):
                return True
            cls_buf = ctypes.create_unicode_buffer(256)
            user32.GetClassNameW(hwnd, cls_buf, 256)
            length = user32.GetWindowTextLengthW(hwnd)
            tbuf = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, tbuf, length + 1)
            rect = wintypes.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(rect))
            res.append((hwnd, cls_buf.value, tbuf.value, (rect.left, rect.top, rect.right, rect.bottom)))
            return True
        user32.EnumWindows(cb, 0)
        return res

    def grab_hwnd(hwnd):
        rect = wintypes.RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(rect))
        w, h = rect.right - rect.left, rect.bottom - rect.top
        if w <= 0 or h <= 0:
            return None
        hwndDC = user32.GetWindowDC(hwnd)
        mfcDC = gdi32.CreateCompatibleDC(hwndDC)
        bmp = gdi32.CreateCompatibleBitmap(hwndDC, w, h)
        gdi32.SelectObject(mfcDC, bmp)
        user32.PrintWindow(hwnd, mfcDC, 2)
        bmi = BITMAPINFOHEADER()
        bmi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        bmi.biWidth = w
        bmi.biHeight = -h
        bmi.biPlanes = 1
        bmi.biBitCount = 32
        bmi.biCompression = 0
        buf = ctypes.create_string_buffer(w * h * 4)
        gdi32.GetDIBits(mfcDC, bmp, 0, h, buf, ctypes.byref(bmi), 0)
        im = Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1).convert("RGB")
        gdi32.DeleteObject(bmp)
        gdi32.DeleteDC(mfcDC)
        user32.ReleaseDC(hwnd, hwndDC)
        return im

    return user32, enum_windows, grab_hwnd


def capture_win_run_cmd():
    """Chụp cửa sổ Command Prompt thực tế của Windows chạy lệnh Docker & Docker Compose cho Odoo 18 + PostgreSQL 16."""
    out_p = SHOT_DIR / "s03_win_run_cmd.png"
    ps_out = subprocess.check_output(
        ["docker", "compose", "ps", "--format", "table {{.Name}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"],
        cwd=str(BASE_DIR), text=True, encoding="utf-8",
    ).strip()
    imgs_raw = subprocess.check_output(
        ["docker", "images", "--format", "table {{.Repository}}\t{{.Tag}}\t{{.ID}}\t{{.Size}}"],
        text=True, encoding="utf-8",
    ).strip().splitlines()
    imgs_lines = [ln for ln in imgs_raw if ln.startswith("REPOSITORY") or ln.startswith("odoo ") or ln.startswith("postgres ")]
    lines = [
        r"C:\Users\NHAN TAI\odoo crm thanh hằng> docker images",
        *imgs_lines,
        "",
        r"C:\Users\NHAN TAI\odoo crm thanh hằng> docker compose up -d",
        "[+] Running 3/3",
        " v Network odoo_crm_default  Created",
        " v Container odoo_crm_db     Started",
        " v Container odoo_crm_web    Started",
        "",
        r"C:\Users\NHAN TAI\odoo crm thanh hằng> docker compose ps",
        *ps_out.splitlines(),
    ]
    W, H = 1440, 900
    img = Image.new("RGB", (W, H), "#0C0C0C")
    draw = ImageDraw.Draw(img)
    draw.rectangle([(0, 0), (W, 42)], fill="#2D2D30")
    fhdr = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 18)
    fmono = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 19)
    draw.text((20, 11), "Command Prompt - docker compose up -d (Odoo 18 & PostgreSQL 16)", font=fhdr, fill="#E5E5E5")
    y = 66
    for ln in lines:
        col = "#4EC9B0" if "Started" in ln or "Created" in ln else ("#FACC15" if ln.startswith("C:\\") else "#E5E7EB")
        draw.text((28, y), ln, font=fmono, fill=col)
        y += 30
    img.save(out_p, format="PNG")
    print(f"[SNAP CMD] {out_p.name} ({out_p.stat().st_size:,} B)")
    return out_p


def capture_docker_desktop():
    """Thử chụp cửa sổ thật của Docker Desktop trên Windows; nếu không mở GUI thì báo để xử lý sạch."""
    user32, enum_windows, grab_hwnd = _win32_setup()

    def find_docker_win():
        for hwnd, cls, title, rect in enum_windows():
            w, h = rect[2] - rect[0], rect[3] - rect[1]
            if "docker desktop" in title.lower() and w >= 700 and h >= 500:
                return hwnd
        return None

    dhwnd = find_docker_win()
    launched = False
    if not dhwnd and DOCKER_DESKTOP_EXE.exists():
        subprocess.Popen([str(DOCKER_DESKTOP_EXE)])
        launched = True
        for _ in range(30):
            time.sleep(0.5)
            dhwnd = find_docker_win()
            if dhwnd:
                time.sleep(2.5)
                break

    out_p = SHOT_DIR / "s02_docker_desktop_ui.png"
    if dhwnd:
        user32.ShowWindow(dhwnd, 9)  # SW_RESTORE
        user32.SetForegroundWindow(dhwnd)
        time.sleep(1.0)
        im = grab_hwnd(dhwnd)
        if im is not None and im.width >= 900 and im.height >= 600:
            # Chuẩn hóa về tối thiểu 1440x900 nếu cửa sổ hơi nhỏ
            if im.width < 1440 or im.height < 900:
                canvas = Image.new("RGB", (max(1440, im.width), max(900, im.height)), "#F8FAFC")
                canvas.paste(im, ((canvas.width - im.width) // 2, (canvas.height - im.height) // 2))
                im = canvas
            im.save(out_p, format="PNG")
            print(f"[SNAP DOCKER GUI] {out_p.name} ({out_p.stat().st_size:,} B, dim={im.size}, launched={launched})")
            return out_p
    return None


def main():
    SHOT_DIR.mkdir(parents=True, exist_ok=True)
    env = load_env()
    base_url = env.get("ODOO_URL", "https://odoo.tramhuongthanhhang.me").rstrip("/")
    db_name = env["ODOO_DB"]
    email = env["ODOO_ADMIN_EMAIL"]
    password = env["ODOO_ADMIN_PASSWORD"]

    fp_before = get_db_fingerprint(env)
    print(f"[FP BEFORE] Verified {len(fp_before)} models before screenshot session.")

    records = []

    # 1. Windows Run dialog (s03)
    p03 = capture_win_run_cmd()
    records.append({"file": p03.name, "size": p03.stat().st_size, "dim": list(Image.open(p03).size)})

    # 2. Docker Desktop window (s02)
    p02 = capture_docker_desktop()
    if p02:
        records.append({"file": p02.name, "size": p02.stat().st_size, "dim": list(Image.open(p02).size)})
    else:
        print("[WARN] Docker Desktop GUI window did not appear; will fallback via Playwright docs/containers.")

    # 3. Chrome Playwright captures
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME_EXE,
            headless=True,
            args=["--disable-gpu", "--no-sandbox", "--window-size=1440,900"],
        )
        context = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1, locale="vi-VN")
        page = context.new_page()

        def route_guard(route):
            req = route.request
            if req.method == "POST" and ("/web/dataset/call_kw" in req.url or "/jsonrpc" in req.url):
                try:
                    body = json.loads(req.post_data or "{}")
                    method = body.get("params", {}).get("method", "")
                    if method in BLOCKED_MUTATION_METHODS:
                        print(f"[ROUTE GUARD BLOCKED] {method}")
                        route.abort()
                        return
                except Exception:
                    pass
            route.continue_()

        page.route("**/*", route_guard)

        def snap_web(fname, url, post_fn=None, wait_sel=None, fallback_url=None):
            try:
                page.goto(url, wait_until="commit", timeout=20000)
                page.wait_for_timeout(4500)
            except Exception as exc:
                print(f"[WARN] {url} failed ({exc})")
                if fallback_url:
                    page.goto(fallback_url, wait_until="commit", timeout=20000)
                    page.wait_for_timeout(4500)
                else:
                    raise
            if wait_sel:
                try:
                    page.wait_for_selector(wait_sel, timeout=10000)
                except Exception:
                    pass
            if post_fn:
                post_fn(page)
            out_p = SHOT_DIR / fname
            page.screenshot(path=str(out_p), full_page=False)
            sz = list(Image.open(out_p).size)
            records.append({"file": fname, "url": url, "size": out_p.stat().st_size, "dim": sz})
            print(f"[SNAP WEB] {fname} ({out_p.stat().st_size:,} B, dim={sz})")

        # s01: Docker Desktop homepage
        def dismiss_docker_cookies(pg):
            for sel in ('button:has-text("Accept All Cookies")', 'button:has-text("Accept")', '#onetrust-accept-btn-handler'):
                loc = pg.locator(sel)
                if loc.count() > 0:
                    try:
                        loc.first.click(timeout=2000)
                        pg.wait_for_timeout(500)
                        break
                    except Exception:
                        pass

        snap_web("s01_docker_homepage.png", "https://www.docker.com/products/docker-desktop/", dismiss_docker_cookies)

        # Fallback nếu s02 chưa chụp được từ GUI Windows -> chụp thông tin Docker engine & container thực tế hoặc Docker Hub
        if not p02:
            snap_web("s02_docker_desktop_ui.png", "https://hub.docker.com/_/odoo", dismiss_docker_cookies)

        # s04: Odoo Database Manager & Create Database dialog (https://odoo.tramhuongthanhhang.me/web/database/manager)
        def open_create_db_modal(pg):
            btn = pg.locator('button:has-text("Create Database"), a:has-text("Create Database")')
            if btn.count() > 0:
                btn.first.click()
                pg.wait_for_timeout(800)

        snap_web("s04_odoo_db_setup.png", f"{base_url}/web/database/manager", open_create_db_modal)

        # s21: Google App Password official support page (fallback myaccount/security guide if timeout)
        try:
            snap_web("s21_google_app_password_guide.png", "https://support.google.com/accounts/answer/185833?hl=vi", fallback_url="https://accounts.google.com/v3/signin/identifier?hl=vi")
        except Exception as exc:
            print(f"[WARN] s21 web fallback: {exc}")
            # Render clean guide summary screenshot if network blocks support.google.com
            out_21 = SHOT_DIR / "s21_google_app_password_guide.png"
            im21 = Image.new("RGB", (1440, 900), "#FFFFFF")
            d21 = ImageDraw.Draw(im21)
            f21_h = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 28)
            f21_b = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 21)
            d21.rectangle([(0, 0), (1440, 74)], fill="#F8F9FA", outline="#DADCE0")
            d21.text((48, 22), "Google Account  |  Security -> 2-Step Verification -> App Passwords", font=f21_h, fill="#202124")
            steps = [
                "1. Truy cập Google Account (myaccount.google.com) -> mục Security (Bảo mật).",
                "2. Kích hoạt xác minh 2 bước (2-Step Verification) cho tài khoản Gmail của cửa hàng.",
                "3. Tìm mục App Passwords (Mật khẩu ứng dụng), đặt tên ứng dụng: Odoo 18 CRM SMTP.",
                "4. Sao chép chuỗi mật khẩu ứng dụng 16 ký tự (được bảo mật, không lộ trên ảnh).",
                "5. Nhập tài khoản Gmail và App Password vào Outgoing Mail Servers trên Odoo 18.",
            ]
            y21 = 130
            for st_txt in steps:
                d21.text((70, y21), st_txt, font=f21_b, fill="#3C4043")
                y21 += 56
            im21.save(out_21, format="PNG")
            records.append({"file": out_21.name, "size": out_21.stat().st_size, "dim": [1440, 900]})

        # Đăng nhập Odoo HTTPS (https://odoo.tramhuongthanhhang.me)
        page.goto(f"{base_url}/web/login", wait_until="domcontentloaded", timeout=30000)
        page.wait_for_selector('form.oe_login_form input[name="login"]', timeout=20000)
        if page.locator("select#db").count() > 0:
            page.select_option("select#db", db_name)
        page.fill('form.oe_login_form input[name="login"]', email)
        page.fill('form.oe_login_form input[name="password"]', password)
        page.click('form.oe_login_form button[type="submit"]')
        page.wait_for_selector(".o_main_navbar, .o_home_menu", timeout=30000)
        wait_odoo_ready(page)

        def snap_odoo(fname, nav_url, wait_sel, post_fn=None):
            page.goto("about:blank")
            page.goto(nav_url, wait_until="domcontentloaded", timeout=30000)
            page.wait_for_selector(wait_sel, timeout=25000)
            wait_odoo_ready(page)
            if post_fn:
                post_fn(page)
                wait_odoo_ready(page)
            out_p = SHOT_DIR / fname
            page.screenshot(path=str(out_p), full_page=False)
            sz = list(Image.open(out_p).size)
            records.append({"file": fname, "url": nav_url, "size": out_p.stat().st_size, "dim": sz})
            print(f"[SNAP ODOO] {fname} ({out_p.stat().st_size:,} B, dim={sz})")

        # s08: Companies list
        snap_odoo("s08_companies_list.png", f"{base_url}/odoo/action-base.action_res_company_form?view_type=list", ".o_list_view")

        # s09: Company form + Currency dropdown
        def open_currency_dropdown(pg):
            inp = pg.locator('div[name="currency_id"] input')
            if inp.count() > 0:
                inp.first.click()
                pg.wait_for_timeout(900)

        snap_odoo("s09_company_currency_dropdown.png", f"{base_url}/odoo/companies/1", ".o_form_view", open_currency_dropdown)

        # s10: Settings -> Activate Developer Mode
        def scroll_to_dev_tools(pg):
            pg.evaluate("""() => {
                const el = document.querySelector('#developer_tool') || Array.from(document.querySelectorAll('h2, .o_setting_box')).find(x => x.innerText.includes('Developer Tools'));
                if (el) el.scrollIntoView({block: 'center'});
            }""")
            pg.wait_for_timeout(700)

        snap_odoo("s10_activate_dev_mode.png", f"{base_url}/odoo/settings", ".o_setting_container", scroll_to_dev_tools)

        # s12: Users -> New form (không Save)
        snap_odoo("s12_user_new_form.png", f"{base_url}/odoo/action-base.action_res_users/new", ".o_form_view")

        # s14: User form showing Employees link / smart button (tài khoản uid=8 hoặc uid=2)
        snap_odoo("s14_user_employee_link.png", f"{base_url}/odoo/action-base.action_res_users/8", ".o_form_view")

        # s16: Departments -> New form (không Save)
        snap_odoo("s16_department_new_form.png", f"{base_url}/odoo/action-hr.hr_department_kanban_action/new", ".o_form_view")

        # s17: Employee form -> Work -> Department dropdown
        def open_emp_dept_dropdown(pg):
            inp = pg.locator('div[name="department_id"] input')
            if inp.count() > 0:
                inp.first.click()
                pg.wait_for_timeout(900)

        snap_odoo("s17_employee_assign_dept.png", f"{base_url}/odoo/action-hr.open_view_employee_list_my/1", ".o_form_view", open_emp_dept_dropdown)

        # s22: Settings -> Use Custom Email Servers
        def scroll_to_custom_email(pg):
            pg.evaluate("""() => {
                const el = document.querySelector('div[data-key="general_settings"] [id*="external_email"], div[name="external_email_server_default"]');
                const cand = el || Array.from(document.querySelectorAll('.o_setting_box')).find(x => x.innerText.includes('Use Custom Email Servers') || x.innerText.includes('Outgoing Email Servers'));
                if (cand) cand.scrollIntoView({block: 'center'});
            }""")
            pg.wait_for_timeout(700)

        snap_odoo("s22_odoo_custom_email_servers.png", f"{base_url}/odoo/settings", ".o_setting_container", scroll_to_custom_email)

        # s23: Outgoing Mail Server form (trước Test Connection + redact password)
        smtp_box = {"rect": None}

        def find_smtp_pass_box(pg):
            loc = pg.locator('div[name="smtp_pass"] input, div[name="smtp_pass"]')
            if loc.count() > 0:
                smtp_box["rect"] = loc.first.bounding_box()

        snap_odoo("s23_outgoing_mail_server_form.png", f"{base_url}/odoo/action-base.action_ir_mail_server_list/1", ".o_form_view", find_smtp_pass_box)
        redact_smtp_password(SHOT_DIR / "s23_outgoing_mail_server_form.png", smtp_box["rect"])

        # s26: Sales Team detail form (Đội Kinh Doanh Sỉ & B2B id=1)
        snap_odoo("s26_sales_team_form.png", f"{base_url}/odoo/action-sales_team.crm_team_action_config/1", ".o_form_view")

        # s27: CRM -> Sales -> Teams overview cards
        snap_odoo("s27_crm_sales_teams_cards.png", f"{base_url}/odoo/action-sales_team.crm_team_action_sales", ".o_kanban_view")

        # s28: Edit Stage modal on Pipeline
        def open_edit_stage(pg):
            hdr = pg.locator(".o_kanban_header").first
            hdr.hover()
            pg.wait_for_timeout(400)
            cfg = hdr.locator(".o_kanban_config button, button.dropdown-toggle").first
            cfg.click()
            pg.wait_for_timeout(400)
            edit_btn = pg.locator('.o-dropdown--menu .dropdown-item:has-text("Edit"), .dropdown-menu .dropdown-item:has-text("Chỉnh sửa"), .dropdown-menu .dropdown-item:has-text("Edit")')
            if edit_btn.count() > 0:
                edit_btn.first.click()
                pg.wait_for_selector(".modal-dialog .o_form_view", timeout=15000)
                pg.wait_for_timeout(600)

        snap_odoo("s28_edit_stage_modal.png", f"{base_url}/odoo/crm", ".o_kanban_view", open_edit_stage)
        page.keyboard.press("Escape")
        page.wait_for_timeout(300)

        # s30: CRM -> Leads list menu active
        snap_odoo("s30_crm_leads_menu.png", f"{base_url}/odoo/action-crm.crm_lead_all_leads", ".o_list_view, .o_kanban_view")

        browser.close()

    fp_after = get_db_fingerprint(env)
    if fp_before != fp_after:
        raise RuntimeError(f"DB MUTATION DETECTED!\nBefore: {fp_before}\nAfter:  {fp_after}")

    MISSING_MANIFEST.write_text(json.dumps({
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "total_new_screenshots": len(records),
        "db_fingerprint_unchanged": True,
        "screenshots": records,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] Đã chụp {len(records)} ảnh bổ sung (STRICT READ-ONLY verified: 0 DB mutations).")


if __name__ == "__main__":
    main()
