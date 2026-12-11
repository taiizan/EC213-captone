#!/usr/bin/env python3
"""
Playwright end-to-end visual & DOM verification for Storefront v4.0 (Heritage E-Commerce).
Checks Desktop 1280x900 & Mobile 390x844 on http://localhost:8080.
"""
import os
import sys
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT_DIR = os.path.join(ROOT, ".scratch", "wp-woo-a48", "verify_v4")
BASE_URL = "http://localhost:8080"


def check_page(page, url: str, label: str, screenshot_name: str, full_page: bool = True):
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    resp = page.goto(url, wait_until="networkidle", timeout=30000)
    assert resp is not None and resp.status == 200, f"{label}: HTTP {resp.status if resp else 'None'}"

    # Wait for fonts & lazy images
    page.evaluate("() => document.fonts.ready")
    page.wait_for_timeout(600)

    # Scroll through once to trigger lazy images
    page.evaluate("""async () => {
        const step = Math.max(400, window.innerHeight);
        for (let y = 0; y <= document.body.scrollHeight; y += step) {
            window.scrollTo(0, y);
            await new Promise(r => setTimeout(r, 120));
        }
        window.scrollTo(0, 0);
    }""")
    page.wait_for_timeout(500)

    metrics = page.evaluate("""() => {
        const imgs = Array.from(document.querySelectorAll('img')).filter(i => {
            const st = getComputedStyle(i);
            return st.display !== 'none' && st.visibility !== 'hidden' && i.offsetParent !== null;
        });
        const brokenImgs = imgs.filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src);
        const overflow = document.documentElement.scrollWidth - window.innerWidth;
        const loadedFonts = Array.from(document.fonts).filter(f => f.status === 'loaded').map(f => f.family);
        const catbar = document.querySelector('.th-catbar');
        const catbarBg = catbar ? getComputedStyle(catbar).backgroundColor : '';
        const brandName = document.querySelector('.th-brand__name');
        const brandFont = brandName ? getComputedStyle(brandName).fontFamily : '';
        const addBtns = document.querySelectorAll('.ajax_add_to_cart').length;
        const leadIframe = document.querySelector('iframe.th-lead-iframe') !== null;
        const catTiles = document.querySelectorAll('.th-cat-tile').length;
        return {
            overflow,
            visibleImgs: imgs.length,
            brokenImgs,
            loadedFonts: [...new Set(loadedFonts)],
            catbarBg,
            brandFont,
            addBtns,
            leadIframe,
            catTiles,
        };
    }""")

    os.makedirs(OUT_DIR, exist_ok=True)
    shot_path = os.path.join(OUT_DIR, screenshot_name)
    page.screenshot(path=shot_path, full_page=full_page)

    print(f"[{label}] OK | overflow={metrics['overflow']}px | imgs={metrics['visibleImgs']} (broken={len(metrics['brokenImgs'])}) | addBtns={metrics['addBtns']} | catTiles={metrics['catTiles']} | leadIframe={metrics['leadIframe']}")
    print(f"   fonts={metrics['loadedFonts']}")
    print(f"   catbarBg={metrics['catbarBg']} | brandFont={metrics['brandFont']}")
    if metrics["brokenImgs"]:
        print(f"   BROKEN IMGS: {metrics['brokenImgs']}")
    if errors:
        print(f"   PAGE ERRORS: {errors}")

    assert metrics["overflow"] <= 2, f"{label}: horizontal overflow {metrics['overflow']}px"
    assert len(metrics["brokenImgs"]) == 0, f"{label}: broken images {metrics['brokenImgs']}"
    assert len(errors) == 0, f"{label}: JS page errors {errors}"
    return metrics


def main():
    with sync_playwright() as p:
        browser = None
        for ch in ("msedge", "chrome", None):
            try:
                browser = p.chromium.launch(headless=True, channel=ch) if ch else p.chromium.launch(headless=True)
                break
            except Exception:
                continue
        assert browser is not None, "Could not launch Chromium/Edge/Chrome"

        # Desktop 1280x900
        ctx_d = browser.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=1)
        page_d = ctx_d.new_page()
        m_home = check_page(page_d, f"{BASE_URL}/", "Home-1280", "home_1280.png", full_page=True)
        assert "rgb(143, 29, 24)" in m_home["catbarBg"], f"Expected #8F1D18 catbar, got {m_home['catbarBg']}"
        assert m_home["catTiles"] == 7, f"Expected 7 category tiles, got {m_home['catTiles']}"
        assert m_home["leadIframe"], "Missing Odoo lead-form iframe on Home"
        assert m_home["addBtns"] >= 6, f"Expected >= 6 AJAX add-to-cart buttons, got {m_home['addBtns']}"

        # Also capture above-the-fold desktop hero
        page_d.screenshot(path=os.path.join(OUT_DIR, "home_1280_fold.png"), full_page=False)

        check_page(page_d, f"{BASE_URL}/san-pham/", "Shop-1280", "shop_1280.png", full_page=False)
        ctx_d.close()

        # Mobile 390x844
        ctx_m = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1)
        page_m = ctx_m.new_page()
        check_page(page_m, f"{BASE_URL}/", "Home-390", "home_390.png", full_page=False)
        ctx_m.close()

        browser.close()
    print("ALL V4.0 VISUAL & DOM CHECKS PASSED!")


if __name__ == "__main__":
    main()
