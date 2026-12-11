from pathlib import Path
from playwright.sync_api import sync_playwright

OUT_DIR = Path(r"c:\Users\NHAN TAI\odoo crm thanh hằng\.scratch\chang5")
OUT_DIR.mkdir(parents=True, exist_ok=True)
BASE = "http://localhost:8080"

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel="msedge",
            headless=True,
            args=["--proxy-bypass-list=127.0.0.1,localhost"],
        )
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()

        console_errors = []
        page_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        # 1. Regression check on / and /san-pham/
        for path in ["/", "/san-pham/"]:
            resp = page.goto(BASE + path, wait_until="domcontentloaded", timeout=30000)
            assert resp and resp.status == 200, f"Unexpected HTTP status on {path}: {resp.status if resp else None}"
            nav_link = page.locator("a[href*='tu-van-ngu-hanh']").first
            assert nav_link.count() > 0, f"Missing nav link to /tu-van-ngu-hanh/ on {path}"
        print("[PASS] Homepage & /san-pham/ HTTP 200 + header nav link OK")

        # 2. Load /tu-van-ngu-hanh/
        resp = page.goto(BASE + "/tu-van-ngu-hanh/", wait_until="networkidle", timeout=45000)
        assert resp and resp.status == 200, f"Unexpected HTTP status on /tu-van-ngu-hanh/: {resp.status if resp else None}"
        page.wait_for_timeout(1200)

        # Verify GSAP loaded, mandala image naturalWidth === 1024, and zero broken images
        img_check = page.evaluate("""() => {
            const imgs = Array.from(document.querySelectorAll('img'));
            const broken = imgs.filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src);
            const mandala = imgs.find(i => i.src.includes('ngu-hanh-mandala.png'));
            return {
                totalImgs: imgs.length,
                broken,
                mandalaWidth: mandala ? mandala.naturalWidth : 0,
                mandalaHeight: mandala ? mandala.naturalHeight : 0,
                hasGsap: typeof window.gsap !== 'undefined',
                catalogLen: (window.thNguHanhData && window.thNguHanhData.products) ? window.thNguHanhData.products.length : 0,
            };
        }""")
        print("[INFO] img_check:", img_check)
        assert len(img_check["broken"]) == 0, f"Broken images found: {img_check['broken']}"
        assert img_check["mandalaWidth"] == 1024, f"Mandala naturalWidth != 1024: {img_check['mandalaWidth']}"
        assert img_check["catalogLen"] == 36, f"Expected 36 catalog products, got {img_check['catalogLen']}"

        # Verify initial Mộc active & capture hero desktop preview
        assert "Mệnh Mộc" in page.locator("#th-nh-center-el").inner_text()
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(500)
        hero_png = OUT_DIR / "preview_ngu_hanh_desktop.png"
        page.screenshot(path=str(hero_png), full_page=False)

        # 3. Birth year 1995 -> Mệnh Hỏa (Sơn Đầu Hỏa)
        page.fill("#th-nh-birth-year", "1995")
        page.click("#th-nh-birth-btn")
        page.wait_for_timeout(1100)
        center_el = page.locator("#th-nh-center-el").inner_text().strip()
        birth_out = page.locator("#th-nh-birth-out").inner_text().strip()
        print("[INFO] 1995 lookup -> center:", center_el, "| out:", birth_out)
        assert center_el == "Mệnh Hỏa", f"Expected 'Mệnh Hỏa', got {center_el!r}"
        assert "Sơn Đầu Hỏa" in birth_out, f"Expected 'Sơn Đầu Hỏa' in {birth_out!r}"
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(300)
        page.screenshot(path=str(hero_png), full_page=False)

        # 4. Click Mộc node button (leaving focus on it) + hover Kim node -> capture hover/focus check
        page.click("[data-nh-element='moc']")
        page.wait_for_timeout(1100)
        page.evaluate("window.scrollTo(0, 0)")
        page.locator("[data-nh-element='moc']").focus()
        page.locator("[data-nh-element='kim']").hover()
        page.wait_for_timeout(300)
        hover_png = OUT_DIR / "preview_ngu_hanh_hover_fix.png"
        page.screenshot(path=str(hover_png), full_page=False)

        center_el2 = page.locator("#th-nh-center-el").inner_text().strip()
        cards_count = page.locator("#th-nh-results-grid .th-nh-card").count()
        print("[INFO] Click Mộc -> center:", center_el2, "| cards:", cards_count)
        assert center_el2 == "Mệnh Mộc", f"Expected 'Mệnh Mộc', got {center_el2!r}"
        assert cards_count == 3, f"Expected 3 product cards, got {cards_count}"

        # Re-check images inside product cards after re-render
        card_broken = page.evaluate("""() => {
            return Array.from(document.querySelectorAll('#th-nh-results-grid img'))
                .filter(i => !i.complete || i.naturalWidth === 0)
                .map(i => i.src);
        }""")
        assert len(card_broken) == 0, f"Broken card images: {card_broken}"

        # Scroll to results + consult form and capture preview_ngu_hanh_results.png
        page.locator(".th-nh-results").scroll_into_view_if_needed()
        page.wait_for_timeout(500)
        results_png = OUT_DIR / "preview_ngu_hanh_results.png"
        page.screenshot(path=str(results_png), full_page=False)

        assert len(console_errors) == 0, f"Console JS errors: {console_errors}"
        assert len(page_errors) == 0, f"Page JS errors: {page_errors}"
        print("[PASS] Zero console/page errors, zero broken images, visual screenshots saved.")
        browser.close()

if __name__ == "__main__":
    main()
