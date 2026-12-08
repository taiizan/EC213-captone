<?php
/**
 * Header 1 Tầng Duy Nhất (72px Desktop / 64px Mobile, Sticky Glassmorphic)
 * Chuẩn DESIGN.md v3.0.0 & Modern Web Guidance (Semantic <header>, <nav>, <search>, [popover])
 */

if (!defined('ABSPATH')) {
    exit;
}

$home_url    = home_url('/');
$shop_url    = function_exists('wc_get_page_permalink') ? wc_get_page_permalink('shop') : home_url('/san-pham/');
$about_url   = home_url('/#ve-chung-toi');
$contact_url = home_url('/lien-he/');
$cart_url    = function_exists('wc_get_cart_url') ? wc_get_cart_url() : home_url('/gio-hang/');
$cart_count  = (function_exists('WC') && WC()->cart) ? (int) WC()->cart->get_cart_contents_count() : 0;

$is_home_active    = is_front_page();
$is_shop_active    = (function_exists('is_shop') && is_shop())
    || (function_exists('is_product_taxonomy') && is_product_taxonomy())
    || (function_exists('is_product') && is_product());
$is_contact_active = is_page('lien-he');

$nav_items = [
    ['label' => 'Trang chủ',    'url' => $home_url,    'active' => $is_home_active],
    ['label' => 'Sản phẩm',     'url' => $shop_url,    'active' => $is_shop_active],
    ['label' => 'Về chúng tôi', 'url' => $about_url,   'active' => false],
    ['label' => 'Liên hệ',      'url' => $contact_url, 'active' => $is_contact_active],
];
?><!doctype html>
<html <?php language_attributes(); ?>>
<head>
  <meta charset="<?php bloginfo('charset'); ?>">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <?php wp_head(); ?>
</head>
<body <?php body_class('th-storefront'); ?>>
<?php wp_body_open(); ?>

<a class="visually-hidden th-skip-link" href="#main-content">Chuyển đến nội dung chính</a>

<header class="th-header">
  <div class="th-container th-header__inner">
    <a class="th-brand" href="<?php echo esc_url($home_url); ?>">
      <img
        class="th-brand__logo"
        src="<?php echo th_asset_url('images/logo-thanh-hang.png'); ?>"
        alt="Logo Trầm Hương Thanh Hằng"
        width="44"
        height="44"
        decoding="async"
      >
      <span class="th-brand__name">Trầm Hương Thanh Hằng</span>
    </a>

    <nav class="th-nav" aria-label="Điều hướng chính">
      <ul class="th-nav__list">
        <?php foreach ($nav_items as $item) : ?>
          <li>
            <a
              class="th-nav__link<?php echo $item['active'] ? ' is-active' : ''; ?>"
              href="<?php echo esc_url($item['url']); ?>"
              <?php echo $item['active'] ? 'aria-current="page"' : ''; ?>
            ><?php echo esc_html($item['label']); ?></a>
          </li>
        <?php endforeach; ?>
      </ul>
    </nav>

    <div class="th-header__actions">
      <search aria-label="Tìm kiếm sản phẩm">
        <form class="th-search-compact" role="search" method="get" action="<?php echo esc_url($home_url); ?>">
          <img src="<?php echo th_asset_url('icons/search.svg'); ?>" alt="" width="16" height="16">
          <label class="visually-hidden" for="th-desktop-search">Tìm sản phẩm trầm hương</label>
          <input
            id="th-desktop-search"
            class="th-search-input"
            type="search"
            name="s"
            value="<?php echo esc_attr(get_search_query()); ?>"
            placeholder="Tìm sản phẩm..."
          >
          <input type="hidden" name="post_type" value="product">
        </form>
      </search>

      <button
        class="th-icon-btn"
        type="button"
        popovertarget="th-mobile-search"
        popovertargetaction="toggle"
        aria-controls="th-mobile-search"
        aria-label="Tìm kiếm sản phẩm"
      >
        <img src="<?php echo th_asset_url('icons/search-mobile.svg'); ?>" alt="" width="18" height="18">
      </button>

      <?php echo th_get_header_cart_button_html(); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?>

      <button
        class="th-icon-btn"
        type="button"
        popovertarget="th-mobile-nav"
        popovertargetaction="toggle"
        aria-controls="th-mobile-nav"
        aria-label="Mở menu điều hướng"
      >
        <img src="<?php echo th_asset_url('icons/menu.svg'); ?>" alt="" width="18" height="18">
      </button>
    </div>
  </div>

  <div id="th-mobile-search" class="th-popover-panel" popover="auto">
    <search aria-label="Tìm kiếm trên di động">
      <form class="th-mobile-search-form" method="get" action="<?php echo esc_url($home_url); ?>">
        <label class="visually-hidden" for="th-mobile-search-input">Tìm sản phẩm trầm hương</label>
        <input
          id="th-mobile-search-input"
          class="th-search-input"
          type="search"
          name="s"
          value="<?php echo esc_attr(get_search_query()); ?>"
          placeholder="Tìm sản phẩm trầm hương..."
        >
        <input type="hidden" name="post_type" value="product">
        <button class="th-btn th-btn--primary" type="submit">Tìm</button>
      </form>
    </search>
  </div>

  <nav id="th-mobile-nav" class="th-popover-panel" popover="auto" aria-label="Menu di động">
    <ul class="th-mobile-menu__list">
      <?php foreach ($nav_items as $item) : ?>
        <li>
          <a
            class="th-mobile-menu__link"
            href="<?php echo esc_url($item['url']); ?>"
            <?php echo $item['active'] ? 'aria-current="page"' : ''; ?>
          ><?php echo esc_html($item['label']); ?></a>
        </li>
      <?php endforeach; ?>
      <li>
        <a class="th-mobile-menu__link" href="<?php echo esc_url($cart_url); ?>">
          <span>Giỏ hàng COD</span>
          <span class="th-cart-btn__badge"><?php echo esc_html((string) $cart_count); ?></span>
        </a>
      </li>
    </ul>
  </nav>
</header>
