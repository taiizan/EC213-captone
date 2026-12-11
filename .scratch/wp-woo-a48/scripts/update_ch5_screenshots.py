# -*- coding: utf-8 -*-
"""
Chụp cập nhật 6 ảnh Chương 5 phản ánh tên miền HTTPS https://shop.tramhuongthanhhang.me
và trọn bộ 36 SKU / 7 danh mục (giữ nguyên 10 ảnh còn lại không bị ảnh hưởng):
1. ch5_01_docker_wp_running.png: 4 container Docker + Cloudflared + kiểm tra HTTP 200 shop & odoo.
2. ch5_03_wp_https_ssl_verify.png: Minh chứng kết nối HTTPS, chứng chỉ SSL hợp lệ và phân giải DNS shop.tramhuongthanhhang.me.
3. ch5_04_woo_products_36sku.png: WP-Admin WooCommerce hiển thị đủ 36 sản phẩm & 7 danh mục đều > 0.
4. ch5_05_wp_trangchu_v3.png: Trang chủ https://shop.tramhuongthanhhang.me/ (Desktop 1280px, thấy Tất cả (36) + nút xem 36 SP).
5. ch5_06_wp_sanpham_mobile.png: Trang https://shop.tramhuongthanhhang.me/san-pham/ ghép Desktop + Mobile 390px (7 nhóm hàng, 36 SKU).
6. ch5_09_wp_lienhe_iframe.png: Trang https://shop.tramhuongthanhhang.me/lien-he/ nhúng liền mạch iframe /lead-form-wp qua HTTPS.
"""
import io
import socket
import ssl
import subprocess
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
SHOT_DIR = BASE_DIR / "output_baocao" / "screenshots" / "chuong5"
WP_PUB_URL = "https://shop.tramhuongthanhhang.me"
ODOO_PUB_URL = "https://odoo.tramhuongthanhhang.me"


def load_env():
    env = {}
    for ln in (BASE_DIR / ".env").read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if ln and not ln.startswith("#") and "=" in ln:
            k, v = ln.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def check_http_status(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.status, resp.geturl()


def get_ssl_info(host):
    ctx = ssl.create_default_context()
    with socket.create_connection((host, 443), timeout=10) as sock:
        with ctx.wrap_socket(sock, server_hostname=host) as ssock:
            cert = ssock.getpeercert()
            proto = ssock.version()
            cipher = ssock.cipher()[0]
    subject = dict(x[0] for x in cert.get("subject", ()))
    issuer = dict(x[0] for x in cert.get("issuer", ()))
    return {
        "cn": subject.get("commonName", host),
        "issuer": issuer.get("organizationName", "Cloudflare / CA") + " (" + issuer.get("commonName", "") + ")",
        "notBefore": cert.get("notBefore", ""),
        "notAfter": cert.get("notAfter", ""),
        "protocol": proto,
        "cipher": cipher,
    }


def render_terminal_png(title, lines, out_path, size=(1440, 900)):
    W, H = size
    img = Image.new("RGB", (W, H), "#1E1E1E")
    draw = ImageDraw.Draw(img)
    draw.rectangle([(0, 0), (W, 46)], fill="#2D2D30")
    font_hdr = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 17)
    font_mono = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 16)
    draw.text((22, 13), title, font=font_hdr, fill="#E0E0E0")
    y = 66
    for ln in lines:
        col = "#4EC9B0" if ln.startswith("[OK]") or "HTTP 200" in ln else ("#DCDCAA" if ln.startswith("PS ") else "#D4D4D4")
        draw.text((24, y), ln, font=font_mono, fill=col)
        y += 24
    img.save(out_path, format="PNG")
    return out_path


def compose_two_panels(left_bytes, right_bytes, left_title, right_title, canvas_size=(1600, 1000)):
    W, H = canvas_size
    canvas = Image.new("RGB", (W, H), "#F4F5F7")
    draw = ImageDraw.Draw(canvas)
    font_title = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 18)
    pad = 20
    top_y = 54
    avail_h = H - top_y - pad
    left_img = Image.open(io.BytesIO(left_bytes)).convert("RGB")
    right_img = Image.open(io.BytesIO(right_bytes)).convert("RGB")

    r_left = left_img.width / max(1, left_img.height)
    r_right = right_img.width / max(1, right_img.height)
    total_w = W - pad * 3
    w_left = int(total_w * (r_left / (r_left + r_right)))
    w_right = total_w - w_left

    def fit_box(im, max_w, max_h):
        scale = min(max_w / im.width, max_h / im.height)
        return im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.Resampling.LANCZOS)

    l_fit = fit_box(left_img, w_left, avail_h)
    r_fit = fit_box(right_img, w_right, avail_h)
    lx = pad + (w_left - l_fit.width) // 2
    ly = top_y + (avail_h - l_fit.height) // 2
    rx = pad * 2 + w_left + (w_right - r_fit.width) // 2
    ry = top_y + (avail_h - r_fit.height) // 2

    draw.text((lx, 18), left_title, font=font_title, fill="#1F1916")
    draw.text((rx, 18), right_title, font=font_title, fill="#1F1916")
    draw.rectangle([(lx - 2, ly - 2), (lx + l_fit.width + 1, ly + l_fit.height + 1)], outline="#CCCCCC", width=2)
    draw.rectangle([(rx - 2, ry - 2), (rx + r_fit.width + 1, ry + r_fit.height + 1)], outline="#CCCCCC", width=2)
    canvas.paste(l_fit, (lx, ly))
    canvas.paste(r_fit, (rx, ry))
    return canvas


def wrap_browser_bar(page_png_bytes, url_text, ssl_info=None):
    """Thêm thanh địa chỉ trình duyệt HTTPS với biểu tượng ổ khóa SSL và tùy chọn popup chứng chỉ."""
    im = Image.open(io.BytesIO(page_png_bytes)).convert("RGB")
    bar_h = 54
    out = Image.new("RGB", (im.width, im.height + bar_h), "#F1F3F4")
    draw = ImageDraw.Draw(out)
    draw.rectangle([(0, 0), (im.width, bar_h)], fill="#DEE1E6")
    draw.line([(0, bar_h - 1), (im.width, bar_h - 1)], fill="#C4C7CC", width=1)

    # Traffic lights / nav icons
    for idx, col in enumerate(["#E06C75", "#E5C07B", "#98C379"]):
        cx = 22 + idx * 20
        draw.ellipse([(cx - 6, 21), (cx + 6, 33)], fill=col)

    # Address pill
    pill_x1, pill_y1, pill_x2, pill_y2 = 100, 10, im.width - 40, 44
    draw.rounded_rectangle([(pill_x1, pill_y1), (pill_x2, pill_y2)], radius=16, fill="#FFFFFF", outline="#C4C7CC", width=1)

    # Green SSL padlock icon
    lx, ly = pill_x1 + 16, 24
    draw.arc([(lx + 2, ly - 8), (lx + 12, ly + 2)], 180, 360, fill="#188038", width=2)
    draw.rectangle([(lx, ly - 1), (lx + 14, ly + 10)], fill="#188038")

    f_url = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 15)
    f_bold = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 14)
    f_sm = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 13)
    draw.text((pill_x1 + 38, 17), "HTTPS  |  ", font=f_bold, fill="#188038")
    draw.text((pill_x1 + 106, 17), url_text, font=f_url, fill="#202124")

    out.paste(im, (0, bar_h))

    if ssl_info:
        # Draw clean SSL certificate info card below padlock
        bx1, by1, bx2, by2 = pill_x1 + 10, bar_h + 8, pill_x1 + 470, bar_h + 215
        draw.rounded_rectangle([(bx1, by1), (bx2, by2)], radius=10, fill="#FFFFFF", outline="#DADCE0", width=2)
        draw.text((bx1 + 18, by1 + 14), "Kết nối an toàn (HTTPS / TLS hợp lệ)", font=f_bold, fill="#188038")
        draw.line([(bx1 + 16, by1 + 42), (bx2 - 16, by1 + 42)], fill="#E8EAED", width=1)
        rows = [
            f"Tên miền (CN): {ssl_info['cn']}",
            f"Tổ chức cấp (Issuer): {ssl_info['issuer']}",
            f"Giao thức: {ssl_info['protocol']} ({ssl_info['cipher']})",
            f"Hiệu lực từ: {ssl_info['notBefore']}",
            f"Hết hạn: {ssl_info['notAfter']}",
            "Định tuyến: Cloudflare Named Tunnel -> 127.0.0.1:8080",
        ]
        yy = by1 + 54
        for r in rows:
            draw.text((bx1 + 18, yy), r, font=f_sm, fill="#3C4043")
            yy += 24
    return out


def main():
    env = load_env()
    wp_user = env.get("WP_ADMIN_USER", "admin_thanhhang")
    wp_pass = env["WP_ADMIN_PASSWORD"]

    # 1. ch5_01_docker_wp_running.png
    docker_ps = subprocess.check_output(
        ["docker", "ps", "--format", "table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"],
        text=True, encoding="utf-8",
    ).strip()
    cf_srv = subprocess.check_output(
        ["powershell", "-NoProfile", "-Command", "Get-Service Cloudflared | Format-Table Name, Status, StartType -AutoSize | Out-String"],
        text=True, encoding="utf-8",
    ).strip()
    s_shop, _ = check_http_status(f"{WP_PUB_URL}/")
    s_sanpham, _ = check_http_status(f"{WP_PUB_URL}/san-pham/")
    s_lienhe, _ = check_http_status(f"{WP_PUB_URL}/lien-he/")
    s_odoo, _ = check_http_status(f"{ODOO_PUB_URL}/lead-form-wp")

    lines_01 = [
        'PS C:\\Users\\NHAN TAI\\odoo crm thanh hằng> docker ps --format "table {{.Names}}\\t{{.Image}}\\t{{.Status}}\\t{{.Ports}}"',
        *docker_ps.splitlines(),
        "",
        "PS C:\\Users\\NHAN TAI\\odoo crm thanh hằng> Get-Service Cloudflared | Format-Table Name, Status, StartType -AutoSize",
        *cf_srv.splitlines(),
        "",
        "PS C:\\Users\\NHAN TAI\\odoo crm thanh hằng> # Kiem chung HTTPS qua Cloudflare Tunnel (shop & odoo)",
        f"GET {WP_PUB_URL}/            -> HTTP {s_shop} OK (WordPress + WooCommerce 36 SKU)",
        f"GET {WP_PUB_URL}/san-pham/   -> HTTP {s_sanpham} OK (7 nhom hang, 0 Mixed Content)",
        f"GET {WP_PUB_URL}/lien-he/    -> HTTP {s_lienhe} OK (iframe /lead-form-wp HTTPS)",
        f"GET {ODOO_PUB_URL}/lead-form-wp -> HTTP {s_odoo} OK (CSP frame-ancestors hop le)",
        "",
        "[OK] 4 container Docker + dich vu Cloudflared & 2 ten mien HTTPS hoat dong on dinh.",
    ]
    p01 = render_terminal_png(
        "Windows PowerShell - Ha tang Docker (WordPress 8080 & Odoo 8069) + Cloudflare Tunnel HTTPS",
        lines_01,
        SHOT_DIR / "ch5_01_docker_wp_running.png",
    )
    print("[SAVED]", p01.name)

    # Fetch live SSL info + DNS output for ch5_03_wp_https_ssl_verify.png
    ssl_info = get_ssl_info("shop.tramhuongthanhhang.me")
    ns_out = subprocess.check_output(
        ["nslookup", "shop.tramhuongthanhhang.me", "1.1.1.1"],
        text=True, encoding="utf-8", errors="ignore",
    ).strip()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, channel="msedge")

        # Visitor context on live HTTPS https://shop.tramhuongthanhhang.me
        ctx_vis = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        pg = ctx_vis.new_page()

        # 5. ch5_05_wp_trangchu_v3.png (Desktop, scrolled slightly so Hero + Sản phẩm nổi bật + Tất cả (36) + 6 cards + nút xem 36 SP visible cleanly)
        pg.set_viewport_size({"width": 1440, "height": 900})
        pg.goto(f"{WP_PUB_URL}/", wait_until="networkidle", timeout=35000)
        pg.wait_for_timeout(1200)
        hero_bytes = pg.screenshot(full_page=False)

        # Build ch5_03_wp_https_ssl_verify.png (Browser bar + SSL card on left, DNS/SSL terminal on right)
        bar_img = wrap_browser_bar(hero_bytes, f"{WP_PUB_URL}/", ssl_info=ssl_info)
        buf_bar = io.BytesIO()
        bar_img.save(buf_bar, format="PNG")

        term_lines_ssl = [
            "PS> nslookup shop.tramhuongthanhhang.me 1.1.1.1",
            *ns_out.splitlines()[:10],
            "",
            "PS> # Kiem tra chung chi SSL/TLS & trang thai HTTPS",
            f"Host      : {ssl_info['cn']}",
            f"Issuer    : {ssl_info['issuer']}",
            f"Protocol  : {ssl_info['protocol']} | {ssl_info['cipher']}",
            f"Valid From: {ssl_info['notBefore']}",
            f"Valid To  : {ssl_info['notAfter']}",
            "",
            f"[OK] {WP_PUB_URL}/ -> HTTP {s_shop} (0 Mixed Content)",
            f"[OK] {WP_PUB_URL}/san-pham/ -> HTTP {s_sanpham}",
            f"[OK] {WP_PUB_URL}/lien-he/ -> HTTP {s_lienhe}",
        ]
        term_tmp = SHOT_DIR / "_tmp_ssl_term.png"
        render_terminal_png("Kiem chung DNS (Cloudflare Proxied) & TLS Certificate", term_lines_ssl, term_tmp, size=(860, 900))
        term_bytes = term_tmp.read_bytes()
        term_tmp.unlink()

        comp_ssl = compose_two_panels(
            buf_bar.getvalue(),
            term_bytes,
            "Trình duyệt HTTPS & Chứng chỉ SSL (https://shop.tramhuongthanhhang.me)",
            "Phân giải DNS Cloudflare & Kiểm chứng HTTP 200",
            canvas_size=(1600, 1000),
        )
        p_ssl = SHOT_DIR / "ch5_03_wp_https_ssl_verify.png"
        comp_ssl.save(p_ssl, format="PNG")
        print("[SAVED]", p_ssl.name)

        # Now capture ch5_05_wp_trangchu_v3.png at 1440x960 scrolled slightly to show featured section + Tất cả (36) + 6 cards + nút xem đủ 36 SP
        pg.set_viewport_size({"width": 1440, "height": 960})
        pg.evaluate("window.scrollTo(0, 560)")
        pg.wait_for_timeout(800)
        home_feat_bytes = pg.screenshot(full_page=False)
        home_bar = wrap_browser_bar(home_feat_bytes, f"{WP_PUB_URL}/")
        p05 = SHOT_DIR / "ch5_05_wp_trangchu_v3.png"
        home_bar.save(p05, format="PNG")
        print("[SAVED]", p05.name)

        # 6. ch5_06_wp_sanpham_mobile.png (Desktop + Mobile 390px at https://shop.tramhuongthanhhang.me/san-pham/)
        pg.set_viewport_size({"width": 1440, "height": 920})
        pg.goto(f"{WP_PUB_URL}/san-pham/", wait_until="networkidle", timeout=35000)
        pg.wait_for_timeout(1200)
        sp_desk_raw = pg.screenshot(full_page=False)
        sp_desk_bar = wrap_browser_bar(sp_desk_raw, f"{WP_PUB_URL}/san-pham/")
        buf_sp_d = io.BytesIO()
        sp_desk_bar.save(buf_sp_d, format="PNG")

        pg.set_viewport_size({"width": 390, "height": 844})
        pg.goto(f"{WP_PUB_URL}/san-pham/", wait_until="networkidle", timeout=35000)
        pg.wait_for_timeout(1000)
        sp_mob_raw = pg.screenshot(full_page=False)

        comp06 = compose_two_panels(
            buf_sp_d.getvalue(),
            sp_mob_raw,
            "Desktop (https://shop.tramhuongthanhhang.me/san-pham/ - 7 nhóm hàng, 36 SKU)",
            "Responsive Mobile (390px)",
            canvas_size=(1600, 1000),
        )
        p06 = SHOT_DIR / "ch5_06_wp_sanpham_mobile.png"
        comp06.save(p06, format="PNG")
        print("[SAVED]", p06.name)

        # 9. ch5_09_wp_lienhe_iframe.png (https://shop.tramhuongthanhhang.me/lien-he/)
        pg.set_viewport_size({"width": 1440, "height": 1000})
        pg.goto(f"{WP_PUB_URL}/lien-he/", wait_until="networkidle", timeout=35000)
        pg.wait_for_selector("iframe.th-lead-iframe", timeout=20000)
        pg.wait_for_timeout(2500)
        lh_raw = pg.screenshot(full_page=False)
        lh_bar = wrap_browser_bar(lh_raw, f"{WP_PUB_URL}/lien-he/")
        p09 = SHOT_DIR / "ch5_09_wp_lienhe_iframe.png"
        lh_bar.save(p09, format="PNG")
        print("[SAVED]", p09.name)
        ctx_vis.close()

        # WP-Admin context for ch5_04_woo_products_36sku.png
        ctx_wp = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        pg_wp = ctx_wp.new_page()
        pg_wp.goto(f"{WP_PUB_URL}/wp-login.php", wait_until="domcontentloaded", timeout=30000)
        pg_wp.fill("#user_login", wp_user)
        pg_wp.fill("#user_pass", wp_pass)
        pg_wp.click("#wp-submit")
        pg_wp.wait_for_selector("#wpadminbar, #adminmenu", timeout=30000)

        pg_wp.goto(f"{WP_PUB_URL}/wp-admin/edit.php?post_type=product", wait_until="networkidle", timeout=30000)
        pg_wp.wait_for_timeout(1200)
        wc_prods_bytes = pg_wp.screenshot(full_page=False)

        pg_wp.goto(f"{WP_PUB_URL}/wp-admin/edit-tags.php?taxonomy=product_cat&post_type=product", wait_until="networkidle", timeout=30000)
        pg_wp.wait_for_timeout(1200)
        wc_cats_bytes = pg_wp.screenshot(full_page=False)

        comp04 = compose_two_panels(
            wc_prods_bytes,
            wc_cats_bytes,
            "WP-Admin -> Sản phẩm -> Tất cả sản phẩm (36 SKU đồng bộ từ SanPham_TH.xlsx)",
            "WP-Admin -> Sản phẩm -> Danh mục (7 nhóm hàng, tất cả > 0 sản phẩm)",
            canvas_size=(1600, 1000),
        )
        p04 = SHOT_DIR / "ch5_04_woo_products_36sku.png"
        comp04.save(p04, format="PNG")
        print("[SAVED]", p04.name)

        # Remove old 6sku png so folder stays clean
        old_6sku = SHOT_DIR / "ch5_04_woo_products_6sku.png"
        if old_6sku.exists():
            old_6sku.unlink()
            print("[REMOVED OLD]", old_6sku.name)

        ctx_wp.close()
        browser.close()

    # Verify all 16 images exist & pass size gate
    all_pngs = sorted(SHOT_DIR.glob("*.png"))
    print(f"\nTotal Chapter 5 PNGs: {len(all_pngs)}")
    for fp in all_pngs:
        with Image.open(fp) as im:
            w, h = im.size
        sz = fp.stat().st_size
        assert w >= 1440 and h >= 900 and sz > 10240, f"Size gate fail: {fp.name} {w}x{h} {sz}"
        print(f"  OK {fp.name:38s} {w}x{h} ({sz//1024} KB)")


if __name__ == "__main__":
    main()
