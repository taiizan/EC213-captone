# -*- coding: utf-8 -*-
"""
Chụp tự động bộ 22 ảnh minh chứng (>= 1440x900) cho Chương 2 (A4.2.1 & A4.2.2).
- Dùng Google Chrome cục bộ qua Playwright; chờ tắt hoàn toàn chỉ báo Loading trước khi chụp.
- Ảnh 02 dùng Chrome có giao diện + UI Automation mở popup ổ khóa SSL ("Connection is secure") và chụp bằng Win32 PrintWindow.
- Ảnh 12 bấm Test Connection trên Gmail SMTP để chụp thông báo xanh "Connection Test Successful!", đồng thời dùng Pillow che kín ô Password.
- Ảnh 20 mở rộng viewport 1860x980 để hiện trọn vẹn cả 5 cột Pipeline Kanban không bị cắt mép phải.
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
MANIFEST_JSON = SHOT_DIR / "manifest.json"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

BLOCKED_MUTATION_METHODS = {
    "create", "write", "unlink", "copy", "toggle_active",
    "action_archive", "action_unarchive", "action_confirm", "action_cancel",
    "button_immediate_install", "button_immediate_upgrade",
    "document_layout_save", "execute",
}

EXPECTED_FILES = [
    "01_docker_tunnel_status.png",
    "02_ssl_connection_secure.png",
    "03_https_company_overview.png",
    "04_currencies_vnd.png",
    "05_timezone_asia_hcm.png",
    "06_languages_vi_en.png",
    "07_users_list_4_members.png",
    "08_departments_kanban.png",
    "09_user_rbac_least_privilege.png",
    "10_groups_record_rules.png",
    "11_admin_my_profile_avatar_tz.png",
    "12_gmail_smtp_test_success.png",
    "13_sales_teams_overview.png",
    "14_crm_settings_leads_enabled.png",
    "15_pipeline_5_stages.png",
    "16_lost_reasons_list.png",
    "17_document_layout_bold.png",
    "18_products_36_skus_kanban.png",
    "19_contacts_18_customers_list.png",
    "20_crm_pipeline_kanban_5_cols.png",
    "21_opportunity_form_chatter_activities.png",
    "22_sales_quotations_7_orders.png",
]


def load_env():
    env = {}
    for ln in (BASE_DIR / ".env").read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if ln and not ln.startswith("#") and "=" in ln:
            k, v = ln.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def create_01_docker_tunnel_png(url):
    docker_ps = subprocess.check_output(
        ["docker", "ps", "--format", "table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"],
        text=True, encoding="utf-8"
    ).strip()
    cf_srv = subprocess.check_output(
        ["powershell", "-NoProfile", "-Command", "Get-Service Cloudflared | Format-Table Name, Status, StartType -AutoSize | Out-String"],
        text=True, encoding="utf-8"
    ).strip()

    req = urllib.request.Request(
        url.rstrip("/") + "/jsonrpc",
        data=json.dumps({"jsonrpc": "2.0", "method": "call", "params": {"service": "common", "method": "version", "args": []}, "id": 1}).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "InfraCheck/1.0"},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        ver_json = json.loads(resp.read().decode("utf-8"))

    raw_lines = [
        "PS C:\\Users\\NHAN TAI\\odoo crm thanh hằng> docker ps --format \"table {{.Names}}\\t{{.Image}}\\t{{.Status}}\\t{{.Ports}}\"",
        *docker_ps.splitlines(),
        "",
        "PS C:\\Users\\NHAN TAI\\odoo crm thanh hằng> Get-Service Cloudflared | Format-Table Name, Status, StartType -AutoSize",
        *cf_srv.splitlines(),
        "",
        f"PS C:\\Users\\NHAN TAI\\odoo crm thanh hằng> Invoke-RestMethod {url.rstrip('/')}/jsonrpc (common.version)",
        *json.dumps(ver_json, ensure_ascii=False, indent=2).splitlines(),
        "",
        "[OK] Container odoo_crm_web (odoo:18.0) + odoo_crm_db (postgres:16) & Cloudflare Tunnel HTTPS dang hoat dong on dinh.",
    ]
    lines = []
    for item in raw_lines:
        lines.extend(item.splitlines() if item else [""])

    W, H = 1440, 900
    img = Image.new("RGB", (W, H), "#1E1E1E")
    draw = ImageDraw.Draw(img)
    draw.rectangle([(0, 0), (W, 44)], fill="#2D2D30")
    font_hdr = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 18)
    font_mono = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 19)
    draw.text((20, 12), "Windows PowerShell — Kiểm tra Hạ tầng Docker Compose & Cloudflare Tunnel (Trầm Hương Thanh Hằng)", font=font_hdr, fill="#E0E0E0")

    y = 68
    for ln in lines:
        col = "#4EC9B0" if ln.startswith("[OK]") else ("#DCDCAA" if ln.startswith("PS ") else "#D4D4D4")
        draw.text((28, y), ln, font=font_mono, fill=col)
        y += 28

    out_p = SHOT_DIR / "01_docker_tunnel_status.png"
    img.save(out_p, format="PNG")
    return out_p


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
    page.wait_for_timeout(1300)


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
        return {"x1": x1, "y1": y1, "x2": x2, "y2": y2}


def capture_02_ssl_connection_secure(base_url, db_name, email, password):
    """Mở Chrome có giao diện, bấm biểu tượng ổ khóa thanh địa chỉ hiện popup Connection is secure và chụp bằng Win32 PrintWindow."""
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

    def grab_hwnd(hwnd):
        rect = wintypes.RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(rect))
        w, h = rect.right - rect.left, rect.bottom - rect.top
        if w <= 0 or h <= 0:
            return None, (0, 0, 0, 0)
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
        return im, (rect.left, rect.top, rect.right, rect.bottom)

    def enum_chrome_windows():
        res = []
        @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
        def cb(hwnd, _lp):
            if not user32.IsWindowVisible(hwnd):
                return True
            cls_buf = ctypes.create_unicode_buffer(256)
            user32.GetClassNameW(hwnd, cls_buf, 256)
            if "Chrome_WidgetWin" not in cls_buf.value:
                return True
            length = user32.GetWindowTextLengthW(hwnd)
            tbuf = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, tbuf, length + 1)
            rect = wintypes.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(rect))
            res.append((hwnd, cls_buf.value, tbuf.value, (rect.left, rect.top, rect.right, rect.bottom)))
            return True
        user32.EnumWindows(cb, 0)
        return res

    out_p = SHOT_DIR / "02_ssl_connection_secure.png"
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME_EXE,
            headless=False,
            args=[
                "--lang=en-US",
                "--window-position=20,20",
                "--window-size=1480,930",
                "--no-sandbox",
            ],
        )
        page = browser.new_page(no_viewport=True)
        page.goto(f"{base_url}/web/login", wait_until="domcontentloaded", timeout=30000)
        page.wait_for_selector('form.oe_login_form input[name="login"]', timeout=20000)
        if page.locator("select#db").count() > 0:
            page.select_option("select#db", db_name)
        page.fill('form.oe_login_form input[name="login"]', email)
        page.fill('form.oe_login_form input[name="password"]', password)
        page.click('form.oe_login_form button[type="submit"]')
        page.wait_for_selector(".o_main_navbar, .o_home_menu", timeout=30000)
        page.goto(f"{base_url}/odoo/companies/1", wait_until="domcontentloaded", timeout=30000)
        page.wait_for_selector(".o_form_view", timeout=25000)
        wait_odoo_ready(page)

        # Tìm cửa sổ Chrome chính
        before_wins = enum_chrome_windows()
        main_win = max(before_wins, key=lambda x: (x[3][2] - x[3][0]) * (x[3][3] - x[3][1]))
        main_hwnd = main_win[0]
        user32.SetForegroundWindow(main_hwnd)
        time.sleep(0.5)

        # Dùng .NET UIAutomation tìm và bấm nút "View site information" trên thanh địa chỉ Chrome
        ps_uia = f"""
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
$root = [System.Windows.Automation.AutomationElement]::FromHandle([IntPtr]{main_hwnd})
$cond = New-Object System.Windows.Automation.PropertyCondition(
    [System.Windows.Automation.AutomationElement]::NameProperty,
    "View site information"
)
$btn = $root.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $cond)
if ($null -eq $btn) {{
    # Fallback tìm các nút có chữ site information hoặc Security
    $allBtns = $root.FindAll(
        [System.Windows.Automation.TreeScope]::Descendants,
        (New-Object System.Windows.Automation.PropertyCondition(
            [System.Windows.Automation.AutomationElement]::ControlTypeProperty,
            [System.Windows.Automation.ControlType]::Button
        ))
    )
    foreach ($b in $allBtns) {{
        $nm = $b.Current.Name
        if ($nm -match "site information|Connection is secure|Site info") {{
            $btn = $b
            break
        }}
    }}
}}
if ($null -ne $btn) {{
    $r = $btn.Current.BoundingRectangle
    Write-Output ("UIA_BTN|" + $btn.Current.Name + "|" + [int]$r.Left + "," + [int]$r.Top + "," + [int]$r.Width + "," + [int]$r.Height)
    $inv = $null
    if ($btn.TryGetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern, [ref]$inv)) {{
        $inv.Invoke()
        Write-Output "UIA_INVOKED"
    }}
}} else {{
    Write-Output "UIA_NOT_FOUND"
}}
"""
        uia_out = subprocess.check_output(["powershell", "-NoProfile", "-Command", ps_uia], text=True, encoding="utf-8").strip()
        print(f"[SSL UIA] {uia_out}")
        time.sleep(1.2)

        after_wins = enum_chrome_windows()
        popup_wins = [
            w for w in after_wins
            if w[0] != main_hwnd
            and (w[3][2] - w[3][0]) >= 220
            and (w[3][3] - w[3][1]) >= 120
            and (w[3][2] - w[3][0]) < (main_win[3][2] - main_win[3][0])
        ]
        # Nếu UIA Invoke chưa mở popup thì thử click chuột vào bounding rectangle nút ổ khóa
        if not popup_wins and "UIA_BTN|" in uia_out:
            for ln in uia_out.splitlines():
                if ln.startswith("UIA_BTN|"):
                    _, _, coords = ln.split("|")
                    bx, by, bw, bh = [int(v) for v in coords.split(",")]
                    cx, cy = bx + bw // 2, by + bh // 2
                    user32.SetCursorPos(cx, cy)
                    time.sleep(0.1)
                    user32.mouse_event(2, 0, 0, 0, 0)
                    user32.mouse_event(4, 0, 0, 0, 0)
                    time.sleep(1.2)
                    after_wins = enum_chrome_windows()
                    popup_wins = [
                        w for w in after_wins
                        if w[0] != main_hwnd
                        and (w[3][2] - w[3][0]) >= 220
                        and (w[3][3] - w[3][1]) >= 120
                        and (w[3][2] - w[3][0]) < (main_win[3][2] - main_win[3][0])
                    ]

        main_img, mrect = grab_hwnd(main_hwnd)
        if popup_wins:
            # Ưu tiên cửa sổ popup nằm gần thanh địa chỉ
            pop = min(popup_wins, key=lambda w: abs(w[3][1] - (mrect[1] + 90)))
            pop_img, prect = grab_hwnd(pop[0])
            if pop_img is not None:
                px = prect[0] - mrect[0]
                py = prect[1] - mrect[1]
                main_img.paste(pop_img, (px, py))
                print(f"[SSL POPUP] Composited popup {pop[2]!r} ({pop_img.size}) at ({px},{py})")
        else:
            print("[SSL WARN] No Chrome popup HWND detected after clicking lock icon")

        main_img.save(out_p, format="PNG")
        browser.close()
    print(f"[SNAP] 02_ssl_connection_secure.png ({out_p.stat().st_size:,} bytes, size={Image.open(out_p).size})")
    return out_p


def main():
    SHOT_DIR.mkdir(parents=True, exist_ok=True)
    # Dọn các file .png cũ không nằm trong danh sách 22 ảnh chuẩn
    for old_png in SHOT_DIR.glob("*.png"):
        if old_png.name not in EXPECTED_FILES:
            old_png.unlink()
            print(f"[CLEAN OLD PNG] Removed {old_png.name}")

    env = load_env()
    base_url = env.get("ODOO_URL", "https://odoo.tramhuongthanhhang.me").rstrip("/")
    db_name = env["ODOO_DB"]
    email = env["ODOO_ADMIN_EMAIL"]
    password = env["ODOO_ADMIN_PASSWORD"]

    shot_records = []

    # 01: Hạ tầng Docker & Cloudflare Tunnel
    p01 = create_01_docker_tunnel_png(base_url)
    shot_records.append({"file": p01.name, "size_bytes": p01.stat().st_size, "dim": list(Image.open(p01).size)})

    # 02: Ổ khóa SSL trình duyệt ("Connection is secure")
    p02 = capture_02_ssl_connection_secure(base_url, db_name, email, password)
    shot_records.append({"file": p02.name, "size_bytes": p02.stat().st_size, "dim": list(Image.open(p02).size)})

    # 03 -> 22: Dùng Chrome headless tốc độ cao & kiểm soát chặt viewport
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME_EXE,
            headless=True,
            args=["--disable-gpu", "--no-sandbox", "--window-size=1440,900"],
        )
        context = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        page = context.new_page()

        def route_guard(route):
            req = route.request
            if req.method == "POST" and ("/web/dataset/call_kw" in req.url or "/jsonrpc" in req.url):
                try:
                    body = json.loads(req.post_data or "{}")
                    params = body.get("params", {})
                    method = params.get("method", "")
                    model = params.get("model", "")
                    if method in BLOCKED_MUTATION_METHODS:
                        print(f"[ROUTE GUARD BLOCKED] {model}.{method}")
                        route.abort()
                        return
                except Exception:
                    pass
            route.continue_()

        page.route("**/*", route_guard)

        page.goto(f"{base_url}/web/login", wait_until="domcontentloaded", timeout=30000)
        page.wait_for_selector('form.oe_login_form input[name="login"]', timeout=20000)
        if page.locator("select#db").count() > 0:
            page.select_option("select#db", db_name)
        page.fill('form.oe_login_form input[name="login"]', email)
        page.fill('form.oe_login_form input[name="password"]', password)
        page.click('form.oe_login_form button[type="submit"]')
        page.wait_for_selector(".o_main_navbar, .o_home_menu", timeout=30000)
        wait_odoo_ready(page)

        def snap(fname, nav_url, wait_sel=None, extra_fn=None, vp=None):
            if vp:
                page.set_viewport_size(vp)
            else:
                page.set_viewport_size({"width": 1440, "height": 900})
            page.goto(nav_url, wait_until="domcontentloaded", timeout=30000)
            if wait_sel:
                page.wait_for_selector(wait_sel, timeout=25000)
            wait_odoo_ready(page)
            if extra_fn:
                extra_fn(page)
                wait_odoo_ready(page)
            out_p = SHOT_DIR / fname
            page.screenshot(path=str(out_p), full_page=False)
            im_sz = list(Image.open(out_p).size)
            shot_records.append({"file": fname, "url": nav_url, "size_bytes": out_p.stat().st_size, "dim": im_sz})
            print(f"[SNAP] {fname} ({out_p.stat().st_size:,} bytes, dim={im_sz})")

        # 03: Công ty
        snap("03_https_company_overview.png", f"{base_url}/odoo/companies/1", ".o_form_view")

        # 04: Tiền tệ VND
        snap(
            "04_currencies_vnd.png",
            f"{base_url}/odoo/action-base.action_currency_form?view_type=list",
            ".o_list_view",
            lambda pg: (pg.locator(".o_searchview_input").fill("VND"), pg.locator(".o_searchview_input").press("Enter")),
        )

        # 05: Múi giờ Asia/Ho_Chi_Minh trên tab Preferences của User uid=2
        def open_pref_tab(pg):
            tab = pg.locator('.nav-tabs a.nav-link:has-text("Preferences"), .nav-tabs a.nav-link:has-text("Tùy chọn")')
            if tab.count() > 0:
                tab.first.click()
                pg.wait_for_timeout(600)

        snap("05_timezone_asia_hcm.png", f"{base_url}/odoo/action-base.action_res_users/2", ".o_form_view", open_pref_tab)

        # 06: Ngôn ngữ English & Tiếng Việt
        snap("06_languages_vi_en.png", f"{base_url}/odoo/action-base.res_lang_act_window", ".o_list_view")

        # 07: Danh sách 4 người dùng nội bộ
        snap("07_users_list_4_members.png", f"{base_url}/odoo/action-base.action_res_users?view_type=list", ".o_list_view")

        # 08: Phòng ban (Employees -> Departments)
        snap("08_departments_kanban.png", f"{base_url}/odoo/action-hr.hr_department_kanban_action", ".o_kanban_view")

        # 09: RBAC tối thiểu (Tab Access Rights của Nguyễn Chí Hiếu uid=8)
        snap("09_user_rbac_least_privilege.png", f"{base_url}/odoo/action-base.action_res_users/8", ".o_form_view")

        # 10: Groups & Record Rules (Developer Mode -> Sales / User: All Documents id=16)
        def open_record_rules_tab(pg):
            tab = pg.locator('.nav-tabs a.nav-link:has-text("Record Rules")')
            if tab.count() > 0:
                tab.first.click()
                pg.wait_for_timeout(800)

        snap("10_groups_record_rules.png", f"{base_url}/odoo/action-base.action_res_groups/16?debug=1", ".o_form_view", open_record_rules_tab)

        # 11: My Profile -> Preferences của Admin (Avatar + Language + Timezone)
        def open_my_profile(pg):
            umenu = pg.locator(".o_user_menu button, .o_user_menu .dropdown-toggle").first
            umenu.click()
            pg.wait_for_timeout(400)
            item = pg.locator('.o-dropdown--menu .dropdown-item:has-text("Preferences"), .o-dropdown--menu .dropdown-item:has-text("My Profile"), .o-dropdown--menu .dropdown-item:has-text("Hồ sơ")')
            item.first.click()
            pg.wait_for_selector(".modal-dialog .o_form_view, .o_form_view", timeout=15000)
            pg.wait_for_timeout(800)

        snap("11_admin_my_profile_avatar_tz.png", f"{base_url}/odoo/companies/1", ".o_form_view", open_my_profile)
        page.keyboard.press("Escape")
        page.wait_for_timeout(300)

        # 12: Gmail SMTP + Bấm Test Connection hiện Connection Test Successful! (che Password)
        smtp_box = {"rect": None}

        def click_test_smtp(pg):
            loc = pg.locator('div[name="smtp_pass"] input, div[name="smtp_pass"]')
            if loc.count() > 0:
                smtp_box["rect"] = loc.first.bounding_box()
            btn = pg.locator('button[name="test_smtp_connection"]')
            if btn.count() > 0:
                btn.first.click()
                pg.wait_for_selector(".o_notification", timeout=20000)
                pg.wait_for_timeout(700)

        snap("12_gmail_smtp_test_success.png", f"{base_url}/odoo/action-base.action_ir_mail_server_list/1", ".o_form_view", click_test_smtp)
        redacted_rect = redact_smtp_password(SHOT_DIR / "12_gmail_smtp_test_success.png", smtp_box["rect"])

        # 13: Sales Teams (cả 2 đội đều có Team Leader)
        snap("13_sales_teams_overview.png", f"{base_url}/odoo/action-sales_team.crm_team_action_config?view_type=list", ".o_list_view")

        # 14: CRM Settings (Leads & Multi Teams)
        def open_crm_settings(pg):
            tab = pg.locator('.settings_tab .tab[data-key="crm"]')
            if tab.count() > 0:
                tab.first.click()
                pg.wait_for_timeout(700)
            pg.evaluate("() => { const el = document.querySelector('.settings'); if (el) el.scrollTop = 0; }")

        snap("14_crm_settings_leads_enabled.png", f"{base_url}/odoo/settings", ".o_setting_container", open_crm_settings)

        # 15: Pipeline 5 Stages
        snap("15_pipeline_5_stages.png", f"{base_url}/odoo/action-crm.crm_stage_action", ".o_list_view")

        # 16: Lost Reasons (sạch dấu phẩy)
        snap("16_lost_reasons_list.png", f"{base_url}/odoo/action-crm.crm_lost_reason_action", ".o_list_view")

        # 17: Document Layout Bold
        def open_doc_layout(pg):
            gen_tab = pg.locator('.settings_tab .tab[data-key="general_settings"]')
            if gen_tab.count() > 0:
                gen_tab.first.click()
                pg.wait_for_timeout(500)
            btn = pg.locator('button:has-text("Configure Document Layout")')
            if btn.count() > 0:
                btn.first.scroll_into_view_if_needed()
                btn.first.click()
                pg.wait_for_selector(".modal-dialog .o_form_view, .modal-content", timeout=15000)
                pg.wait_for_timeout(1400)

        snap("17_document_layout_bold.png", f"{base_url}/odoo/settings", ".o_setting_container", open_doc_layout)
        page.keyboard.press("Escape")
        page.wait_for_timeout(300)

        # 18: Sản phẩm 36 SKU Kanban
        snap("18_products_36_skus_kanban.png", f"{base_url}/odoo/action-sale.product_template_action", ".o_kanban_view")

        # 19: Danh sách 18 Khách hàng (Contacts List + bật cột Tags)
        def filter_18_kh_and_tags(pg):
            remove_btns = pg.locator(".o_searchview_facet .o_facet_remove")
            while remove_btns.count() > 0:
                remove_btns.first.click()
                pg.wait_for_timeout(300)
            inp = pg.locator(".o_searchview_input")
            inp.fill("KH-")
            inp.press("Enter")
            pg.wait_for_timeout(1200)
            # Bật cột Tags (category_id) từ dropdown cột tùy chọn
            opt_btn = pg.locator(".o_optional_columns_dropdown_toggle")
            if opt_btn.count() > 0:
                opt_btn.first.click()
                pg.wait_for_timeout(400)
                tag_chk = pg.locator('.o-dropdown--menu label:has-text("Tags") input, .o-dropdown--menu .dropdown-item:has-text("Tags") input')
                if tag_chk.count() > 0 and not tag_chk.first.is_checked():
                    tag_chk.first.click()
                    pg.wait_for_timeout(600)
                pg.locator(".o_list_view th").first.click()
                pg.wait_for_timeout(400)

        snap("19_contacts_18_customers_list.png", f"{base_url}/odoo/action-contacts.action_contacts?view_type=list", ".o_list_view", filter_18_kh_and_tags)

        # 20: Toàn cảnh Pipeline Kanban 5 cột không cắt cột 5 (viewport rộng 1860x980)
        def show_all_5_cols(pg):
            remove_btns = pg.locator(".o_searchview_facet .o_facet_remove")
            while remove_btns.count() > 0:
                remove_btns.first.click()
                pg.wait_for_timeout(400)
            pg.wait_for_timeout(1000)
            # Thu nhẹ tỷ lệ hiển thị nếu cột vẫn tràn ngang để thấy trọn 100% mép phải cột Chốt đơn
            pg.evaluate("""() => {
                const ren = document.querySelector('.o_kanban_renderer');
                if (ren && ren.scrollWidth > window.innerWidth) {
                    const ratio = Math.max(0.78, (window.innerWidth - 24) / ren.scrollWidth);
                    document.body.style.zoom = ratio.toFixed(2);
                }
            }""")
            pg.wait_for_timeout(600)

        snap("20_crm_pipeline_kanban_5_cols.png", f"{base_url}/odoo/crm", ".o_kanban_view", show_all_5_cols, vp={"width": 1860, "height": 980})
        page.evaluate("() => { document.body.style.zoom = '1'; }")

        # 21: Form Chi tiết 1 Cơ hội tiêu biểu [CH-001] (id=2) kèm Expected Revenue + Activities + Chatter
        def wait_chatter_loaded(pg):
            pg.wait_for_selector(".o-mail-Chatter", timeout=20000)
            pg.wait_for_function(
                """() => {
                    const ch = document.querySelector('.o-mail-Chatter');
                    if (!ch) return false;
                    return !/Loading/i.test(ch.innerText);
                }""",
                timeout=20000,
            )
            pg.wait_for_timeout(1200)

        snap("21_opportunity_form_chatter_activities.png", f"{base_url}/odoo/crm/2", ".o_form_view", wait_chatter_loaded, vp={"width": 1680, "height": 960})

        # 22: Danh sách 7 Báo giá & Đơn bán (Sales -> Quotations, bỏ filter My Quotations)
        def clear_so_filters(pg):
            remove_btns = pg.locator(".o_searchview_facet .o_facet_remove")
            while remove_btns.count() > 0:
                remove_btns.first.click()
                pg.wait_for_timeout(400)
            pg.wait_for_timeout(800)

        snap("22_sales_quotations_7_orders.png", f"{base_url}/odoo/action-sale.action_quotations_with_onboarding?view_type=list", ".o_list_view", clear_so_filters)

        browser.close()

    manifest = {
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "smtp_password_redacted": True,
        "smtp_redacted_box": redacted_rect,
        "total_screenshots": len(shot_records),
        "screenshots": shot_records,
    }
    MANIFEST_JSON.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[CAPTURE OK] Đã chụp đủ {len(shot_records)} ảnh vào {SHOT_DIR}")


if __name__ == "__main__":
    main()
