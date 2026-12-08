# -*- coding: utf-8 -*-
"""
Cổng nghiệm thu tổng hợp (Phần D) cho đợt rà soát & sửa triệt để Chương 1 – Chương 2:
1. Zero-Leak & Clean-Text Check trên toàn bộ XML của output_baocao/Report - Nhóm 06.docx.
2. Odoo Live Audit Check (xác nhận 5 chỉnh sửa Phần A & bảo toàn 100% dữ liệu thật).
3. Image Check (liệt kê toàn bộ ảnh Chương 1 & Chương 2 kèm kích thước px, KB).
"""

import json
import re
import sys
import urllib.request
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
import io

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
OUT_DIR = BASE_DIR / "output_baocao"
DOCX_PATH = OUT_DIR / "Report - Nhóm 06.docx"

FORBIDDEN_ALL = [
    # Từ cấm mẫu cũ & phạm vi
    "IELTS", "Nhóm 3", "Nhom3", "Nhom 3", "NHÓM: 3",
    "Hoàng Phương Nhật Nam", "Chu Thị Cẩm Tú", "Lê Minh Đức", "Nguyễn Đức Duy",
    "signatureofyouth", "Manufacturing", "EC213.Q12", "Outlook", "Entra", "Exchange Online",
    "BOM", "MRP", "gia công", "xâu chuỗi", "đặt cọc", "học viên", "tuyển sinh", "khóa học",
    # Tên sai & dấu vết debug/code
    "La Vĩ", "cleanup_warnings", "LAB-API", "STRICT READ-ONLY", "STRICT_READ_ONLY",
    "has_custom_avatar", "use_leads_enabled", "UID [", "uid=",
    "external_layout_bold", "Is Won = True", "Chưa chỉ định trưởng nhóm",
    "Giá cao / Vượt ngân sách,",
]


def fail(msg):
    print(f"[FAIL] {msg}")
    sys.exit(1)


def load_env():
    env = {}
    for ln in (BASE_DIR / ".env").read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if ln and not ln.startswith("#") and "=" in ln:
            k, v = ln.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def check_clean_docx():
    if not DOCX_PATH.exists():
        fail(f"Missing {DOCX_PATH}")
    with zipfile.ZipFile(DOCX_PATH, "r") as z:
        hits = []
        for fn in z.namelist():
            if not (fn.endswith(".xml") or fn.endswith(".rels")):
                continue
            raw = z.read(fn).decode("utf-8", errors="ignore")
            target = " ".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", raw)) if fn.startswith("word/") else raw
            for term in FORBIDDEN_ALL:
                if re.search(re.escape(term), target, flags=re.IGNORECASE):
                    hits.append((fn, term))
        if hits:
            fail(f"Clean-Text / Zero-Leak violations found: {hits}")
    print(f"[PASS 1/3] Zero-Leak & Clean-Text Check on {DOCX_PATH.name}: 0 hits across {len(FORBIDDEN_ALL)} forbidden patterns.")


def check_odoo_live():
    env = load_env()
    url = env["ODOO_URL"].rstrip("/") + "/jsonrpc"
    db = env["ODOO_DB"]
    sec = env.get("ODOO_API_KEY") or env["ODOO_ADMIN_PASSWORD"]

    def rpc(service, method, args):
        payload = json.dumps({"jsonrpc": "2.0", "method": "call", "params": {"service": service, "method": method, "args": args}, "id": 1}).encode()
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json", "User-Agent": "OverhaulVerify/1.0"})
        res = json.loads(urllib.request.urlopen(req, timeout=20).read().decode())
        if "error" in res:
            raise RuntimeError(res["error"])
        return res["result"]

    uid = rpc("common", "authenticate", [db, env["ODOO_ADMIN_EMAIL"], sec, {}])
    def kw(m, fn, args, opt=None):
        return rpc("object", "execute_kw", [db, uid, sec, m, fn, args, opt or {}])

    total_leads = kw("crm.lead", "search_count", [[]], {"context": {"active_test": False}})
    ch_leads = kw("crm.lead", "search_count", [[["name", "ilike", "[CH-"]]], {"context": {"active_test": False}})
    lab_leads = kw("crm.lead", "search_count", [["|", ["name", "ilike", "LAB"], ["name", "ilike", "TEST"]]], {"context": {"active_test": False}})
    kh_partners = kw("res.partner", "search_count", [[["ref", "=like", "KH-%"]]], {"context": {"active_test": False}})
    lab_partners = kw("res.partner", "search_count", [["|", ["name", "ilike", "LAB"], ["name", "ilike", "TEST"]]], {"context": {"active_test": False}})
    skus = kw("product.template", "search_count", [[["default_code", "=like", "SP-%"]]], {"context": {"active_test": False}})
    sos = kw("sale.order", "search_count", [[]])

    assert total_leads == 21 and ch_leads == 21 and lab_leads == 0, (total_leads, ch_leads, lab_leads)
    assert kh_partners == 18 and lab_partners == 0, (kh_partners, lab_partners)
    assert skus == 36 and sos == 7, (skus, sos)

    params = {p["key"]: p["value"] for p in kw("ir.config_parameter", "search_read", [[["key", "in", ["web.base.url", "web.base.url.freeze"]]]], {"fields": ["key", "value"]})}
    assert params.get("web.base.url") == "https://odoo.tramhuongthanhhang.me", params
    assert params.get("web.base.url.freeze") == "True", params

    users = kw("res.users", "search_read", [[["id", "in", [2, 6, 7, 8]]]], {"fields": ["id", "name", "tz", "groups_id"], "order": "id asc"})
    assert all(u["tz"] == "Asia/Ho_Chi_Minh" for u in users), users
    all_gids = sorted({g for u in users for g in u["groups_id"]})
    gmap = {g["id"]: g["full_name"] for g in kw("res.groups", "search_read", [[["id", "in", all_gids]]], {"fields": ["full_name"]})}
    umap = {u["id"]: {gmap[g] for g in u["groups_id"] if g in gmap} for u in users}

    assert "Administration / Settings" in umap[2]
    assert "Sales / Administrator" in umap[6] and "Invoicing / Invoicing" in umap[6]
    assert "Invoicing / Administrator" not in umap[6] and "Employees / Administrator" not in umap[6] and "Administration / Settings" not in umap[6]
    for uid_chk in (7, 8):
        assert "Sales / User: All Documents" in umap[uid_chk]
        assert "Sales / Administrator" not in umap[uid_chk]
        assert "Invoicing / Invoicing" not in umap[uid_chk]
        assert "Employees / Administrator" not in umap[uid_chk]
        assert "Administration / Settings" not in umap[uid_chk]

    teams = kw("crm.team", "search_read", [[]], {"fields": ["id", "name", "user_id"], "order": "id asc"})
    assert all(bool(t["user_id"]) for t in teams), teams
    lr4 = kw("crm.lost.reason", "search_read", [[["id", "=", 4]]], {"fields": ["name"], "context": {"active_test": False}})[0]
    assert lr4["name"] == "Giá cao / Vượt ngân sách", lr4

    print("[PASS 2/3] Odoo Live Audit Check:")
    print(f"           crm.lead=21 (0 [LAB-API]), res.partner(KH)=18 (0 [LAB-API]), SKU=36, sale.order=7")
    print(f"           web.base.url={params['web.base.url']} (freeze={params['web.base.url.freeze']}), all 4 users tz=Asia/Ho_Chi_Minh")
    print("           RBAC least privilege verified (uid=2 Full Admin, uid=6 Sales Admin+Billing, uid=7 & uid=8 Sales User All Docs+Contacts)")
    print(f"           Sales Teams leaders: {[(t['name'], t['user_id'][1]) for t in teams]} | Lost Reason 4: {lr4['name']!r}")


def list_docx_images():
    NS = {
        "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
        "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    }
    R_EMBED = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"
    with zipfile.ZipFile(DOCX_PATH, "r") as z:
        rels = {el.attrib["Id"]: el.attrib["Target"] for el in ET.fromstring(z.read("word/_rels/document.xml.rels"))}
        doc_root = ET.fromstring(z.read("word/document.xml"))
        paras = doc_root.findall(".//w:body/w:p", NS)
        figs = []
        last_media = None
        for p in paras:
            blips = p.findall(".//a:blip", NS)
            if blips:
                rid = blips[0].attrib.get(R_EMBED)
                if rid in rels:
                    last_media = rels[rid]
            pPr = p.find("w:pPr", NS)
            pStyle = pPr.find("w:pStyle", NS) if pPr is not None else None
            st_val = pStyle.attrib.get("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val") if pStyle is not None else ""
            txt = "".join(t.text for t in p.findall(".//w:t", NS) if t.text).strip()
            if st_val == "Caption" and txt.startswith("Hình ") and last_media:
                target = "word/" + last_media.lstrip("/")
                data = z.read(target)
                with Image.open(io.BytesIO(data)) as im:
                    figs.append((txt, last_media, im.size[0], im.size[1], len(data) / 1024.0))
                last_media = None

    print(f"[PASS 3/3] Embedded Figures Check ({len(figs)} figures in {DOCX_PATH.name}):")
    for cap, media, w, h, kb in figs:
        print(f"           - {w}x{h}px | {kb:6.1f} KB | {media} | {cap}")
    assert len(figs) == 24, f"Expected 24 figures (2 Ch1 + 22 Ch2), found {len(figs)}"


def main():
    check_clean_docx()
    check_odoo_live()
    list_docx_images()
    print("[SUCCESS] ALL PART D VERIFICATION GATES PASSED 100%.")


if __name__ == "__main__":
    main()
