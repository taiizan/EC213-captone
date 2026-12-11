"""
Giao diện Web Mini chạy cục bộ tại http://localhost:8095
Giúp demo trực tiếp 2 AI Agent (B10) khi quay Video B11 và chụp ảnh báo cáo.
Chỉ dùng thư viện chuẩn Python (http.server) + gọi trực tiếp agents.py.
"""

import json
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.path.insert(0, os.path.dirname(__file__))
from agents import PipelineAuditorAgent, TuVanTramAgent
from odoo_tools import OdooTools

HTML_PAGE = """<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>AI Agent Trầm Hương Thanh Hằng - Demo Nhóm 06</title>
  <style>
    :root { --berry:#8F1D18; --berry-dark:#6E1410; --bg:#FAFAF7; --card:#FFFFFF; --baltic:#235789; --ink:#1F1715; --muted:#5E524C; --border:#E6DFD5; }
    * { box-sizing: border-box; }
    body { margin:0; font-family: 'Segoe UI', system-ui, sans-serif; background:var(--bg); color:var(--ink); line-height:1.55; }
    header { background:var(--berry); color:#fff; padding:18px 28px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; }
    header h1 { margin:0; font-size:1.25rem; }
    header span { font-size:0.85rem; opacity:0.9; }
    main { max-width:1100px; margin:24px auto; padding:0 20px 40px; }
    .tabs { display:flex; gap:10px; margin-bottom:20px; flex-wrap:wrap; }
    .tab-btn { padding:10px 18px; border-radius:10px; border:1px solid var(--border); background:#fff; color:var(--ink); font-weight:600; cursor:pointer; }
    .tab-btn.active { background:var(--berry); color:#fff; border-color:var(--berry); }
    .panel { display:none; background:var(--card); border:1px solid var(--border); border-radius:14px; padding:24px; box-shadow:0 6px 20px -8px rgba(31,23,21,0.08); }
    .panel.active { display:block; }
    .grid-2 { display:grid; grid-template-columns:1fr 1fr; gap:14px; }
    @media (max-width:720px){ .grid-2 { grid-template-columns:1fr; } }
    label { display:block; font-weight:600; font-size:0.88rem; margin:10px 0 4px; }
    input, textarea, select { width:100%; padding:10px 12px; border:1px solid #C9BFB6; border-radius:8px; font:inherit; background:#FAFAF7; }
    .btn { margin-top:14px; padding:11px 20px; border:0; border-radius:8px; background:var(--berry); color:#fff; font-weight:600; cursor:pointer; }
    .btn:hover { background:var(--berry-dark); }
    .btn-blue { background:var(--baltic); margin-left:8px; }
    .result-box { margin-top:20px; padding:18px; border-radius:12px; background:#FAF6F2; border-left:4px solid var(--berry); }
    .sku-grid { display:grid; grid-template-columns:repeat(3, 1fr); gap:12px; margin:14px 0; }
    @media (max-width:720px){ .sku-grid { grid-template-columns:1fr; } }
    .sku-card { background:#fff; border:1px solid var(--border); border-radius:10px; padding:12px; }
    .sku-code { font-family:monospace; font-size:0.78rem; color:var(--baltic); font-weight:700; }
    .sku-price { color:var(--berry); font-weight:700; margin-top:6px; }
    .kpi-row { display:grid; grid-template-columns:repeat(4, 1fr); gap:12px; margin:14px 0; }
    @media (max-width:720px){ .kpi-row { grid-template-columns:repeat(2, 1fr); } }
    .kpi { background:#fff; border:1px solid var(--border); border-top:3px solid var(--baltic); border-radius:10px; padding:14px; text-align:center; }
    .kpi strong { display:block; font-size:1.5rem; color:var(--berry); }
    .kpi span { font-size:0.82rem; color:var(--muted); }
    pre { white-space:pre-wrap; font-family:inherit; background:#fff; border:1px solid var(--border); padding:14px; border-radius:10px; }
    .badge { display:inline-block; padding:3px 10px; border-radius:99px; font-size:0.78rem; font-weight:600; background:#EEF4FA; color:var(--baltic); }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>AI Agent Trầm Hương Thanh Hằng (Nhóm 06)</h1>
      <span>Kết nối trực tiếp Odoo 18 (crm_thanhhang) và Nhóm Telegram Thông Báo Đơn Won CRM</span>
    </div>
    <span class="badge">2 Nhân viên ảo | Hybrid / Gemini 2.5 Flash</span>
  </header>

  <main>
    <div class="tabs">
      <button class="tab-btn active" onclick="showTab('tuvan', this)">Nhân viên ảo 1: Tư vấn Quà Trầm và Tạo Lead</button>
      <button class="tab-btn" onclick="showTab('auditor', this)">Nhân viên ảo 2: Kiểm tra Pipeline và Gửi Telegram</button>
    </div>

    <section id="tab-tuvan" class="panel active">
      <h2>Nhân viên ảo 1: Tư vấn Quà Biếu Trầm Hương theo Ngũ Hành và Ngân sách</h2>
      <label for="q_text">Yêu cầu tự nhiên của khách hàng:</label>
      <textarea id="q_text" rows="2">Mình muốn mua quà biếu sếp nam mệnh Mộc, ngân sách khoảng 3 triệu, thích chuỗi hạt hoặc trầm cảnh</textarea>
      <div class="grid-2">
        <div>
          <label for="c_name">Tên khách hàng (nếu muốn tạo Lead trên Odoo)</label>
          <input id="c_name" value="Nguyễn Quốc Anh">
        </div>
        <div>
          <label for="c_phone">Số điện thoại</label>
          <input id="c_phone" value="0908123456">
        </div>
      </div>
      <label for="c_email">Email khách hàng</label>
      <input id="c_email" value="quocanh.ai@thanhhang.example.com">

      <button class="btn" onclick="runConsult(false)">Chạy AI Tư vấn (36 SKU Odoo)</button>
      <button class="btn btn-blue" onclick="runConsult(true)">Tư vấn &amp; Tạo Lead thẳng vào Odoo 18</button>
      <div id="tuvan-out"></div>
    </section>

    <section id="tab-auditor" class="panel">
      <h2>Nhân viên ảo 2: Kiểm tra Sức khỏe Pipeline và Cảnh báo Telegram</h2>
      <p>Quét trực tiếp dữ liệu crm.lead, mail.activity, sale.order, res.partner trên Odoo 18 và gửi bản tin tóm tắt vào nhóm Telegram.</p>
      <button class="btn" onclick="runAudit(false)">Quét chỉ số sức khỏe Pipeline</button>
      <button class="btn btn-blue" onclick="runAudit(true)">Quét &amp; Gửi Báo cáo vào Nhóm Telegram</button>
      <div id="audit-out"></div>
    </section>
  </main>

  <script>
    function showTab(id, btn) {
      document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      document.getElementById('tab-' + id).classList.add('active');
      btn.classList.add('active');
    }

    async function runConsult(createLead) {
      const box = document.getElementById('tuvan-out');
      box.innerHTML = '<div class="result-box">Đang đọc 36 SKU từ Odoo 18 và phân tích...</div>';
      const res = await fetch('/api/consult', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          query: document.getElementById('q_text').value,
          create_lead: createLead,
          contact: {
            name: document.getElementById('c_name').value,
            phone: document.getElementById('c_phone').value,
            email: document.getElementById('c_email').value
          }
        })
      });
      const d = await res.json();
      const cards = (d.recommendations || []).map(p => `
        <div class="sku-card">
          <div class="sku-code">${p.sku} · ${p.category}</div>
          <div><strong>${p.name}</strong></div>
          <div class="sku-price">${Math.round(p.price).toLocaleString('vi-VN')} VNĐ</div>
        </div>`).join('');
      const leadInfo = d.created_lead
        ? `<p><strong>✅ Đã tạo Lead trên Odoo 18:</strong> #${d.created_lead.lead_id} - ${d.created_lead.lead_name} (<a href="${d.created_lead.lead_url}" target="_blank">Mở trên Odoo</a>)</p>`
        : '';
      box.innerHTML = `<div class="result-box">
        <span class="badge">Engine: ${d.engine}</span>
        <span class="badge">Mệnh: ${d.detected_element}</span>
        <span class="badge">Ngân sách: ${Math.round(d.detected_budget_vnd || 0).toLocaleString('vi-VN')} VNĐ</span>
        <div class="sku-grid">${cards}</div>
        <p>${d.advice}</p>
        ${leadInfo}
      </div>`;
    }

    async function runAudit(sendTg) {
      const box = document.getElementById('audit-out');
      box.innerHTML = '<div class="result-box">Đang quét Pipeline crm_thanhhang...</div>';
      const res = await fetch('/api/audit', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ send_telegram: sendTg })
      });
      const d = await res.json();
      const m = d.metrics;
      const tgNote = sendTg
        ? (d.telegram_sent ? '<p><strong>✅ Đã bắn báo cáo vào nhóm Telegram Thông Báo Đơn Won CRM!</strong></p>' : '<p><strong>⚠️ Gửi Telegram chưa thành công.</strong></p>')
        : '';
      box.innerHTML = `<div class="result-box">
        <span class="badge">Engine: ${d.engine}</span>
        <div class="kpi-row">
          <div class="kpi"><strong>${m.health_score}/100</strong><span>Điểm sức khỏe Pipeline</span></div>
          <div class="kpi"><strong>${m.open_activity_pct}%</strong><span>Cơ hội mở có lịch gọi</span></div>
          <div class="kpi"><strong>${m.overdue_activities}</strong><span>Activity quá hạn</span></div>
          <div class="kpi"><strong>${m.duplicate_emails}</strong><span>Email khách hàng trùng</span></div>
        </div>
        ${tgNote}
        <pre>${d.report_text}</pre>
      </div>`;
    }
  </script>
</body>
</html>
"""


class AgentHandler(BaseHTTPRequestHandler):
    tools = None

    def _send_json(self, code, payload):
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            raw = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        else:
            self.send_error(404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        if self.tools is None:
            self.tools = OdooTools()

        if self.path == "/api/consult":
            agent = TuVanTramAgent(self.tools)
            res = agent.recommend(
                query_text=body.get("query", ""),
                create_lead=bool(body.get("create_lead")),
                contact=body.get("contact") or {},
            )
            self._send_json(200, res)
        elif self.path == "/api/audit":
            agent = PipelineAuditorAgent(self.tools)
            res = agent.run_audit(send_telegram=bool(body.get("send_telegram")))
            self._send_json(200, res)
        else:
            self.send_error(404)


def main():
    port = int(os.environ.get("AI_AGENT_PORT", "8095"))
    print(f"AI Agent Demo Server đang chạy tại http://127.0.0.1:{port} (Ctrl+C để dừng)")
    HTTPServer(("127.0.0.1", port), AgentHandler).serve_forever()


if __name__ == "__main__":
    main()
