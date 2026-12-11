<?php
/**
 * Header 2 Tầng Heritage E-Commerce (Storefront v4.0.0)
 * - Tầng 1 (#FAFAF7): Logo dấu triện + Tên cửa hàng Cormorant Garamond (#8F1D18) + Tìm kiếm + Hotline (#235789) + Giỏ hàng COD
 * - Tầng 2 (#8F1D18, sticky): Trang chủ + 7 nhóm sản phẩm thật + Liên hệ
 * Giữ nguyên 100% selector `a.th-cart-btn` & `.th-cart-btn__badge` cho WooCommerce AJAX fragments.
 */

if (!defined('ABSPATH')) {
    exit;
}

$home_url    = home_url('/');
$shop_url    = function_exists('wc_get_page_permalink') ? wc_get_page_permalink('shop') : home_url('/san-pham/');
$contact_url = home_url('/lien-he/');
$cart_url    = function_exists('wc_get_cart_url') ? wc_get_cart_url() : home_url('/gio-hang/');
$cart_count  = (function_exists('WC') && WC()->cart) ? (int) WC()->cart->get_cart_contents_count() : 0;
$cats        = th_get_7_categories();

$is_home_active    = is_front_page();
$is_nh_active      = is_page('tu-van-ngu-hanh');
$nh_url            = home_url('/tu-van-ngu-hanh/');
$is_contact_active = is_page('lien-he');
$active_cat_slug   = '';
$queried_obj       = get_queried_object();
if ($queried_obj instanceof WP_Term && $queried_obj->taxonomy === 'product_cat') {
    $active_cat_slug = $queried_obj->slug;
} elseif (!empty($_GET['danh_muc'])) {
    $active_cat_slug = sanitize_title((string) wp_unslash($_GET['danh_muc']));
}
?><!doctype html>
<html <?php language_attributes(); ?>>
<head>
  <meta charset="<?php bloginfo('charset'); ?>">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <link rel="icon" type="image/png" href="<?php echo th_asset_url('images/logo-thanh-hang.png'); ?>">
  <link rel="apple-touch-icon" href="<?php echo th_asset_url('images/logo-thanh-hang.png'); ?>">
  <?php wp_head(); ?>
</head>
<body <?php body_class('th-storefront th-v4'); ?>>
<?php wp_body_open(); ?>

<a class="visually-hidden th-skip-link" href="#main-content">Chuyển đến nội dung chính</a>

<header class="th-header th-header--v4">
  <div class="th-scroll-progress" aria-hidden="true"></div>

  <!-- Tầng 1: Thương hiệu + Tìm kiếm + Hotline + Giỏ hàng -->
  <div class="th-header-top">
    <div class="th-container th-header-top__inner">
      <a class="th-brand" href="<?php echo esc_url($home_url); ?>">
        <img
          class="th-brand__logo"
          src="<?php echo th_asset_url('images/logo-thanh-hang.png'); ?>"
          alt="Logo Trầm Hương Thanh Hằng"
          width="48"
          height="48"
          decoding="async"
        >
        <span class="th-brand__text">
          <span class="th-brand__name">Trầm Hương Thanh Hằng</span>
          <span class="th-brand__sub">64 Cộng Hòa · Tân Bình · TP.HCM</span>
        </span>
      </a>

      <search class="th-header-search" aria-label="Tìm kiếm sản phẩm">
        <form class="th-search-bar" role="search" method="get" action="<?php echo esc_url($home_url); ?>">
          <label class="visually-hidden" for="th-desktop-search">Tìm sản phẩm trầm hương</label>
          <input
            id="th-desktop-search"
            class="th-search-bar__input"
            type="search"
            name="s"
            value="<?php echo esc_attr(get_search_query()); ?>"
            placeholder="Tìm vòng trầm, nhang sạch, lư xông, tượng gỗ..."
          >
          <input type="hidden" name="post_type" value="product">
          <button class="th-search-bar__btn" type="submit" aria-label="Tìm kiếm">
            <img src="<?php echo th_asset_url('icons/search.svg'); ?>" alt="" width="16" height="16">
            <span>Tìm</span>
          </button>
        </form>
      </search>

      <div class="th-header__actions">
        <a class="th-hotline-pill" href="tel:0824656747" aria-label="Gọi hotline 0824 656 747">
          <img src="<?php echo th_asset_url('icons/phone.svg'); ?>" alt="" width="16" height="16">
          <span class="th-hotline-pill__text">
            <span class="th-hotline-pill__label">Tư vấn 24/7</span>
            <strong class="th-hotline-pill__num">0824.656.747</strong>
          </span>
        </a>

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
  </div>

  <!-- Tầng 2: Thanh Danh mục Đỏ Son Mài (#8F1D18) -->
  <nav class="th-catbar" aria-label="Danh mục sản phẩm trầm hương">
    <div class="th-container th-catbar__inner">
      <ul class="th-catbar__list">
        <li>
          <a
            class="th-catbar__link<?php echo $is_home_active ? ' is-active' : ''; ?>"
            href="<?php echo esc_url($home_url); ?>"
            <?php echo $is_home_active ? 'aria-current="page"' : ''; ?>
          >Trang chủ</a>
        </li>
        <?php foreach ($cats as $cat) :
            $cat_url   = add_query_arg('danh_muc', $cat->slug, $shop_url);
            $is_active = ($active_cat_slug === $cat->slug);
            ?>
          <li>
            <a
              class="th-catbar__link<?php echo $is_active ? ' is-active' : ''; ?>"
              href="<?php echo esc_url($cat_url); ?>"
              <?php echo $is_active ? 'aria-current="page"' : ''; ?>
            ><?php echo esc_html($cat->name); ?></a>
          </li>
        <?php endforeach; ?>
        <li>
          <a
            class="th-catbar__link th-catbar__link--highlight<?php echo $is_nh_active ? ' is-active' : ''; ?>"
            href="<?php echo esc_url($nh_url); ?>"
            <?php echo $is_nh_active ? 'aria-current="page"' : ''; ?>
          >Tư vấn Ngũ Hành</a>
        </li>
        <li>
          <a
            class="th-catbar__link<?php echo $is_contact_active ? ' is-active' : ''; ?>"
            href="<?php echo esc_url($contact_url); ?>"
            <?php echo $is_contact_active ? 'aria-current="page"' : ''; ?>
          >Liên hệ</a>
        </li>
      </ul>
    </div>
  </nav>

  <!-- Mobile Search Popover -->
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

  <!-- Mobile Navigation Popover -->
  <nav id="th-mobile-nav" class="th-popover-panel" popover="auto" aria-label="Menu di động">
    <ul class="th-mobile-menu__list">
      <li>
        <a class="th-mobile-menu__link" href="<?php echo esc_url($home_url); ?>" <?php echo $is_home_active ? 'aria-current="page"' : ''; ?>>Trang chủ</a>
      </li>
      <li>
        <a class="th-mobile-menu__link" href="<?php echo esc_url($shop_url); ?>">Tất cả sản phẩm</a>
      </li>
      <?php foreach ($cats as $cat) : ?>
        <li>
          <a class="th-mobile-menu__link th-mobile-menu__link--sub" href="<?php echo esc_url(add_query_arg('danh_muc', $cat->slug, $shop_url)); ?>">
            <span><?php echo esc_html($cat->name); ?></span>
            <span class="th-mobile-menu__count"><?php echo (int) $cat->count; ?></span>
          </a>
        </li>
      <?php endforeach; ?>
      <li>
        <a class="th-mobile-menu__link" href="<?php echo esc_url($nh_url); ?>" <?php echo $is_nh_active ? 'aria-current="page"' : ''; ?>>Tư vấn Ngũ Hành</a>
      </li>
      <li>
        <a class="th-mobile-menu__link" href="<?php echo esc_url($contact_url); ?>" <?php echo $is_contact_active ? 'aria-current="page"' : ''; ?>>Liên hệ · 64 Cộng Hòa</a>
      </li>
      <li>
        <a class="th-mobile-menu__link" href="tel:0824656747">Hotline: 0824.656.747</a>
      </li>
      <li>
        <a class="th-mobile-menu__link" href="<?php echo esc_url($cart_url); ?>">
          <span>Giỏ hàng COD</span>
          <span class="th-cart-btn__badge"><?php echo esc_html((string) $cart_count); ?></span>
        </a>
      </li>
    </ul>
  </nav>
</header>
