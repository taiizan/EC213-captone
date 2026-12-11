<?php
/**
 * Trang Liên hệ (/lien-he/)
 * Bố cục 2 cột: Thông tin Cửa hàng 64 Cộng Hòa + Bản đồ Google Maps (5 cột) | Card Liên hệ <iframe> (7 cột)
 */

if (!defined('ABSPATH')) {
    exit;
}

get_header();

$home_url    = home_url('/');
$contact_url = home_url('/lien-he/');
$gmaps_url   = 'https://maps.app.goo.gl/TzfTqTGZUZhCneWSA';
?>

<main id="main-content" class="th-main">
  <section class="th-section th-section--page">
    <div class="th-container">
      <div class="th-section-head th-reveal">
        <nav class="th-breadcrumb" aria-label="Breadcrumbs">
          <ol>
            <li><a href="<?php echo esc_url($home_url); ?>">Trang chủ</a></li>
            <li><a href="<?php echo esc_url($contact_url); ?>" aria-current="page">Liên hệ</a></li>
          </ol>
        </nav>

        <h1 class="th-section-title">Liên hệ</h1>
        <p class="th-page-lead">Ghé trực tiếp cửa hàng tại 64 Cộng Hòa hoặc để lại lời nhắn bên dưới, nhân viên sẽ gọi lại tư vấn trong ngày.</p>
      </div>

      <div class="th-contact-layout">
        <!-- Cột trái: Thẻ thông tin Cửa hàng + Bản đồ Google Maps thật -->
        <div class="th-contact-aside th-reveal">
          <div class="th-info-panel">
            <p class="th-eyebrow">Cửa hàng chính thức</p>
            <h2 class="th-info-panel__title">Trầm Hương Thanh Hằng</h2>

            <ul class="th-info-list" role="list">
              <li class="th-info-item">
                <img class="th-info-item__icon" src="<?php echo th_asset_url('icons/map-pin.svg'); ?>" alt="" width="18" height="18">
                <div>
                  <span class="th-info-item__label">Địa chỉ cửa hàng</span>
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
                  <span class="th-info-item__label">Fanpage Facebook</span>
                  <p class="th-info-item__val">
                    <a href="https://www.facebook.com/thanhhangtramhuong" target="_blank" rel="noopener noreferrer">facebook.com/thanhhangtramhuong</a>
                  </p>
                </div>
              </li>
            </ul>
          </div>

          <div class="th-map-embed-card">
            <div class="th-map-embed-card__frame">
              <iframe
                title="Bản đồ chỉ đường tới Cửa hàng Trầm Hương Thanh Hằng"
                src="https://www.google.com/maps?q=64+Cong+Hoa,+Phuong+4,+Tan+Binh,+Ho+Chi+Minh&amp;output=embed"
                loading="lazy"
                referrerpolicy="no-referrer-when-downgrade"
                allowfullscreen
              ></iframe>
            </div>
            <a
              class="th-map-embed-card__link"
              href="<?php echo esc_url($gmaps_url); ?>"
              target="_blank"
              rel="noopener noreferrer"
            >
              <img src="<?php echo th_asset_url('icons/map-pin.svg'); ?>" alt="" width="16" height="16" loading="lazy">
              <span>Mở chỉ đường trên Google Maps</span>
              <span aria-hidden="true">→</span>
            </a>
          </div>
        </div>

        <!-- Cột phải: Card Liên hệ nhúng <iframe> /lead-form-wp -->
        <div class="th-reveal">
          <?php
          get_template_part('template-parts/consult-card', null, [
              'full_width' => true,
              'subtitle'   => '',
          ]);
          ?>
        </div>
      </div>
    </div>
  </section>
</main>

<?php
get_footer();
