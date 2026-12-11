<?php
/**
 * Trầm Hương Thanh Hằng Storefront v3.0 — Child Theme Functions
 * Parent Theme: Storefront (WooCommerce Official)
 * Scope: UI presentation only — preserves 100% core WooCommerce Cart, COD Checkout & Webhooks.
 */

if (!defined('ABSPATH')) {
    exit;
}

define('TH_CHILD_VERSION', '4.2.0');

/**
 * 1. Theme Setup & Clean Storefront Defaults
 */
add_action('after_setup_theme', function (): void {
    add_theme_support('woocommerce');
    add_theme_support('title-tag');
    add_theme_support('post-thumbnails');
    add_theme_support('html5', ['search-form', 'gallery', 'caption', 'style', 'script']);

    // Hide the default Storefront blue bottom demo notice bar
    if (get_option('woocommerce_demo_store') === 'yes') {
        update_option('woocommerce_demo_store', 'no');
    }
}, 20);

// Replace default WordPress site icon / favicon with Trầm Hương Thanh Hằng logo
add_filter('get_site_icon_url', function (): string {
    return th_asset_url('images/logo-thanh-hang.png');
}, 99);

/**
 * Deliver WooCommerce webhooks synchronously on checkout shutdown so local Docker
 * does not stall waiting for WP-Cron / Action Scheduler intervals (A4.8).
 */
add_filter('woocommerce_webhook_deliver_async', '__return_false');

/**
 * Remove Storefront sidebar & redundant chrome on Single Product / Cart / Checkout
 */
add_action('get_header', function (): void {
    remove_action('storefront_sidebar', 'storefront_get_sidebar', 10);
    remove_action('storefront_after_footer', 'storefront_sticky_single_add_to_cart', 999);
});

add_filter('body_class', function (array $classes): array {
    $classes[] = 'th-storefront';
    $classes[] = 'storefront-full-width-content';
    return array_unique($classes);
}, 20);

/**
 * 2. Resource Hints & Styles/Scripts Enqueue
 */
add_filter('wp_resource_hints', function (array $urls, string $relation_type): array {
    if ($relation_type === 'preconnect') {
        $urls[] = 'https://fonts.googleapis.com';
        $urls[] = [
            'href'        => 'https://fonts.gstatic.com',
            'crossorigin' => 'anonymous',
        ];
    }
    return $urls;
}, 10, 2);

add_action('wp_enqueue_scripts', function (): void {
    wp_enqueue_style(
        'th-google-fonts',
        'https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,500;0,600;0,700;1,400;1,500;1,600&display=swap',
        [],
        null
    );

    wp_enqueue_style(
        'th-storefront-v3',
        get_stylesheet_directory_uri() . '/assets/css/th-storefront.css',
        ['storefront-style', 'th-google-fonts'],
        (string) filemtime(get_stylesheet_directory() . '/assets/css/th-storefront.css')
    );

    wp_enqueue_script(
        'th-storefront-v3-js',
        get_stylesheet_directory_uri() . '/assets/js/th-storefront.js',
        [],
        (string) filemtime(get_stylesheet_directory() . '/assets/js/th-storefront.js'),
        ['strategy' => 'defer', 'in_footer' => true]
    );

    // Conditionally load Popover API polyfill only on legacy browsers lacking native HTMLElement.prototype.popover
    wp_add_inline_script(
        'th-storefront-v3-js',
        'if(typeof HTMLElement!=="undefined"&&!Object.hasOwn(HTMLElement.prototype,"popover")){import("https://unpkg.com/@oddbird/popover-polyfill@latest/dist/popover.min.js").catch(()=>{});}',
        'before'
    );

    if (is_page('tu-van-ngu-hanh')) {
        $nh_css = get_stylesheet_directory() . '/assets/css/th-ngu-hanh.css';
        $nh_js  = get_stylesheet_directory() . '/assets/js/th-ngu-hanh.js';
        if (file_exists($nh_css)) {
            wp_enqueue_style(
                'th-ngu-hanh',
                get_stylesheet_directory_uri() . '/assets/css/th-ngu-hanh.css',
                ['th-storefront-v3'],
                (string) filemtime($nh_css)
            );
        }
        wp_enqueue_script(
            'gsap-core',
            'https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js',
            [],
            '3.12.5',
            ['strategy' => 'defer', 'in_footer' => true]
        );
        if (file_exists($nh_js)) {
            wp_enqueue_script(
                'th-ngu-hanh-js',
                get_stylesheet_directory_uri() . '/assets/js/th-ngu-hanh.js',
                ['gsap-core'],
                (string) filemtime($nh_js),
                ['strategy' => 'defer', 'in_footer' => true]
            );
            wp_add_inline_script(
                'th-ngu-hanh-js',
                'Object.assign(window.thNguHanhData = window.thNguHanhData || {}, ' . wp_json_encode([
                    'ajaxUrl'        => admin_url('admin-ajax.php'),
                    'nonce'          => wp_create_nonce('th_nguhanh_lead_nonce'),
                    'wcAddToCartUrl' => home_url('/?wc-ajax=add_to_cart'),
                ]) . ');',
                'before'
            );
        }
    }
}, 30);

/**
 * 3. Helper: Asset URL in Child Theme
 */
function th_asset_url(string $relative_path): string {
    return esc_url(get_stylesheet_directory_uri() . '/assets/' . ltrim($relative_path, '/'));
}

/**
 * 4. Helper: Return Ordered 7 Commercial Categories
 *
 * @return WP_Term[]
 */
function th_get_7_categories(): array {
    $ordered_slugs = [
        'nhang-tram',
        'chuoi-hat-tram',
        'cay-canh-tram',
        'lu-xong-tram',
        'tram-hut-thuoc',
        'tuong-phat-tram',
        'tu-dan-go-sua',
    ];
    $terms = get_terms([
        'taxonomy'   => 'product_cat',
        'hide_empty' => false,
    ]);
    if (is_wp_error($terms) || empty($terms)) {
        return [];
    }
    $by_slug = [];
    foreach ($terms as $term) {
        if ($term->slug !== 'uncategorized' && $term->slug !== 'chua-phan-loai') {
            $by_slug[$term->slug] = $term;
        }
    }
    $result = [];
    foreach ($ordered_slugs as $slug) {
        if (isset($by_slug[$slug])) {
            $result[] = $by_slug[$slug];
            unset($by_slug[$slug]);
        }
    }
    foreach ($by_slug as $remaining) {
        $result[] = $remaining;
    }
    return $result;
}

/**
 * 4b. Helper: Category Thumbnail URL from Optimized Project Assets (v4.0)
 */
function th_get_category_image_url(string $slug): string {
    $map = [
        'chuoi-hat-tram'  => 'images/categories/cat-chuoi-hat-tram.jpg',
        'nhang-tram'      => 'images/categories/cat-nhang-tram.jpg',
        'lu-xong-tram'    => 'images/categories/cat-lu-xong-tram.jpg',
        'tu-dan-go-sua'   => 'images/categories/cat-tu-dan-go-sua.jpg',
        'cay-canh-tram'   => 'images/categories/cat-cay-canh-tram.jpg',
        'tuong-phat-tram' => 'images/categories/cat-tuong-phat-tram.jpg',
        'tram-hut-thuoc'  => 'images/categories/cat-tram-hut-thuoc.jpg',
    ];
    $rel = $map[$slug] ?? 'images/about-showroom.jpg';
    return th_asset_url($rel);
}

/**
 * 4b2. Helper: Clean 1.5px Vector Icons for Trust Strip (Stitch Taste-Design)
 */
function th_get_trust_icon_svg(string $key): string {
    $icons = [
        'natural'  => '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/></svg>',
        'cod'      => '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z"/><path d="m9 12 2 2 4-4"/></svg>',
        'showroom' => '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>',
        'consult'  => '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92Z"/></svg>',
    ];
    return $icons[$key] ?? $icons['natural'];
}

/**
 * 4c. Helper: Fetch Published WooCommerce Products by Category Slugs (v4.0 Shelves)
 *
 * @param string[] $slugs
 * @return WC_Product[]
 */
function th_get_products_by_cats(array $slugs, int $limit = 4): array {
    if (!function_exists('wc_get_products') || empty($slugs)) {
        return [];
    }
    return wc_get_products([
        'status'   => 'publish',
        'limit'    => $limit,
        'category' => $slugs,
        'orderby'  => 'menu_order',
        'order'    => 'ASC',
    ]);
}

/**
 * 5. Render Semantic Product Card (<article class="th-card">)
 *    Uses genuine WooCommerce AJAX Add-to-Cart attributes so core cart/checkout flow works natively.
 */
function th_render_product_card(WC_Product $product, string $badge_label = ''): void {
    $prod_id   = $product->get_id();
    $sku       = $product->get_sku();
    $title     = $product->get_name();
    $permalink = get_permalink($prod_id);
    $price_raw = (float) $product->get_price();
    $price_fmt = number_format($price_raw, 0, ',', '.') . ' ₫';

    $terms     = get_the_terms($prod_id, 'product_cat');
    $cat_name  = 'Trầm hương';
    $cat_slugs = [];
    if (!empty($terms) && !is_wp_error($terms)) {
        $cat_name  = $terms[0]->name;
        $cat_slugs = array_map(static fn(WP_Term $t): string => $t->slug, $terms);
    }

    $img_id     = $product->get_image_id();
    $img_src    = $img_id ? wp_get_attachment_image_url($img_id, 'large') : wc_placeholder_img_src('woocommerce_single');
    if (!$img_src && $img_id) {
        $img_src = wp_get_attachment_image_url($img_id, 'full');
    }
    $img_srcset = $img_id ? (string) wp_get_attachment_image_srcset($img_id, 'large') : '';
    $img_alt    = $img_id ? (string) get_post_meta($img_id, '_wp_attachment_image_alt', true) : '';
    if ($img_alt === '') {
        $img_alt = $title;
    }

    $add_url = $product->add_to_cart_url();
    ?>
    <article class="th-card product type-product" data-th-cats="<?php echo esc_attr(implode(',', $cat_slugs)); ?>">
      <a class="th-card__media" href="<?php echo esc_url($permalink); ?>" tabindex="-1" aria-hidden="true">
        <img
          src="<?php echo esc_url($img_src); ?>"
          <?php if ($img_srcset !== '') : ?>
            srcset="<?php echo esc_attr($img_srcset); ?>"
            sizes="(max-width: 560px) 50vw, (max-width: 960px) 33vw, 400px"
          <?php endif; ?>
          alt="<?php echo esc_attr($img_alt); ?>"
          width="600"
          height="600"
          loading="lazy"
          decoding="async"
        >
        <?php if ($badge_label !== '') : ?>
          <span class="th-card__badge"><?php echo esc_html($badge_label); ?></span>
        <?php endif; ?>
        <?php if ($sku !== '') : ?>
          <span class="th-sku-badge"><?php echo esc_html($sku); ?></span>
        <?php endif; ?>
      </a>

      <div class="th-card__body">
        <p class="th-card__cat"><?php echo esc_html($cat_name); ?></p>
        <h3 class="th-card__title">
          <a href="<?php echo esc_url($permalink); ?>"><?php echo esc_html($title); ?></a>
        </h3>
        <p class="th-card__price"><?php echo esc_html($price_fmt); ?></p>
        <div class="th-card__actions">
          <a
            href="<?php echo esc_url($add_url); ?>"
            data-quantity="1"
            class="button product_type_simple add_to_cart_button ajax_add_to_cart th-card__add-btn"
            data-product_id="<?php echo esc_attr((string) $prod_id); ?>"
            data-product_sku="<?php echo esc_attr($sku); ?>"
            aria-label="<?php echo esc_attr('Thêm vào giỏ: ' . $title); ?>"
            rel="nofollow"
          >Thêm vào giỏ</a>
        </div>
      </div>
    </article>
    <?php
}

/**
 * 6. Render Live Sticky Mini-Cart Summary Card (GioHangMini_300 / GioHangMini_Mobile)
 */
function th_get_mini_cart_panel_html(): string {
    $cart       = (function_exists('WC') && WC()->cart) ? WC()->cart : null;
    $item_count = $cart ? (int) $cart->get_cart_contents_count() : 0;
    $subtotal   = $cart ? (float) $cart->get_subtotal() : 0.0;
    $sub_fmt    = number_format($subtotal, 0, ',', '.') . ' ₫';
    $cta_url    = $item_count > 0 ? wc_get_checkout_url() : wc_get_page_permalink('shop');
    $cta_label  = $item_count > 0 ? 'Đặt hàng COD' : 'Chọn sản phẩm';

    ob_start();
    ?>
    <aside id="th-mini-cart-panel" class="th-mini-cart" aria-label="Giỏ hàng tạm tính">
      <div class="th-mini-cart__head">
        <h2 class="th-mini-cart__title">Giỏ hàng tạm tính</h2>
        <span class="th-mini-cart__count"><?php echo esc_html($item_count . ' món'); ?></span>
      </div>

      <hr class="th-mini-cart__divider">

      <?php if ($cart && $item_count > 0) : ?>
        <ul class="th-mini-cart__items" role="list">
          <?php foreach ($cart->get_cart() as $cart_item) :
              /** @var WC_Product $item_prod */
              $item_prod  = $cart_item['data'];
              if (!$item_prod) {
                  continue;
              }
              $item_sku   = $item_prod->get_sku();
              $item_qty   = (int) $cart_item['quantity'];
              $unit_price = number_format((float) $item_prod->get_price(), 0, ',', '.') . ' ₫';
              ?>
            <li class="th-mini-cart__item">
              <?php if ($item_sku !== '') : ?>
                <span class="th-mini-cart__sku"><?php echo esc_html($item_sku); ?></span>
              <?php endif; ?>
              <span class="th-mini-cart__name"><?php echo esc_html($item_prod->get_name()); ?></span>
              <span class="th-mini-cart__qty"><?php echo esc_html($item_qty . ' × ' . $unit_price); ?></span>
            </li>
          <?php endforeach; ?>
        </ul>
      <?php else : ?>
        <p class="th-mini-cart__empty">Chưa có sản phẩm trong giỏ. Bấm <strong>Thêm vào giỏ</strong> để đặt mua COD.</p>
      <?php endif; ?>

      <hr class="th-mini-cart__divider">

      <div class="th-mini-cart__subtotal">
        <span class="th-mini-cart__subtotal-label">Tạm tính:</span>
        <span class="th-mini-cart__subtotal-val"><?php echo esc_html($sub_fmt); ?></span>
      </div>

      <div class="th-cod-badge">
        <img src="<?php echo th_asset_url('icons/check-cod.svg'); ?>" alt="" width="14" height="14">
        <span>Thanh toán khi nhận hàng (COD)</span>
      </div>

      <a class="th-btn th-btn--primary th-btn--full" href="<?php echo esc_url($cta_url); ?>">
        <?php echo esc_html($cta_label); ?>
      </a>
    </aside>
    <?php
    return (string) ob_get_clean();
}

/**
 * 7. WooCommerce AJAX Add-to-Cart Fragments (Updates Header Cart Button/ARIA & Sticky Mini-Cart Live)
 */
function th_get_header_cart_button_html(): string {
    $cart_url = function_exists('wc_get_cart_url') ? wc_get_cart_url() : home_url('/gio-hang/');
    $count    = (function_exists('WC') && WC()->cart) ? (int) WC()->cart->get_cart_contents_count() : 0;
    ob_start();
    ?>
    <a class="th-cart-btn" href="<?php echo esc_url($cart_url); ?>" aria-label="<?php echo esc_attr('Giỏ hàng (' . $count . ' sản phẩm)'); ?>">
      <img src="<?php echo th_asset_url('icons/cart.svg'); ?>" alt="" width="16" height="16">
      <span class="th-cart-btn__label">Giỏ hàng</span>
      <span class="th-cart-btn__badge th-cart-count-fragment"><?php echo esc_html((string) $count); ?></span>
    </a>
    <?php
    return trim((string) ob_get_clean());
}

add_filter('woocommerce_add_to_cart_fragments', function (array $fragments): array {
    $fragments['a.th-cart-btn']       = th_get_header_cart_button_html();
    $fragments['#th-mini-cart-panel'] = th_get_mini_cart_panel_html();
    return $fragments;
});

/**
 * 8. Same-Origin HTTP Preview Route for Consultation <iframe> Slot (Issue 02)
 *    Avoids `about:srcdoc` blanking in strict/Electron webviews while mirroring `/lead-form-wp` Light Minimal v3.0 UI.
 *    Automatically superseded in Issue 03 when `th_odoo_lead_form_url` option is set.
 */
add_action('template_redirect', function (): void {
    if (empty($_GET['th_lead_form_preview'])) {
        return;
    }
    status_header(200);
    header('Content-Type: text/html; charset=UTF-8');
    header('X-Frame-Options: SAMEORIGIN');
    $chevron_url = th_asset_url('icons/chevron-down.svg');
    $cats        = th_get_7_categories();
    ?>
<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Biểu mẫu Đăng ký tư vấn — Trầm Hương Thanh Hằng</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Lora:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    *, *::before, *::after { box-sizing: border-box; }
    html, body {
      margin: 0;
      padding: 0;
      background: #FFFFFF;
      color: #1F1715;
      font-family: 'Lora', Georgia, serif;
      font-size: 16px;
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }
    .th-embed-form { display: grid; gap: 16px; padding: 2px; }
    .th-row-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
    .th-field { display: flex; flex-direction: column; gap: 6px; }
    .th-label { font-size: 14px; font-weight: 600; color: #1F1916; }
    .th-req { color: #8F1D18; }
    .th-input {
      width: 100%;
      height: 48px;
      padding: 0 14px;
      background: #FAFAF7;
      color: #1F1916;
      border: 1px solid #8C827A;
      border-radius: 8px;
      font-family: inherit;
      font-size: 16px;
      transition: border-color 160ms ease, box-shadow 160ms ease;
    }
    .th-input::placeholder { color: #635750; opacity: 0.9; }
    .th-input:focus-visible {
      outline: none;
      border-color: #8F1D18;
      box-shadow: 0 0 0 3px rgba(143, 29, 24, 0.16);
    }
    select.th-input {
      appearance: none;
      background-image: url("<?php echo esc_url($chevron_url); ?>");
      background-repeat: no-repeat;
      background-position: right 14px center;
      background-size: 18px 18px;
      padding-right: 40px;
    }
    textarea.th-input {
      height: auto;
      min-height: 108px;
      padding: 12px 14px;
      resize: vertical;
    }
    .th-actions {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      padding-top: 4px;
    }
    .th-submit {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 44px;
      padding: 10px 22px;
      border: 0;
      border-radius: 8px;
      background: #8F1D18;
      color: #FFFFFF;
      font-family: inherit;
      font-size: 15px;
      font-weight: 600;
      cursor: pointer;
      transition: background-color 160ms ease;
    }
    .th-submit:hover { background: #721511; }
    .th-submit:focus-visible {
      outline: 2px solid #8F1D18;
      outline-offset: 2px;
    }
    .th-meta {
      margin: 0;
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 12px;
      color: #635750;
    }
    .th-preview-toast {
      display: none;
      padding: 10px 14px;
      border-radius: 8px;
      background: rgba(46, 125, 82, 0.08);
      border: 1px solid rgba(46, 125, 82, 0.28);
      color: #2E7D52;
      font-size: 14px;
      font-weight: 500;
    }
    @media (max-width: 560px) {
      .th-row-2 { grid-template-columns: 1fr; gap: 14px; }
      .th-submit { width: 100%; }
      .th-meta { display: none; }
    }
  </style>
</head>
<body>
  <form class="th-embed-form" id="th-preview-form">
    <div id="th-toast" class="th-preview-toast" role="status">
      Khung chờ &lt;iframe&gt; hoạt động tốt — Issue 03 sẽ gắn endpoint trực tiếp <code>/lead-form-wp</code> từ Odoo 18 CRM.
    </div>
    <div class="th-row-2">
      <div class="th-field">
        <label class="th-label" for="f_name">Họ và tên <span class="th-req">*</span></label>
        <input class="th-input" id="f_name" name="contact_name" type="text" autocomplete="name" required placeholder="Nguyễn Văn A">
      </div>
      <div class="th-field">
        <label class="th-label" for="f_phone">Số điện thoại <span class="th-req">*</span></label>
        <input class="th-input" id="f_phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" required placeholder="09xx xxx xxx">
      </div>
    </div>
    <div class="th-row-2">
      <div class="th-field">
        <label class="th-label" for="f_email">Email <span class="th-req">*</span></label>
        <input class="th-input" id="f_email" name="email_from" type="email" inputmode="email" autocomplete="email" required placeholder="email@example.com">
      </div>
      <div class="th-field">
        <label class="th-label" for="f_group">Nhóm sản phẩm quan tâm</label>
        <select class="th-input" id="f_group" name="product_group">
          <option value="">Chọn nhóm sản phẩm trầm hương</option>
          <?php foreach ($cats as $cat) : ?>
            <option value="<?php echo esc_attr($cat->name); ?>"><?php echo esc_html($cat->name); ?></option>
          <?php endforeach; ?>
        </select>
      </div>
    </div>
    <div class="th-field">
      <label class="th-label" for="f_note">Nội dung yêu cầu tư vấn</label>
      <textarea class="th-input" id="f_note" name="description" placeholder="Chia sẻ nhu cầu (đeo phong thủy, thờ cúng, quà biếu, ngân sách dự kiến)..."></textarea>
    </div>
    <div class="th-actions">
      <button class="th-submit" type="submit">Đăng ký tư vấn</button>
      <p class="th-meta">UTM_source=Website WordPress · &lt;iframe&gt; /lead-form-wp</p>
    </div>
  </form>
  <script>
    const notifyHeight = () => {
      const h = document.documentElement.scrollHeight;
      window.parent.postMessage({ type: 'th-lead-form-height', height: h }, '*');
    };
    window.addEventListener('load', notifyHeight);
    window.addEventListener('resize', notifyHeight);
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(notifyHeight);
    }
    document.getElementById('th-preview-form').addEventListener('submit', (e) => {
      e.preventDefault();
      document.getElementById('th-toast').style.display = 'block';
      notifyHeight();
    });
  </script>
</body>
</html>
    <?php
    exit;
});


/**
 * 9. Hiển thị thẻ VietQR MB Bank (LA VI NHAN TAI - 0824656747) tại Checkout BACS & Trang Xác nhận đơn hàng
 */
function th_get_vietqr_card_html(?WC_Order $order = null): string {
    $qr_url    = th_asset_url('images/vietqr-mbbank.jpg');
    $note_text = $order
        ? 'TH' . $order->get_order_number() . ' ' . preg_replace('/\D+/', '', (string) $order->get_billing_phone())
        : 'Tram Huong Thanh Hang + So dien thoai';
    $amount_html = $order
        ? number_format((float) $order->get_total(), 0, ',', '.') . ' ₫'
        : '';

    ob_start();
    ?>
    <div class="th-vietqr-box">
      <div class="th-vietqr-box__img-wrap">
        <img
          src="<?php echo esc_url($qr_url); ?>"
          alt="Mã VietQR MB Bank - LA VI NHAN TAI - 0824656747"
          width="220"
          height="278"
          loading="lazy"
          decoding="async"
        >
      </div>
      <div class="th-vietqr-box__info">
        <p class="th-vietqr-box__eyebrow">Chuyển khoản nhanh 24/7 · VietQR</p>
        <h4 class="th-vietqr-box__bank">Ngân hàng TMCP Quân đội (MB Bank)</h4>
        <dl class="th-vietqr-box__meta">
          <div>
            <dt>Chủ tài khoản</dt>
            <dd><strong>LA VI NHAN TAI</strong></dd>
          </div>
          <div>
            <dt>Số tài khoản</dt>
            <dd><strong class="th-vietqr-box__acct">0824656747</strong></dd>
          </div>
          <?php if ($amount_html !== '') : ?>
            <div>
              <dt>Số tiền cần chuyển</dt>
              <dd><strong class="th-vietqr-box__amount"><?php echo esc_html($amount_html); ?></strong></dd>
            </div>
          <?php endif; ?>
          <div>
            <dt>Nội dung chuyển khoản</dt>
            <dd><code><?php echo esc_html(trim($note_text)); ?></code></dd>
          </div>
        </dl>
      </div>
    </div>
    <?php
    return trim((string) ob_get_clean());
}

add_filter('woocommerce_gateway_description', function (string $description, string $gateway_id): string {
    if ($gateway_id !== 'bacs') {
        return $description;
    }
    return '<p class="th-bacs-intro">' . wp_kses_post($description) . '</p>' . th_get_vietqr_card_html(null);
}, 20, 2);

add_action('woocommerce_thankyou_bacs', function (int $order_id): void {
    $order = wc_get_order($order_id);
    if (!$order instanceof WC_Order) {
        return;
    }
    echo '<section class="th-thankyou-vietqr" aria-label="Thông tin chuyển khoản VietQR">';
    echo th_get_vietqr_card_html($order); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
    echo '</section>';
}, 15);

/**
 * Proxy server-side đẩy yêu cầu tư vấn Ngũ Hành về Odoo CRM webhook (ẩn URL webhook khỏi trình duyệt).
 */
function th_handle_ngu_hanh_lead_ajax(): void {
    if (!check_ajax_referer('th_nguhanh_lead_nonce', 'nonce', false)) {
        wp_send_json_error(['message' => 'Phiên làm việc đã hết hạn, vui lòng tải lại trang.'], 403);
    }

    $name    = isset($_POST['name']) ? sanitize_text_field(wp_unslash($_POST['name'])) : '';
    $phone   = isset($_POST['phone']) ? sanitize_text_field(wp_unslash($_POST['phone'])) : '';
    $email   = isset($_POST['email']) ? sanitize_email(wp_unslash($_POST['email'])) : '';
    $element = isset($_POST['element']) ? sanitize_text_field(wp_unslash($_POST['element'])) : 'Mệnh Mộc';
    $birth   = isset($_POST['birth_info']) ? sanitize_text_field(wp_unslash($_POST['birth_info'])) : '';
    $skus    = isset($_POST['recommended_skus']) ? sanitize_text_field(wp_unslash($_POST['recommended_skus'])) : '';
    $note    = isset($_POST['note']) ? sanitize_textarea_field(wp_unslash($_POST['note'])) : '';

    if ($name === '' || $phone === '') {
        wp_send_json_error(['message' => 'Vui lòng nhập đầy đủ Họ tên và Số điện thoại để chuyên viên liên hệ.'], 400);
    }

    $webhook_url = (string) get_option('th_odoo_wp_webhook_url', '');
    if ($webhook_url === '') {
        wp_send_json_error(['message' => 'Kênh tiếp nhận tự động đang bảo trì. Quý khách vui lòng gọi 0824.656.747.'], 503);
    }

    $desc_lines = array_filter([
        'Nguồn: Trang Tư vấn Ngũ Hành (/tu-van-ngu-hanh/)',
        'Bản mệnh chọn: ' . $element,
        $birth !== '' ? 'Thông tin năm sinh: ' . $birth : '',
        $skus !== '' ? 'Top 3 sản phẩm đề xuất: ' . $skus : '',
        $note !== '' ? 'Ghi chú khách hàng: ' . $note : '',
    ]);

    $payload = [
        'name'          => '[Ngũ Hành - ' . $element . '] ' . $name,
        'contact_name'  => $name,
        'phone'         => $phone,
        'email'         => $email !== '' ? $email : 'khach.nguhanh@example.com',
        'product_group' => 'Tư vấn Ngũ Hành - ' . $element,
        'description'   => implode("\n", $desc_lines),
    ];

    $resp = wp_remote_post($webhook_url, [
        'timeout' => 12,
        'headers' => ['Content-Type' => 'application/json'],
        'body'    => wp_json_encode($payload),
    ]);

    if (is_wp_error($resp)) {
        wp_send_json_error(['message' => 'Không kết nối được hệ thống CRM lúc này. Vui lòng thử lại sau.'], 502);
    }

    $code = (int) wp_remote_retrieve_response_code($resp);
    if ($code < 200 || $code >= 300) {
        wp_send_json_error(['message' => 'Hệ thống CRM phản hồi mã ' . $code . '. Vui lòng thử lại hoặc gọi hotline.'], 502);
    }

    wp_send_json_success([
        'message' => 'Đã ghi nhận yêu cầu tư vấn ' . $element . ' về CRM Trầm Hương Thanh Hằng. Chuyên viên sẽ liên hệ trong ngày.',
    ]);
}
add_action('wp_ajax_th_nguhanh_lead', 'th_handle_ngu_hanh_lead_ajax');
add_action('wp_ajax_nopriv_th_nguhanh_lead', 'th_handle_ngu_hanh_lead_ajax');
