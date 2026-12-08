<?php
/**
 * Trang chủ (Front Page) — Chuẩn Figma 01_TrangChu_1280 & 01_TrangChu_390
 * Bố cục: Hero 2 cột bo 24px -> Sản phẩm nổi bật (7 chip + 6 SKU) -> Về chúng tôi -> Đăng ký tư vấn (<iframe>)
 */

if (!defined('ABSPATH')) {
    exit;
}

get_header();

$shop_url = function_exists('wc_get_page_permalink') ? wc_get_page_permalink('shop') : home_url('/san-pham/');
$cats     = th_get_7_categories();
$products = function_exists('wc_get_products') ? wc_get_products([
    'status'  => 'publish',
    'limit'   => 6,
    'orderby' => 'menu_order',
    'order'   => 'ASC',
]) : [];
$total_count = count($products);
?>

<main id="main-content" class="th-main">
  <!-- 1. Hero Section (Bo góc 24px Desktop / 20px Mobile, LCP Image fetchpriority="high") -->
  <section class="th-hero-wrap" aria-labelledby="th-hero-heading">
    <div class="th-container">
      <div class="th-hero">
        <div class="th-hero__content">
          <p class="th-eyebrow">Showroom 64 Cộng Hòa · TP.HCM</p>
          <h1 id="th-hero-heading" class="th-hero__title">
            Tinh hoa trầm Việt –<br>Giá trị vượt thời gian
          </h1>
          <p class="th-hero__desc">
            Không gian trầm hương tự nhiên tuyển chọn, chế tác tinh tế cho thưởng trầm, thờ cúng và quà biếu.
          </p>
          <div class="th-hero__actions">
            <a class="th-btn th-btn--primary" href="<?php echo esc_url($shop_url); ?>">Khám phá sản phẩm</a>
            <a class="th-btn th-btn--secondary" href="#dang-ky-tu-van">Đăng ký tư vấn</a>
          </div>
        </div>

        <div class="th-hero__media">
          <img
            src="<?php echo th_asset_url('images/hero-showroom.jpg'); ?>"
            alt="Không gian trưng bày trầm hương tự nhiên tại Showroom 64 Cộng Hòa"
            width="768"
            height="576"
            fetchpriority="high"
            decoding="async"
          >
        </div>
      </div>
    </div>
  </section>

  <!-- 2. Sản phẩm nổi bật (1 dòng chú thích giá giả định + 7 chip lọc + 6 SKU WooCommerce) -->
  <section class="th-section th-section--featured" aria-labelledby="th-featured-heading" data-th-filter-scope>
    <div class="th-container">
      <div class="th-section-head">
        <h2 id="th-featured-heading" class="th-section-title">Sản phẩm nổi bật</h2>
        <p class="th-price-notice">Giá bán hiển thị là giá giả định mô phỏng phục vụ đồ án.</p>
      </div>

      <div class="th-chips" role="toolbar" aria-label="Lọc nhanh theo nhóm sản phẩm">
        <button class="th-chip is-active" type="button" data-th-chip="all" aria-pressed="true">
          <?php echo esc_html('Tất cả (' . $total_count . ')'); ?>
        </button>
        <?php foreach ($cats as $cat) : ?>
          <button
            class="th-chip"
            type="button"
            data-th-chip="<?php echo esc_attr($cat->slug); ?>"
            aria-pressed="false"
          ><?php echo esc_html($cat->name); ?></button>
        <?php endforeach; ?>
      </div>

      <div class="th-product-grid">
        <?php foreach ($products as $product) :
            th_render_product_card($product);
        endforeach; ?>

        <div class="th-empty-filter" data-th-empty hidden>
          <p>Nhóm sản phẩm này hiện chưa gắn mã mẫu trong bộ 6 SKU tiêu biểu trên Storefront (đầy đủ 36 SKU được quản lý trực tiếp trên Odoo 18 CRM <code>crm_thanhhang</code>).</p>
        </div>
      </div>
    </div>
  </section>

  <!-- 3. Khối Về chúng tôi (2 cột cân đối + 3 điểm nhấn vàng đồng nhám, tuyệt đối không chèn Tin tức) -->
  <section id="ve-chung-toi" class="th-section" aria-labelledby="th-about-heading">
    <div class="th-container">
      <div class="th-about">
        <div class="th-about__media">
          <img
            src="<?php echo th_asset_url('images/about-showroom.jpg'); ?>"
            alt="Tác phẩm trầm hương trưng bày tại Cơ sở kinh doanh Trầm Hương Thanh Hằng"
            width="576"
            height="420"
            loading="lazy"
            decoding="async"
          >
        </div>

        <div class="th-about__content">
          <p class="th-eyebrow">Về chúng tôi</p>
          <h2 id="th-about-heading" class="th-section-title">Di sản trầm hương thuần khiết giữa lòng Sài Gòn</h2>
          <p class="th-about__desc">
            Trầm Hương Thanh Hằng chuyên phân phối 7 nhóm sản phẩm trầm hương và gỗ quý: nhang trầm sạch, chuỗi hạt trầm, gỗ sưa, gỗ tử đàn, lư xông cùng tượng và cảnh trầm trưng bày.
          </p>
          <ul class="th-about__highlights" role="list">
            <li>
              <img src="<?php echo th_asset_url('icons/dot-gold.svg'); ?>" alt="" width="8" height="8" loading="lazy">
              <span>Nguồn trầm tự nhiên tuyển chọn, hương thơm dịu sâu</span>
            </li>
            <li>
              <img src="<?php echo th_asset_url('icons/dot-gold.svg'); ?>" alt="" width="8" height="8" loading="lazy">
              <span>Đầy đủ 7 nhóm sản phẩm từ thưởng trầm đến quà biếu</span>
            </li>
            <li>
              <img src="<?php echo th_asset_url('icons/dot-gold.svg'); ?>" alt="" width="8" height="8" loading="lazy">
              <span>Showroom 64 Cộng Hòa mở cửa cả tuần (9h - 18h T2–T6, 9h - 17h T7–CN)</span>
            </li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <!-- 4. Khối Đăng Ký Tư Vấn Theo Yêu Cầu (Nền #F2EDE4, Card trắng 860px, khung chờ <iframe> /lead-form-wp) -->
  <section id="dang-ky-tu-van" class="th-section th-section--subtle" aria-label="Đăng ký tư vấn theo yêu cầu">
    <div class="th-container">
      <?php
      get_template_part('template-parts/consult-card', null, [
          'full_width' => false,
          'subtitle'   => 'Biểu mẫu nhúng liền mạch từ Odoo 18 CRM (/lead-form-wp) · Phản hồi trong ngày làm việc',
      ]);
      ?>
    </div>
  </section>
</main>

<?php
get_footer();
