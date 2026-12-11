<?php
/**
 * Template Name: Tư vấn Ngũ Hành (Trầm Hương Thanh Hằng)
 * Đường dẫn: /tu-van-ngu-hanh/
 * Kết nối trực tiếp 36 sản phẩm WooCommerce thật + GSAP Bàn Xoay Ngũ Hành + Proxy đẩy Lead về Odoo CRM.
 */

if (!defined('ABSPATH')) {
    exit;
}

get_header();

$home_url    = home_url('/');
$nh_url      = home_url('/tu-van-ngu-hanh/');
$mandala_url = th_asset_url('images/ngu-hanh-mandala.png');

$wc_products = function_exists('wc_get_products')
    ? wc_get_products(['limit' => -1, 'status' => 'publish', 'orderby' => 'menu_order', 'order' => 'ASC'])
    : [];

$catalog_json = [];
foreach ($wc_products as $prod) {
    if (!$prod instanceof WC_Product) {
        continue;
    }
    $img_id   = $prod->get_image_id();
    $img_url  = $img_id ? wp_get_attachment_image_url($img_id, 'woocommerce_thumbnail') : '';
    if (!$img_url) {
        $img_url = function_exists('wc_placeholder_img_src') ? wc_placeholder_img_src('woocommerce_thumbnail') : '';
    }
    $term_names = wp_get_post_terms($prod->get_id(), 'product_cat', ['fields' => 'names']);
    $cats_text  = is_array($term_names) ? implode(', ', $term_names) : '';

    $catalog_json[] = [
        'id'        => $prod->get_id(),
        'sku'       => (string) $prod->get_sku(),
        'name'      => (string) $prod->get_name(),
        'price'     => (float) ($prod->get_price() ?: 0),
        'permalink' => (string) get_permalink($prod->get_id()),
        'image'     => (string) $img_url,
        'has_image' => (bool) $img_id,
        'cats_text' => $cats_text,
    ];
}
?>

<main id="main-content" class="th-nh-page" data-nh-root>
  <div id="th-nguhanh-root">
    <!-- 1. Sân khấu Ngũ Hành Sơn Mài & Bàn Xoay Tương Sinh -->
    <section class="th-nh-stage" aria-label="Bàn xoay tư vấn trầm hương theo Ngũ Hành">
      <canvas id="th-nh-smoke-canvas" class="th-nh-smoke-canvas" aria-hidden="true"></canvas>

      <div class="th-container th-nh-stage__inner">
        <nav class="th-breadcrumb" aria-label="Breadcrumbs">
          <ol>
            <li><a href="<?php echo esc_url($home_url); ?>">Trang chủ</a></li>
            <li><a href="<?php echo esc_url($nh_url); ?>" aria-current="page">Tư vấn Ngũ Hành</a></li>
          </ol>
        </nav>

        <div class="th-nh-hero-grid">
          <!-- Cột trái: Bàn xoay Ngũ Hành tương tác -->
          <div class="th-nh-wheel-wrap">
            <div class="th-nh-wheel-aura" aria-hidden="true"></div>
            <div class="th-nh-crown-pointer" aria-hidden="true"></div>

            <div id="th-nh-rotator" class="th-nh-wheel-rotator">
              <div class="th-nh-mandala-disc">
                <img
                  class="th-nh-mandala-img"
                  src="<?php echo esc_url($mandala_url); ?>"
                  alt="Bàn xoay Ngũ Hành tương sinh sơn mài Trầm Hương Thanh Hằng"
                  width="1024"
                  height="1024"
                  decoding="async"
                >
              </div>

              <!-- Vòng SVG đồng tâm chạy dòng năng lượng Tương Sinh ôm sát viền ngoài đĩa -->
              <svg class="th-nh-svg-overlay" viewBox="0 0 100 100" aria-hidden="true">
                <circle class="th-nh-orbit-ring" cx="50" cy="50" r="49.2" />
                <circle id="th-nh-sheng-path" class="th-nh-sheng-path" cx="50" cy="50" r="47.3" />
              </svg>

              <div class="th-nh-nodes" role="group" aria-label="Chọn bản mệnh Ngũ Hành">
                <button type="button" class="th-nh-node" data-nh-element="hoa" aria-pressed="false">
                  <span class="th-nh-node__inner">
                    <span class="th-nh-node__dot" style="background:#E05334;"></span>
                    <span>Hỏa · 火</span>
                  </span>
                </button>
                <button type="button" class="th-nh-node" data-nh-element="tho" aria-pressed="false">
                  <span class="th-nh-node__inner">
                    <span class="th-nh-node__dot" style="background:#D4A847;"></span>
                    <span>Thổ · 土</span>
                  </span>
                </button>
                <button type="button" class="th-nh-node" data-nh-element="kim" aria-pressed="false">
                  <span class="th-nh-node__inner">
                    <span class="th-nh-node__dot" style="background:#DCE2EC;"></span>
                    <span>Kim · 金</span>
                  </span>
                </button>
                <button type="button" class="th-nh-node" data-nh-element="thuy" aria-pressed="false">
                  <span class="th-nh-node__inner">
                    <span class="th-nh-node__dot" style="background:#5CA4EA;"></span>
                    <span>Thủy · 水</span>
                  </span>
                </button>
                <button type="button" class="th-nh-node is-active" data-nh-element="moc" aria-pressed="true">
                  <span class="th-nh-node__inner">
                    <span class="th-nh-node__dot" style="background:#3C9D6D;"></span>
                    <span>Mộc · 木</span>
                  </span>
                </button>
              </div>
            </div>

            <!-- Tâm tĩnh đứng yên hiển thị Bản mệnh hiện tại -->
            <div class="th-nh-center-badge" aria-live="polite">
              <span class="th-nh-center-badge__sub">Bản mệnh chọn</span>
              <strong id="th-nh-center-el" class="th-nh-center-badge__el">Mệnh Mộc</strong>
              <span id="th-nh-center-sheng" class="th-nh-center-badge__sheng">Thủy sinh Mộc</span>
            </div>
          </div>

          <!-- Cột phải: Tra năm sinh & chọn tiêu chí lọc -->
          <div class="th-nh-panel">
            <span class="th-nh-panel__kicker">Gợi ý thông minh theo phong thủy trầm tự nhiên</span>
            <h1 class="th-nh-panel__title">Chọn Trầm Hợp Bản Mệnh Ngũ Hành</h1>
            <p class="th-nh-panel__lead">
              Xoay bàn Ngũ Hành hoặc nhập năm sinh dương lịch để tra đúng Nạp Âm bản mệnh và nhận ngay 3 gợi ý trầm hương phù hợp nhất từ kho cửa hàng 64 Cộng Hòa.
            </p>

            <div class="th-nh-control-card">
              <div>
                <label class="th-nh-form-label" for="th-nh-birth-year">1. Tra nhanh bản mệnh theo năm sinh (tùy chọn)</label>
                <div class="th-nh-birth-row">
                  <input
                    id="th-nh-birth-year"
                    class="th-nh-birth-input"
                    type="number"
                    min="1930"
                    max="2026"
                    placeholder="Ví dụ: 1995, 1990, 2004..."
                  >
                  <button id="th-nh-birth-btn" class="th-nh-birth-btn" type="button">Tra bản mệnh</button>
                </div>
                <p id="th-nh-birth-out" class="th-nh-napam-result"></p>
              </div>

              <div>
                <span class="th-nh-form-label">2. Khoảng ngân sách dự kiến</span>
                <div class="th-nh-chip-row" role="group" aria-label="Chọn khoảng ngân sách">
                  <button type="button" class="th-nh-chip is-active" data-nh-budget="all">Tất cả mức giá</button>
                  <button type="button" class="th-nh-chip" data-nh-budget="under1">Dưới 1 triệu</button>
                  <button type="button" class="th-nh-chip" data-nh-budget="1to3">1 – 3 triệu</button>
                  <button type="button" class="th-nh-chip" data-nh-budget="3to8">3 – 8 triệu</button>
                  <button type="button" class="th-nh-chip" data-nh-budget="over8">Trên 8 triệu</button>
                </div>
              </div>

              <div>
                <span class="th-nh-form-label">3. Mục đích chọn trầm</span>
                <div class="th-nh-chip-row" role="group" aria-label="Chọn mục đích sử dụng">
                  <button type="button" class="th-nh-chip is-active" data-nh-purpose="tat-ca">Tất cả</button>
                  <button type="button" class="th-nh-chip" data-nh-purpose="qua-bieu">Quà biếu sếp & đối tác</button>
                  <button type="button" class="th-nh-chip" data-nh-purpose="phong-thuy">Đeo tay phong thủy</button>
                  <button type="button" class="th-nh-chip" data-nh-purpose="thuong-tram">Thờ cúng & thưởng trầm</button>
                </div>
              </div>

              <div class="th-nh-insight">
                <h2 id="th-nh-insight-title" class="th-nh-insight__title">Mệnh Mộc — Sinh sôi tự nhiên & hài hòa phong thủy</h2>
                <p id="th-nh-insight-desc" class="th-nh-insight__desc">
                  Trầm hương là tinh hoa gỗ quý mang mộc khí thuần khiết. Người mệnh Mộc ưu tiên chuỗi trầm tốc mộc 6mm–8mm, cảnh gỗ trưng bày và nhang sạch không hóa chất.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 2. Danh sách 3 sản phẩm thật từ WooCommerce -->
    <section class="th-nh-results" aria-label="Sản phẩm trầm hương gợi ý theo mệnh">
      <div class="th-container">
        <div class="th-nh-results__head">
          <div>
            <h2 id="th-nh-results-title" class="th-nh-results__title">3 Gợi Ý Hợp Mệnh Mộc Từ Kho Thanh Hằng</h2>
            <p id="th-nh-results-sub" class="th-nh-results__sub">Chọn lọc trực tiếp từ 36 sản phẩm trầm hương tự nhiên đang bán.</p>
          </div>
          <a class="th-nh-card__view" href="<?php echo esc_url(home_url('/san-pham/')); ?>">Xem toàn bộ 36 sản phẩm</a>
        </div>

        <div id="th-nh-results-grid" class="th-nh-results__grid"></div>
      </div>
    </section>
  </div>
</main>

<script>
window.thNguHanhData = window.thNguHanhData || {};
window.thNguHanhData.products = <?php echo wp_json_encode($catalog_json, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES); ?>;
</script>

<?php
get_footer();
