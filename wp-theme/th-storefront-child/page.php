<?php
/**
 * Trang Mặc định (Giỏ hàng /gio-hang/, Thanh toán COD /thanh-toan/, Order Received, v.v.)
 * TUYỆT ĐỐI giữ nguyên the_content() để bảo toàn 100% luồng Giỏ hàng / Checkout COD & Webhook lõi của WooCommerce.
 */

if (!defined('ABSPATH')) {
    exit;
}

get_header();
$home_url = home_url('/');
$shop_url = function_exists('wc_get_page_permalink') ? wc_get_page_permalink('shop') : home_url('/san-pham/');
?>

<main id="main-content" class="th-main th-woo-core-wrap">
  <div class="th-container">
    <?php while (have_posts()) : the_post(); ?>
      <div class="th-section-head">
        <nav class="th-breadcrumb" aria-label="Breadcrumbs">
          <ol>
            <li><a href="<?php echo esc_url($home_url); ?>">Trang chủ</a></li>
            <?php if ((function_exists('is_cart') && is_cart()) || (function_exists('is_checkout') && is_checkout())) : ?>
              <li><a href="<?php echo esc_url($shop_url); ?>">Sản phẩm</a></li>
            <?php endif; ?>
            <li><a href="<?php the_permalink(); ?>" aria-current="page"><?php the_title(); ?></a></li>
          </ol>
        </nav>
        <h1 class="th-section-title"><?php the_title(); ?></h1>
        <?php if ((function_exists('is_cart') && is_cart()) || (function_exists('is_checkout') && is_checkout())) : ?>
          <p class="th-price-notice">Giá bán hiển thị là giá giả định mô phỏng phục vụ đồ án · Thanh toán tiền mặt khi nhận hàng (COD).</p>
        <?php endif; ?>
      </div>

      <div class="th-woo-core-surface">
        <?php the_content(); ?>
      </div>
    <?php endwhile; ?>
  </div>
</main>

<?php
get_footer();
