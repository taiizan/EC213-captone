<?php
/**
 * Bootstrap & Seed Script for Issue 01 (WordPress + WooCommerce A4.8)
 * Run via: wp eval-file /tmp/setup_wp_woo.php
 * Scope: WordPress container ONLY. Zero writes to Odoo crm_thanhhang.
 */

if (!defined('ABSPATH')) {
    exit("Must be executed inside WP-CLI.\n");
}

require_once ABSPATH . 'wp-admin/includes/image.php';
require_once ABSPATH . 'wp-admin/includes/file.php';
require_once ABSPATH . 'wp-admin/includes/media.php';

echo "=== [1/6] Configuring WordPress General & Locale Settings ===\n";
update_option('blogname', 'Trầm Hương Thanh Hằng');
update_option('blogdescription', 'Cơ sở kinh doanh Trầm Hương & Gỗ Quý — 64 Cộng Hòa, Tân Bình, TP.HCM');
update_option('timezone_string', 'Asia/Ho_Chi_Minh');
update_option('date_format', 'd/m/Y');
update_option('time_format', 'H:i');

// Clean default starter content if present
foreach ([1, 2, 3] as $default_id) {
    $p = get_post($default_id);
    if ($p && in_array($p->post_name, ['hello-world', 'chao-moi-nguoi', 'sample-page', 'trang-mau', 'privacy-policy', 'chinh-sach-bao-mat'], true)) {
        wp_delete_post($default_id, true);
    }
}

echo "=== [2/6] Configuring WooCommerce Store, Currency (VND) & COD ===\n";
if (!class_exists('WooCommerce')) {
    fwrite(STDERR, "ERROR: WooCommerce is not active.\n");
    exit(1);
}

if (class_exists('WC_Install')) {
    WC_Install::create_pages();
}

update_option('woocommerce_store_address', '64 Cộng Hòa, Phường 4');
update_option('woocommerce_store_address_2', '');
update_option('woocommerce_store_city', 'Quận Tân Bình, TP. Hồ Chí Minh');
update_option('woocommerce_default_country', 'VN');
update_option('woocommerce_store_postcode', '700000');

update_option('woocommerce_currency', 'VND');
update_option('woocommerce_currency_pos', 'right_space');
update_option('woocommerce_price_thousand_sep', '.');
update_option('woocommerce_price_decimal_sep', ',');
update_option('woocommerce_price_num_decimals', 0);

// Ensure public storefront is LIVE (disable WooCommerce 9.x Coming Soon wall)
update_option('woocommerce_coming_soon', 'no');
update_option('woocommerce_store_pages_only', 'no');
update_option('woocommerce_calc_shipping', 'no');
update_option('woocommerce_enable_guest_checkout', 'yes');
update_option('woocommerce_onboarding_profile', ['completed' => true, 'skipped' => true]);
update_option('storefront_nux_dismissed', true);

// Enable ONLY Cash on Delivery (COD), disable other built-in gateways
update_option('woocommerce_cod_settings', [
    'enabled'            => 'yes',
    'title'              => 'Trả tiền mặt khi nhận hàng (COD)',
    'description'        => 'Thanh toán tiền mặt trực tiếp khi nhận sản phẩm trầm hương tại địa chỉ giao hàng.',
    'instructions'       => 'Quý khách thanh toán tiền mặt khi nhận hàng (COD). Nhân viên cửa hàng sẽ liên hệ xác nhận đơn.',
    'enable_for_methods' => [],
    'enable_for_virtual' => 'yes',
]);
update_option('woocommerce_bacs_settings', ['enabled' => 'no']);
update_option('woocommerce_cheque_settings', ['enabled' => 'no']);
update_option('woocommerce_paypal_settings', ['enabled' => 'no']);

echo "=== [3/6] Creating Exact 7 Commercial Product Categories ===\n";
$categories_spec = [
    ['name' => 'Nhang trầm',       'slug' => 'nhang-tram',       'desc' => 'Nhang cây trầm hương, nhang vòng, nhang nụ và nhang không tăm tự nhiên.'],
    ['name' => 'Chuỗi hạt trầm',   'slug' => 'chuoi-hat-tram',   'desc' => 'Vòng tay trầm hương tự nhiên, chuỗi trầm 108 hạt và vòng trầm bọc vàng.'],
    ['name' => 'Cây cảnh trầm',    'slug' => 'cay-canh-tram',    'desc' => 'Cảnh gỗ trầm hương tự nhiên trưng bày phòng khách và bàn làm việc.'],
    ['name' => 'Lư xông trầm',     'slug' => 'lu-xong-tram',     'desc' => 'Lư xông trầm bằng gốm, đồng, hợp kim và lư điện xông trầm chỉnh nhiệt.'],
    ['name' => 'Trầm hút thuốc',   'slug' => 'tram-hut-thuoc',   'desc' => 'Sánh trầm và tăm trầm hương tự nhiên tuyển chọn.'],
    ['name' => 'Tượng Phật trầm',  'slug' => 'tuong-phat-tram',  'desc' => 'Tượng Phật và tượng mỹ nghệ chế tác từ gỗ trầm hương.'],
    ['name' => 'Tử đàn & Gỗ sưa',  'slug' => 'tu-dan-go-sua',    'desc' => 'Chuỗi vòng và vật phẩm gỗ quý Tử đàn Ấn Độ, Gỗ sưa đỏ.'],
];

$cat_ids = [];
foreach ($categories_spec as $idx => $c) {
    $existing = get_term_by('slug', $c['slug'], 'product_cat');
    if ($existing) {
        wp_update_term($existing->term_id, 'product_cat', [
            'name'        => $c['name'],
            'description' => $c['desc'],
        ]);
        $term_id = (int) $existing->term_id;
    } else {
        $res = wp_insert_term($c['name'], 'product_cat', [
            'slug'        => $c['slug'],
            'description' => $c['desc'],
        ]);
        if (is_wp_error($res)) {
            fwrite(STDERR, "Category error ({$c['name']}): " . $res->get_error_message() . "\n");
            exit(1);
        }
        $term_id = (int) $res['term_id'];
    }
    update_term_meta($term_id, 'order', $idx + 1);
    $cat_ids[$c['name']] = $term_id;
    echo "  + Category [{$term_id}]: {$c['name']} ({$c['slug']})\n";
}

// Set 'Nhang trầm' as default WooCommerce product category and remove 'Uncategorized'
update_option('default_product_cat', $cat_ids['Nhang trầm']);
foreach (['uncategorized', 'chua-phan-loai'] as $uncat_slug) {
    $uncat = get_term_by('slug', $uncat_slug, 'product_cat');
    if ($uncat && !in_array((int) $uncat->term_id, array_values($cat_ids), true)) {
        wp_delete_term((int) $uncat->term_id, 'product_cat');
        echo "  - Removed default uncategorized term [{$uncat->term_id}]\n";
    }
}

echo "=== [4/6] Creating 3 Frame Pages + Classic WooCommerce Cart/Checkout Pages ===\n";
function th_upsert_page(string $slug, string $title, string $content, int $menu_order = 0): int {
    $existing = get_page_by_path($slug, OBJECT, 'page');
    $post_data = [
        'post_title'   => $title,
        'post_name'    => $slug,
        'post_content' => $content,
        'post_status'  => 'publish',
        'post_type'    => 'page',
        'menu_order'   => $menu_order,
        'comment_status' => 'closed',
    ];
    if ($existing) {
        $post_data['ID'] = $existing->ID;
        $page_id = wp_update_post($post_data, true);
    } else {
        $page_id = wp_insert_post($post_data, true);
    }
    if (is_wp_error($page_id)) {
        fwrite(STDERR, "Page error ({$title}): " . $page_id->get_error_message() . "\n");
        exit(1);
    }
    update_post_meta($page_id, '_wp_page_template', 'default');
    return (int) $page_id;
}

$home_content = <<<HTML
<p><strong>Showroom Trầm Hương Thanh Hằng:</strong> 64 Cộng Hòa, Phường 4, Quận Tân Bình, TP. Hồ Chí Minh — Hotline: <strong>0824.656.747</strong></p>
<p><em>Lưu ý: Toàn bộ đơn giá hiển thị trên cửa hàng trực tuyến là <strong>Giá giả định mô phỏng đồ án</strong> (website thực tế để trạng thái "Liên hệ").</em></p>
<h2>Sản phẩm trầm hương tiêu biểu</h2>
[products limit="6" columns="3" orderby="menu_order" order="ASC"]
<h2>7 Danh mục sản phẩm thương mại</h2>
[product_categories number="7" columns="4" hide_empty="0"]
HTML;

$contact_content = <<<HTML
<h2>Thông tin liên hệ Cơ sở kinh doanh Trầm Hương Thanh Hằng</h2>
<ul>
  <li><strong>Địa chỉ Showroom:</strong> 64 Cộng Hòa, Phường 4, Quận Tân Bình, TP. Hồ Chí Minh</li>
  <li><strong>Hotline tư vấn:</strong> 0824.656.747</li>
  <li><strong>Giờ mở cửa:</strong> Thứ 2 - Thứ 6: 09:00 - 18:00 | Thứ 7 - Chủ nhật: 09:00 - 17:00</li>
  <li><strong>Kênh bán hàng:</strong> Cửa hàng trực tiếp, Website WordPress/WooCommerce và Fanpage Facebook</li>
</ul>
<p><em>Khung nhúng biểu mẫu Đăng ký tư vấn Odoo 18 CRM (<code>/lead-form-wp</code>) sẽ được kết nối tại Issue 03.</em></p>
HTML;

$home_id     = th_upsert_page('trang-chu', 'Trang chủ', $home_content, 1);
$shop_id     = th_upsert_page('san-pham', 'Sản phẩm', '', 2);
$contact_id  = th_upsert_page('lien-he', 'Liên hệ', $contact_content, 3);
$cart_id     = th_upsert_page('gio-hang', 'Giỏ hàng', '[woocommerce_cart]', 4);
$checkout_id = th_upsert_page('thanh-toan', 'Thanh toán', '[woocommerce_checkout]', 5);

// Remove any duplicate auto-generated English shop/cart/checkout pages if different IDs
foreach (['shop', 'cart', 'checkout'] as $old_slug) {
    $old_p = get_page_by_path($old_slug, OBJECT, 'page');
    if ($old_p && !in_array((int) $old_p->ID, [$home_id, $shop_id, $contact_id, $cart_id, $checkout_id], true)) {
        wp_delete_post($old_p->ID, true);
    }
}

update_option('show_on_front', 'page');
update_option('page_on_front', $home_id);
update_option('woocommerce_shop_page_id', $shop_id);
update_option('woocommerce_cart_page_id', $cart_id);
update_option('woocommerce_checkout_page_id', $checkout_id);

echo "  + Trang chủ ID={$home_id}, Sản phẩm (Shop) ID={$shop_id}, Liên hệ ID={$contact_id}, Giỏ hàng ID={$cart_id}, Thanh toán ID={$checkout_id}\n";

echo "=== [5/6] Seeding 6 Authentic SKUs from SanPham_TH.xlsx with Real Images ===\n";
function th_import_product_image(string $filepath, string $title, string $sku): int {
    // Reuse existing attachment by meta key if re-running
    $existing = get_posts([
        'post_type'      => 'attachment',
        'posts_per_page' => 1,
        'meta_key'       => '_th_sku_image',
        'meta_value'     => $sku,
        'fields'         => 'ids',
    ]);
    if (!empty($existing)) {
        return (int) $existing[0];
    }
    if (!file_exists($filepath)) {
        fwrite(STDERR, "Missing image file: {$filepath}\n");
        exit(1);
    }

    $upload_dir = wp_upload_dir();
    $ext = pathinfo($filepath, PATHINFO_EXTENSION) ?: 'jpg';
    $filename = sanitize_file_name(strtolower($sku) . '-' . basename($filepath, '.' . $ext) . '.' . $ext);
    $dest = trailingslashit($upload_dir['path']) . $filename;
    if (!copy($filepath, $dest)) {
        fwrite(STDERR, "Failed copying image to {$dest}\n");
        exit(1);
    }
    $filetype = wp_check_filetype($filename, null);
    $attachment = [
        'guid'           => trailingslashit($upload_dir['url']) . $filename,
        'post_mime_type' => $filetype['type'] ?: 'image/jpeg',
        'post_title'     => $title,
        'post_content'   => '',
        'post_status'    => 'inherit',
    ];
    $attach_id = wp_insert_attachment($attachment, $dest);
    $attach_data = wp_generate_attachment_metadata($attach_id, $dest);
    wp_update_attachment_metadata($attach_id, $attach_data);
    update_post_meta($attach_id, '_th_sku_image', $sku);
    update_post_meta($attach_id, '_wp_attachment_image_alt', $title . ' (' . $sku . ')');
    return (int) $attach_id;
}

$products_spec = [
    [
        'sku'   => 'SP-CH-010',
        'name'  => 'Vòng Tay Trầm Nam Bọc Vàng 18K (12 mm)',
        'cat'   => 'Chuỗi hạt trầm',
        'price' => '7900000',
        'uom'   => 'Chuỗi',
        'img'   => '/tmp/th_seed_images/prod-20.jpg',
        'desc'  => 'Vòng tay trầm hương tự nhiên cỡ hạt 12 mm dành cho nam, phối chi tiết bọc vàng 18K sang trọng. Phân phối thương mại chính hãng tại Trầm Hương Thanh Hằng.',
    ],
    [
        'sku'   => 'SP-CH-004',
        'name'  => 'Chuỗi trầm mẫu 108 hạt 6 mm',
        'cat'   => 'Chuỗi hạt trầm',
        'price' => '1150000',
        'uom'   => 'Chuỗi',
        'img'   => '/tmp/th_seed_images/prod-23.jpg',
        'desc'  => 'Chuỗi vòng trầm hương 108 hạt đường kính 6 mm vân dầu tự nhiên, hương trầm dịu nhẹ, thích hợp đeo tay nhiều vòng hoặc làm quà tặng ý nghĩa.',
    ],
    [
        'sku'   => 'SP-NT-001',
        'name'  => 'Nhang cây trầm 100 g',
        'cat'   => 'Nhang trầm',
        'price' => '120000',
        'uom'   => 'Hộp',
        'img'   => '/tmp/th_seed_images/prod-03.jpg',
        'desc'  => 'Nhang cây trầm hương nguyên chất khối lượng 100 g, ít khói, hương thơm thanh khiết dùng dâng hương thờ phụng và thư giãn không gian sống.',
    ],
    [
        'sku'   => 'SP-LX-002',
        'name'  => 'Lư Điện Xông Trầm 1 (Gốm chỉnh nhiệt)',
        'cat'   => 'Lư xông trầm',
        'price' => '690000',
        'uom'   => 'Cái',
        'img'   => '/tmp/th_seed_images/prod-41.jpg',
        'desc'  => 'Lư điện xông trầm chất liệu gốm sứ cao cấp tích hợp bộ điều chỉnh nhiệt độ ổn định, giúp lan tỏa trọn vẹn tinh dầu trầm miếng và bột trầm.',
    ],
    [
        'sku'   => 'SP-CC-001',
        'name'  => 'Cảnh gỗ trầm trưng bày 20 cm',
        'cat'   => 'Cây cảnh trầm',
        'price' => '3500000',
        'uom'   => 'Món',
        'img'   => '/tmp/th_seed_images/prod-34.jpg',
        'desc'  => 'Cảnh gỗ trầm hương tự nhiên kích thước 20 cm dáng mỹ thuật độc bản, thích hợp trưng bày bàn trà, phòng khách hoặc phòng làm việc.',
    ],
    [
        'sku'   => 'SP-TP-001',
        'name'  => 'Tượng Phật gỗ trầm 15 cm',
        'cat'   => 'Tượng Phật trầm',
        'price' => '4500000',
        'uom'   => 'Tượng',
        'img'   => '/tmp/th_seed_images/prod-37.jpg',
        'desc'  => 'Tượng Phật gỗ trầm hương cao 15 cm tuyển chọn từ phôi trầm vân đẹp, tôn nghiêm và tỏa hương trầm ấm nhẹ theo thời gian.',
    ],
];

foreach ($products_spec as $order => $item) {
    $existing_id = wc_get_product_id_by_sku($item['sku']);
    $product = $existing_id ? wc_get_product($existing_id) : new WC_Product_Simple();
    if (!$product) {
        $product = new WC_Product_Simple();
    }

    $note_short = sprintf(
        '<p><strong>Mã SKU:</strong> <code>%s</code> | <strong>Đơn vị tính:</strong> %s<br><em>* Giá giả định mô phỏng đồ án (website thực tế của Trầm Hương Thanh Hằng để trạng thái "Liên hệ").</em></p>',
        esc_html($item['sku']),
        esc_html($item['uom'])
    );
    $note_long = sprintf(
        '<p>%s</p><p><em>Ghi chú: Giá bán hiển thị (%s ₫) là <strong>Giá giả định mô phỏng đồ án</strong> phục vụ mô phỏng luồng đặt hàng COD tích hợp Odoo 18 CRM (Tiêu chí A4.8).</em></p>',
        esc_html($item['desc']),
        number_format((float) $item['price'], 0, ',', '.')
    );

    $attach_id = th_import_product_image($item['img'], $item['name'], $item['sku']);

    $product->set_name($item['name']);
    $product->set_sku($item['sku']);
    $product->set_status('publish');
    $product->set_catalog_visibility('visible');
    $product->set_regular_price($item['price']);
    $product->set_manage_stock(false);
    $product->set_stock_status('instock');
    $product->set_menu_order($order + 1);
    $product->set_category_ids([$cat_ids[$item['cat']]]);
    $product->set_image_id($attach_id);
    $product->set_short_description($note_short);
    $product->set_description($note_long);
    $saved_id = $product->save();

    echo "  + Product [{$saved_id}] {$item['sku']} | {$item['name']} | {$item['cat']} | {$item['price']} VND | img_id={$attach_id}\n";
}

echo "=== [6/6] Setting Up Primary Navigation Menu & Flushing Permalinks ===\n";
$menu_name = 'Menu Chính Thanh Hằng';
$menu_obj  = wp_get_nav_menu_object($menu_name);
if ($menu_obj) {
    wp_delete_nav_menu($menu_obj->term_id);
}
$menu_id = wp_create_nav_menu($menu_name);
foreach ([$home_id => 'Trang chủ', $shop_id => 'Sản phẩm', $contact_id => 'Liên hệ', $cart_id => 'Giỏ hàng'] as $pid => $label) {
    wp_update_nav_menu_item($menu_id, 0, [
        'menu-item-title'     => $label,
        'menu-item-object'    => 'page',
        'menu-item-object-id' => $pid,
        'menu-item-type'      => 'post_type',
        'menu-item-status'    => 'publish',
    ]);
}
$locations = get_theme_mod('nav_menu_locations', []);
$locations['primary']  = $menu_id;
$locations['handheld'] = $menu_id;
set_theme_mod('nav_menu_locations', $locations);

// Add shop notice banner on archive page noting simulation pricing
add_filter('pre_option_woocommerce_demo_store', '__return_false');
update_option('woocommerce_demo_store', 'yes');
update_option('woocommerce_demo_store_notice', 'Trầm Hương Thanh Hằng (Mô phỏng đồ án CRM Nhóm 06): Giá bán hiển thị là Giá giả định mô phỏng đồ án — Hỗ trợ đặt hàng thanh toán COD (VND).');

global $wp_rewrite;
$wp_rewrite->set_permalink_structure('/%postname%/');
$wp_rewrite->flush_rules(true);

echo "=== COMPLETED ISSUE 01 SEEDING SUCCESSFULLY ===\n";
