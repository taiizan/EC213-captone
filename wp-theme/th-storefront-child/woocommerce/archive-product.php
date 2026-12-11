<?php
/**
 * Trang Danh mục Sản phẩm WooCommerce (Shop & Category Archive)
 * Chuẩn Figma 02_SanPham_Woo_1280 & 02_SanPham_Woo_390
 * Giữ nguyên toàn bộ cơ chế giỏ hàng AJAX & Checkout COD lõi của WooCommerce.
 */

if (!defined('ABSPATH')) {
    exit;
}

get_header();

$home_url    = home_url('/');
$shop_url    = function_exists('wc_get_page_permalink') ? wc_get_page_permalink('shop') : home_url('/san-pham/');
$cats        = th_get_7_categories();
$search_q    = trim(get_search_query());
$queried_obj = get_queried_object();
$active_slug = 'all';
$active_name = 'Sản phẩm';

if ($queried_obj instanceof WP_Term && $queried_obj->taxonomy === 'product_cat') {
    $active_slug = $queried_obj->slug;
    $active_name = $queried_obj->name;
} elseif (!empty($_GET['danh_muc'])) {
    $req_slug = sanitize_title((string) wp_unslash($_GET['danh_muc']));
    foreach ($cats as $c) {
        if ($c->slug === $req_slug) {
            $active_slug = $c->slug;
            $active_name = $c->name;
            break;
        }
    }
}

$query_args = [
    'status'  => 'publish',
    'limit'   => -1,
    'orderby' => 'menu_order',
    'order'   => 'ASC',
];
if ($search_q !== '') {
    $query_args['s'] = $search_q;
}
$all_products = function_exists('wc_get_products') ? wc_get_products($query_args) : [];
$total_all    = count(wc_get_products(['status' => 'publish', 'limit' => -1]));
?>

<main id="main-content" class="th-main">
  <section class="th-section th-section--page" data-th-filter-scope>
    <div class="th-container">
      <div class="th-section-head">
        <nav class="th-breadcrumb" aria-label="Breadcrumbs">
          <ol>
            <li><a href="<?php echo esc_url($home_url); ?>">Trang chủ</a></li>
            <?php if ($active_slug !== 'all') : ?>
              <li><a href="<?php echo esc_url($shop_url); ?>">Sản phẩm</a></li>
              <li><a href="<?php echo esc_url(add_query_arg('danh_muc', $active_slug, $shop_url)); ?>" aria-current="page"><?php echo esc_html($active_name); ?></a></li>
            <?php else : ?>
              <li><a href="<?php echo esc_url($shop_url); ?>" aria-current="page">Sản phẩm</a></li>
            <?php endif; ?>
          </ol>
        </nav>

        <p class="th-script-eyebrow">Trầm Hương Thanh Hằng</p>
        <h1 class="th-section-title">
          <?php
          if ($search_q !== '') {
              echo esc_html('Kết quả tìm kiếm: “' . $search_q . '”');
          } else {
              echo esc_html('Danh Mục Sản Phẩm Trầm Hương');
          }
          ?>
        </h1>
      </div>

      <p class="th-price-notice">
        Giá bán hiển thị là giá giả định mô phỏng phục vụ đồ án CRM.
      </p>

      <?php if (function_exists('woocommerce_output_all_notices')) {
          woocommerce_output_all_notices();
      } ?>

      <div class="th-chips" role="navigation" aria-label="Lọc nhóm sản phẩm trầm hương">
        <a
          class="th-chip<?php echo $active_slug === 'all' ? ' is-active' : ''; ?>"
          href="<?php echo esc_url($shop_url); ?>"
          data-th-chip="all"
          <?php echo $active_slug === 'all' ? 'aria-current="page"' : ''; ?>
        ><?php echo esc_html('Tất cả (' . $total_all . ')'); ?></a>

        <?php foreach ($cats as $cat) :
            $is_cat_active = ($active_slug === $cat->slug);
            $chip_url      = add_query_arg('danh_muc', $cat->slug, $shop_url);
            ?>
          <a
            class="th-chip<?php echo $is_cat_active ? ' is-active' : ''; ?>"
            href="<?php echo esc_url($chip_url); ?>"
            data-th-chip="<?php echo esc_attr($cat->slug); ?>"
            <?php echo $is_cat_active ? 'aria-current="page"' : ''; ?>
          ><?php echo esc_html($cat->name . ' (' . (int) $cat->count . ')'); ?></a>
        <?php endforeach; ?>
      </div>

      <div class="th-woo-layout">
        <div class="th-product-grid">
          <?php
          $visible_initial = 0;
          foreach ($all_products as $product) :
              $p_terms = get_the_terms($product->get_id(), 'product_cat');
              $p_slugs = (!empty($p_terms) && !is_wp_error($p_terms))
                  ? array_map(static fn(WP_Term $t): string => $t->slug, $p_terms)
                  : [];
              $matches_initial = ($active_slug === 'all') || in_array($active_slug, $p_slugs, true);
              if ($matches_initial) {
                  $visible_initial++;
              }
              ob_start();
              th_render_product_card($product);
              $card_html = (string) ob_get_clean();
              if (!$matches_initial) {
                  $card_html = preg_replace('/^<article\b/', '<article hidden', trim($card_html), 1) ?? $card_html;
              }
              echo $card_html; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
          endforeach;
          ?>

          <div class="th-empty-filter" data-th-empty <?php echo $visible_initial > 0 ? 'hidden' : ''; ?>>
            <p>
              <?php if ($search_q !== '') : ?>
                Không tìm thấy sản phẩm khớp từ khóa <strong><?php echo esc_html($search_q); ?></strong>. <a href="<?php echo esc_url($shop_url); ?>"><u>Xem toàn bộ <?php echo (int) $total_all; ?> sản phẩm</u></a>.
              <?php else : ?>
                Hiện chưa có sản phẩm nào trong nhóm này. <a href="<?php echo esc_url($shop_url); ?>"><u>Xem toàn bộ <?php echo (int) $total_all; ?> sản phẩm</u></a>.
              <?php endif; ?>
            </p>
          </div>
        </div>

        <?php echo th_get_mini_cart_panel_html(); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?>
      </div>
    </div>
  </section>
</main>

<?php
get_footer();
