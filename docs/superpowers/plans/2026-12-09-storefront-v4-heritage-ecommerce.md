# Storefront v4.0 (Heritage E-Commerce) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Upgrade the WordPress + WooCommerce child theme (`wp-theme/th-storefront-child/`) and `DESIGN.md` to v4.0.0 with a `tramhuongkyanh.com`-inspired multi-shelf e-commerce layout, `tramhuongthinhvuong.vn`-inspired Vietnamese Serif + Dancing Script typography, the user's 4-color palette (`#8F1D18`, `#FAFAF7`, `#235789`, `#FE621D`), and real product photography from `Hinh_Anh_SanPham_Goc/` & `Hinh_Anh_SanPham_ToiUu/`.

**Architecture:** Use a 3-layer CSS Custom Property architecture (`Primitive -> Semantic -> Component`) in `assets/css/th-storefront.css`, optimize 9 selected project images via Pillow into `assets/images/` (leaving source folders untouched), refactor `header.php`, `front-page.php`, `footer.php`, `functions.php`, `archive-product.php`, and `consult-card.php` while preserving 100% of WooCommerce AJAX cart fragments, COD checkout, webhooks, and the Odoo 18 `/lead-form-wp` iframe.

**Tech Stack:** WordPress, WooCommerce (Storefront child theme), PHP 8, CSS3 Custom Properties, Vanilla JS, Python Pillow (asset optimization), Playwright (visual verification).

**Spec:** [2026-12-09-storefront-v4-design.md](file:///c:/Users/NHAN%20TAI/odoo%20crm%20thanh%20h%E1%BA%B1ng/docs/superpowers/specs/2026-12-09-storefront-v4-design.md)

## Global Constraints
- Palette locked: `#8F1D18` (Crushed Berry — 30% primary), `#FAFAF7` (Porcelain — 60% canvas), `#235789` (Baltic Blue — secondary/trust), `#FE621D` (Blaze Orange — `< 5%` micro-accent only, never small white text on `#FE621D`).
- Typography locked: `Cormorant Garamond` (600/700, uppercase for store name & section headings), `Dancing Script` (600/700, subtle eyebrows/slogans), `Manrope` (400–700, body/UI/prices/forms), `ui-monospace` (SKU badges).
- Form inputs/selects/textareas MUST keep `font-size >= 16px` and `min-height: 48px`.
- Zero writes to Odoo `crm_thanhhang`, zero changes to `docker-compose.yml` or WooCommerce 36 SKUs/prices, and 100% preservation of `.ajax_add_to_cart`, `#th-mini-cart-panel`, `a.th-cart-btn`, and `iframe.th-lead-iframe`.
- Never modify or delete source files in `Hinh_Anh_SanPham_Goc/` or `Hinh_Anh_SanPham_ToiUu/`.

## Review Focus
- **Vietnamese diacritics rendering:** `Cormorant Garamond` and `Dancing Script` must load the `vietnamese` subset from Google Fonts so accented characters (`Trầm Hương Thanh Hằng`, `Chuỗi hạt trầm`, `Tượng Phật`) never fall back to mismatched system fonts.
- **Category bar overflow on medium/mobile screens:** The 2-tier header category bar with 7 categories + Home + Contact must wrap or scroll cleanly without horizontal page overflow at `1280px`, `1024px`, and `390px`.
- **Empty category resilience:** If any WooCommerce category has 0 published products, `front-page.php` shelves must skip cleanly without rendering empty sections or PHP warnings.
- **Contrast on `#FE621D` badges:** Featured badges using `#FE621D` must use `#FFF3EC` tint background with `#C84409` text (or `#FE621D` border/dot) so WCAG AA contrast (`>= 4.5:1`) holds everywhere.
- **WooCommerce AJAX fragment integrity:** Updating `header.php` cart button must preserve `a.th-cart-btn` and `.th-cart-btn__badge` selectors so `woocommerce_add_to_cart_fragments` and `th-storefront.js` toast/pop continue working seamlessly.

---

### Task 1: Optimize & Stage Showcase/Category Images from Project Folders

**Files:**
- Create: `.scratch/wp-woo-a48/scripts/prepare_v4_assets.py`
- Create: `wp-theme/th-storefront-child/assets/images/hero-vong-tram.jpg`
- Create: `wp-theme/th-storefront-child/assets/images/hero-nhang-tram.jpg`
- Create: `wp-theme/th-storefront-child/assets/images/categories/cat-*.jpg` (7 files for all 7 slugs)

**Interfaces:**
- Produces: 2 Hero JPGs (`960×640`) and 7 Category JPGs (`600×600`) under `wp-theme/th-storefront-child/assets/images/`.

- [ ] **Step 1:** Write `.scratch/wp-woo-a48/scripts/prepare_v4_assets.py` using `PIL.Image` and `ImageOps.fit` to center-crop/composite transparent PNGs onto `#F3EFEA` warm porcelain background and save progressive JPEGs (`quality=86`) for the 2 hero slides and 7 category thumbnails mapped in Spec Section 5.2.
- [ ] **Step 2:** Run `python .scratch/wp-woo-a48/scripts/prepare_v4_assets.py` and verify all 9 output files exist, have exact dimensions (`960×640` / `600×600`), and each file is `< 180KB`.

---

### Task 2: Update `DESIGN.md` (v4.0.0) & Theme Helpers (`functions.php`)

**Files:**
- Modify: `DESIGN.md`
- Modify: `wp-theme/th-storefront-child/functions.php`

**Interfaces:**
- Consumes: Asset filenames from Task 1 (`assets/images/categories/cat-<slug>.jpg`).
- Produces:
  - `th_get_category_image_url(string $slug): string`
  - `th_get_products_by_cats(array $slugs, int $limit = 4): array`
  - `th_render_product_card(WC_Product $product, string $badge_label = ''): void`

- [ ] **Step 1:** Update `DESIGN.md` YAML frontmatter (`version: 4.0.0`) and body sections to reflect the 3-layer Design System (`#8F1D18`, `#FAFAF7`, `#235789`, `#FE621D`), typography (`Cormorant Garamond` + `Dancing Script` + `Manrope`), and 2-tier Heritage E-Commerce component specs.
- [ ] **Step 2:** Update `functions.php`:
  - Bump `TH_CHILD_VERSION` to `'4.0.0'`.
  - Update `th-google-fonts` URL to load `Cormorant Garamond` (600, 700), `Dancing Script` (600, 700), and `Manrope` (400, 500, 600, 700).
  - Add `th_get_category_image_url(string $slug): string` and `th_get_products_by_cats(array $slugs, int $limit = 4): array`.
  - Extend `th_render_product_card(WC_Product $product, string $badge_label = ''): void` to render `<span class="th-card__badge">` when `$badge_label !== ''`.
  - Sync `/th_lead_form_preview=1` inline CSS button/focus colors to `#8F1D18` / `#721511`.
- [ ] **Step 3:** Run PHP syntax check (`docker exec th_wp_app php -l /var/www/html/wp-content/themes/th-storefront-child/functions.php`) and confirm `No syntax errors detected`.

---

### Task 3: Upgrade 2-Tier Header, Footer & 3-Layer CSS Tokens

**Files:**
- Modify: `wp-theme/th-storefront-child/header.php`
- Modify: `wp-theme/th-storefront-child/footer.php`
- Modify: `wp-theme/th-storefront-child/assets/css/th-storefront.css`

**Interfaces:**
- Consumes: `th_get_7_categories()`, `th_get_header_cart_button_html()`, `th_asset_url()`.
- Produces: Styled classes `.th-header-top`, `.th-catbar`, `.th-hero-layout`, `.th-cat-sidebar`, `.th-trust-strip`, `.th-cat-grid`, `.th-shelf`, `.th-script-eyebrow`, `.th-card__badge`.

- [ ] **Step 1:** Refactor `header.php` into the 2-tier layout:
  - Tier 1 (`.th-header-top`): Logo `48×48` + `.th-brand__name` (`TRẦM HƯƠNG THANH HẰNG` in Cormorant Garamond) + `.th-brand__sub` (`64 Cộng Hòa · Tân Bình`) + wide search form + Hotline link (`0824.656.747`, Baltic Blue accent) + `th_get_header_cart_button_html()` + mobile popover buttons.
  - Tier 2 (`.th-catbar` on `#8F1D18`): `Trang chủ`, all 7 categories from `th_get_7_categories()`, and `Liên hệ`.
  - Mobile popover `#th-mobile-nav`: includes `Trang chủ`, `Tất cả sản phẩm`, all 7 category links, `Liên hệ`, Hotline, and `Giỏ hàng COD`.
- [ ] **Step 2:** Update `footer.php` to keep `#F3EFEA` surface with `3px solid #8F1D18` top accent, `Cormorant Garamond` uppercase headings, and `#235789` contact/social links.
- [ ] **Step 3:** Update `assets/css/th-storefront.css`:
  - Define 3-layer `:root` tokens (Primitive -> Semantic -> Component) matching Spec Section 4.
  - Apply `Cormorant Garamond` uppercase to `.th-brand__name`, `.th-section-title`, `.th-hero__title`, `.th-shelf__title`, `.th-footer__title`; `Dancing Script` to `.th-script-eyebrow`; `Manrope` to body/UI/prices/inputs.
  - Add clean responsive styles for 2-tier header, Hero + Sidebar (`260px + 1fr` on desktop, stacked on mobile), 4-column Trust Strip (`#235789`), 7-Category Visual Grid, Category Shelves, and `#FE621D` micro-accent badges (`#FFF3EC` bg + `#C84409` text).
- [ ] **Step 4:** Run PHP syntax checks on `header.php` and `footer.php` inside `th_wp_app`.

---

### Task 4: Rebuild Front Page (7 Sections), Archive & Consult Card

**Files:**
- Modify: `wp-theme/th-storefront-child/front-page.php`
- Modify: `wp-theme/th-storefront-child/woocommerce/archive-product.php`
- Modify: `wp-theme/th-storefront-child/template-parts/consult-card.php`

**Interfaces:**
- Consumes: `th_get_7_categories()`, `th_get_category_image_url()`, `th_get_products_by_cats()`, `th_render_product_card()`, CSS classes from Task 3.

- [ ] **Step 1:** Rewrite `front-page.php` with the 7 sections from Spec Section 5.2:
  1. Hero Showcase: Desktop Category Sidebar (7 categories + counts + `"Xem tất cả"` link) + 3-Slide Hero Slider (`hero-showroom.jpg`, `hero-vong-tram.jpg`, `hero-nhang-tram.jpg`).
  2. 4-Column Trust Strip (Baltic Blue `#235789` accents).
  3. 7-Category Visual Showcase Grid (`th_get_category_image_url($cat->slug)`).
  4. Featured Products Shelf (6 SKUs with `'Nổi bật'` badge + single polite simulated-price notice).
  5. 3 Category-Grouped Product Shelves (`Chuỗi Hạt Trầm & Gỗ Quý`, `Nhang Trầm Hương Sạch`, `Lư Xông, Cây Cảnh & Tượng Trầm`) skipping any empty group safely.
  6. About Showroom 64 Cộng Hòa (`Dancing Script` eyebrow + `Cormorant Garamond` title + animated counters).
  7. Consultation Form (`consult-card.php` with Odoo `/lead-form-wp` iframe).
- [ ] **Step 2:** Polish `woocommerce/archive-product.php` and `template-parts/consult-card.php` to include subtle `Dancing Script` eyebrow + `Cormorant Garamond` uppercase title and keep all client-side chip filtering & WooCommerce hooks intact.
- [ ] **Step 3:** Run PHP syntax checks on `front-page.php`, `archive-product.php`, and `consult-card.php` inside `th_wp_app`.

---

### Task 5: End-to-End Verification & Visual Audit (Desktop 1280px + Mobile 390px)

**Files:**
- Create (scratch): `.scratch/wp-woo-a48/scripts/verify_v4_ui.py`

- [ ] **Step 1:** Ensure Docker WordPress (`th_wp_app`) is running; if stopped, start with `docker compose -f docker-compose.wp.yml up -d`.
- [ ] **Step 2:** Run `.scratch/wp-woo-a48/scripts/verify_v4_ui.py` using Playwright to:
  - Visit `http://localhost:8080/`, `http://localhost:8080/san-pham/`, and `http://localhost:8080/lien-he/`.
  - Assert HTTP 200, zero console/page errors, zero broken `<img>` elements (`naturalWidth > 0`), zero horizontal overflow (`scrollWidth <= innerWidth`) at both `1280×900` and `390×844`.
  - Assert `Cormorant Garamond` and `Dancing Script` are loaded in `document.fonts`, `.th-catbar` has `#8F1D18` (`rgb(143, 29, 24)`), `iframe.th-lead-iframe` exists, and AJAX add-to-cart buttons exist.
  - Save full-page screenshots (`home_1280.png`, `home_390.png`, `shop_1280.png`) in `.scratch/wp-woo-a48/verify_v4/`.
- [ ] **Step 3:** Visually inspect the captured screenshots via `read_file` to verify typography, spacing, contrast, and image quality; fix any visual polish issues found and re-verify.
