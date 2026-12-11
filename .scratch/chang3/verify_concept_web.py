import functools
import http.server
import os
import socketserver
import threading
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CONCEPT_DIR = os.path.join(ROOT, "web_redesign_concept")
OUT_DIR = os.path.join(ROOT, ".scratch", "chang3", "concept_preview")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_local_server():
    handler = functools.partial(QuietHandler, directory=CONCEPT_DIR)
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    httpd, port = start_local_server()
    base_url = f"http://127.0.0.1:{port}/index.html"
    print(f"Serving {CONCEPT_DIR} at {base_url}")

    try:
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(
                    channel="chrome",
                    headless=True,
                    args=[f"--proxy-bypass-list=127.0.0.1,localhost"],
                )
            except Exception:
                browser = p.chromium.launch(
                    channel="msedge",
                    headless=True,
                    args=[f"--proxy-bypass-list=127.0.0.1,localhost"],
                )

            # 1. Check all 4 viewports: 1440x900, 1024x768, 768x1024, 390x844
            viewports = [
                ("desktop_1440", 1440, 900),
                ("laptop_1024", 1024, 768),
                ("tablet_768", 768, 1024),
                ("mobile_390", 390, 844),
            ]
            for label, vw, vh in viewports:
                ctx = browser.new_context(viewport={"width": vw, "height": vh})
                page = ctx.new_page()
                js_errs = []
                console_errs = []
                bad_local = []
                page.on("pageerror", lambda e: js_errs.append(str(e)))
                page.on("console", lambda m: console_errs.append(m.text) if m.type == "error" else None)
                page.on(
                    "response",
                    lambda r: bad_local.append((r.url, r.status))
                    if r.url.startswith(f"http://127.0.0.1:{port}") and r.status >= 400
                    else None,
                )

                page.goto(base_url, wait_until="networkidle", timeout=30000)
                # Scroll progressively so loading="lazy" images load just like a real user scroll
                total_h = page.evaluate("() => document.body.scrollHeight")
                for y in range(0, total_h + 600, 600):
                    page.evaluate(f"window.scrollTo(0, {y})")
                    page.wait_for_timeout(120)
                page.wait_for_load_state("networkidle")
                page.evaluate("window.scrollTo(0, 0)")
                page.wait_for_timeout(900)

                stats = page.evaluate(
                    """() => {
                    const imgs = Array.from(document.querySelectorAll('img')).filter(img => {
                        const cs = getComputedStyle(img);
                        return !img.closest('[hidden]') && cs.display !== 'none' && img.getAttribute('src');
                    });
                    const brokenImgs = imgs.filter(img => !img.complete || img.naturalWidth === 0).map(i => i.getAttribute('src'));
                    const missingAlt = imgs.filter(img => img.getAttribute('alt') === null).length;
                    const h1Count = document.querySelectorAll('h1').length;
                    const overflow = document.documentElement.scrollWidth > window.innerWidth;
                    const cardCount = document.querySelectorAll('.product-card').length;
                    const catCount = document.querySelectorAll('.cat-row').length;
                    return { totalImgs: imgs.length, brokenImgs, missingAlt, h1Count, overflow, cardCount, catCount };
                }"""
                )
                print(
                    f"[{label} {vw}x{vh}] overflow={stats['overflow']} h1={stats['h1Count']} "
                    f"cards={stats['cardCount']} cats={stats['catCount']} "
                    f"imgs={stats['totalImgs']} broken={stats['brokenImgs']} js_errs={len(js_errs)} console_errs={len(console_errs)} bad_local={bad_local}"
                )
                assert not stats["overflow"], f"Horizontal overflow at {label}"
                assert stats["h1Count"] == 1, f"Expected 1 H1, got {stats['h1Count']}"
                assert not stats["brokenImgs"], f"Broken images at {label}: {stats['brokenImgs']}"
                assert stats["cardCount"] == 36, f"Expected 36 product cards, got {stats['cardCount']}"
                assert stats["catCount"] == 7, f"Expected 7 categories, got {stats['catCount']}"
                assert not js_errs, f"JS errors at {label}: {js_errs}"
                assert not bad_local, f"Failed local requests at {label}: {bad_local}"

                if label == "desktop_1440":
                    page.screenshot(path=os.path.join(OUT_DIR, "desktop_hero.png"))
                    page.locator("#danh-muc").scroll_into_view_if_needed()
                    page.wait_for_timeout(400)
                    page.screenshot(path=os.path.join(OUT_DIR, "desktop_categories.png"))
                    page.locator("#bo-suu-tap").scroll_into_view_if_needed()
                    page.wait_for_timeout(400)
                    page.screenshot(path=os.path.join(OUT_DIR, "desktop_catalog.png"))
                    page.locator("#cua-hang").scroll_into_view_if_needed()
                    page.wait_for_timeout(800)
                    page.screenshot(path=os.path.join(OUT_DIR, "desktop_dark_atelier.png"))
                    page.locator("#tu-van").scroll_into_view_if_needed()
                    page.wait_for_timeout(400)
                    page.screenshot(path=os.path.join(OUT_DIR, "desktop_consult_qr.png"))

                    # Interactive E2E Tests on Desktop
                    page.evaluate("window.scrollTo(0, 0)")
                    # Test 1: Filter by 'nhang-tram' -> 5 products
                    page.click('[data-filter-slug="nhang-tram"]')
                    assert page.locator(".product-card").count() == 5, "Filter nhang-tram count mismatch"
                    # Test 2: Search SKU 'SP-NT-001' -> 1 product
                    page.fill("#catalog-search", "SP-NT-001")
                    assert page.locator(".product-card").count() == 1, "Search SKU count mismatch"
                    # Reset
                    page.fill("#catalog-search", "")
                    page.click('[data-filter-slug="all"]')
                    assert page.locator(".product-card").count() == 36, "Reset filter failed"

                    # Test 3: Quick View Modal opens & Escape closes
                    page.locator(".product-card__media-btn").first.click()
                    assert not page.locator("#product-modal").is_hidden(), "Quick-View modal did not open"
                    page.keyboard.press("Escape")
                    assert page.locator("#product-modal").is_hidden(), "Escape did not close Quick-View modal"

                    # Test 4: Add 2 products to Cart & open Slide-Over Drawer
                    page.locator("[data-add-id]").nth(0).click()
                    page.locator("[data-add-id]").nth(2).click()
                    assert page.locator("#header-cart-count").inner_text() == "2"
                    page.click("#open-cart-btn")
                    assert not page.locator("#cart-drawer").is_hidden(), "Cart drawer did not open"
                    subtotal = page.locator("#cart-subtotal").inner_text()
                    assert "₫" in subtotal and subtotal != "0 ₫", f"Unexpected subtotal: {subtotal}"
                    page.wait_for_timeout(300)
                    page.screenshot(path=os.path.join(OUT_DIR, "desktop_cart_drawer.png"))
                    page.click("#close-cart-btn")

                    # Test 5: Empty form validation shows error alert
                    page.click('#concept-consult-form button[type="submit"]')
                    fb = page.locator("#form-feedback")
                    assert not fb.is_hidden() and "is-error" in (fb.get_attribute("class") or ""), "Form validation error not shown"
                    print("[E2E Interactions] Filter, Search, Quick-View, Cart Drawer, Form Validation: ALL PASSED!")

                elif label == "mobile_390":
                    page.screenshot(path=os.path.join(OUT_DIR, "mobile_390_top.png"))
                    page.locator("#bo-suu-tap").scroll_into_view_if_needed()
                    page.wait_for_timeout(400)
                    page.screenshot(path=os.path.join(OUT_DIR, "mobile_390_catalog.png"))

                ctx.close()
            browser.close()
    finally:
        httpd.shutdown()

    print("STEP 3 CONCEPT WEB VERIFICATION: ALL PASSED 100%!")


if __name__ == "__main__":
    main()
