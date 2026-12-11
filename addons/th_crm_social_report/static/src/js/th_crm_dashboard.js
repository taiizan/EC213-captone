/** @odoo-module **/
import { Component, onWillStart, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

/**
 * Dashboard tổng hợp KPI CRM & Sales (B8.2) — Trầm Hương Thanh Hằng.
 * Gọn nhẹ: chỉ gọi 1 hàm RPC `get_dashboard_data(period, team_id)` và render bằng OWL.
 */
export class ThCrmDashboard extends Component {
    static template = "th_crm_social_report.ThCrmDashboard";

    setup() {
        this.orm = useService("orm");
        this.state = useState({
            period: "all",
            teamId: "",
            loading: true,
            data: { kpis: {}, by_team: [], by_channel: [], teams: [] },
        });
        onWillStart(async () => {
            await this.loadData();
        });
    }

    // Nạp lại dữ liệu khi người dùng đổi bộ lọc Thời gian hoặc Đội Kinh Doanh
    async loadData() {
        this.state.loading = true;
        const tid = this.state.teamId ? Number(this.state.teamId) : false;
        this.state.data = await this.orm.call(
            "th.crm.channel.report",
            "get_dashboard_data",
            [this.state.period, tid]
        );
        this.state.loading = false;
    }

    async onFilterChange(ev) {
        const { name, value } = ev.target;
        this.state[name] = value;
        await this.loadData();
    }

    // Định dạng tiền tệ VNĐ có dấu chấm phân cách hàng nghìn
    formatVnd(value) {
        return Math.round(value || 0).toLocaleString("vi-VN") + " đ";
    }
}

registry.category("actions").add("th_crm_social_report.dashboard", ThCrmDashboard);
