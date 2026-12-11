import json
import os
import shutil
import subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CONCEPT_DIR = os.path.join(ROOT, "web_redesign_concept")
WP_IMAGES = os.path.join(ROOT, "wp-theme", "th-storefront-child", "assets", "images")
CONCEPT_IMAGES = os.path.join(CONCEPT_DIR, "assets", "images")
PROD_IMAGES = os.path.join(CONCEPT_IMAGES, "products")
DATA_JS = os.path.join(CONCEPT_DIR, "data", "catalog.js")

ORDERED_CATS = [
    ("nhang-tram", "Nhang trầm", "Không tăm, nụ tháp & nhang vòng mộc tinh khiết", "cat-nhang-tram.jpg"),
    ("chuoi-hat-tram", "Chuỗi hạt trầm", "Vòng tay đơn, chuỗi 108 hạt & trầm bọc vàng", "cat-chuoi-hat-tram.jpg"),
    ("cay-canh-tram", "Cây cảnh trầm", "Tác phẩm trầm cảnh dáng tự nhiên trưng bày bàn trà", "cat-cay-canh-tram.jpg"),
    ("lu-xong-tram", "Lư xông trầm", "Lư gốm men ngọc, đồng đúc & lư điện chỉnh nhiệt", "cat-lu-xong-tram.jpg"),
    ("tram-hut-thuoc", "Trầm hút thuốc", "Dăm xỉa trầm kiến & lát trầm thưởng hương truyền thống", "cat-tram-hut-thuoc.jpg"),
    ("tuong-phat-tram", "Tượng Phật trầm", "Điêu khắc thủ công trên phôi trầm hương tự nhiên", "cat-tuong-phat-tram.jpg"),
    ("tu-dan-go-sua", "Tử đàn & Gỗ sưa", "Chuỗi hạt gỗ sưa đỏ Quảng Bình & tử đàn Ấn Độ", "cat-tu-dan-go-sua.jpg"),
]

PHP_EXPORT = r"""<?php
require '/var/www/html/wp-load.php';
$prods = wc_get_products(['status' => 'publish', 'limit' => -1, 'orderby' => 'menu_order', 'order' => 'ASC']);
$items = [];
foreach ($prods as $p) {
    $id = $p->get_id();
    $terms = get_the_terms($id, 'product_cat');
    $cat_slug = 'khac';
    $cat_name = 'Trầm hương';
    if (!empty($terms) && !is_wp_error($terms)) {
        foreach ($terms as $t) {
            if ($t->slug !== 'uncategorized' && $t->slug !== 'chua-phan-loai') {
                $cat_slug = $t->slug;
                $cat_name = $t->name;
                break;
            }
        }
    }
    $img_id = $p->get_image_id();
    $img_file = $img_id ? (string) get_attached_file($img_id) : '';
    $desc = wp_strip_all_tags($p->get_short_description() ?: $p->get_description());
    $items[] = [
        'id' => $id,
        'sku' => $p->get_sku() ?: ('TH-' . $id),
        'name' => $p->get_name(),
        'price' => (float) $p->get_price(),
        'cat_slug' => $cat_slug,
        'cat_name' => $cat_name,
        'short_desc' => trim($desc),
        'container_img' => $img_file,
    ];
}
echo json_encode($items, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);
"""


def copy_brand_assets():
    os.makedirs(CONCEPT_IMAGES, exist_ok=True)
    os.makedirs(os.path.join(CONCEPT_IMAGES, "categories"), exist_ok=True)
    os.makedirs(PROD_IMAGES, exist_ok=True)
    brand_files = [
        "logo-thanh-hang.png",
        "hero-showroom.jpg",
        "hero-vong-tram.jpg",
        "hero-nhang-tram.jpg",
        "about-showroom.jpg",
        "vietqr-mbbank.jpg",
    ]
    for fn in brand_files:
        src = os.path.join(WP_IMAGES, fn)
        assert os.path.exists(src), f"Missing brand image: {src}"
        shutil.copy2(src, os.path.join(CONCEPT_IMAGES, fn))
    for _, _, _, cat_fn in ORDERED_CATS:
        src = os.path.join(WP_IMAGES, "categories", cat_fn)
        assert os.path.exists(src), f"Missing category image: {src}"
        shutil.copy2(src, os.path.join(CONCEPT_IMAGES, "categories", cat_fn))
    print(f"Copied {len(brand_files) + len(ORDERED_CATS)} brand & category assets.")


def main():
    copy_brand_assets()
    res = subprocess.run(
        ["docker", "exec", "-i", "th_wp_app", "php"],
        input=PHP_EXPORT,
        text=True,
        capture_output=True,
        encoding="utf-8",
    )
    if res.returncode != 0:
        raise RuntimeError(f"PHP export failed: {res.stderr}")
    raw_items = json.loads(res.stdout)
    print(f"Fetched {len(raw_items)} published WooCommerce products.")

    cat_counts = {slug: 0 for slug, _, _, _ in ORDERED_CATS}
    products = []
    for idx, item in enumerate(raw_items):
        sku = item["sku"]
        c_path = item["container_img"]
        ext = os.path.splitext(c_path)[1].lower() or ".jpg"
        local_name = f"{sku.lower()}{ext}"
        local_path = os.path.join(PROD_IMAGES, local_name)
        if c_path:
            cp = subprocess.run(
                ["docker", "cp", f"th_wp_app:{c_path}", local_path],
                capture_output=True,
                text=True,
            )
            if cp.returncode != 0:
                raise RuntimeError(f"docker cp failed for {c_path}: {cp.stderr}")
        assert os.path.exists(local_path) and os.path.getsize(local_path) > 0, f"Missing image for {sku}"

        slug = item["cat_slug"]
        if slug in cat_counts:
            cat_counts[slug] += 1

        short = item["short_desc"]
        if not short:
            short = f"Sản phẩm {item['cat_name'].lower()} tuyển chọn tại Cửa hàng 64 Cộng Hòa, kiểm tra hàng trước khi thanh toán."

        products.append(
            {
                "id": item["id"],
                "sku": sku,
                "name": item["name"],
                "price": int(round(item["price"])),
                "catSlug": slug,
                "catName": item["cat_name"],
                "desc": short,
                "img": f"assets/images/products/{local_name}",
                "featured": idx < 6,
            }
        )

    categories = [
        {
            "slug": slug,
            "name": name,
            "desc": desc,
            "img": f"assets/images/categories/{img_fn}",
            "count": cat_counts.get(slug, 0),
        }
        for slug, name, desc, img_fn in ORDERED_CATS
    ]

    payload = {
        "brand": {
            "name": "Trầm Hương Thanh Hằng",
            "address": "64 Cộng Hòa, Phường 4, Quận Tân Bình, TP. Hồ Chí Minh",
            "hotline": "0824.656.747",
            "hoursWeekday": "Thứ 2 – Thứ 6: 9h00 – 18h00",
            "hoursWeekend": "Thứ 7 – Chủ nhật: 9h00 – 17h00",
            "facebook": "https://www.facebook.com/thanhhangtramhuong",
        },
        "categories": categories,
        "products": products,
    }

    os.makedirs(os.path.dirname(DATA_JS), exist_ok=True)
    with open(DATA_JS, "w", encoding="utf-8") as f:
        f.write("// Dữ liệu 36 sản phẩm & 7 nhóm hàng thật của Trầm Hương Thanh Hằng\n")
        f.write("window.TH_CATALOG = ")
        json.dump(payload, f, ensure_ascii=False, indent=2)
        f.write(";\n")

    print(f"Wrote {DATA_JS} ({len(products)} products, {len(categories)} categories).")
    print("Category breakdown:", [(c["slug"], c["count"]) for c in categories])


if __name__ == "__main__":
    main()
