<?php
/**
 * Trầm Hương Thanh Hằng Storefront v3.0 — Child Theme Functions
 * Parent Theme: Storefront (WooCommerce Official)
 * Scope: UI presentation only — preserves 100% core WooCommerce Cart, COD Checkout & Webhooks.
 */

if (!defined('ABSPATH')) {
    exit;
}

define('TH_CHILD_VERSION', '3.0.0');

/**
 * 1. Theme Setup & Clean Storefront Defaults
 */
add_action('after_setup_theme', function (): void {
    add_theme_support('woocommerce');
    add_theme_support('title-tag');
    add_theme_support('post-thumbnails');
    add_theme_support('html5', ['search-form', 'gallery', 'caption', 'style', 'script']);

    // Hide the default Storefront blue bottom demo notice bar (simulation price notice is rendered inline per DESIGN.md v3.0.0)
    if (get_option('woocommerce_demo_store') === 'yes') {
        update_option('woocommerce_demo_store', 'no');
    }
}, 20);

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
        'https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700&display=swap',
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
 * 5. Render Semantic Product Card (<article class="th-card">)
 *    Uses genuine WooCommerce AJAX Add-to-Cart attributes so core cart/checkout flow works natively.
 */
function th_render_product_card(WC_Product $product): void {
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

    $img_id  = $product->get_image_id();
    $img_src = $img_id ? wp_get_attachment_image_url($img_id, 'woocommerce_thumbnail') : wc_placeholder_img_src('woocommerce_thumbnail');
    $img_alt = $img_id ? (string) get_post_meta($img_id, '_wp_attachment_image_alt', true) : '';
    if ($img_alt === '') {
        $img_alt = $title;
    }

    $add_url = $product->add_to_cart_url();
    ?>
    <article class="th-card product type-product" data-th-cats="<?php echo esc_attr(implode(',', $cat_slugs)); ?>">
      <a class="th-card__media" href="<?php echo esc_url($permalink); ?>" tabindex="-1" aria-hidden="true">
        <img
          src="<?php echo esc_url($img_src); ?>"
          alt="<?php echo esc_attr($img_alt); ?>"
          width="384"
          height="384"
          loading="lazy"
          decoding="async"
        >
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
  <link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    *, *::before, *::after { box-sizing: border-box; }
    html, body {
      margin: 0;
      padding: 0;
      background: #FFFFFF;
      color: #1F1916;
      font-family: 'Manrope', system-ui, -apple-system, sans-serif;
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
      border-color: #2C211D;
      box-shadow: 0 0 0 3px rgba(44, 33, 29, 0.14);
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
      background: #2C211D;
      color: #FFFFFF;
      font-family: inherit;
      font-size: 15px;
      font-weight: 600;
      cursor: pointer;
      transition: background-color 160ms ease;
    }
    .th-submit:hover { background: #42322C; }
    .th-submit:focus-visible {
      outline: 2px solid #2C211D;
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
      <p class="th-meta">UTM_source=Website_WP · &lt;iframe&gt; /lead-form-wp</p>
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
