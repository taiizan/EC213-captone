#!/usr/bin/env python3
"""
Tạo bản DB gốc SẠCH `crm_thanhhang_base_c1_c8` (CHỈ app chuẩn Odoo 18 Community, 0 addon ngoài):
1. Clone `crm_thanhhang` -> `crm_thanhhang_base_c1_c8` trong PostgreSQL + copy filestore.
2. Gỡ sạch 2 module custom (`th_crm_social_report`, `th_crm_social_webhook`).
3. Cài app chuẩn `project` + tạo dự án `Chăm sóc sau bán & Hỗ trợ khách hàng` (2 cột: Mới tiếp nhận, Đã giải quyết (Solved)) cho C6.
4. Đồng bộ giá bán mô phỏng (`list_price > 0`) cho đủ 36 SKU từ `SanPham_TH.xlsx` + giá WooCommerce.
5. Kiểm tra 0 module `th_crm_*` đang cài -> xuất `backups/crm_thanhhang_base_C1_C8.zip` (SQL + filestore + manifest.json).
6. Xóa DB tạm `crm_thanhhang_base_c1_c8` khỏi PostgreSQL & filestore để hệ thống gọn sạch.
"""
import json
import os
import re
import shutil
import subprocess
import time
import xml.etree.ElementTree as ET
import xmlrpc.client
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TMP_DB = "crm_thanhhang_base_c1_c8"
OUT_ZIP = os.path.join(ROOT, "backups", "crm_thanhhang_base_C1_C8.zip")


def load_env(path):
    env = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def run(cmd, check=True):
    print("+", cmd)
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if check and res.returncode != 0:
        print(res.stdout)
        print(res.stderr)
        raise RuntimeError(f"Command failed ({res.returncode}): {cmd}")
    return res


def read_sku_prices():
    """Đọc giá bán mô phỏng từ SanPham_TH.xlsx (nếu 0 thì fallback giá chuẩn theo nhóm)."""
    xlsx_path = os.path.join(ROOT, "SanPham_TH.xlsx")
    prices = {
        "SP-CH-010": 7900000, "SP-CH-004": 1150000, "SP-NT-001": 120000,
        "SP-LX-002": 690000,  "SP-CC-001": 3500000, "SP-TP-001": 4500000,
    }
    if not os.path.exists(xlsx_path):
        return prices
    with zipfile.ZipFile(xlsx_path) as z:
        ss = []
        if "xl/sharedStrings.xml" in z.namelist():
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
            for si in root.findall("s:si", ns):
                ss.append("".join(t.text or "" for t in si.findall(".//s:t", ns)))
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        header = {}
        for r_idx, row in enumerate(sheet.findall(".//s:sheetData/s:row", ns)):
            vals = {}
            for c in row.findall("s:c", ns):
                col = re.match(r"[A-Z]+", c.attrib.get("r", "")).group(0)
                t = c.attrib.get("t")
                v = c.find("s:v", ns)
                if v is None or v.text is None:
                    continue
                vals[col] = ss[int(v.text)] if t == "s" else v.text
            if r_idx == 0:
                header = {v.strip().lower(): k for k, v in vals.items()}
                continue
            sku_col = next((col for name, col in header.items() if "mã" in name or "sku" in name or "reference" in name), "A")
            price_col = next((col for name, col in header.items() if "giá bán" in name or "list_price" in name or "đơn giá" in name), None)
            sku = str(vals.get(sku_col, "")).strip()
            if sku.startswith("SP-") and sku not in prices:
                raw_p = 0.0
                if price_col and price_col in vals:
                    try:
                        raw_p = float(str(vals[price_col]).replace(",", "").strip())
                    except ValueError:
                        raw_p = 0.0
                if raw_p > 0:
                    prices[sku] = raw_p
    return prices


def fallback_price(sku: str) -> float:
    if sku.startswith("SP-NT-") or sku.startswith("SP-ND-"):
        return 120000.0
    if sku.startswith("SP-CH-"):
        return 850000.0
    if sku.startswith("SP-LX-"):
        return 550000.0
    if sku.startswith("SP-CC-"):
        return 3200000.0
    if sku.startswith("SP-TP-"):
        return 4500000.0
    if sku.startswith("SP-HT-"):
        return 250000.0
    return 350000.0


def main():
    env = load_env(os.path.join(ROOT, ".env"))
    url = env.get("ODOO_LOCAL_URL") or "http://localhost:8069"
    user = env["ODOO_ADMIN_EMAIL"]
    pwd = env["ODOO_ADMIN_PASSWORD"]

    # 1. Drop nếu tồn tại & clone DB bằng pg_dump | psql (an toàn dù crm_thanhhang đang có connection)
    run(f'docker exec odoo_crm_db psql -U odoo -d postgres -c "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = \'{TMP_DB}\';"', check=False)
    run(f'docker exec odoo_crm_db psql -U odoo -d postgres -c "DROP DATABASE IF EXISTS {TMP_DB};"')
    run(f'docker exec odoo_crm_db psql -U odoo -d postgres -c "CREATE DATABASE {TMP_DB} OWNER odoo;"')
    run(f'docker exec odoo_crm_db sh -c "pg_dump -U odoo --no-owner crm_thanhhang | psql -U odoo -d {TMP_DB} > /dev/null"')
    run(f'docker exec odoo_crm_web sh -c "rm -rf /var/lib/odoo/filestore/{TMP_DB} && cp -r /var/lib/odoo/filestore/crm_thanhhang /var/lib/odoo/filestore/{TMP_DB}"')

    # 2. Kết nối XML-RPC vào TMP_DB bằng admin password
    time.sleep(2)
    common = xmlrpc.client.ServerProxy(f"{url}/xmlrpc/2/common")
    uid = common.authenticate(TMP_DB, user, pwd, {})
    assert uid, f"Cannot authenticate to {TMP_DB}"
    obj = xmlrpc.client.ServerProxy(f"{url}/xmlrpc/2/object", allow_none=True)
    call = lambda m, fn, *a, **kw: obj.execute_kw(TMP_DB, uid, pwd, m, fn, list(a), kw)

    # 3. Gỡ 2 module custom (report trước vì depends webhook)
    for mod_name in ("th_crm_social_report", "th_crm_social_webhook"):
        mids = call("ir.module.module", "search", [("name", "=", mod_name), ("state", "=", "installed")])
        if mids:
            print(f"Uninstalling custom module: {mod_name}")
            call("ir.module.module", "button_immediate_uninstall", mids)

    # 4. Cài app chuẩn `project` (cho C6 tương đương Helpdesk)
    proj_ids = call("ir.module.module", "search", [("name", "=", "project"), ("state", "!=", "installed")])
    if proj_ids:
        print("Installing standard app: project")
        call("ir.module.module", "button_immediate_install", proj_ids)

    # Tạo dự án CSKH + 2 cột (Mới tiếp nhận, Đã giải quyết (Solved))
    existing_p = call("project.project", "search", [("name", "=", "Chăm sóc sau bán & Hỗ trợ khách hàng")], limit=1)
    if existing_p:
        pid = existing_p[0]
    else:
        pid = call("project.project", "create", {"name": "Chăm sóc sau bán & Hỗ trợ khách hàng"})
    for seq, st_name, fold in [(10, "Mới tiếp nhận", False), (20, "Đã giải quyết (Solved)", True)]:
        st_ids = call("project.task.type", "search", [("name", "=", st_name)], limit=1)
        if st_ids:
            call("project.task.type", "write", st_ids, {"project_ids": [(4, pid)]})
        else:
            call("project.task.type", "create", {"name": st_name, "sequence": seq, "fold": fold, "project_ids": [(4, pid)]})

    # 5. Đồng bộ list_price > 0 cho đủ 36 SKU
    sku_prices = read_sku_prices()
    prods = call("product.template", "search_read", [("default_code", "like", "SP-")], fields=["id", "default_code", "list_price"])
    fixed_cnt = 0
    for p in prods:
        if (p["list_price"] or 0) <= 0:
            code = p["default_code"]
            new_p = sku_prices.get(code) or fallback_price(code)
            call("product.template", "write", [p["id"]], {"list_price": new_p})
            fixed_cnt += 1
    print(f"Synced list_price > 0 for {fixed_cnt} SKUs on {TMP_DB}")

    # 6. Xác nhận 0 module th_crm_* đang cài
    leftover = call("ir.module.module", "search_read", [("name", "like", "th_crm_%"), ("state", "=", "installed")], fields=["name"])
    assert len(leftover) == 0, f"Custom modules still installed: {leftover}"
    print("VERIFIED: 0 custom th_crm_* modules installed on base DB!")

    # 7. Xuất ZIP backup chuẩn (dump.sql + manifest.json + filestore/)
    stage = os.path.join(ROOT, "backups", "_stage_base_c1_c8")
    if os.path.exists(stage):
        shutil.rmtree(stage)
    os.makedirs(os.path.join(stage, "filestore"), exist_ok=True)
    run(f'docker exec odoo_crm_db sh -c "pg_dump -U odoo --no-owner --format=plain {TMP_DB} > /tmp/base_dump.sql"')
    run(f'docker cp odoo_crm_db:/tmp/base_dump.sql "{os.path.join(stage, "dump.sql")}"')
    run(f'docker cp odoo_crm_web:/var/lib/odoo/filestore/{TMP_DB}/. "{os.path.join(stage, "filestore")}"')

    manifest = {
        "odoo_dump": "1",
        "db_name": TMP_DB,
        "version": "18.0",
        "pg_version": "16",
        "note": "Clean Odoo 18 Community base DB for C1-C8 (0 custom addons, A1-A2 + 36 SKUs + Project)",
    }
    with open(os.path.join(stage, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    with zipfile.ZipFile(OUT_ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for r, _, files in os.walk(stage):
            for fn in files:
                full = os.path.join(r, fn)
                z.write(full, os.path.relpath(full, stage))

    with zipfile.ZipFile(OUT_ZIP) as z:
        assert z.testzip() is None, "Corrupt ZIP!"
        assert "dump.sql" in z.namelist()
        print(f"EXPORTED CLEAN BASE ZIP: {OUT_ZIP} ({os.path.getsize(OUT_ZIP)/1048576:.2f} MB, {len(z.namelist())} entries)")

    # 8. Dọn dẹp DB tạm & stage
    shutil.rmtree(stage)
    run('docker exec odoo_crm_db rm -f /tmp/base_dump.sql')
    run(f'docker exec odoo_crm_db psql -U odoo -d postgres -c "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = \'{TMP_DB}\';"', check=False)
    run(f'docker exec odoo_crm_db psql -U odoo -d postgres -c "DROP DATABASE IF EXISTS {TMP_DB};"')
    run(f'docker exec odoo_crm_web rm -rf /var/lib/odoo/filestore/{TMP_DB}')
    print("Cleaned up temporary DB & staging folder. DONE!")


if __name__ == "__main__":
    main()
