<?php
/**
 * Khối "Đăng Ký Tư Vấn Theo Yêu Cầu" (Khung <iframe> /lead-form-wp)
 * - Dùng trên cả Trang chủ (860px căn giữa trên nền #F2EDE4) và Trang Liên hệ (cột phải 7fr).
 * - Khi Issue 03 cấu hình option `th_odoo_lead_form_url`, thẻ <iframe> tự nạp URL thật `/lead-form-wp` từ Odoo 18.
 * - Khi ở Issue 02 (chưa gắn URL Odoo), thẻ <iframe> nạp route HTTP nội bộ `/?th_lead_form_preview=1` liền mạch nền #FFFFFF.
 */

if (!defined('ABSPATH')) {
    exit;
}

$is_full_width = !empty($args['full_width']);
$subtitle      = $args['subtitle'] ?? 'Để lại thông tin, cửa hàng sẽ liên hệ tư vấn trong ngày.';
$live_odoo_url = trim((string) get_option('th_odoo_lead_form_url', ''));
$planned_url   = 'https://odoo.tramhuongthanhhang.me/lead-form-wp?utm_source=Website%20WordPress&utm_medium=iframe_consult';
$preview_url   = add_query_arg('th_lead_form_preview', '1', home_url('/'));
$iframe_src    = $live_odoo_url !== '' ? $live_odoo_url : $preview_url;
?>
<div class="th-consult-card<?php echo $is_full_width ? ' th-consult-card--full' : ''; ?>">
  <div class="th-consult-card__head">
    <p class="th-script-eyebrow">Tư vấn chọn trầm theo nhu cầu</p>
    <h2 class="th-consult-card__title">Đăng Ký Tư Vấn</h2>
    <?php if ($subtitle !== '') : ?>
      <p class="th-consult-card__sub"><?php echo esc_html($subtitle); ?></p>
    <?php endif; ?>
  </div>

  <div class="th-lead-iframe-wrap" data-odoo-lead-slot="<?php echo esc_url($planned_url); ?>">
    <iframe
      class="th-lead-iframe"
      src="<?php echo esc_url($iframe_src); ?>"
      data-pending-src="<?php echo esc_url($planned_url); ?>"
      title="Biểu mẫu Đăng ký tư vấn Trầm Hương Thanh Hằng (/lead-form-wp)"
    ></iframe>
  </div>
</div>
