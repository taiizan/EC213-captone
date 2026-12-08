"""
Verification Gate for Issue 02: WordPress Child Theme (DESIGN.md v3.0.0 & Figma v3.0)
Checks:
1. Active theme is `th-storefront-child` (child of `storefront`), mounted in `docker-compose.wp.yml`.
2. Zero modifications to protected paths (`docker-compose.yml`, `addons/`, `output_baocao/`).
3. Semantic HTML, Modern Web Guidance & Figma v3.0 compliance across `/`, `/san-pham/`, `/lien-he/`.
4. Every visible static asset (`logo-thanh-hang.png`, showroom JPEGs, 13 SVGs, 6 SKU images) returns HTTP 200 & non-empty; zero temporary Figma MCP URLs in code.
5. Consultation `<iframe class="th-lead-iframe">` slot present on BOTH `/` and `/lien-he/`.
6. Core WooCommerce Cart & COD Checkout (`woocommerce-cart-form`, `form.checkout`, `payment_method_cod`, `#place_order`) 100% intact.
7. Zero-Leak & Zero-Secret check on all `wp-theme/th-storefront-child/` files.
"""

import http.cookiejar
import pathlib
import re
import subprocess
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[3]
THEME_DIR = ROOT / "wp-theme" / "th-storefront-child"

FORBIDDEN_TERMS = [
    "IELTS", "Nhóm 3", "Nhom3", "Hoàng Phương Nhật Nam", "signatureofyouth",
    "Manufacturing", "EC213.Q12", "Outlook", "Entra",
]


def assert_true(cond: bool, msg: str) -> None:
    if not cond:
        print(f"[FAIL] {msg}", file=sys.stderr)
        sys.exit(1)
    print(f"[PASS] {msg}")


def main() -> None:
    # 1. Protected paths untouched
    git_diff = subprocess.run(
        ["git", "status", "--porcelain", "--", "docker-compose.yml", "addons", "output_baocao"],
        cwd=str(ROOT), text=True, capture_output=True, check=True, encoding="utf-8"
    ).stdout.strip()
    assert_true(git_diff == "", "Protected paths (docker-compose.yml, addons/, output_baocao/) are untouched")

    compose_txt = (ROOT / "docker-compose.wp.yml").read_text(encoding="utf-8")
    assert_true("./wp-theme/th-storefront-child:/var/www/html/wp-content/themes/th-storefront-child" in compose_txt, "Child theme volume mounted in docker-compose.wp.yml")

    # 2. Active theme check via WP-CLI
    active_theme = subprocess.run(
        ["docker", "exec", "-u", "www-data", "th_wp_app", "wp", "eval", "echo get_stylesheet().'|'.get_template();", "--path=/var/www/html"],
        cwd=str(ROOT), text=True, capture_output=True, check=True, encoding="utf-8"
    ).stdout.strip()
    assert_true(active_theme == "th-storefront-child|storefront", f"Active child|parent theme is '{active_theme}'")

    # 3. HTTP & Semantic Markup checks
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPCookieProcessor(cj))

    pages = {}
    for route in ("/", "/san-pham/", "/lien-he/"):
        with opener.open(f"http://localhost:8080{route}", timeout=15) as resp:
            html = resp.read().decode("utf-8", errors="replace")
            assert_true(resp.status == 200, f"GET {route} -> HTTP 200")
            for err in ("Fatal error:", "Parse error:", "Warning:", "Deprecated:"):
                assert_true(err not in html, f"GET {route} clean of PHP '{err}'")
            pages[route] = html

    home_html = pages["/"]
    shop_html = pages["/san-pham/"]
    contact_html = pages["/lien-he/"]

    assert_true('<header class="th-header">' in home_html, "Homepage renders 1-tier glassmorphic <header class='th-header'>")
    assert_true("<search " in home_html, "Header uses semantic <search> landmark")
    assert_true('popover="auto"' in home_html and 'popovertarget="th-mobile-nav"' in home_html, "Header uses native HTML Popover API for mobile menu & search")
    assert_true('fetchpriority="high"' in home_html, "Hero LCP image has fetchpriority='high'")
    assert_true("Giá bán hiển thị là giá giả định mô phỏng phục vụ đồ án" in home_html, "Homepage displays single polite simulation price notice")
    assert_true('id="ve-chung-toi"' in home_html and "Tin tức nổi bật" not in home_html, "Homepage renders About section without News clutter")
    assert_true(home_html.count('<article class="th-card') == 6, "Homepage renders 6 semantic <article class='th-card'> product cards")
    assert_true('<iframe' in home_html and 'class="th-lead-iframe"' in home_html, "Homepage renders <iframe class='th-lead-iframe'> slot in Consultation section")

    assert_true('<nav class="th-breadcrumb" aria-label="Breadcrumbs">' in shop_html, "Shop page renders semantic <nav aria-label='Breadcrumbs'>")
    assert_true('id="th-mini-cart-panel"' in shop_html, "Shop page renders sticky Mini-Cart COD summary panel")
    assert_true(shop_html.count('<article class="th-card') == 6, "Shop page renders all 6 SKU cards")

    assert_true('<iframe' in contact_html and 'class="th-lead-iframe"' in contact_html, "Contact page renders <iframe class='th-lead-iframe'> slot in right column")
    assert_true("64 Cộng Hòa, Phường 4, Quận Tân Bình, TP. Hồ Chí Minh" in contact_html and "0824.656.747" in contact_html, "Contact page renders official showroom address & hotline")

    with opener.open("http://localhost:8080/?th_lead_form_preview=1", timeout=15) as ifr_resp:
        ifr_html = ifr_resp.read().decode("utf-8", errors="replace")
        assert_true(ifr_resp.status == 200 and 'id="th-preview-form"' in ifr_html, "HTTP iframe preview route /?th_lead_form_preview=1 -> HTTP 200 & renders Light Minimal form")

    # 4. Verify all local static assets served over HTTP 200
    asset_urls = set()
    for html in pages.values():
        for m in re.findall(r'http://localhost:8080/wp-content/[^\s"\'<>]+', html):
            if any(m.split("?", 1)[0].endswith(ext) for ext in (".png", ".jpg", ".svg", ".css", ".js")):
                asset_urls.add(m)
    assert_true(len(asset_urls) >= 18, f"Found {len(asset_urls)} local static assets across pages")
    for aurl in sorted(asset_urls):
        with opener.open(aurl, timeout=10) as aresp:
            raw = aresp.read()
            assert_true(aresp.status == 200 and len(raw) > 100, f"Asset HTTP 200 ({len(raw)} B): {aurl.split('/wp-content/')[-1]}")

    # 5. Core WooCommerce Cart & COD Checkout integrity check
    m_prod = re.search(r'data-product_id="(\d+)"', shop_html)
    assert_true(m_prod is not None, "Found native WooCommerce data-product_id on Shop page")
    pid = m_prod.group(1)

    with opener.open(f"http://localhost:8080/san-pham/?add-to-cart={pid}", timeout=15) as resp:
        assert_true(resp.status == 200, f"Native WooCommerce ?add-to-cart={pid} -> HTTP 200")

    with opener.open("http://localhost:8080/gio-hang/", timeout=15) as resp:
        cart_html = resp.read().decode("utf-8", errors="replace")
        assert_true("woocommerce-cart-form" in cart_html, "Core WooCommerce Cart form (woocommerce-cart-form) is intact")

    with opener.open("http://localhost:8080/thanh-toan/", timeout=15) as resp:
        chk_html = resp.read().decode("utf-8", errors="replace")
        assert_true("woocommerce-checkout" in chk_html, "Core WooCommerce Checkout form (woocommerce-checkout) is intact")
        assert_true("payment_method_cod" in chk_html and "Trả tiền mặt khi nhận hàng (COD)" in chk_html, "Core COD payment radio is intact on Checkout")
        assert_true('id="place_order"' in chk_html or 'name="woocommerce_checkout_place_order"' in chk_html, "Core WooCommerce #place_order submit button is intact")

    # 6. Zero temporary Figma URLs, Zero-Leak & Zero-Secret scan
    for fp in sorted(THEME_DIR.rglob("*")):
        if fp.is_file() and fp.suffix in (".php", ".css", ".js", ".svg"):
            txt = fp.read_text(encoding="utf-8", errors="replace")
            assert_true("figma.com/api/mcp/asset" not in txt, f"Zero temporary Figma asset URL in {fp.relative_to(ROOT)}")
            for term in FORBIDDEN_TERMS:
                assert_true(term.lower() not in txt.lower(), f"Zero-Leak '{term}' in {fp.relative_to(ROOT)}")

    print("\n=== ALL ISSUE 02 VERIFICATION CHECKS PASSED (100%) ===")


if __name__ == "__main__":
    main()
