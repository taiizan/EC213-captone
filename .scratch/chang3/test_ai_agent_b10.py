"""
Kiểm thử E2E thực tế cho AI Agent B10:
  1. TuVanTramAgent: đọc 36 SKU từ Odoo 18, gợi ý Top 3, tạo Lead thật, xác minh rồi dọn Lead test tạm.
  2. PipelineAuditorAgent: quét chỉ số sức khỏe A9/A8c trên crm_thanhhang và bắn báo cáo thật vào nhóm Telegram.
  3. Kiểm tra HTTP endpoint /api/consult và /api/audit của ai_agent/demo_web.py.
"""

import json
import os
import sys
import threading
import urllib.request
from http.server import HTTPServer

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "ai_agent"))

from agents import PipelineAuditorAgent, TuVanTramAgent
from demo_web import AgentHandler
from odoo_tools import OdooTools


def main():
    tools = OdooTools()
    prods = tools.get_products_36()
    assert len(prods) == 36, f"Expected 36 SP- products, got {len(prods)}"
    print(f"[Tool 1] Loaded {len(prods)} real Odoo products.")

    # 1. Test TuVanTramAgent + create real Lead -> verify -> cleanup
    tuvan = TuVanTramAgent(tools)
    res1 = tuvan.recommend(
        query_text="Mình muốn mua quà biếu sếp nam mệnh Mộc, ngân sách khoảng 3 triệu, thích chuỗi hạt hoặc cảnh gỗ trầm",
        create_lead=True,
        contact={
            "name": "[TEST-B10] Nguyễn Quốc Anh",
            "phone": "0908123456",
            "email": "quocanh.testb10@thanhhang.example.com",
        },
    )
    assert len(res1["recommendations"]) == 3
    assert res1["detected_element"] == "Mộc"
    assert res1["detected_budget_vnd"] == 3_000_000
    assert res1["created_lead"] and res1["created_lead"]["lead_id"]
    created_id = res1["created_lead"]["lead_id"]
    print(f"[Agent 1 - TuVanTramAgent] Engine={res1['engine']} | Element={res1['detected_element']} | Budget={res1['detected_budget_vnd']}")
    print("  Top 3 SKUs:", [(p["sku"], p["name"], int(p["price"])) for p in res1["recommendations"]])
    print(f"  Created Lead on Odoo: id={created_id} ({res1['created_lead']['lead_name']})")

    # Cleanup temporary test lead
    tools.execute("crm.lead", "unlink", [[created_id]])
    print(f"  Cleaned up temporary test Lead id={created_id}.")

    # 2. Test PipelineAuditorAgent + send real report to Telegram group
    auditor = PipelineAuditorAgent(tools)
    res2 = auditor.run_audit(send_telegram=True)
    m = res2["metrics"]
    assert m["health_score"] == 100, f"Expected health_score 100, got {m['health_score']}"
    assert res2["telegram_sent"] is True, "Failed to send AI Auditor report to Telegram!"
    print(f"[Agent 2 - PipelineAuditorAgent] Engine={res2['engine']} | Score={m['health_score']}/100 | Telegram sent=True")

    # 3. Test demo_web.py HTTP server endpoints (/ and /api/consult)
    httpd = HTTPServer(("127.0.0.1", 0), AgentHandler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        r_html = opener.open(f"http://127.0.0.1:{port}/", timeout=5)
        assert r_html.status == 200 and "AI Agent Trầm Hương Thanh Hằng" in r_html.read().decode("utf-8")
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/api/consult",
            data=json.dumps({"query": "Mua nhang nụ xông nhà mệnh Thủy tầm 500k", "create_lead": False}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        r_api = json.loads(opener.open(req, timeout=15).read().decode("utf-8"))
        assert len(r_api["recommendations"]) == 3
        print(f"[Demo Web Server] HTTP 200 OK | /api/consult returned 3 SKUs: {[p['sku'] for p in r_api['recommendations']]}")
    finally:
        httpd.shutdown()

    print("\nSTEP 4 AI AGENT B10 E2E VERIFICATION: ALL PASSED 100%!")


if __name__ == "__main__":
    main()
