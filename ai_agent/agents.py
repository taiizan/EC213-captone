"""
Lõi 2 Nhân viên ảo AI Agent cho Trầm Hương Thanh Hằng (Tiêu chí B10):
  1. TuVanTramAgent: Tư vấn chọn quà trầm theo Ngũ Hành + Ngân sách từ 36 SKU Odoo & tự tạo Lead.
  2. PipelineAuditorAgent: Kiểm toán sức khỏe Pipeline A9/A8c & gửi báo cáo vào nhóm Telegram.

Hỗ trợ chế độ Hybrid: tự động gọi Gemini 2.5 Flash nếu có GEMINI_API_KEY trong .env,
và tự fallback mượt sang bộ luật chấm điểm nếu chưa có key hoặc mất mạng.
"""

import json
import re
import urllib.request

from odoo_tools import OdooTools

# Bản đồ gợi ý Ngũ Hành -> từ khóa nhóm sản phẩm & chất liệu phù hợp
ELEMENT_KEYWORDS = {
    "Kim": ["vàng", "bọc vàng", "đồng", "hợp kim", "vòng", "chuỗi"],
    "Mộc": ["trầm", "nhang", "cảnh gỗ", "chuỗi", "108", "tượng"],
    "Thủy": ["gốm", "thác khói", "xông", "nhang nụ", "tốc", "chuỗi"],
    "Hỏa": ["sưa đỏ", "tử đàn", "nhang", "nụ", "lư điện", "xông"],
    "Thổ": ["gốm", "tượng", "cảnh gỗ", "trưng bày", "lư", "vàng"],
}


def call_gemini_if_available(api_key, prompt):
    """Gọi Gemini 2.5 Flash REST API (không cần cài SDK). Trả None nếu chưa có key hoặc lỗi."""
    if not api_key:
        return None
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    body = json.dumps(
        {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.4, "maxOutputTokens": 450},
        }
    ).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception:
        return None


def parse_budget_vnd(text):
    """Trích xuất ngân sách tiếng Việt (vd: '3 triệu' -> 3000000, '800k' -> 800000)."""
    low = text.lower().replace(",", ".")
    m_tr = re.search(r"(\d+(?:\.\d+)?)\s*(?:triệu|trieu|tr\b|củ)", low)
    if m_tr:
        return int(float(m_tr.group(1)) * 1_000_000)
    m_k = re.search(r"(\d+(?:\.\d+)?)\s*(?:k\b|nghìn|ngàn|ngan)", low)
    if m_k:
        return int(float(m_k.group(1)) * 1_000)
    return 0


def parse_element(text):
    """Nhận diện mệnh Ngũ Hành trong câu hỏi của khách."""
    low = text.lower()
    for elem in ["Kim", "Mộc", "Thủy", "Hỏa", "Thổ"]:
        if re.search(rf"\b{elem.lower()}\b", low):
            return elem
    return ""


class TuVanTramAgent:
    """Nhân viên ảo 1: Đọc 36 SKU thật từ Odoo 18, chấm điểm & tư vấn quà trầm hương."""

    def __init__(self, tools=None):
        self.tools = tools or OdooTools()
        self.gemini_key = self.tools.env.get("GEMINI_API_KEY", "")

    def recommend(self, query_text, budget_vnd=0, element="", create_lead=False, contact=None):
        products = self.tools.get_products_36()
        detected_budget = budget_vnd or parse_budget_vnd(query_text)
        detected_elem = element or parse_element(query_text)
        low_q = query_text.lower()

        scored = []
        for p in products:
            score = 10
            hay = f"{p['name']} {p['category']} {p['sku']}".lower()

            # 1. Khớp mục đích trong câu hỏi
            for kw, pts in [
                ("quà", 18), ("biếu", 18), ("tặng", 18), ("vòng", 25), ("chuỗi", 25),
                ("108", 22), ("nhang", 25), ("nụ", 20), ("lư", 25), ("xông", 22),
                ("tượng", 28), ("cảnh", 24), ("sưa", 25), ("tử đàn", 25), ("thờ", 20),
            ]:
                if kw in low_q and kw in hay:
                    score += pts

            # 2. Khớp Ngũ Hành
            if detected_elem:
                for ekw in ELEMENT_KEYWORDS.get(detected_elem, []):
                    if ekw in hay:
                        score += 12

            # 3. Khớp ngân sách (ưu tiên sản phẩm nằm trong <= 115% ngân sách và gần mức chi)
            if detected_budget > 0 and p["price"] > 0:
                ratio = p["price"] / detected_budget
                if 0.35 <= ratio <= 1.15:
                    score += 35 - abs(1.0 - ratio) * 20
                elif ratio < 0.35:
                    score += 12
                else:
                    score -= min(30, (ratio - 1.15) * 25)

            scored.append((round(score, 1), p))

        scored.sort(key=lambda x: (-x[0], -x[1]["price"]))
        top3 = [p for _, p in scored[:3]]

        # Tạo lời tư vấn bằng Gemini (nếu có GEMINI_API_KEY), không thì dùng mẫu chuyên gia
        engine = "Rule-Based Hybrid"
        sku_context = "\n".join(
            f"- {p['sku']} | {p['name']} | Nhóm: {p['category']} | Giá: {int(p['price']):,} VNĐ".replace(",", ".")
            for p in top3
        )
        prompt = (
            "Bạn là nhân viên tư vấn của Cửa hàng Trầm Hương Thanh Hằng (64 Cộng Hòa, Tân Bình). "
            "Viết câu trả lời tiếng Việt ngắn gọn, tự nhiên (4-5 câu) giải thích vì sao 3 sản phẩm sau "
            f"phù hợp với yêu cầu: '{query_text}' (Mệnh: {detected_elem or 'không nêu'}, "
            f"Ngân sách: {int(detected_budget):,} VNĐ).\nDanh sách sản phẩm thật từ Odoo:\n{sku_context}"
        )
        llm_reply = call_gemini_if_available(self.gemini_key, prompt)
        if llm_reply:
            advice = llm_reply
            engine = "Gemini 2.5 Flash + Odoo 18 API"
        else:
            b_txt = f"tầm {int(detected_budget):,} VNĐ".replace(",", ".") if detected_budget else "linh hoạt"
            e_txt = f"mệnh {detected_elem}" if detected_elem else "nhu cầu của anh/chị"
            advice = (
                f"Dựa trên {e_txt} và ngân sách {b_txt}, Trầm Hương Thanh Hằng gợi ý 3 lựa chọn "
                f"trầm tự nhiên từ kho 36 mã đang có sẵn tại 64 Cộng Hòa: "
                f"nổi bật nhất là {top3[0]['name']} ({top3[0]['sku']}), kết hợp lựa chọn dự phòng "
                f"{top3[1]['name']} và {top3[2]['name']}. "
                f"Anh/chị có thể ghé cửa hàng thử mùi trực tiếp hoặc đặt giao COD kiểm tra hàng."
            )

        lead_result = None
        if create_lead and contact:
            lead_result = self.tools.create_consult_lead(
                contact_name=contact.get("name", "Khách tư vấn AI"),
                phone=contact.get("phone", "0900000000"),
                email=contact.get("email", "khach.ai@thanhhang.example.com"),
                query_text=query_text,
                recommended=top3,
                budget_vnd=detected_budget,
                element=detected_elem,
            )

        return {
            "engine": engine,
            "detected_element": detected_elem or "Không chỉ định",
            "detected_budget_vnd": detected_budget,
            "recommendations": top3,
            "advice": advice,
            "created_lead": lead_result,
        }


class PipelineAuditorAgent:
    """Nhân viên ảo 2: Kiểm tra tự động chỉ số sức khỏe Pipeline A9/A8c & gửi Telegram."""

    def __init__(self, tools=None):
        self.tools = tools or OdooTools()
        self.gemini_key = self.tools.env.get("GEMINI_API_KEY", "")

    def run_audit(self, send_telegram=False):
        m = self.tools.fetch_pipeline_metrics()
        engine = "Rule-Based Hybrid"

        status_label = "TỐT (Đạt chuẩn A9)" if m["health_score"] >= 90 else "CẦN LƯU Ý"
        top_lines = "\n".join(
            f"  {i + 1}. {o['name']} — {int(o['revenue']):,} VNĐ (Hạn: {o['deadline']}, Phụ trách: {o['owner']})".replace(",", ".")
            for i, o in enumerate(m["top_priority_opps"])
        )

        # Nhận định ngắn từ Gemini (nếu có key)
        prompt = (
            "Bạn là trợ lý quản trị CRM của Trầm Hương Thanh Hằng. "
            f"Dựa trên chỉ số Pipeline ngày {m['checked_at']}: điểm sức khỏe {m['health_score']}/100, "
            f"{m['total_open']} cơ hội mở (tổng {int(m['total_open_revenue']):,} VNĐ), "
            f"{m['open_activity_pct']}% có lịch gọi kế tiếp, {m['overdue_activities']} activity quá hạn, "
            f"{m['duplicate_emails']} email trùng, {m['won_with_order']}/{m['won_total']} đơn Won có Sales Order. "
            "Viết đúng 2 câu nhận xét ngắn gọn và 1 việc ưu tiên hôm nay bằng tiếng Việt."
        )
        ai_summary = call_gemini_if_available(self.gemini_key, prompt)
        if ai_summary:
            engine = "Gemini 2.5 Flash + Odoo 18 API"
        else:
            if m["overdue_activities"] == 0 and m["duplicate_emails"] == 0:
                ai_summary = (
                    "Pipeline đang vận hành sạch theo chuẩn A9 (100% cơ hội mở có lịch hẹn, 0 việc quá hạn, 0 email trùng). "
                    "Ưu tiên hôm nay: tập trung chốt 3 cơ hội mở giá trị cao nhất để hoàn thành chỉ tiêu doanh số tháng."
                )
            else:
                ai_summary = (
                    f"Phát hiện {m['overdue_activities']} lịch quá hạn và {m['duplicate_emails']} email trùng cần xử lý ngay "
                    "trước khi khóa sổ kiểm tra chất lượng Pipeline."
                )

        report_text = (
            f"📊 BÁO CÁO AI AUDITOR — SỨC KHỎE PIPELINE CRM ({m['checked_at']})\n\n"
            f"• Điểm sức khỏe A9: {m['health_score']}/100 ({status_label})\n"
            f"• Cơ hội đang mở: {m['total_open']} (Tổng kỳ vọng: {int(m['total_open_revenue']):,} VNĐ)\n"
            f"• Có Activity kế tiếp: {m['open_with_activity']}/{m['total_open']} ({m['open_activity_pct']}%)\n"
            f"• Activity quá hạn: {m['overdue_activities']} | Email trùng (A8c): {m['duplicate_emails']}\n"
            f"• Cơ hội Won có đơn bán Confirmed: {m['won_with_order']}/{m['won_total']}\n\n"
            f"🔥 Top 3 cơ hội mở giá trị cao cần ưu tiên:\n{top_lines}\n\n"
            f"💡 Nhận định AI ({engine}):\n{ai_summary}"
        ).replace(",", ".")

        tg_res = None
        if send_telegram:
            tg_res = self.tools.send_telegram_report(report_text)

        return {
            "engine": engine,
            "metrics": m,
            "summary": ai_summary,
            "report_text": report_text,
            "telegram_sent": bool(tg_res and tg_res.get("ok")),
        }
