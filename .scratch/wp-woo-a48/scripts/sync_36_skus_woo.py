#!/usr/bin/env python3
"""
Idempotent sync of all 36 SKUs from SanPham_TH.xlsx + real product images
from Hinh_Anh_SanPham_ToiUu/ into WooCommerce inside container th_wp_app.

Rules:
- Preserves the 6 existing featured SKUs & their prices (menu_order 1..6).
- Upserts the remaining 30 SKUs matched by SKU (zero duplicates).
- Maps all 11 Odoo categories (`TH - ...`) into exact 7 WooCommerce categories:
  Nhang trầm (5), Chuỗi hạt trầm (7), Tử đàn & Gỗ sưa (6), Cây cảnh trầm (3),
  Lư xông trầm (12), Trầm hút thuốc (2), Tượng Phật trầm (1).
- Zero writes to Odoo crm_thanhhang.
"""
import json
import os
import re
import subprocess
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
XLSX_PATH = os.path.join(ROOT, "SanPham_TH.xlsx")
IMG_DIR = os.path.join(ROOT, "Hinh_Anh_SanPham_ToiUu")

EXISTING_6_PRICES = {
    "SP-CH-010": 7900000,
    "SP-CH-004": 1150000,
    "SP-NT-001": 120000,
    "SP-LX-002": 690000,
    "SP-CC-001": 3500000,
    "SP-TP-001": 4500000,
}

FEATURED_ORDER = [
    "SP-CH-010",
    "SP-CH-004",
    "SP-NT-001",
    "SP-LX-002",
    "SP-CC-001",
    "SP-TP-001",
]

CAT_MAP = {
    "TH - Nhang - Trầm": "nhang-tram",
    "TH - Nhang - Đàn hương": "nhang-tram",
    "TH - Chuỗi - Trầm": "chuoi-hat-tram",
    "TH - Chuỗi - Gỗ sưa": "tu-dan-go-sua",
    "TH - Chuỗi - Gỗ tử đàn": "tu-dan-go-sua",
    "TH - Cây cảnh - Cảnh gỗ trầm": "cay-canh-tram",
    "TH - Lư xông - Gốm": "lu-xong-tram",
    "TH - Lư xông - Hợp kim": "lu-xong-tram",
    "TH - Lư xông - Điện": "lu-xong-tram",
    "TH - Trầm hút thuốc": "tram-hut-thuoc",
    "TH - Tượng - Gỗ trầm": "tuong-phat-tram",
}

SKU_IMAGE_MAP = {
    # Nhang trầm (5)
    "SP-NT-001": "prod-03.jpg",
    "SP-NT-002": "prod-10.jpg",
    "SP-NT-003": "prod-12.jpg",
    "SP-NT-004": "prod-09.jpg",
    "SP-ND-001": "prod-05.jpg",
    # Chuỗi hạt trầm (7)
    "SP-CH-010": "prod-20.jpg",
    "SP-CH-004": "prod-23.jpg",
    "SP-CH-001": "prod-18.jpg",
    "SP-CH-009": "prod-24.jpg",
    "SP-CH-011": "prod-21.jpg",
    "SP-CH-012": "prod-17.jpg",
    "SP-CH-013": "prod-22.jpg",
    # Tử đàn & Gỗ sưa (6)
    "SP-CH-002": "prod-46.jpg",
    "SP-CH-003": "prod-19.jpg",
    "SP-CH-005": "prod-22.jpg",
    "SP-CH-006": "prod-19.jpg",
    "SP-CH-007": "prod-25.jpg",
    "SP-CH-008": "prod-26.jpg",
    # Cây cảnh trầm (3)
    "SP-CC-001": "prod-34.jpg",
    "SP-CC-002": "prod-33.jpg",
    "SP-CC-003": "prod-38.jpg",
    # Lư xông trầm (12)
    "SP-LX-001": "prod-39.jpg",
    "SP-LX-002": "prod-41.jpg",
    "SP-LX-003": "prod-43.jpg",
    "SP-LX-004": "prod-10.jpg",
    "SP-LX-005": "prod-42.jpg",
    "SP-LX-006": "prod-39.jpg",
    "SP-LX-007": "prod-44.jpg",
    "SP-LX-008": "prod-40.jpg",
    "SP-LX-009": "prod-14.jpg",
    "SP-LX-010": "prod-02.jpg",
    "SP-LX-011": "prod-11.jpg",
    "SP-LX-012": "prod-15.jpg",
    # Trầm hút thuốc (2)
    "SP-HT-001": "prod-29.jpg",
    "SP-HT-002": "prod-45.jpg",
    # Tượng Phật trầm (1)
    "SP-TP-001": "prod-37.jpg",
}


def read_xlsx(path):
    with zipfile.ZipFile(path) as z:
        ss = []
        if "xl/sharedStrings.xml" in z.namelist():
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
            for si in root.findall("s:si", ns):
                ss.append("".join(t.text or "" for t in si.findall(".//s:t", ns)))
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        rows = []
        for row in sheet.findall(".//s:sheetData/s:row", ns):
            vals = {}
            for c in row.findall("s:c", ns):
                ref = c.attrib.get("r", "")
                col = re.match(r"[A-Z]+", ref).group(0)
                idx = 0
                for ch in col:
                    idx = idx * 26 + (ord(ch) - 64)
                t = c.attrib.get("t")
                v = c.find("s:v", ns)
                if t == "s" and v is not None:
                    val = ss[int(v.text)]
                elif t == "inlineStr":
                    is_el = c.find("s:is", ns)
                    val = "".join(x.text or "" for x in is_el.findall(".//s:t", ns)) if is_el is not None else ""
                elif v is not None:
                    val = v.text
                else:
                    val = ""
                vals[idx] = val
            if vals:
                max_c = max(vals)
                rows.append([vals.get(i, "") for i in range(1, max_c + 1)])
        return rows


def compute_price(sku, list_price, std_price):
    if sku in EXISTING_6_PRICES:
        return EXISTING_6_PRICES[sku]
    lp = int(round(float(list_price or 0)))
    if lp > 0:
        return lp
    sp = float(std_price or 0)
    raw = sp * 1.7
    return int(round(raw / 10000.0) * 10000)


def main():
    rows = read_xlsx(XLSX_PATH)
    headers = rows[0]
    idx = {h: i for i, h in enumerate(headers)}
    products = []
    for r in rows[1:]:
        sku = r[idx["default_code"]].strip()
        name = r[idx["name"]].strip()
        uom = r[idx["uom_id"]].strip()
        odoo_cat = r[idx["categ_id"]].strip()
        cat_slug = CAT_MAP[odoo_cat]
        price = compute_price(sku, r[idx["list_price"]], r[idx["standard_price"]])
        img_file = SKU_IMAGE_MAP[sku]
        assert os.path.exists(os.path.join(IMG_DIR, img_file)), f"Missing {img_file}"
        products.append(
            {
                "sku": sku,
                "name": name,
                "uom": uom,
                "odoo_cat": odoo_cat,
                "cat_slug": cat_slug,
                "price": str(price),
                "img_file": img_file,
                "preserve_existing": sku in EXISTING_6_PRICES,
            }
        )

    # Sort so the 6 featured SKUs keep menu_order 1..6, then remaining 30 by SKU
    def sort_key(item):
        if item["sku"] in FEATURED_ORDER:
            return (0, FEATURED_ORDER.index(item["sku"]), item["sku"])
        return (1, 0, item["sku"])

    products.sort(key=sort_key)
    for i, item in enumerate(products, 1):
        item["menu_order"] = i

    print(f"Prepared {len(products)} SKUs from SanPham_TH.xlsx.")

    # Copy images into container /tmp/th_seed_images
    subprocess.run(["docker", "exec", "th_wp_app", "mkdir", "-p", "/tmp/th_seed_images"], check=True)
    needed_imgs = sorted({p["img_file"] for p in products})
    for fn in needed_imgs:
        src = os.path.join(IMG_DIR, fn)
        subprocess.run(["docker", "cp", src, f"th_wp_app:/tmp/th_seed_images/{fn}"], check=True)
    print(f"Copied {len(needed_imgs)} unique images into th_wp_app:/tmp/th_seed_images/.")

    payload_path = os.path.join(os.path.dirname(__file__), "products_36.json")
    with open(payload_path, "w", encoding="utf-8") as f:
        json.dump(products, f, ensure_ascii=False, indent=2)
    subprocess.run(["docker", "cp", payload_path, "th_wp_app:/tmp/products_36.json"], check=True)

    php_script = r"""<?php
require '/var/www/html/wp-load.php';
require_once ABSPATH . 'wp-admin/includes/image.php';
require_once ABSPATH . 'wp-admin/includes/file.php';
require_once ABSPATH . 'wp-admin/includes/media.php';

$items = json_decode(file_get_contents('/tmp/products_36.json'), true);
if (!is_array($items) || count($items) !== 36) {
    fwrite(STDERR, "Invalid payload count\n");
    exit(1);
}

// Build category slug -> term_id map
$cat_map = [];
foreach (get_terms(['taxonomy' => 'product_cat', 'hide_empty' => false]) as $t) {
    $cat_map[$t->slug] = (int) $t->term_id;
}

function th_get_or_import_image($filepath, $title, $sku) {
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
    $upload_dir = wp_upload_dir();
    $ext = pathinfo($filepath, PATHINFO_EXTENSION) ?: 'jpg';
    $filename = sanitize_file_name(strtolower($sku) . '-' . basename($filepath, '.' . $ext) . '.' . $ext);
    $dest = trailingslashit($upload_dir['path']) . $filename;
    if (!copy($filepath, $dest)) {
        fwrite(STDERR, "Failed copy {$filepath} -> {$dest}\n");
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

$created = 0;
$kept = 0;
foreach ($items as $item) {
    $sku = $item['sku'];
    $existing_id = wc_get_product_id_by_sku($sku);
    if ($existing_id && !empty($item['preserve_existing'])) {
        $p = wc_get_product($existing_id);
        $p->set_menu_order((int) $item['menu_order']);
        $p->set_category_ids([$cat_map[$item['cat_slug']]]);
        $p->save();
        $kept++;
        echo "  = KEPT  [{$existing_id}] {$sku} | {$item['price']} VND | {$item['cat_slug']}\n";
        continue;
    }

    $product = $existing_id ? wc_get_product($existing_id) : new WC_Product_Simple();
    $img_path = '/tmp/th_seed_images/' . $item['img_file'];
    $attach_id = th_get_or_import_image($img_path, $item['name'], $sku);

    $note_short = sprintf(
        '<p><strong>Mã SKU:</strong> <code>%s</code> | <strong>Đơn vị tính:</strong> %s<br><em>* Giá bán giả định mô phỏng đồ án (website thực tế của Trầm Hương Thanh Hằng để trạng thái "Liên hệ").</em></p>',
        esc_html($sku),
        esc_html($item['uom'])
    );
    $note_long = sprintf(
        '<p>%s — Phân phối thương mại chính hãng tại Cơ sở kinh doanh Trầm Hương Thanh Hằng (64 Cộng Hòa, Tân Bình, TP.HCM). Nhóm Odoo: %s.</p><p><em>Ghi chú: Giá bán hiển thị (%s ₫) là <strong>Giá bán giả định mô phỏng đồ án</strong> phục vụ mô phỏng đặt hàng COD tích hợp Odoo 18 CRM (A4.8).</em></p>',
        esc_html($item['name']),
        esc_html($item['odoo_cat']),
        number_format((float) $item['price'], 0, ',', '.')
    );

    $product->set_name($item['name']);
    $product->set_sku($sku);
    $product->set_status('publish');
    $product->set_catalog_visibility('visible');
    $product->set_regular_price($item['price']);
    $product->set_manage_stock(false);
    $product->set_stock_status('instock');
    $product->set_menu_order((int) $item['menu_order']);
    $product->set_category_ids([$cat_map[$item['cat_slug']]]);
    $product->set_image_id($attach_id);
    $product->set_short_description($note_short);
    $product->set_description($note_long);
    $saved_id = $product->save();
    $created++;
    echo "  + SYNC  [{$saved_id}] {$sku} | {$item['price']} VND | {$item['cat_slug']} | img={$attach_id}\n";
}

// Recount product_cat terms cleanly
$term_ids = array_values($cat_map);
wp_update_term_count_now($term_ids, 'product_cat');
if (function_exists('wc_delete_product_transients')) {
    wc_delete_product_transients();
}

echo "\n=== FINAL CATEGORY COUNTS ===\n";
$total = 0;
foreach (get_terms(['taxonomy' => 'product_cat', 'hide_empty' => false, 'orderby' => 'term_id']) as $t) {
    echo "  {$t->name} ({$t->slug}): {$t->count}\n";
    $total += (int) $t->count;
}
$all_p = wc_get_products(['status' => 'publish', 'limit' => -1]);
echo "TOTAL PUBLISHED PRODUCTS: " . count($all_p) . " (sum cats={$total}, kept={$kept}, synced={$created})\n";
"""
    proc = subprocess.run(
        ["docker", "exec", "-i", "th_wp_app", "php"],
        input=php_script,
        text=True,
        encoding="utf-8",
        check=True,
    )
    os.remove(payload_path)


if __name__ == "__main__":
    main()
