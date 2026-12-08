<?php
/**
 * Trang Liên hệ (/lien-he/) — Chuẩn Figma 03_LienHe_iFrame_1280 & 03_LienHe_iFrame_390
 * Bố cục 2 cột: Thông tin Showroom 64 Cộng Hòa + Bản đồ (5 cột) | Card trắng <iframe> /lead-form-wp (7 cột)
 */

if (!defined('ABSPATH')) {
    exit;
}

get_header();

$home_url    = home_url('/');
$contact_url = home_url('/lien-he/');
?>

<main id="main-content" class="th-main">
  <section class="th-section th-section--page">
    <div class="th-container">
      <div class="th-section-head">
        <nav class="th-breadcrumb" aria-label="Breadcrumbs">
          <ol>
            <li><a href="<?php echo esc_url($home_url); ?>">Trang chủ</a></li>
            <li><a href="<?php echo esc_url($contact_url); ?>" aria-current="page">Liên hệ</a></li>
          </ol>
        </nav>

        <h1 class="th-section-title">Liên Hệ Showroom &amp; Đăng Ký Tư Vấn</h1>
        <p class="th-page-lead">Kết nối trực tiếp với Trầm Hương Thanh Hằng qua biểu mẫu đồng bộ Odoo 18 CRM.</p>
      </div>

      <div class="th-contact-layout">
        <!-- Cột trái: Thẻ thông tin Showroom + Khung chỉ đường -->
        <div class="th-contact-aside">
          <div class="th-info-panel">
            <p class="th-eyebrow">Showroom chính thức</p>
            <h2 class="th-info-panel__title">Trầm Hương Thanh Hằng</h2>

            <ul class="th-info-list" role="list">
              <li class="th-info-item">
                <img class="th-info-item__icon" src="<?php echo th_asset_url('icons/map-pin.svg'); ?>" alt="" width="18" height="18">
                <div>
                  <span class="th-info-item__label">Địa chỉ showroom</span>
                  <p class="th-info-item__val">64 Cộng Hòa, Phường 4, Quận Tân Bình, TP. Hồ Chí Minh</p>
                </div>
              </li>

              <li class="th-info-item">
                <img class="th-info-item__icon" src="<?php echo th_asset_url('icons/phone.svg'); ?>" alt="" width="18" height="18">
                <div>
                  <span class="th-info-item__label">Hotline tư vấn</span>
                  <p class="th-info-item__val"><a href="tel:0824656747">0824.656.747</a></p>
                </div>
              </li>

              <li class="th-info-item">
                <img class="th-info-item__icon" src="<?php echo th_asset_url('icons/clock.svg'); ?>" alt="" width="18" height="18">
                <div>
                  <span class="th-info-item__label">Giờ mở cửa</span>
                  <p class="th-info-item__val">Thứ 2 - Thứ 6: 9h - 18h<br>Thứ 7 - Chủ nhật: 9h - 17h</p>
                </div>
              </li>

              <li class="th-info-item">
                <img class="th-info-item__icon" src="<?php echo th_asset_url('icons/globe.svg'); ?>" alt="" width="18" height="18">
                <div>
                  <span class="th-info-item__label">Website</span>
                  <p class="th-info-item__val">tramhuongthanhhang.com</p>
                </div>
              </li>
            </ul>
          </div>

          <a
            class="th-map-card"
            href="https://www.google.com/maps/search/?api=1&amp;query=64+Cong+Hoa+Phuong+4+Tan+Binh+TP+Ho+Chi+Minh"
            target="_blank"
            rel="noopener noreferrer"
          >
            <img src="<?php echo th_asset_url('icons/map-pin-lg.svg'); ?>" alt="" width="32" height="32" loading="lazy">
            <span class="th-map-card__title">64 Cộng Hòa, P.4, Q. Tân Bình, TP.HCM</span>
            <p class="th-map-card__sub">Bản đồ chỉ đường tới showroom Trầm Hương Thanh Hằng</p>
          </a>
        </div>

        <!-- Cột phải: Card trắng #FFFFFF nhúng liền mạch khung chờ <iframe> /lead-form-wp -->
        <?php
        get_template_part('template-parts/consult-card', null, [
            'full_width' => true,
            'subtitle'   => 'Nội dung nhúng trực tiếp từ /lead-form-wp (Odoo 18 CRM · Nền #FFFFFF liền mạch)',
        ]);
        ?>
      </div>
    </div>
  </section>
</main>

<?php
get_footer();
