import os
import re
import xml.etree.ElementTree as ET

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BPMN_PATH = os.path.join(ROOT, "output_baocao", "Nhom06_QuyTrinh_TuVanBanHang.bpmn")

NS = {
    "bpmn": "http://www.omg.org/spec/BPMN/20100524/MODEL",
    "bpmndi": "http://www.omg.org/spec/BPMN/20100524/DI",
}


def main():
    tree = ET.parse(BPMN_PATH)
    root = tree.getroot()

    participants = root.findall(".//bpmn:collaboration/bpmn:participant", NS)
    assert len(participants) == 2, f"Expected 2 pools, got {len(participants)}"

    lanes = root.findall(".//bpmn:process/bpmn:laneSet/bpmn:lane", NS)
    assert len(lanes) >= 3, f"Expected >= 3 lanes, got {len(lanes)}"

    starts = root.findall(".//bpmn:process/bpmn:startEvent", NS)
    ends = root.findall(".//bpmn:process/bpmn:endEvent", NS)
    assert len(starts) >= 1 and len(ends) >= 1, "Missing start/end event"

    gateways = root.findall(".//bpmn:process/bpmn:exclusiveGateway", NS)
    assert len(gateways) >= 1, "Expected >= 1 gateway"
    seq_flows = root.findall(".//bpmn:process/bpmn:sequenceFlow", NS)
    for gw in gateways:
        gw_id = gw.attrib["id"]
        outs = [sf for sf in seq_flows if sf.attrib["sourceRef"] == gw_id]
        assert len(outs) >= 2, f"Gateway {gw_id} has < 2 outgoing flows"
        for sf in outs:
            assert sf.attrib.get("name", "").strip(), f"Gateway flow {sf.attrib['id']} missing label"

    tasks = root.findall(".//bpmn:process/bpmn:task", NS)
    assert len(tasks) >= 6, f"Expected >= 6 tasks, got {len(tasks)}"
    for t in tasks:
        name = t.attrib.get("name", "").strip()
        assert re.match(r"^T\d{2}\s+\S+", name), f"Task name missing Txx code: {name}"
        assert len(name.split()) >= 3, f"Task name must be Txx + Verb+Noun: {name}"
        assert "[" not in name and "—" not in name and "–" not in name, f"Task name has cluttered chars: {name}"

    gateway_ids = {g.attrib["id"] for g in gateways}
    msg_flows = root.findall(".//bpmn:collaboration/bpmn:messageFlow", NS)
    assert len(msg_flows) >= 1, "Expected >= 1 messageFlow"
    for mf in msg_flows:
        assert mf.attrib["sourceRef"] not in gateway_ids, f"MessageFlow {mf.attrib['id']} connects from Gateway!"
        assert mf.attrib["targetRef"] not in gateway_ids, f"MessageFlow {mf.attrib['id']} connects to Gateway!"

    all_model_ids = (
        {p.attrib["id"] for p in participants}
        | {l.attrib["id"] for l in lanes}
        | {e.attrib["id"] for e in starts + ends + gateways + tasks}
    )
    all_edge_ids = {sf.attrib["id"] for sf in seq_flows} | {mf.attrib["id"] for mf in msg_flows}

    di_shapes = {s.attrib["bpmnElement"] for s in root.findall(".//bpmndi:BPMNShape", NS)}
    di_edges = {e.attrib["bpmnElement"] for e in root.findall(".//bpmndi:BPMNEdge", NS)}

    missing_shapes = all_model_ids - di_shapes
    missing_edges = all_edge_ids - di_edges
    assert not missing_shapes, f"Missing BPMNShape for: {missing_shapes}"
    assert not missing_edges, f"Missing BPMNEdge for: {missing_edges}"

    print(
        f"[PASS] {os.path.basename(BPMN_PATH)} valid: "
        f"{len(participants)} pools, {len(lanes)} lanes, {len(tasks)} tasks, "
        f"{len(gateways)} gateways, {len(msg_flows)} messageFlows, "
        f"{len(di_shapes)} shapes, {len(di_edges)} edges."
    )


if __name__ == "__main__":
    main()
