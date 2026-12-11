<?php
/**
 * Footer 3 Cột Heritage E-Commerce (#F3EFEA + viền nhấn #8F1D18) — Storefront v4.0.0
 * Bảo toàn dấu triện logo tròn đỏ trên nền sáng theo DESIGN.md v4.0.0.
 */

if (!defined('ABSPATH')) {
    exit;
}

$cats     = th_get_7_categories();
$shop_url = function_exists('wc_get_page_permalink') ? wc_get_page_permalink('shop') : home_url('/san-pham/');
?>
<footer class="th-footer th-footer--v4">
  <div class="th-container">
    <!-- Desktop 3-Column Footer -->
    <div class="th-footer__grid">
      <div>
        <h2 class="th-footer__title">Liên hệ &amp; Giờ mở cửa</h2>
        <p class="th-footer__text">64 Cộng Hòa, Phường 4, Quận Tân Bình, TP. Hồ Chí Minh</p>
        <p class="th-footer__text th-footer__text--strong">
          Hotline: <a class="th-footer__accent-link" href="tel:0824656747">0824.656.747</a> · tramhuongthanhhang.com
        </p>
        <p class="th-footer__text">Thứ 2 - Thứ 6: 9h - 18h &nbsp;|&nbsp; Thứ 7 - Chủ nhật: 9h - 17h</p>
      </div>

      <div class="th-footer__brand">
        <img
          class="th-footer__brand-logo"
          src="<?php echo th_asset_url('images/logo-thanh-hang.png'); ?>"
          alt="Dấu triện Trầm Hương Thanh Hằng"
          width="60"
          height="60"
          loading="lazy"
          decoding="async"
        >
        <p class="th-footer__brand-name">Trầm Hương Thanh Hằng</p>
        <p class="th-footer__tagline">Tinh hoa trầm Việt · Hương ấm từng không gian</p>
        <p class="th-footer__copy">© 2026 Trầm Hương Thanh Hằng · Nhóm 06 (EC213.R12)</p>
      </div>

      <div>
        <h2 class="th-footer__title">7 Nhóm sản phẩm &amp; Kết nối</h2>
        <p class="th-footer__cats">
          <?php
          $links = [];
          foreach ($cats as $cat) {
              $cat_link = add_query_arg('danh_muc', $cat->slug, $shop_url);
              $links[]  = '<a href="' . esc_url($cat_link) . '">' . esc_html($cat->name) . '</a>';
          }
          echo implode(' · ', $links);
          ?>
        </p>
        <a
          class="th-footer__social"
          href="https://www.facebook.com/thanhhangtramhuong"
          target="_blank"
          rel="noopener noreferrer"
        >
          <img src="<?php echo th_asset_url('icons/facebook.svg'); ?>" alt="" width="15" height="15" loading="lazy">
          <span>Fanpage Trầm Hương Thanh Hằng</span>
        </a>
      </div>
    </div>

    <!-- Mobile Compact Footer -->
    <div class="th-footer__mobile">
      <div class="th-footer__mobile-top">
        <img
          class="th-footer__mobile-logo"
          src="<?php echo th_asset_url('images/logo-thanh-hang.png'); ?>"
          alt="Dấu triện Trầm Hương Thanh Hằng"
          width="48"
          height="48"
          loading="lazy"
          decoding="async"
        >
        <div>
          <p class="th-footer__brand-name">Trầm Hương Thanh Hằng</p>
          <p class="th-footer__copy">64 Cộng Hòa, P.4, Q. Tân Bình, TP.HCM</p>
        </div>
      </div>

      <div class="th-footer__mobile-meta">
        <p class="th-footer__text th-footer__text--strong">Hotline: 0824.656.747 · tramhuongthanhhang.com</p>
        <p class="th-footer__text">Thứ 2 - Thứ 6: 9h - 18h &nbsp;|&nbsp; Thứ 7 - CN: 9h - 17h</p>
        <p class="th-footer__copy">7 nhóm: Nhang trầm · Chuỗi hạt trầm · Cây cảnh trầm · Lư xông · Trầm hút thuốc · Tượng Phật · Tử đàn &amp; Gỗ sưa</p>
        <p class="th-footer__copy">© 2026 Trầm Hương Thanh Hằng · Nhóm 06 (EC213.R12)</p>
      </div>
    </div>
  </div>
</footer>

<!-- Floating Back-to-Top với vòng tròn tiến độ cuộn SVG + Toast giỏ hàng -->
<button type="button" class="th-back-top" id="th-back-top" aria-label="Quay lại đầu trang" hidden>
  <svg class="th-back-top__ring" viewBox="0 0 44 44" aria-hidden="true">
    <circle class="th-back-top__track" cx="22" cy="22" r="19"/>
    <circle class="th-back-top__fill" cx="22" cy="22" r="19"/>
  </svg>
  <span class="th-back-top__arrow" aria-hidden="true">↑</span>
</button>

<div class="th-toast" id="th-cart-toast" role="status" aria-live="polite" hidden>
  <span class="th-toast__dot" aria-hidden="true"></span>
  <span class="th-toast__text">Đã thêm sản phẩm vào giỏ hàng</span>
  <a class="th-toast__link" href="<?php echo esc_url(function_exists('wc_get_cart_url') ? wc_get_cart_url() : home_url('/gio-hang/')); ?>">Xem giỏ →</a>
</div>

<?php wp_footer(); ?>
</body>
</html>
