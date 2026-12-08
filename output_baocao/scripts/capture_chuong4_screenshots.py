# -*- coding: utf-8 -*-
"""
Chụp tự động 8 ảnh biểu đồ Báo cáo (Bar, Pie, Line, Pivot) trên CRM -> Reporting & Sales -> Reporting
ở chế độ STRICT READ-ONLY (route_guard chặn mọi RPC create/write/unlink/copy/toggle_active).
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
OUT_DIR = BASE_DIR / "output_baocao"
SHOT_DIR = OUT_DIR / "screenshots" / "chuong4"
MANIFEST_JSON = SHOT_DIR / "manifest.json"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

BLOCKED_MUTATION_METHODS = {
    "create", "write", "unlink", "copy", "toggle_active",
    "action_archive", "action_unarchive", "action_confirm", "action_cancel",
    "button_immediate_install", "button_immediate_upgrade", "execute",
}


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
            const bodyTxt = document.body ? document.body.innerText : '';
            if (/^\\s*Loading/m.test(bodyTxt)) return false;
            return true;
        }""",
        timeout=timeout_ms,
    )
    page.wait_for_timeout(1200)


def clear_all_facets(pg):
    remove_btns = pg.locator(".o_searchview_facet .o_facet_remove")
    while remove_btns.count() > 0:
        remove_btns.first.click()
        pg.wait_for_timeout(300)
    pg.wait_for_timeout(500)


def open_search_dropdown(pg):
    if pg.locator(".o_search_bar_menu").count() == 0:
        pg.locator("button.o_searchview_dropdown_toggler").first.click()
        pg.wait_for_selector(".o_search_bar_menu", timeout=10000)
        pg.wait_for_timeout(300)


def close_search_dropdown(pg):
    if pg.locator(".o_search_bar_menu").count() > 0:
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(300)


def click_filter_item(pg, exact_label):
    open_search_dropdown(pg)
    items = pg.locator(".o_filter_menu .dropdown-item, .o_filter_menu span.o_menu_item")
    for i in range(items.count()):
        txt = items.nth(i).inner_text().strip()
        if txt == exact_label:
            items.nth(i).click()
            pg.wait_for_timeout(500)
            return
    items.filter(has_text=exact_label).first.click()
    pg.wait_for_timeout(500)


def click_groupby_item(pg, label, sublabel=None):
    open_search_dropdown(pg)
    item = pg.locator(".o_group_by_menu .dropdown-item, .o_group_by_menu button, .o_group_by_menu span").filter(has_text=label).first
    item.click()
    pg.wait_for_timeout(450)
    if sublabel:
        sub = pg.locator(".o_group_by_menu .dropdown-item, .o-dropdown--menu .dropdown-item").filter(has_text=sublabel).first
        sub.click()
        pg.wait_for_timeout(500)


def select_single_measure(pg, measure_label):
    btn = pg.locator('button:has-text("Measures")').first
    btn.click()
    pg.wait_for_timeout(350)
    item = pg.locator(".o-dropdown--menu .dropdown-item").filter(has_text=measure_label).first
    item.click()
    pg.wait_for_timeout(600)
    if pg.locator(".o-dropdown--menu").count() > 0:
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(300)


def set_pivot_measures(pg, wanted_labels):
    btn = pg.locator('button:has-text("Measures")').first
    btn.click()
    pg.wait_for_timeout(350)
    items = pg.locator(".o-dropdown--menu .dropdown-item")
    for i in range(items.count()):
        it = items.nth(i)
        txt = it.inner_text().strip()
        cls = it.get_attribute("class") or ""
        is_sel = "selected" in cls
        should_sel = txt in wanted_labels
        if is_sel != should_sel:
            it.click()
            pg.wait_for_timeout(450)
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(500)


def select_graph_mode(pg, mode):
    title_map = {"bar": "Bar Chart", "line": "Line Chart", "pie": "Pie Chart"}
    sel = f'button[data-mode="{mode}"], button[data-tooltip="{title_map[mode]}"], button[aria-label="{title_map[mode]}"]'
    pg.locator(sel).first.click()
    pg.wait_for_timeout(900)


def main():
    SHOT_DIR.mkdir(parents=True, exist_ok=True)
    env = load_env()
    base_url = env.get("ODOO_URL", "https://odoo.tramhuongthanhhang.me").rstrip("/")
    db_name = env["ODOO_DB"]
    email = env["ODOO_ADMIN_EMAIL"]
    password = env["ODOO_ADMIN_PASSWORD"]

    shot_records = []
    blocked_calls = []

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME_EXE,
            headless=True,
            args=["--disable-gpu", "--no-sandbox", "--window-size=1520,920"],
        )
        context = browser.new_context(viewport={"width": 1520, "height": 920}, device_scale_factor=1)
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
                        blocked_calls.append(f"{model}.{method}")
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

        def snap_report(fname, nav_url, wait_sel, setup_fn):
            page.goto("about:blank", wait_until="domcontentloaded", timeout=10000)
            page.goto(nav_url, wait_until="domcontentloaded", timeout=30000)
            page.wait_for_selector(".o_control_panel", timeout=25000)
            wait_odoo_ready(page)
            setup_fn(page)
            page.wait_for_selector(wait_sel, timeout=25000)
            wait_odoo_ready(page)
            page.mouse.move(10, 10)
            page.wait_for_timeout(700)
            facets_txt = [page.locator(".o_searchview_facet").nth(i).inner_text().replace("\n", " ") for i in range(page.locator(".o_searchview_facet").count())]
            out_p = SHOT_DIR / fname
            page.screenshot(path=str(out_p), full_page=False)
            im_sz = list(Image.open(out_p).size)
            shot_records.append({"file": fname, "facets": facets_txt, "size_bytes": out_p.stat().st_size, "dim": im_sz})
            print(f"[SNAP] {fname} ({out_p.stat().st_size:,} bytes) | facets={facets_txt}")

        crm_graph_url = f"{base_url}/odoo/action-crm.crm_opportunity_report_action?view_type=graph"
        crm_pivot_url = f"{base_url}/odoo/action-crm.crm_opportunity_report_action?view_type=pivot"
        sales_graph_url = f"{base_url}/odoo/action-sale.action_order_report_all?view_type=graph"
        sales_pivot_url = f"{base_url}/odoo/action-sale.action_order_report_all?view_type=pivot"

        # 01: CRM Bar — Stage x Sales Team (Active 18 cơ hội = 124.030.000 đ)
        def s01(pg):
            clear_all_facets(pg)
            click_filter_item(pg, "Opportunities")
            click_filter_item(pg, "Active")
            click_groupby_item(pg, "Stage")
            click_groupby_item(pg, "Sales Team")
            close_search_dropdown(pg)
            select_single_measure(pg, "Expected Revenue")
            select_graph_mode(pg, "bar")

        snap_report("01_crm_bar_stage_team.png", crm_graph_url, ".o_graph_renderer canvas", s01)

        # 02: CRM Pie — Sales Team (Active + Inactive = 21 cơ hội = 184.510.000 đ)
        def s02(pg):
            clear_all_facets(pg)
            click_filter_item(pg, "Opportunities")
            click_filter_item(pg, "Active")
            click_filter_item(pg, "Inactive")
            click_groupby_item(pg, "Sales Team")
            close_search_dropdown(pg)
            select_single_measure(pg, "Expected Revenue")
            select_graph_mode(pg, "pie")

        snap_report("02_crm_pie_sales_team.png", crm_graph_url, ".o_graph_renderer canvas", s02)

        # 03: CRM Line — Expected Closing: Month (Active + Inactive = 21 cơ hội)
        def s03(pg):
            clear_all_facets(pg)
            click_filter_item(pg, "Opportunities")
            click_filter_item(pg, "Active")
            click_filter_item(pg, "Inactive")
            click_groupby_item(pg, "Expected Closing", "Month")
            close_search_dropdown(pg)
            select_single_measure(pg, "Expected Revenue")
            select_graph_mode(pg, "line")

        snap_report("03_crm_line_expected_closing_month.png", crm_graph_url, ".o_graph_renderer canvas", s03)

        # 04: CRM Bar — UTM Source (Active + Inactive = 21 cơ hội)
        def s04(pg):
            clear_all_facets(pg)
            click_filter_item(pg, "Opportunities")
            click_filter_item(pg, "Active")
            click_filter_item(pg, "Inactive")
            click_groupby_item(pg, "Source")
            close_search_dropdown(pg)
            select_single_measure(pg, "Expected Revenue")
            select_graph_mode(pg, "bar")

        snap_report("04_crm_bar_utm_source.png", crm_graph_url, ".o_graph_renderer canvas", s04)

        # 05: CRM Pie — Lost Reasons (3 cơ hội Lost)
        def s05(pg):
            clear_all_facets(pg)
            click_filter_item(pg, "Lost")
            click_groupby_item(pg, "Lost Reason")
            close_search_dropdown(pg)
            select_single_measure(pg, "Count")
            select_graph_mode(pg, "pie")

        snap_report("05_crm_pie_lost_reasons.png", crm_graph_url, ".o_graph_renderer canvas", s05)

        # 06: CRM Pivot — Sales Team > Salesperson x Stage (18 Active = 124.030.000 đ, Expected Revenue & Count)
        def s06(pg):
            clear_all_facets(pg)
            click_filter_item(pg, "Opportunities")
            click_filter_item(pg, "Active")
            click_groupby_item(pg, "Sales Team")
            click_groupby_item(pg, "Salesperson")
            close_search_dropdown(pg)
            # Bật Expected Revenue + Count (tắt Prorated Revenue)
            set_pivot_measures(pg, {"Expected Revenue", "Count"})
            # Chuyển cột từ Creation Date sang Stage: bấm thu gọn "- Total" rồi mở "+ Total" chọn Stage
            col_total = pg.locator(".o_pivot table thead th.o_pivot_header_cell_opened").first
            if col_total.count() > 0:
                col_total.click()
                pg.wait_for_timeout(450)
            col_closed = pg.locator(".o_pivot table thead th.o_pivot_header_cell_closed").first
            if col_closed.count() > 0:
                col_closed.click()
                pg.wait_for_timeout(400)
                st_item = pg.locator(".o-dropdown--menu .dropdown-item").filter(has_text="Stage").first
                if st_item.count() > 0:
                    st_item.click()
                    pg.wait_for_timeout(600)
            # Chỉ mở rộng 2 dòng Đội Sales (không bấm vào dòng Salesperson để tránh mở menu cộng nhóm con)
            for _ in range(4):
                exp = pg.locator(".o_pivot table tbody th.o_pivot_header_cell_closed").filter(has_text="Đội ")
                if exp.count() == 0:
                    break
                exp.first.click()
                pg.wait_for_timeout(450)
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(300)

        snap_report("06_crm_pivot_team_stage.png", crm_pivot_url, ".o_pivot table", s06)

        # 07: Sales Bar — Sales Team x Status (7 chứng từ = 109.582.000 đ, Measure = Total)
        def s07(pg):
            clear_all_facets(pg)
            click_groupby_item(pg, "Sales Team")
            click_groupby_item(pg, "Status")
            close_search_dropdown(pg)
            select_single_measure(pg, "Total")
            select_graph_mode(pg, "bar")

        snap_report("07_sales_bar_team_status.png", sales_graph_url, ".o_graph_renderer canvas", s07)

        # 08: Sales Pivot — Sales Team > Customer x Sales Team (7 chứng từ, Ordered Qty & Total)
        def s08(pg):
            clear_all_facets(pg)
            click_groupby_item(pg, "Sales Team")
            click_groupby_item(pg, "Customer")
            close_search_dropdown(pg)
            for _ in range(5):
                exp = pg.locator(".o_pivot table tbody th.o_pivot_header_cell_closed")
                if exp.count() == 0:
                    break
                exp.first.click()
                pg.wait_for_timeout(450)
            set_pivot_measures(pg, {"Total", "Ordered Qty"})

        snap_report("08_sales_pivot_team_customer.png", sales_pivot_url, ".o_pivot table", s08)

        browser.close()

    manifest = {
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "viewport": "1520x920",
        "mutating_rpc_blocked": blocked_calls,
        "total_screenshots": len(shot_records),
        "screenshots": shot_records,
    }
    MANIFEST_JSON.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[CAPTURE CH4 OK] Đã chụp {len(shot_records)} ảnh vào {SHOT_DIR}")


if __name__ == "__main__":
    main()
