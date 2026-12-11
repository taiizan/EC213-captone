<?php
/**
 * Trang chủ (Front Page) — Trầm Hương Thanh Hằng v4.0 (Vietnamese Heritage E-Commerce)
 * Cảm hứng bố cục: tramhuongkyanh.com | Typography: tramhuongthinhvuong.vn
 * 7 Khối:
 *  1. Hero Showcase (Sidebar 7 Danh mục + Slider 3 Slide dùng ảnh đồ án)
 *  2. Dải Cam Kết 4 Cột (Baltic Blue #235789)
 *  3. Lưới 7 Danh Mục Có Ảnh Thật (Hinh_Anh_SanPham_Goc & Hinh_Anh_SanPham_ToiUu)
 *  4. Kệ Sản Phẩm Nổi Bật (6 SKU chủ lực + badge Nổi bật)
 *  5. 3 Kệ Sản Phẩm Chia Theo Nhóm Hàng (Chuỗi Hạt & Gỗ Quý · Nhang Sạch · Lư Xông, Cây Cảnh & Tượng)
 *  6. Về Chúng Tôi (Cửa hàng 64 Cộng Hòa + Counters)
 *  7. Đăng Ký Tư Vấn (<iframe> Odoo 18 /lead-form-wp)
 */

if (!defined('ABSPATH')) {
    exit;
}

get_header();

$shop_url = function_exists('wc_get_page_permalink') ? wc_get_page_permalink('shop') : home_url('/san-pham/');
$cats     = th_get_7_categories();

$featured_products = function_exists('wc_get_products') ? wc_get_products([
    'status'  => 'publish',
    'limit'   => 6,
    'orderby' => 'menu_order',
    'order'   => 'ASC',
]) : [];

$total_count = function_exists('wc_get_products') ? count(wc_get_products([
    'status' => 'publish',
    'limit'  => -1,
    'return' => 'ids',
])) : count($featured_products);

$hero_slides = [
    [
        'eyebrow'  => 'Tinh hoa trầm Việt',
        'title'    => 'Trầm Hương Tự Nhiên<br>Hương Ấm Từng Không Gian',
        'desc'     => 'Cửa hàng phân phối nhang trầm sạch, chuỗi hạt trầm, gỗ sưa, tử đàn, lư xông và tượng trưng bày tại 64 Cộng Hòa, Tân Bình.',
        'cta_text' => 'Khám phá sản phẩm',
        'cta_url'  => $shop_url,
        'img'      => th_asset_url('images/hero-showroom.jpg'),
        'alt'      => 'Không gian trưng bày trầm hương tự nhiên tại Cửa hàng 64 Cộng Hòa',
    ],
    [
        'eyebrow'  => 'Trang sức trầm hương & gỗ quý',
        'title'    => 'Chuỗi Hạt Trầm &amp; Gỗ Quý<br>Xem Vân Gỗ Tại Cửa Hàng',
        'desc'     => 'Tuyển chọn vòng trầm bọc vàng, chuỗi 108 hạt, gỗ sưa đỏ và tử đàn mùi ngọt thanh, hỗ trợ thử trực tiếp tại cửa hàng.',
        'cta_text' => 'Xem chuỗi hạt trầm',
        'cta_url'  => add_query_arg('danh_muc', 'chuoi-hat-tram', $shop_url),
        'img'      => th_asset_url('images/hero-vong-tram.jpg'),
        'alt'      => 'Vòng trầm hương thiên nhiên khúc mix vàng tại Trầm Hương Thanh Hằng',
    ],
    [
        'eyebrow'  => 'Thưởng trầm & Quà biếu chỉn chu',
        'title'    => 'Nhang Trầm Sạch Hộp Gỗ<br>Giao Hàng COD Toàn Quốc',
        'desc'     => 'Nhang không tăm, nhang nụ tháp, nhang vòng 24h mùi dịu nhẹ không hóa chất, đóng gói quà biếu trang nhã.',
        'cta_text' => 'Xem nhang trầm sạch',
        'cta_url'  => add_query_arg('danh_muc', 'nhang-tram', $shop_url),
        'img'      => th_asset_url('images/hero-nhang-tram.jpg'),
        'alt'      => 'Nhang trầm hương không tăm hộp gỗ tại Trầm Hương Thanh Hằng',
    ],
];

$trust_items = [
    [
        'icon_key' => 'natural',
        'title'    => 'Trầm tự nhiên 100%',
        'desc'     => 'Mùi dịu nhẹ tự nhiên, không tẩm hóa chất hay hương liệu nhân tạo.',
    ],
    [
        'icon_key' => 'cod',
        'title'    => 'Giao COD & VietQR 24/7',
        'desc'     => 'Kiểm tra sản phẩm nguyên vẹn trước khi thanh toán khi nhận hàng hoặc chuyển khoản MB Bank.',
    ],
    [
        'icon_key' => 'showroom',
        'title'    => 'Thử mùi tại 64 Cộng Hòa',
        'desc'     => 'Mở cửa cả tuần tại Quận Tân Bình để xem trực tiếp vân gỗ & thử mùi.',
    ],
    [
        'icon_key' => 'consult',
        'title'    => 'Tư vấn chọn quà 1-1',
        'desc'     => 'Đội ngũ tư vấn hỗ trợ chọn trầm theo nhu cầu & ngân sách trong ngày.',
    ],
];

$cat_subtitles = [
    'nhang-tram'     => 'Không tăm, nụ tháp & nhang vòng thư giãn hằng ngày',
    'chuoi-hat-tram' => 'Vòng đơn, chuỗi 108 hạt & trầm bọc vàng tuyển chọn',
];

$category_shelves = [
    [
        'eyebrow' => 'Trang sức phong thủy',
        'title'   => 'Chuỗi Hạt Trầm & Gỗ Quý',
        'slugs'   => ['chuoi-hat-tram', 'tu-dan-go-sua'],
        'cta_url' => add_query_arg('danh_muc', 'chuoi-hat-tram', $shop_url),
        'alt_bg'  => true,
    ],
    [
        'eyebrow' => 'Hương sạch mỗi ngày',
        'title'   => 'Nhang Trầm Hương Sạch',
        'slugs'   => ['nhang-tram'],
        'cta_url' => add_query_arg('danh_muc', 'nhang-tram', $shop_url),
        'alt_bg'  => false,
    ],
    [
        'eyebrow' => 'Nghệ thuật thưởng trầm & trưng bày',
        'title'   => 'Lư Xông, Cây Cảnh & Tượng Trầm',
        'slugs'   => ['lu-xong-tram', 'cay-canh-tram', 'tuong-phat-tram'],
        'cta_url' => add_query_arg('danh_muc', 'lu-xong-tram', $shop_url),
        'alt_bg'  => true,
    ],
];
?>

<main id="main-content" class="th-main">
  <!-- 1. Hero Showcase: Slider 3 Slide Toàn Chiều Rộng -->
  <section class="th-hero-wrap" aria-labelledby="th-hero-heading">
    <div class="th-container">
      <div class="th-hero th-hero-slider" data-th-hero-slider>
          <div class="th-hero-slides">
            <?php foreach ($hero_slides as $idx => $slide) : ?>
              <div class="th-hero-slide<?php echo $idx === 0 ? ' is-active' : ''; ?>" data-th-slide="<?php echo (int) $idx; ?>" aria-hidden="<?php echo $idx === 0 ? 'false' : 'true'; ?>">
                <div class="th-hero__content">
                  <p class="th-script-eyebrow th-slide-anim th-slide-anim--1"><?php echo esc_html($slide['eyebrow']); ?></p>
                  <?php if ($idx === 0) : ?>
                    <h1 id="th-hero-heading" class="th-hero__title th-slide-anim th-slide-anim--2"><?php echo wp_kses($slide['title'], ['br' => []]); ?></h1>
                  <?php else : ?>
                    <p class="th-hero__title th-slide-anim th-slide-anim--2"><?php echo wp_kses($slide['title'], ['br' => []]); ?></p>
                  <?php endif; ?>
                  <p class="th-hero__desc th-slide-anim th-slide-anim--3"><?php echo esc_html($slide['desc']); ?></p>
                  <div class="th-hero__actions th-slide-anim th-slide-anim--4">
                    <a class="th-btn th-btn--primary th-magnetic" href="<?php echo esc_url($slide['cta_url']); ?>"><?php echo esc_html($slide['cta_text']); ?></a>
                    <a class="th-hero__consult-link" href="#dang-ky-tu-van">Đăng ký tư vấn <span aria-hidden="true">→</span></a>
                  </div>
                </div>

                <div class="th-hero__media">
                  <img
                    src="<?php echo esc_url($slide['img']); ?>"
                    alt="<?php echo esc_attr($slide['alt']); ?>"
                    width="960"
                    height="640"
                    <?php echo $idx === 0 ? 'fetchpriority="high"' : 'loading="lazy"'; ?>
                    decoding="async"
                  >
                </div>
              </div>
            <?php endforeach; ?>
          </div>

          <div class="th-hero-controls">
            <div class="th-hero-dots" role="tablist" aria-label="Chọn slide giới thiệu">
              <?php foreach ($hero_slides as $idx => $slide) : ?>
                <button
                  type="button"
                  class="th-hero-dot<?php echo $idx === 0 ? ' is-active' : ''; ?>"
                  data-th-dot="<?php echo (int) $idx; ?>"
                  role="tab"
                  aria-selected="<?php echo $idx === 0 ? 'true' : 'false'; ?>"
                  aria-label="<?php echo esc_attr('Xem slide ' . ($idx + 1)); ?>"
                ><span class="th-hero-dot__fill"></span></button>
              <?php endforeach; ?>
            </div>
            <div class="th-hero-arrows">
              <button type="button" class="th-hero-arrow" data-th-prev aria-label="Slide trước">←</button>
              <button type="button" class="th-hero-arrow" data-th-next aria-label="Slide tiếp theo">→</button>
            </div>
          </div>
      </div>
    </div>
  </section>

  <!-- 2. Dải Cam Kết 4 Cột (Baltic Blue #235789) -->
  <section class="th-trust-strip" aria-label="Cam kết của Trầm Hương Thanh Hằng">
    <div class="th-container">
      <div class="th-trust-grid">
        <?php foreach ($trust_items as $item) : ?>
          <div class="th-trust-card">
            <span class="th-trust-card__icon" aria-hidden="true"><?php echo th_get_trust_icon_svg($item['icon_key']); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?></span>
            <div>
              <h2 class="th-trust-card__title"><?php echo esc_html($item['title']); ?></h2>
              <p class="th-trust-card__desc"><?php echo esc_html($item['desc']); ?></p>
            </div>
          </div>
        <?php endforeach; ?>
      </div>
    </div>
  </section>

  <!-- 3. Lưới 7 Danh Mục Sản Phẩm Kiểu Bento Editorial -->
  <section class="th-section--cats" aria-labelledby="th-cats-heading">
    <div class="th-container">
      <div class="th-section-head--center th-reveal">
        <p class="th-script-eyebrow">Bộ sưu tập 7 nhóm hàng</p>
        <h2 id="th-cats-heading" class="th-section-title">Danh Mục Sản Phẩm Trầm Hương</h2>
        <div class="th-section-divider" aria-hidden="true"></div>
      </div>

      <div class="th-cat-grid">
        <?php foreach ($cats as $c_idx => $cat) :
            $is_featured_cat = $c_idx < 2;
            $cat_desc        = $cat_subtitles[$cat->slug] ?? '';
            ?>
          <a class="th-cat-tile<?php echo $is_featured_cat ? ' th-cat-tile--featured' : ''; ?>" href="<?php echo esc_url(add_query_arg('danh_muc', $cat->slug, $shop_url)); ?>">
            <div class="th-cat-tile__media">
              <img
                src="<?php echo esc_url(th_get_category_image_url($cat->slug)); ?>"
                alt="<?php echo esc_attr($cat->name . ' tại Trầm Hương Thanh Hằng'); ?>"
                width="600"
                height="600"
                loading="lazy"
                decoding="async"
              >
            </div>
            <div class="th-cat-tile__body">
              <span class="th-cat-tile__name"><?php echo esc_html($cat->name); ?></span>
              <?php if ($is_featured_cat && $cat_desc !== '') : ?>
                <span class="th-cat-tile__desc"><?php echo esc_html($cat_desc); ?></span>
              <?php endif; ?>
              <span class="th-cat-tile__count"><?php echo esc_html((int) $cat->count . ' sản phẩm'); ?></span>
            </div>
          </a>
        <?php endforeach; ?>
      </div>
    </div>
  </section>

  <!-- 4. Kệ Sản Phẩm Nổi Bật (6 SKU chủ lực) -->
  <section class="th-shelf" aria-labelledby="th-featured-heading">
    <div class="th-container">
      <div class="th-shelf__head th-reveal">
        <div>
          <p class="th-script-eyebrow">Được khách hàng chọn mua nhiều</p>
          <h2 id="th-featured-heading" class="th-shelf__title">Sản Phẩm Nổi Bật</h2>
        </div>
        <a class="th-shelf__more" href="<?php echo esc_url($shop_url); ?>">
          <?php echo esc_html('Xem toàn bộ ' . $total_count . ' sản phẩm →'); ?>
        </a>
      </div>

      <p class="th-price-notice">
        Lưu ý: Giá bán hiển thị là giá giả định mô phỏng phục vụ đồ án CRM (website thực tế của cửa hàng để trạng thái “Liên hệ”).
      </p>

      <div class="th-product-grid th-stagger-grid">
        <?php foreach ($featured_products as $product) :
            th_render_product_card($product, 'Nổi bật');
        endforeach; ?>
      </div>
    </div>
  </section>

  <!-- 5. Các Kệ Sản Phẩm Chia Theo Nhóm Hàng (Kiểu Trầm Hương Kỳ Anh) -->
  <?php foreach ($category_shelves as $s_idx => $shelf) :
      $shelf_products = th_get_products_by_cats($shelf['slugs'], 4);
      if (empty($shelf_products)) {
          continue;
      }
      $shelf_id = 'th-shelf-' . ($s_idx + 1);
      ?>
    <section class="th-shelf<?php echo !empty($shelf['alt_bg']) ? ' th-shelf--alt' : ''; ?>" aria-labelledby="<?php echo esc_attr($shelf_id); ?>">
      <div class="th-container">
        <div class="th-shelf__head th-reveal">
          <div>
            <p class="th-script-eyebrow"><?php echo esc_html($shelf['eyebrow']); ?></p>
            <h2 id="<?php echo esc_attr($shelf_id); ?>" class="th-shelf__title"><?php echo esc_html($shelf['title']); ?></h2>
          </div>
          <a class="th-shelf__more" href="<?php echo esc_url($shelf['cta_url']); ?>">Xem tất cả →</a>
        </div>

        <div class="th-product-grid--4">
          <?php foreach ($shelf_products as $product) :
              th_render_product_card($product);
          endforeach; ?>
        </div>
      </div>
    </section>
  <?php endforeach; ?>

  <!-- 6. Khối Về Chúng Tôi (Cửa hàng 64 Cộng Hòa) -->
  <section id="ve-chung-toi" class="th-section" aria-labelledby="th-about-heading">
    <div class="th-container">
      <div class="th-about th-reveal">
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
          <p class="th-script-eyebrow">Cửa hàng 64 Cộng Hòa</p>
          <h2 id="th-about-heading" class="th-section-title">Trầm Hương Thanh Hằng · 64 Cộng Hòa</h2>
          <p class="th-about__desc">
            Trầm Hương Thanh Hằng chuyên phân phối 7 nhóm sản phẩm trầm hương và gỗ quý, từ nhang trầm đốt hằng ngày, chuỗi hạt trầm, gỗ sưa, tử đàn đến lư xông và tượng trưng bày. Khách ở TP.HCM có thể ghé trực tiếp cửa hàng để xem vân gỗ và thử mùi trước khi chọn mua.
          </p>

          <div class="th-stats-row">
            <div class="th-stat-box">
              <span class="th-stat-box__num" data-th-counter="<?php echo (int) $total_count; ?>" data-th-suffix="+">0</span>
              <span class="th-stat-box__label">Sản phẩm trầm &amp; gỗ quý</span>
            </div>
            <div class="th-stat-box">
              <span class="th-stat-box__num" data-th-counter="7" data-th-suffix="">0</span>
              <span class="th-stat-box__label">Nhóm hàng tuyển chọn</span>
            </div>
            <div class="th-stat-box">
              <span class="th-stat-box__num" data-th-counter="100" data-th-suffix="%">0</span>
              <span class="th-stat-box__label">Trầm hương tự nhiên</span>
            </div>
          </div>

          <ul class="th-about__highlights" role="list">
            <li>
              <img src="<?php echo th_asset_url('icons/dot-gold.svg'); ?>" alt="" width="8" height="8" loading="lazy">
              <span>Trầm hương tự nhiên, mùi dịu nhẹ, không tẩm hóa chất</span>
            </li>
            <li>
              <img src="<?php echo th_asset_url('icons/dot-gold.svg'); ?>" alt="" width="8" height="8" loading="lazy">
              <span>Đủ 7 nhóm hàng từ nhang dùng hằng ngày đến hộp quà biếu</span>
            </li>
            <li>
              <img src="<?php echo th_asset_url('icons/dot-gold.svg'); ?>" alt="" width="8" height="8" loading="lazy">
              <span>Cửa hàng 64 Cộng Hòa mở cửa cả tuần (9h - 18h T2 - T6, 9h - 17h T7 - CN)</span>
            </li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <!-- 7. Khối Đăng Ký Tư Vấn (Đồng bộ <iframe> Odoo 18 /lead-form-wp) -->
  <section id="dang-ky-tu-van" class="th-section th-section--subtle" aria-label="Đăng ký tư vấn">
    <div class="th-container th-reveal">
      <?php
      get_template_part('template-parts/consult-card', null, [
          'full_width' => false,
          'subtitle'   => 'Để lại thông tin, cửa hàng sẽ liên hệ tư vấn chọn trầm phù hợp trong ngày.',
      ]);
      ?>
    </div>
  </section>
</main>

<?php
get_footer();
