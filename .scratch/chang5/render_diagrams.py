# -*- coding: utf-8 -*-
"""Tạo sơ đồ tổ chức B1.2 và xuất PNG độ phân giải cao từ file BPMN B2 chuẩn Camunda."""

import os
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

BASE_DIR = Path(r"C:\Users\NHAN TAI\odoo crm thanh hằng")
BPMN_PATH = BASE_DIR / "output_baocao" / "Nhom06_QuyTrinh_TuVanBanHang.bpmn"
BPMN_PNG_OUT = BASE_DIR / "output_baocao" / "Nhom06_QuyTrinh_TuVanBanHang.png"
SHOT_DIR = BASE_DIR / "output_baocao" / "screenshots" / "chang5"
ORG_PNG_OUT = SHOT_DIR / "b1_org_chart.png"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


ORG_HTML = """<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8"/>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: "Times New Roman", "Segoe UI", serif;
    background: #ffffff;
    width: 1480px;
    padding: 36px 40px 40px 40px;
    color: #1f2937;
  }
  .wrap {
    border: 2px solid #e5e7eb;
    border-radius: 14px;
    padding: 28px 28px 34px 28px;
    background: #ffffff;
  }
  .title {
    text-align: center;
    font-size: 26px;
    font-weight: 700;
    color: #8F1D18;
    margin-bottom: 6px;
    text-transform: uppercase;
    letter-spacing: 0.4px;
  }
  .subtitle {
    text-align: center;
    font-size: 15px;
    color: #4b5563;
    margin-bottom: 28px;
  }
  .tree {
    display: flex;
    flex-direction: column;
    align-items: center;
  }
  .root-box {
    width: 440px;
    background: #8F1D18;
    color: #ffffff;
    border-radius: 10px;
    padding: 16px 20px;
    text-align: center;
    box-shadow: 0 4px 12px rgba(143, 29, 24, 0.18);
  }
  .root-dept {
    font-size: 19px;
    font-weight: 700;
    margin-bottom: 4px;
  }
  .root-user {
    font-size: 16px;
    font-weight: 600;
    color: #fef3c7;
  }
  .root-role {
    font-size: 14px;
    margin-top: 6px;
    color: #f3f4f6;
  }
  .vline {
    width: 3px;
    height: 30px;
    background: #8F1D18;
  }
  .hline-wrap {
    width: 960px;
    height: 30px;
    position: relative;
  }
  .hline {
    position: absolute;
    top: 0;
    left: 150px;
    right: 150px;
    height: 3px;
    background: #8F1D18;
  }
  .branch-v {
    position: absolute;
    top: 0;
    width: 3px;
    height: 30px;
    background: #8F1D18;
  }
  .branch-v.b1 { left: 150px; }
  .branch-v.b2 { left: 50%; transform: translateX(-1.5px); }
  .branch-v.b3 { right: 150px; }

  .depts {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 28px;
    width: 100%;
    max-width: 1340px;
  }
  .card {
    border: 2px solid #8F1D18;
    border-radius: 10px;
    overflow: hidden;
    background: #fffdfb;
  }
  .card-head {
    background: #fdf2f2;
    border-bottom: 1.5px solid #e5b8b6;
    padding: 12px 16px;
    text-align: center;
  }
  .card-dept {
    font-size: 18px;
    font-weight: 700;
    color: #8F1D18;
  }
  .card-body {
    padding: 16px 18px;
    font-size: 15px;
    line-height: 1.55;
  }
  .pill {
    display: inline-block;
    background: #f3f4f6;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    padding: 3px 9px;
    font-size: 13.5px;
    font-weight: 700;
    color: #111827;
    margin-bottom: 8px;
  }
  .kv { margin-bottom: 5px; }
  .k { font-weight: 700; color: #374151; }
</style>
</head>
<body>
  <div class="wrap">
    <div class="title">Sơ đồ Tổ chức &amp; Phân quyền CRM - Trầm Hương Thanh Hằng</div>
    <div class="subtitle">Khớp 4 phòng ban (Employees &gt; Departments) và 4 tài khoản trên cơ sở dữ liệu Odoo 18 crm_thanhhang</div>
    <div class="tree">
      <div class="root-box">
        <div class="root-dept">Ban Quản lí &amp; Điều hành</div>
        <div class="root-user">La Vi Nhân Tài (24521546@gm.uit.edu.vn)</div>
        <div class="root-role">Quản trị hệ thống, API/Webhook | Sales: All Documents</div>
      </div>
      <div class="vline"></div>
      <div class="hline-wrap">
        <div class="hline"></div>
        <div class="branch-v b1"></div>
        <div class="branch-v b2"></div>
        <div class="branch-v b3"></div>
      </div>
      <div class="depts">
        <div class="card">
          <div class="card-head">
            <div class="card-dept">Phòng Marketing</div>
          </div>
          <div class="card-body">
            <div class="pill">User: Nguyễn Chí Hiếu (24520499@gm.uit.edu.vn)</div>
            <div class="kv"><span class="k">Phân quyền Sales:</span> Own Documents Only</div>
            <div class="kv"><span class="k">Nhiệm vụ CRM:</span> Thu thập Lead từ Form WordPress, Facebook, Email; gắn nguồn UTM và phân loại nhu cầu ban đầu.</div>
          </div>
        </div>
        <div class="card">
          <div class="card-head">
            <div class="card-dept">Phòng Kinh Doanh</div>
          </div>
          <div class="card-body">
            <div class="pill">User: Ngụy Trọng Phúc (24521383@gm.uit.edu.vn)</div>
            <div class="kv"><span class="k">Phân quyền Sales:</span> All Documents (Trưởng đội Sỉ &amp; B2B)</div>
            <div class="kv"><span class="k">Nhiệm vụ CRM:</span> Sàng lọc Lead, tư vấn báo giá, thương lượng, xác nhận đơn bán, xuất hóa đơn và đối soát doanh số hai đội.</div>
          </div>
        </div>
        <div class="card">
          <div class="card-head">
            <div class="card-dept">Phòng Chăm sóc khách hàng</div>
          </div>
          <div class="card-body">
            <div class="pill">User: Chu Huỳnh Khánh An (24520038@gm.uit.edu.vn)</div>
            <div class="kv"><span class="k">Phân quyền Sales:</span> Own Documents Only (Đội Khách Lẻ &amp; VIP)</div>
            <div class="kv"><span class="k">Nhiệm vụ CRM:</span> Bàn giao hàng, hướng dẫn bảo quản trầm, xử lý phiếu CSKH và nhắc lịch tái mua định kỳ.</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</body>
</html>
"""


def find_bpmn_js_from_camunda():
    cm_dir = Path(r"C:\Users\NHAN TAI\Downloads\camunda-modeler-5.44.0-win-x64")
    # Try to see if unpacked/dist assets exist, else return None to use bpmn-js CDN
    for p in cm_dir.rglob("*.js"):
        if "bpmn-viewer" in p.name.lower() or "bpmn-navigated-viewer" in p.name.lower():
            return p
    return None


def main():
    SHOT_DIR.mkdir(parents=True, exist_ok=True)
    BPMN_PNG_OUT.parent.mkdir(parents=True, exist_ok=True)
    bpmn_xml = BPMN_PATH.read_text(encoding="utf-8")

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME_EXE,
            headless=True,
            args=["--disable-gpu", "--no-sandbox"],
        )

        # 1. Render Org Chart
        ctx1 = browser.new_context(viewport={"width": 1520, "height": 760}, device_scale_factor=2)
        page1 = ctx1.new_page()
        page1.set_content(ORG_HTML, wait_until="load")
        page1.locator(".wrap").screenshot(path=str(ORG_PNG_OUT))
        ctx1.close()
        with Image.open(ORG_PNG_OUT) as im:
            print(f"[PASS] Org chart saved: {ORG_PNG_OUT} ({im.size[0]}x{im.size[1]})")

        # 2. Render BPMN PNG directly from Nhom06_QuyTrinh_TuVanBanHang.bpmn using bpmn-js viewer
        ctx2 = browser.new_context(viewport={"width": 1680, "height": 960}, device_scale_factor=2)
        page2 = ctx2.new_page()
        bpmn_viewer_html = """<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8"/>
  <style>
    html, body, #canvas { width: 100%; height: 100%; margin: 0; padding: 0; background: #ffffff; }
    .bjs-powered-by { display: none !important; }
  </style>
  <script src="https://unpkg.com/bpmn-js@17.11.1/dist/bpmn-viewer.production.min.js"></script>
</head>
<body>
  <div id="canvas"></div>
  <script>
    window.__renderBpmn = async function(xml) {
      const viewer = new BpmnJS({ container: '#canvas' });
      await viewer.importXML(xml);
      const canvas = viewer.get('canvas');
      canvas.zoom('fit-viewport', 'auto');
      return true;
    };
  </script>
</body>
</html>"""
        page2.set_content(bpmn_viewer_html, wait_until="networkidle")
        ok = page2.evaluate("(xml) => window.__renderBpmn(xml)", bpmn_xml)
        assert ok, "bpmn-js failed to render BPMN XML"
        page2.wait_for_timeout(800)
        raw_bpmn = SHOT_DIR / "_raw_bpmn.png"
        page2.locator("#canvas").screenshot(path=str(raw_bpmn))
        ctx2.close()
        # Tight crop white margins cleanly around the diagram
        with Image.open(raw_bpmn) as im:
            rgb = im.convert("RGB")
            px = rgb.load()
            w, h = rgb.size
            minx, miny, maxx, maxy = w, h, 0, 0
            for y in range(h):
                for x in range(w):
                    r, g, b = px[x, y]
                    if r < 248 or g < 248 or b < 248:
                        if x < minx: minx = x
                        if y < miny: miny = y
                        if x > maxx: maxx = x
                        if y > maxy: maxy = y
            pad = 28
            crop_box = (max(0, minx - pad), max(0, miny - pad), min(w, maxx + pad), min(h, maxy + pad))
            cropped = rgb.crop(crop_box)
            cropped.save(BPMN_PNG_OUT)
            cropped.save(SHOT_DIR / "b2_bpmn.png")
            print(f"[PASS] BPMN PNG rendered from XML: {BPMN_PNG_OUT} ({cropped.size[0]}x{cropped.size[1]})")
        if raw_bpmn.exists():
            raw_bpmn.unlink()

        browser.close()


if __name__ == "__main__":
    main()
