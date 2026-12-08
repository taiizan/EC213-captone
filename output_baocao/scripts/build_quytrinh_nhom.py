# -*- coding: utf-8 -*-
"""
Sinh bộ tài liệu Quy trình CRM Nhóm (Tiêu chí A4.3.1) trong output_baocao/QuyTrinhNhom/:
1. QuyTrinhTuVanBanHang-Nhom06.docx: Bản đặc tả quy trình chuẩn format QuyTrinhTuyenSinh-Nhom3.docx,
   áp dụng /humanizer, nền trắng sạch Times New Roman 13pt, khổ A4.
2. QuyTrinhTuVanBanHang-Nhom06.bpmn: Mã XML BPMN 2.0 chuẩn Camunda Platform 7 (Camunda Modeler 5.x)
   gồm 1 Pool và 4 Lanes (Marketing, Kinh doanh, Kế toán, Chăm sóc khách hàng) với tọa độ vuông góc sạch.
"""

import xml.etree.ElementTree as ET
from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Pt

from report_core import (
    BASE_DIR,
    HEX_BLACK,
    RGB_BLACK,
    TEMPLATE_PATH,
    _apply_a4_margins,
    _clear_header_or_footer,
    add_body,
    finalize_docx_package,
    format_run,
    set_run_font_tnr,
)

OUT_DIR = BASE_DIR / "output_baocao" / "QuyTrinhNhom"
DOCX_OUT = OUT_DIR / "QuyTrinhTuVanBanHang-Nhom06.docx"
BPMN_OUT = OUT_DIR / "QuyTrinhTuVanBanHang-Nhom06.bpmn"


def _add_h1_plain(doc, text, page_break=False):
    p = doc.add_paragraph(style="Heading 1")
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(10 if page_break else 0)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.page_break_before = page_break
    format_run(p.add_run(text), size_pt=15, bold=True, color=RGB_BLACK)
    return p


def _add_h3_plain(doc, text):
    p = doc.add_paragraph(style="Heading 3")
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.keep_with_next = True
    format_run(p.add_run(text), size_pt=13, bold=True, italic=False, color=RGB_BLACK)
    return p


def build_spec_docx():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = Document(str(TEMPLATE_PATH))
    doc.core_properties.author = "Nhóm 06 - EC213.R12 - UIT"
    doc.core_properties.title = "Đặc tả Quy trình CRM Nhóm - Trầm Hương Thanh Hằng"

    body = doc._body._body
    sectPr = body.find(qn("w:sectPr"))
    for ch in list(body):
        if ch is not sectPr:
            body.remove(ch)

    _apply_a4_margins(sectPr)
    pgBorders = sectPr.find(qn("w:pgBorders"))
    if pgBorders is not None:
        sectPr.remove(pgBorders)

    sec = doc.sections[0]
    sec.different_first_page_header_footer = False
    _clear_header_or_footer(sec.header)
    _clear_header_or_footer(sec.footer)

    styles_el = doc.styles._element
    for sid in ("Normal", "Heading1", "Heading3"):
        for st in styles_el.findall(qn("w:style")):
            if st.attrib.get(qn("w:styleId")) == sid:
                pPr = st.find(qn("w:pPr"))
                if pPr is not None:
                    numPr = pPr.find(qn("w:numPr"))
                    if numPr is not None:
                        pPr.remove(numPr)
                rPr = st.find(qn("w:rPr"))
                if rPr is None:
                    rPr = OxmlElement("w:rPr")
                    st.append(rPr)
                sz = "30" if sid == "Heading1" else "26"
                set_run_font_tnr(rPr, size_half_pt=sz, bold=(sid != "Normal"), italic=False, color_hex=HEX_BLACK)

    # Phần 1: Tổng quan quy trình (khớp cấu trúc QuyTrinhTuyenSinh-Nhom3.docx)
    _add_h1_plain(doc, "Quy trình tư vấn, bán hàng và chăm sóc khách hàng Trầm Hương", page_break=False)

    _add_h3_plain(doc, "1. Mục tiêu quy trình")
    add_body(
        doc,
        "Chuẩn hóa quy trình phối hợp liên phòng ban trên Odoo 18 CRM từ khâu tiếp nhận khách hàng tiềm năng đến khi chốt đơn, xuất hóa đơn và chăm sóc hậu mãi, giúp tăng tỷ lệ chuyển đổi đơn hàng và lưu vết đầy đủ lịch sử tư vấn cho cửa hàng Trầm Hương Thanh Hằng.",
    )

    _add_h3_plain(doc, "2. Phạm vi áp dụng")
    add_body(
        doc,
        "Quy trình bắt đầu khi Marketing chạy chiến dịch thu hút khách hàng trên các kênh bán hàng và kết thúc khi khách nhận sản phẩm, hoàn tất thanh toán hóa đơn và được lên lịch chăm sóc định kỳ trên Odoo CRM.",
    )

    _add_h3_plain(doc, "3. Các bên tham gia (Vai trò)")
    add_body(doc, "Phòng Marketing: Thu hút khách hàng đa kênh, thu thập thông tin đầu mối (Leads) và gắn nguồn kênh tiếp cận (UTM).")
    add_body(doc, "Phòng Kinh doanh: Tiếp nhận, sàng lọc Lead thành Cơ hội (Opportunity), tư vấn mẫu trầm hương, gửi báo giá (Quotation) qua email, chốt đơn bán hàng (Sales Order) hoặc ghi nhận lý do thất bại (Lost Reason).")
    add_body(doc, "Phòng Kế toán: Xuất hóa đơn bán hàng (Invoice), thu thanh toán chuẩn (tiền mặt hoặc chuyển khoản) và ghi nhận doanh thu trên hệ thống.")
    add_body(doc, "Phòng Chăm sóc khách hàng: Bàn giao sản phẩm kèm hướng dẫn bảo quản trầm hương, tạo Activity nhắc lịch chăm sóc sau bán và nhắc mua lặp lại.")

    _add_h3_plain(doc, "4. Dữ liệu Đầu vào và Đầu ra")
    add_body(doc, "Input (Đầu vào): Thông tin liên hệ của khách hàng (Họ tên, Số điện thoại, Email, nhu cầu mua nhang trầm, vòng trầm hay quà biếu và mức ngân sách dự kiến).")
    add_body(doc, "Output (Đầu ra): Đơn bán hàng (Sales Order) đã xác nhận, hóa đơn đã ghi nhận doanh thu và lịch hẹn chăm sóc hậu mãi trên Odoo 18 CRM (hoặc hồ sơ Lost Reason đối với khách chưa chốt).")

    # Phần 2: Thực hiện quy trình tuần tự theo BPMN
    _add_h1_plain(doc, "Thực hiện quy trình", page_break=False)
    add_body(doc, "Quy trình được thực hiện tuần tự theo sơ đồ BPMN với các bước cụ thể sau:")

    _add_h3_plain(doc, "Bước 1: Khởi tạo và Thu thập thông tin khách hàng (Phòng Marketing)")
    add_body(doc, "Bắt đầu chiến dịch: Quy trình được kích hoạt khi Marketing triển khai bài viết, quảng cáo hoặc khách hàng để lại thông tin tại cửa hàng.")
    add_body(doc, "Thu thập thông tin khách hàng (Lead): Hệ thống Odoo CRM ghi nhận đầu mối từ Website, Facebook, Zalo OA, TikTok hoặc nhập trực tiếp kèm nhãn nguồn UTM rồi chuyển giao sang Phòng Kinh doanh.")

    _add_h3_plain(doc, "Bước 2: Tiếp nhận và Sàng lọc Lead (Phòng Kinh doanh)")
    add_body(doc, "Tiếp nhận & Sàng lọc Lead: Nhân viên kinh doanh mở danh sách Leads trên Odoo CRM, liên hệ sơ bộ qua điện thoại hoặc tin nhắn để xác định mục đích mua (dùng cá nhân, quà biếu hay nhập sỉ) và ngân sách.")
    add_body(doc, "Cổng quyết định (Gateway 1): Khách có tiềm năng không?")
    add_body(doc, "Trường hợp \"Không\": Khách sai số, không còn nhu cầu thực hoặc chỉ hỏi tham khảo chung. Nhân viên lưu thông tin vào nhóm chăm sóc sau để gửi thông tin khuyến mãi dịp lễ và kết thúc quy trình với đầu mối này.")
    add_body(doc, "Trường hợp \"Có\": Khách có nhu cầu mua cụ thể. Nhân viên nhấn Convert to Opportunity trên Odoo CRM để đẩy hồ sơ vào Pipeline 5 giai đoạn và chuyển sang bước tư vấn báo giá.")

    _add_h3_plain(doc, "Bước 3: Tư vấn mẫu trầm, Báo giá và Chốt đơn (Phòng Kinh doanh)")
    add_body(doc, "Tư vấn mẫu trầm & Gửi báo giá: Nhân viên tư vấn chất gỗ, kích cỡ hạt hoặc combo quà biếu phù hợp, tạo Quotation trực tiếp từ cơ hội trên CRM và gửi bản PDF qua Gmail SMTP cho khách hàng.")
    add_body(doc, "Cổng quyết định (Gateway 2): Khách đồng ý chốt đơn?")
    add_body(doc, "Trường hợp \"Không\": Nếu khách từ chối, nhân viên bấm Lost trên cơ hội và chọn nguyên nhân thất bại (như Giá cao / Vượt ngân sách, Không đủ số lượng hàng sỉ / Thời gian giao lâu, hoặc Khách chọn đối thủ) để lưu hồ sơ tái tiếp cận sau và kết thúc cơ hội này.")
    add_body(doc, "Trường hợp \"Có\": Khi khách đồng ý báo giá, nhân viên chuyển cơ hội sang cột Chốt đơn (đánh dấu Won) và xác nhận Quotation thành Sales Order trên Odoo.")

    _add_h3_plain(doc, "Bước 4: Xử lý hóa đơn và Ghi nhận doanh thu (Phòng Kế toán)")
    add_body(doc, "Xuất hóa đơn & Thu thanh toán: Kế toán đối chiếu Sales Order đã xác nhận, tạo Customer Invoice trên Odoo Invoicing và thực hiện thu tiền một lần khi thanh toán đơn hàng.")
    add_body(doc, "Ghi nhận doanh thu: Sau khi hóa đơn chuyển sang trạng thái đã thanh toán, hệ thống ghi nhận doanh thu hợp lệ và kích hoạt khâu bàn giao, chăm sóc sau bán.")

    _add_h3_plain(doc, "Bước 5: Bàn giao và Chăm sóc hậu mãi (Phòng Chăm sóc khách hàng)")
    add_body(doc, "Bàn giao & Hướng dẫn bảo quản trầm: Nhân viên CSKH gửi sản phẩm cùng hướng dẫn bảo quản vòng trầm tránh ẩm hoặc hóa chất.")
    add_body(doc, "Lên lịch Activity chăm sóc & Nhắc tái mua: Tạo lịch hẹn Activity trên hồ sơ khách hàng trong Odoo CRM để hỏi thăm trải nghiệm sau 7 ngày, nhắc mua lại nhang trầm sau 30 đến 45 ngày hoặc chào mẫu quà biếu mới cho khách VIP.")
    add_body(doc, "Kết thúc: Hoàn tất đơn hàng và duy trì chăm sóc dài hạn trên hệ thống CRM.")

    doc.save(str(DOCX_OUT))
    finalize_docx_package(DOCX_OUT)
    print(f"[DOCX OK] {DOCX_OUT} ({DOCX_OUT.stat().st_size:,} B)")


def build_camunda_bpmn():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL"
                  xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI"
                  xmlns:dc="http://www.omg.org/spec/DD/20100524/DC"
                  xmlns:di="http://www.omg.org/spec/DD/20100524/DI"
                  xmlns:camunda="http://camunda.org/schema/1.0/bpmn"
                  xmlns:modeler="http://camunda.org/schema/modeler/1.0"
                  id="Definitions_TramHuongCRM"
                  targetNamespace="http://bpmn.io/schema/bpmn"
                  exporter="Camunda Modeler"
                  exporterVersion="5.17.0"
                  modeler:executionPlatform="Camunda Platform"
                  modeler:executionPlatformVersion="7.24.0">
  <bpmn:collaboration id="Collaboration_TramHuongCRM">
    <bpmn:participant id="Participant_TramHuongCRM" name="QUY TRÌNH TƯ VẤN, BÁN HÀNG VÀ CHĂM SÓC KHÁCH HÀNG TRẦM HƯƠNG" processRef="Process_TramHuongCRM" />
  </bpmn:collaboration>
  <bpmn:process id="Process_TramHuongCRM" name="Quy trinh tu van ban hang Tram Huong Thanh Hang" isExecutable="true" camunda:historyTimeToLive="180">
    <bpmn:laneSet id="LaneSet_Main">
      <bpmn:lane id="Lane_Marketing" name="Phòng Marketing">
        <bpmn:flowNodeRef>StartEvent_Campaign</bpmn:flowNodeRef>
        <bpmn:flowNodeRef>Task_CollectLead</bpmn:flowNodeRef>
      </bpmn:lane>
      <bpmn:lane id="Lane_Sales" name="Phòng Kinh doanh">
        <bpmn:flowNodeRef>Task_QualifyLead</bpmn:flowNodeRef>
        <bpmn:flowNodeRef>Gateway_Potential</bpmn:flowNodeRef>
        <bpmn:flowNodeRef>EndEvent_NotPotential</bpmn:flowNodeRef>
        <bpmn:flowNodeRef>Task_ConsultQuote</bpmn:flowNodeRef>
        <bpmn:flowNodeRef>Gateway_Agreed</bpmn:flowNodeRef>
        <bpmn:flowNodeRef>Task_LostReason</bpmn:flowNodeRef>
        <bpmn:flowNodeRef>EndEvent_Lost</bpmn:flowNodeRef>
        <bpmn:flowNodeRef>Task_ConfirmSO</bpmn:flowNodeRef>
      </bpmn:lane>
      <bpmn:lane id="Lane_Accounting" name="Phòng Kế toán">
        <bpmn:flowNodeRef>Task_InvoicePay</bpmn:flowNodeRef>
        <bpmn:flowNodeRef>Task_RecordRevenue</bpmn:flowNodeRef>
      </bpmn:lane>
      <bpmn:lane id="Lane_CSKH" name="Phòng Chăm sóc khách hàng">
        <bpmn:flowNodeRef>Task_HandoverGuide</bpmn:flowNodeRef>
        <bpmn:flowNodeRef>Task_Aftercare</bpmn:flowNodeRef>
        <bpmn:flowNodeRef>EndEvent_Success</bpmn:flowNodeRef>
      </bpmn:lane>
    </bpmn:laneSet>

    <bpmn:startEvent id="StartEvent_Campaign" name="Bắt đầu chiến dịch">
      <bpmn:outgoing>Flow_Start_Collect</bpmn:outgoing>
    </bpmn:startEvent>
    <bpmn:task id="Task_CollectLead" name="Thu thập thông tin khách hàng (Lead)">
      <bpmn:incoming>Flow_Start_Collect</bpmn:incoming>
      <bpmn:outgoing>Flow_Collect_Qualify</bpmn:outgoing>
    </bpmn:task>

    <bpmn:task id="Task_QualifyLead" name="Tiếp nhận &#38; Sàng lọc Lead">
      <bpmn:incoming>Flow_Collect_Qualify</bpmn:incoming>
      <bpmn:outgoing>Flow_Qualify_Gw1</bpmn:outgoing>
    </bpmn:task>
    <bpmn:exclusiveGateway id="Gateway_Potential" name="Khách có tiềm năng không?">
      <bpmn:incoming>Flow_Qualify_Gw1</bpmn:incoming>
      <bpmn:outgoing>Flow_Gw1_No</bpmn:outgoing>
      <bpmn:outgoing>Flow_Gw1_Yes</bpmn:outgoing>
    </bpmn:exclusiveGateway>
    <bpmn:endEvent id="EndEvent_NotPotential" name="Lưu data chăm sóc sau">
      <bpmn:incoming>Flow_Gw1_No</bpmn:incoming>
    </bpmn:endEvent>

    <bpmn:task id="Task_ConsultQuote" name="Tư vấn mẫu trầm &#38; Gửi báo giá">
      <bpmn:incoming>Flow_Gw1_Yes</bpmn:incoming>
      <bpmn:outgoing>Flow_Consult_Gw2</bpmn:outgoing>
    </bpmn:task>
    <bpmn:exclusiveGateway id="Gateway_Agreed" name="Khách đồng ý chốt đơn?">
      <bpmn:incoming>Flow_Consult_Gw2</bpmn:incoming>
      <bpmn:outgoing>Flow_Gw2_No</bpmn:outgoing>
      <bpmn:outgoing>Flow_Gw2_Yes</bpmn:outgoing>
    </bpmn:exclusiveGateway>
    <bpmn:task id="Task_LostReason" name="Ghi nhận Lost Reason">
      <bpmn:incoming>Flow_Gw2_No</bpmn:incoming>
      <bpmn:outgoing>Flow_Lost_End</bpmn:outgoing>
    </bpmn:task>
    <bpmn:endEvent id="EndEvent_Lost" name="Lưu hồ sơ tái tiếp cận">
      <bpmn:incoming>Flow_Lost_End</bpmn:incoming>
    </bpmn:endEvent>
    <bpmn:task id="Task_ConfirmSO" name="Đánh dấu Won &#38; Xác nhận Sales Order">
      <bpmn:incoming>Flow_Gw2_Yes</bpmn:incoming>
      <bpmn:outgoing>Flow_Confirm_Invoice</bpmn:outgoing>
    </bpmn:task>

    <bpmn:task id="Task_InvoicePay" name="Xuất hóa đơn &#38; Thu thanh toán">
      <bpmn:incoming>Flow_Confirm_Invoice</bpmn:incoming>
      <bpmn:outgoing>Flow_Invoice_Rev</bpmn:outgoing>
    </bpmn:task>
    <bpmn:task id="Task_RecordRevenue" name="Ghi nhận doanh thu">
      <bpmn:incoming>Flow_Invoice_Rev</bpmn:incoming>
      <bpmn:outgoing>Flow_Rev_Handover</bpmn:outgoing>
    </bpmn:task>

    <bpmn:task id="Task_HandoverGuide" name="Bàn giao &#38; Hướng dẫn bảo quản trầm">
      <bpmn:incoming>Flow_Rev_Handover</bpmn:incoming>
      <bpmn:outgoing>Flow_Handover_Aftercare</bpmn:outgoing>
    </bpmn:task>
    <bpmn:task id="Task_Aftercare" name="Lên lịch Activity chăm sóc &#38; Nhắc tái mua">
      <bpmn:incoming>Flow_Handover_Aftercare</bpmn:incoming>
      <bpmn:outgoing>Flow_Aftercare_End</bpmn:outgoing>
    </bpmn:task>
    <bpmn:endEvent id="EndEvent_Success" name="Hoàn tất đơn hàng &#38; Chăm sóc dài hạn">
      <bpmn:incoming>Flow_Aftercare_End</bpmn:incoming>
    </bpmn:endEvent>

    <bpmn:sequenceFlow id="Flow_Start_Collect" sourceRef="StartEvent_Campaign" targetRef="Task_CollectLead" />
    <bpmn:sequenceFlow id="Flow_Collect_Qualify" sourceRef="Task_CollectLead" targetRef="Task_QualifyLead" />
    <bpmn:sequenceFlow id="Flow_Qualify_Gw1" sourceRef="Task_QualifyLead" targetRef="Gateway_Potential" />
    <bpmn:sequenceFlow id="Flow_Gw1_No" name="Không" sourceRef="Gateway_Potential" targetRef="EndEvent_NotPotential" />
    <bpmn:sequenceFlow id="Flow_Gw1_Yes" name="Có" sourceRef="Gateway_Potential" targetRef="Task_ConsultQuote" />
    <bpmn:sequenceFlow id="Flow_Consult_Gw2" sourceRef="Task_ConsultQuote" targetRef="Gateway_Agreed" />
    <bpmn:sequenceFlow id="Flow_Gw2_No" name="Không" sourceRef="Gateway_Agreed" targetRef="Task_LostReason" />
    <bpmn:sequenceFlow id="Flow_Lost_End" sourceRef="Task_LostReason" targetRef="EndEvent_Lost" />
    <bpmn:sequenceFlow id="Flow_Gw2_Yes" name="Có" sourceRef="Gateway_Agreed" targetRef="Task_ConfirmSO" />
    <bpmn:sequenceFlow id="Flow_Confirm_Invoice" sourceRef="Task_ConfirmSO" targetRef="Task_InvoicePay" />
    <bpmn:sequenceFlow id="Flow_Invoice_Rev" sourceRef="Task_InvoicePay" targetRef="Task_RecordRevenue" />
    <bpmn:sequenceFlow id="Flow_Rev_Handover" sourceRef="Task_RecordRevenue" targetRef="Task_HandoverGuide" />
    <bpmn:sequenceFlow id="Flow_Handover_Aftercare" sourceRef="Task_HandoverGuide" targetRef="Task_Aftercare" />
    <bpmn:sequenceFlow id="Flow_Aftercare_End" sourceRef="Task_Aftercare" targetRef="EndEvent_Success" />
  </bpmn:process>

  <bpmndi:BPMNDiagram id="BPMNDiagram_TramHuongCRM">
    <bpmndi:BPMNPlane id="BPMNPlane_TramHuongCRM" bpmnElement="Collaboration_TramHuongCRM">
      <bpmndi:BPMNShape id="Participant_TramHuongCRM_di" bpmnElement="Participant_TramHuongCRM" isHorizontal="true">
        <dc:Bounds x="150" y="80" width="1160" height="760" />
        <bpmndi:BPMNLabel />
      </bpmndi:BPMNShape>
      <bpmndi:BPMNShape id="Lane_Marketing_di" bpmnElement="Lane_Marketing" isHorizontal="true">
        <dc:Bounds x="180" y="80" width="1130" height="130" />
        <bpmndi:BPMNLabel />
      </bpmndi:BPMNShape>
      <bpmndi:BPMNShape id="Lane_Sales_di" bpmnElement="Lane_Sales" isHorizontal="true">
        <dc:Bounds x="180" y="210" width="1130" height="360" />
        <bpmndi:BPMNLabel />
      </bpmndi:BPMNShape>
      <bpmndi:BPMNShape id="Lane_Accounting_di" bpmnElement="Lane_Accounting" isHorizontal="true">
        <dc:Bounds x="180" y="570" width="1130" height="130" />
        <bpmndi:BPMNLabel />
      </bpmndi:BPMNShape>
      <bpmndi:BPMNShape id="Lane_CSKH_di" bpmnElement="Lane_CSKH" isHorizontal="true">
        <dc:Bounds x="180" y="700" width="1130" height="140" />
        <bpmndi:BPMNLabel />
      </bpmndi:BPMNShape>

      <bpmndi:BPMNShape id="StartEvent_Campaign_di" bpmnElement="StartEvent_Campaign">
        <dc:Bounds x="232" y="127" width="36" height="36" />
        <bpmndi:BPMNLabel>
          <dc:Bounds x="210" y="170" width="80" height="27" />
        </bpmndi:BPMNLabel>
      </bpmndi:BPMNShape>
      <bpmndi:BPMNShape id="Task_CollectLead_di" bpmnElement="Task_CollectLead">
        <dc:Bounds x="320" y="105" width="120" height="80" />
        <bpmndi:BPMNLabel />
      </bpmndi:BPMNShape>

      <bpmndi:BPMNShape id="Task_QualifyLead_di" bpmnElement="Task_QualifyLead">
        <dc:Bounds x="320" y="240" width="120" height="80" />
        <bpmndi:BPMNLabel />
      </bpmndi:BPMNShape>
      <bpmndi:BPMNShape id="Gateway_Potential_di" bpmnElement="Gateway_Potential" isMarkerVisible="true">
        <dc:Bounds x="505" y="255" width="50" height="50" />
        <bpmndi:BPMNLabel>
          <dc:Bounds x="490" y="218" width="80" height="27" />
        </bpmndi:BPMNLabel>
      </bpmndi:BPMNShape>
      <bpmndi:BPMNShape id="EndEvent_NotPotential_di" bpmnElement="EndEvent_NotPotential">
        <dc:Bounds x="642" y="262" width="36" height="36" />
        <bpmndi:BPMNLabel>
          <dc:Bounds x="620" y="305" width="80" height="27" />
        </bpmndi:BPMNLabel>
      </bpmndi:BPMNShape>

      <bpmndi:BPMNShape id="Task_ConsultQuote_di" bpmnElement="Task_ConsultQuote">
        <dc:Bounds x="470" y="365" width="120" height="80" />
        <bpmndi:BPMNLabel />
      </bpmndi:BPMNShape>
      <bpmndi:BPMNShape id="Gateway_Agreed_di" bpmnElement="Gateway_Agreed" isMarkerVisible="true">
        <dc:Bounds x="665" y="380" width="50" height="50" />
        <bpmndi:BPMNLabel>
          <dc:Bounds x="650" y="343" width="80" height="27" />
        </bpmndi:BPMNLabel>
      </bpmndi:BPMNShape>
      <bpmndi:BPMNShape id="Task_LostReason_di" bpmnElement="Task_LostReason">
        <dc:Bounds x="780" y="365" width="120" height="80" />
        <bpmndi:BPMNLabel />
      </bpmndi:BPMNShape>
      <bpmndi:BPMNShape id="EndEvent_Lost_di" bpmnElement="EndEvent_Lost">
        <dc:Bounds x="962" y="387" width="36" height="36" />
        <bpmndi:BPMNLabel>
          <dc:Bounds x="938" y="430" width="84" height="27" />
        </bpmndi:BPMNLabel>
      </bpmndi:BPMNShape>
      <bpmndi:BPMNShape id="Task_ConfirmSO_di" bpmnElement="Task_ConfirmSO">
        <dc:Bounds x="630" y="470" width="120" height="80" />
        <bpmndi:BPMNLabel />
      </bpmndi:BPMNShape>

      <bpmndi:BPMNShape id="Task_InvoicePay_di" bpmnElement="Task_InvoicePay">
        <dc:Bounds x="630" y="595" width="120" height="80" />
        <bpmndi:BPMNLabel />
      </bpmndi:BPMNShape>
      <bpmndi:BPMNShape id="Task_RecordRevenue_di" bpmnElement="Task_RecordRevenue">
        <dc:Bounds x="820" y="595" width="120" height="80" />
        <bpmndi:BPMNLabel />
      </bpmndi:BPMNShape>

      <bpmndi:BPMNShape id="Task_HandoverGuide_di" bpmnElement="Task_HandoverGuide">
        <dc:Bounds x="820" y="730" width="120" height="80" />
        <bpmndi:BPMNLabel />
      </bpmndi:BPMNShape>
      <bpmndi:BPMNShape id="Task_Aftercare_di" bpmnElement="Task_Aftercare">
        <dc:Bounds x="1000" y="730" width="130" height="80" />
        <bpmndi:BPMNLabel />
      </bpmndi:BPMNShape>
      <bpmndi:BPMNShape id="EndEvent_Success_di" bpmnElement="EndEvent_Success">
        <dc:Bounds x="1200" y="752" width="36" height="36" />
        <bpmndi:BPMNLabel>
          <dc:Bounds x="1175" y="795" width="86" height="27" />
        </bpmndi:BPMNLabel>
      </bpmndi:BPMNShape>

      <bpmndi:BPMNEdge id="Flow_Start_Collect_di" bpmnElement="Flow_Start_Collect">
        <di:waypoint x="268" y="145" />
        <di:waypoint x="320" y="145" />
      </bpmndi:BPMNEdge>
      <bpmndi:BPMNEdge id="Flow_Collect_Qualify_di" bpmnElement="Flow_Collect_Qualify">
        <di:waypoint x="380" y="185" />
        <di:waypoint x="380" y="240" />
      </bpmndi:BPMNEdge>
      <bpmndi:BPMNEdge id="Flow_Qualify_Gw1_di" bpmnElement="Flow_Qualify_Gw1">
        <di:waypoint x="440" y="280" />
        <di:waypoint x="505" y="280" />
      </bpmndi:BPMNEdge>
      <bpmndi:BPMNEdge id="Flow_Gw1_No_di" bpmnElement="Flow_Gw1_No">
        <di:waypoint x="555" y="280" />
        <di:waypoint x="642" y="280" />
        <bpmndi:BPMNLabel>
          <dc:Bounds x="582" y="262" width="33" height="14" />
        </bpmndi:BPMNLabel>
      </bpmndi:BPMNEdge>
      <bpmndi:BPMNEdge id="Flow_Gw1_Yes_di" bpmnElement="Flow_Gw1_Yes">
        <di:waypoint x="530" y="305" />
        <di:waypoint x="530" y="365" />
        <bpmndi:BPMNLabel>
          <dc:Bounds x="538" y="328" width="15" height="14" />
        </bpmndi:BPMNLabel>
      </bpmndi:BPMNEdge>
      <bpmndi:BPMNEdge id="Flow_Consult_Gw2_di" bpmnElement="Flow_Consult_Gw2">
        <di:waypoint x="590" y="405" />
        <di:waypoint x="665" y="405" />
      </bpmndi:BPMNEdge>
      <bpmndi:BPMNEdge id="Flow_Gw2_No_di" bpmnElement="Flow_Gw2_No">
        <di:waypoint x="715" y="405" />
        <di:waypoint x="780" y="405" />
        <bpmndi:BPMNLabel>
          <dc:Bounds x="731" y="387" width="33" height="14" />
        </bpmndi:BPMNLabel>
      </bpmndi:BPMNEdge>
      <bpmndi:BPMNEdge id="Flow_Lost_End_di" bpmnElement="Flow_Lost_End">
        <di:waypoint x="900" y="405" />
        <di:waypoint x="962" y="405" />
      </bpmndi:BPMNEdge>
      <bpmndi:BPMNEdge id="Flow_Gw2_Yes_di" bpmnElement="Flow_Gw2_Yes">
        <di:waypoint x="690" y="430" />
        <di:waypoint x="690" y="470" />
        <bpmndi:BPMNLabel>
          <dc:Bounds x="698" y="443" width="15" height="14" />
        </bpmndi:BPMNLabel>
      </bpmndi:BPMNEdge>
      <bpmndi:BPMNEdge id="Flow_Confirm_Invoice_di" bpmnElement="Flow_Confirm_Invoice">
        <di:waypoint x="690" y="550" />
        <di:waypoint x="690" y="595" />
      </bpmndi:BPMNEdge>
      <bpmndi:BPMNEdge id="Flow_Invoice_Rev_di" bpmnElement="Flow_Invoice_Rev">
        <di:waypoint x="750" y="635" />
        <di:waypoint x="820" y="635" />
      </bpmndi:BPMNEdge>
      <bpmndi:BPMNEdge id="Flow_Rev_Handover_di" bpmnElement="Flow_Rev_Handover">
        <di:waypoint x="880" y="675" />
        <di:waypoint x="880" y="730" />
      </bpmndi:BPMNEdge>
      <bpmndi:BPMNEdge id="Flow_Handover_Aftercare_di" bpmnElement="Flow_Handover_Aftercare">
        <di:waypoint x="940" y="770" />
        <di:waypoint x="1000" y="770" />
      </bpmndi:BPMNEdge>
      <bpmndi:BPMNEdge id="Flow_Aftercare_End_di" bpmnElement="Flow_Aftercare_End">
        <di:waypoint x="1130" y="770" />
        <di:waypoint x="1200" y="770" />
      </bpmndi:BPMNEdge>
    </bpmndi:BPMNPlane>
  </bpmndi:BPMNDiagram>
</bpmn:definitions>
"""
    BPMN_OUT.write_text(xml_content, encoding="utf-8")
    # Kiểm chứng XML parser & tham chiếu toàn vẹn ngay sau khi ghi
    root = ET.fromstring(BPMN_OUT.read_text(encoding="utf-8"))
    ns = {
        "bpmn": "http://www.omg.org/spec/BPMN/20100524/MODEL",
        "bpmndi": "http://www.omg.org/spec/BPMN/20100524/DI",
    }
    lane_refs = {el.text.strip() for el in root.findall(".//bpmn:flowNodeRef", ns) if el.text}
    proc = root.find(".//bpmn:process", ns)
    node_ids = {
        el.attrib["id"]
        for el in proc
        if el.tag.split("}")[-1] in ("startEvent", "endEvent", "task", "exclusiveGateway")
    }
    assert lane_refs == node_ids, f"Lane refs mismatch: {lane_refs ^ node_ids}"
    shape_elems = {el.attrib["bpmnElement"] for el in root.findall(".//bpmndi:BPMNShape", ns)}
    edge_elems = {el.attrib["bpmnElement"] for el in root.findall(".//bpmndi:BPMNEdge", ns)}
    flow_ids = {el.attrib["id"] for el in root.findall(".//bpmn:sequenceFlow", ns)}
    assert node_ids.issubset(shape_elems), f"Missing BPMNShape for {node_ids - shape_elems}"
    assert flow_ids == edge_elems, f"Missing BPMNEdge for {flow_ids ^ edge_elems}"
    print(f"[BPMN OK] {BPMN_OUT} ({BPMN_OUT.stat().st_size:,} B, {len(node_ids)} nodes, {len(flow_ids)} flows)")


if __name__ == "__main__":
    build_spec_docx()
    build_camunda_bpmn()
