<?php
/**
 * Footer 3 Cột Tinh Gọn (#F2EDE4) — Desktop 1280px & Mobile 390px
 * Chuẩn DESIGN.md v3.0.0 & CONTEXT.md
 */

if (!defined('ABSPATH')) {
    exit;
}

$cats = th_get_7_categories();
?>
<footer class="th-footer">
  <div class="th-container">
    <!-- Desktop 3-Column Footer (v3/Footer-Desktop) -->
    <div class="th-footer__grid">
      <div>
        <h2 class="th-footer__title">Liên hệ &amp; Giờ mở cửa</h2>
        <p class="th-footer__text">64 Cộng Hòa, Phường 4, Quận Tân Bình, TP. Hồ Chí Minh</p>
        <p class="th-footer__text th-footer__text--strong">Hotline: 0824.656.747 · tramhuongthanhhang.com</p>
        <p class="th-footer__text">Thứ 2 - Thứ 6: 9h - 18h &nbsp;|&nbsp; Thứ 7 - Chủ nhật: 9h - 17h</p>
      </div>

      <div class="th-footer__brand">
        <img
          class="th-footer__brand-logo"
          src="<?php echo th_asset_url('images/logo-thanh-hang.png'); ?>"
          alt="Dấu triện Trầm Hương Thanh Hằng"
          width="56"
          height="56"
          loading="lazy"
          decoding="async"
        >
        <p class="th-footer__brand-name">Trầm Hương Thanh Hằng</p>
        <p class="th-footer__copy">© 2026 Trầm Hương Thanh Hằng · Nhóm 06 (EC213.R12)</p>
      </div>

      <div>
        <h2 class="th-footer__title">7 Nhóm sản phẩm &amp; Kết nối</h2>
        <p class="th-footer__cats">
          <?php
          $links = [];
          foreach ($cats as $cat) {
              $cat_link = get_term_link($cat, 'product_cat');
              if (!is_wp_error($cat_link)) {
                  $links[] = '<a href="' . esc_url($cat_link) . '">' . esc_html($cat->name) . '</a>';
              }
          }
          echo implode(' · ', $links);
          ?>
        </p>
        <a
          class="th-footer__social"
          href="https://www.facebook.com/"
          target="_blank"
          rel="noopener noreferrer"
        >
          <img src="<?php echo th_asset_url('icons/facebook.svg'); ?>" alt="" width="15" height="15" loading="lazy">
          <span>Fanpage Trầm Hương Thanh Hằng</span>
        </a>
      </div>
    </div>

    <!-- Mobile Compact Footer (v3/Footer-Mobile 390px) -->
    <div class="th-footer__mobile">
      <div class="th-footer__mobile-top">
        <img
          class="th-footer__mobile-logo"
          src="<?php echo th_asset_url('images/logo-thanh-hang.png'); ?>"
          alt="Dấu triện Trầm Hương Thanh Hằng"
          width="44"
          height="44"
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

<?php wp_footer(); ?>
</body>
</html>
