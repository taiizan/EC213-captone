"""
Verification Gate for Issue 01: WordPress + WooCommerce Setup (http://localhost:8080)
Checks:
1. Container isolation & status (th_wp_app, th_wp_db Up; odoo_crm_web, odoo_crm_db untouched).
2. Zero modifications to docker-compose.yml, addons/, output_baocao/.
3. HTTP 200 & zero PHP errors on /, /san-pham/, /lien-he/.
4. Exact 7 product categories & 6 SKUs with real images (HTTP 200) + VND prices + simulation note.
5. Cookie-session Add-to-Cart + Checkout page shows COD (Trả tiền mặt khi nhận hàng (COD)).
6. Zero-Leak & Zero-Secret check on newly created files.
"""

import html
import http.cookiejar
import json
import pathlib
import subprocess
import sys
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[3]

EXPECTED_CATEGORIES = {
    "Nhang trầm",
    "Chuỗi hạt trầm",
    "Cây cảnh trầm",
    "Lư xông trầm",
    "Trầm hút thuốc",
    "Tượng Phật trầm",
    "Tử đàn & Gỗ sưa",
}

EXPECTED_PRODUCTS = {
    "SP-CH-010": ("Vòng Tay Trầm Nam Bọc Vàng 18K (12 mm)", "Chuỗi hạt trầm", "7900000"),
    "SP-CH-004": ("Chuỗi trầm mẫu 108 hạt 6 mm", "Chuỗi hạt trầm", "1150000"),
    "SP-NT-001": ("Nhang cây trầm 100 g", "Nhang trầm", "120000"),
    "SP-LX-002": ("Lư Điện Xông Trầm 1 (Gốm chỉnh nhiệt)", "Lư xông trầm", "690000"),
    "SP-CC-001": ("Cảnh gỗ trầm trưng bày 20 cm", "Cây cảnh trầm", "3500000"),
    "SP-TP-001": ("Tượng Phật gỗ trầm 15 cm", "Tượng Phật trầm", "4500000"),
}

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
    # 1. Containers & isolation
    ps = subprocess.run(
        ["docker", "ps", "--format", "{{.Names}}|{{.Status}}"],
        cwd=str(ROOT), text=True, capture_output=True, check=True, encoding="utf-8"
    ).stdout.strip().splitlines()
    running = {line.split("|", 1)[0]: line.split("|", 1)[1] for line in ps if "|" in line}
    for cname in ("th_wp_app", "th_wp_db", "odoo_crm_web", "odoo_crm_db"):
        assert_true(cname in running and running[cname].startswith("Up"), f"Container {cname} is Up ({running.get(cname)})")

    net_inspect = subprocess.run(
        ["docker", "network", "inspect", "th_wp_net", "--format", "{{json .Containers}}"],
        cwd=str(ROOT), text=True, capture_output=True, check=True, encoding="utf-8"
    ).stdout
    assert_true("odoo_crm" not in net_inspect, "Network th_wp_net is isolated from Odoo containers")

    # 2. Protected paths untouched
    git_diff = subprocess.run(
        ["git", "status", "--porcelain", "--", "docker-compose.yml", "addons", "output_baocao"],
        cwd=str(ROOT), text=True, capture_output=True, check=True, encoding="utf-8"
    ).stdout.strip()
    assert_true(git_diff == "", "Protected paths (docker-compose.yml, addons/, output_baocao/) are untouched")

    # 3. WP-CLI internal data verification
    php_audit = (
        "$cats = get_terms(['taxonomy'=>'product_cat','hide_empty'=>false]);"
        "$cat_names = array_map(fn($t)=>$t->name, $cats);"
        "$prods = wc_get_products(['limit'=>-1,'status'=>'publish']);"
        "$p_out = [];"
        "foreach($prods as $p){"
        "  $cnames = wp_get_post_terms($p->get_id(),'product_cat',['fields'=>'names']);"
        "  $img_url = wp_get_attachment_url($p->get_image_id());"
        "  $p_out[$p->get_sku()] = ["
        "    'id'=>$p->get_id(),'name'=>$p->get_name(),'price'=>$p->get_regular_price(),"
        "    'cats'=>$cnames,'img'=>$img_url,'short'=>$p->get_short_description()"
        "  ];"
        "}"
        "$gateways = WC()->payment_gateways()->get_available_payment_gateways();"
        "echo json_encode(["
        "  'title'=>get_option('blogname'),'currency'=>get_option('woocommerce_currency'),"
        "  'cats'=>$cat_names,'products'=>$p_out,'gateways'=>array_keys($gateways)"
        "], JSON_UNESCAPED_UNICODE);"
    )
    audit_raw = subprocess.run(
        ["docker", "exec", "-u", "www-data", "th_wp_app", "wp", "eval", php_audit, "--path=/var/www/html"],
        cwd=str(ROOT), text=True, capture_output=True, check=True, encoding="utf-8"
    ).stdout.strip()
    audit = json.loads(audit_raw)

    assert_true(audit["title"] == "Trầm Hương Thanh Hằng", f"Site title is '{audit['title']}'")
    assert_true(audit["currency"] == "VND", f"WooCommerce currency is '{audit['currency']}'")
    assert_true(audit["gateways"] == ["cod"], f"Active payment gateways == ['cod'] (got {audit['gateways']})")

    actual_cats = {html.unescape(c) for c in audit["cats"]}
    assert_true(actual_cats == EXPECTED_CATEGORIES, f"Exact 7 commercial categories present: {sorted(actual_cats)}")

    assert_true(len(audit["products"]) == 6, f"Exact 6 published products found (got {len(audit['products'])})")
    first_prod_id = None
    for sku, (exp_name, exp_cat, exp_price) in EXPECTED_PRODUCTS.items():
        assert_true(sku in audit["products"], f"SKU {sku} exists")
        pdata = audit["products"][sku]
        if first_prod_id is None:
            first_prod_id = pdata["id"]
        assert_true(html.unescape(pdata["name"]) == exp_name, f"{sku} name matches '{exp_name}'")
        assert_true(pdata["price"] == exp_price, f"{sku} price matches {exp_price} VND")
        prod_cats = [html.unescape(c) for c in pdata["cats"]]
        assert_true(exp_cat in prod_cats, f"{sku} assigned to category '{exp_cat}'")
        assert_true("Giá giả định mô phỏng đồ án" in pdata["short"], f"{sku} carries simulation price disclaimer")
        assert_true(bool(pdata["img"]), f"{sku} has attached image URL ({pdata['img']})")
        no_proxy_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with no_proxy_opener.open(pdata["img"], timeout=10) as img_resp:
            img_bytes = img_resp.read()
            assert_true(img_resp.status == 200 and len(img_bytes) > 5000, f"{sku} image HTTP 200 ({len(img_bytes)} bytes)")

    # 4. Frontend pages & PHP error check + Cookie Add-to-Cart -> COD Checkout flow
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPCookieProcessor(cj))

    for route in ("/", "/san-pham/", "/lien-he/"):
        with opener.open(f"http://localhost:8080{route}", timeout=15) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            assert_true(resp.status == 200, f"GET {route} -> HTTP 200")
            for php_err in ("Fatal error:", "Parse error:", "Warning:", "Deprecated:"):
                assert_true(php_err not in body, f"GET {route} clean of '{php_err}'")

    with opener.open(f"http://localhost:8080/san-pham/?add-to-cart={first_prod_id}", timeout=15) as resp:
        assert_true(resp.status == 200, f"Add product ID {first_prod_id} to cart -> HTTP 200")

    with opener.open("http://localhost:8080/gio-hang/", timeout=15) as resp:
        cart_html = resp.read().decode("utf-8", errors="replace")
        assert_true("Vòng Tay Trầm Nam Bọc Vàng 18K" in cart_html, "Cart page renders added product")
        assert_true("7.900.000" in cart_html, "Cart page renders VND formatted price 7.900.000")

    with opener.open("http://localhost:8080/thanh-toan/", timeout=15) as resp:
        chk_html = resp.read().decode("utf-8", errors="replace")
        assert_true("payment_method_cod" in chk_html or "Trả tiền mặt khi nhận hàng (COD)" in chk_html, "Checkout page renders COD payment option")

    # 4b. Verify /wp-admin authentication with .env credentials
    env_map = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            env_map[k.strip()] = v.strip().strip('"').strip("'")

    admin_cj = http.cookiejar.CookieJar()
    admin_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPCookieProcessor(admin_cj))
    admin_opener.open("http://localhost:8080/wp-login.php", timeout=10).read()
    login_data = urllib.parse.urlencode({
        "log": env_map["WP_ADMIN_USER"],
        "pwd": env_map["WP_ADMIN_PASSWORD"],
        "wp-submit": "Log In",
        "redirect_to": "http://localhost:8080/wp-admin/",
        "testcookie": "1",
    }).encode("utf-8")
    login_req = urllib.request.Request(
        "http://localhost:8080/wp-login.php",
        data=login_data,
    )
    with admin_opener.open(login_req, timeout=15) as adm_resp:
        adm_html = adm_resp.read().decode("utf-8", errors="replace")
        logged_in = any("wordpress_logged_in_" in c.name for c in admin_cj) and ("wp-admin" in adm_resp.geturl()) and ("wpadminbar" in adm_html)
        assert_true(logged_in, f"/wp-admin HTTP login & dashboard verified for user '{env_map['WP_ADMIN_USER']}'")

    # 5. Zero-Leak & Zero-Secret scan
    env_secrets = []
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            v = v.strip().strip('"').strip("'")
            if k.strip() in ("WP_DB_PASSWORD", "WP_ADMIN_PASSWORD", "ODOO_API_KEY", "ODOO_ADMIN_PASSWORD") and len(v) >= 6:
                env_secrets.append((k.strip(), v))

    files_to_scan = [
        ROOT / "docker-compose.wp.yml",
        ROOT / ".env.example",
        ROOT / ".scratch" / "wp-woo-a48" / "scripts" / "setup_wp_woo.php",
        ROOT / ".scratch" / "wp-woo-a48" / "scripts" / "provision_issue01.py",
    ]
    for fp in files_to_scan:
        txt = fp.read_text(encoding="utf-8")
        for secret_key, secret_val in env_secrets:
            assert_true(secret_val not in txt, f"Zero hardcoded {secret_key} in {fp.name}")
        for term in FORBIDDEN_TERMS:
            assert_true(term.lower() not in txt.lower(), f"Zero-Leak '{term}' in {fp.name}")

    print("\n=== ALL ISSUE 01 VERIFICATION CHECKS PASSED (100%) ===")


if __name__ == "__main__":
    main()
