/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component, onMounted, useState, useRef } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

export class CRMDashboard extends Component {
    setup() {
        this.rpc = useService("rpc");
        this.state = useState({
            period: 'daily',
            stages: [],
        });

        this.timeFilterRef = useRef('timeFilter');

        onMounted(async () => {
            await this.loadData();
            // We bind the event manually since we used t-ref, 
            // though t-on-change in XML is often preferred in modern OWL.
            if (this.timeFilterRef.el) {
                this.timeFilterRef.el.addEventListener('change', this.onChangePeriod.bind(this));
            }
        });
    }

    async onChangePeriod(event) {
        this.state.period = event.target.value;
        await this.loadData();
        // No need to call renderTiles(), OWL updates the UI automatically because 'stages' is in useState
    }

    async loadData() {
        try {
            const result = await this.rpc('/web/dataset/call_kw', {
                model: 'crm.lead',
                method: 'get_dashboard_counts',
                args: [this.state.period],
                kwargs: {}
            });
            this.state.stages = result;
        } catch (error) {
            console.error("Error fetching CRM data", error);
        }
    }

    // --- UI Helper Functions ---

    /**
     * Returns a hex color based on the stage name to make it look professional.
     */
    getStageColor(name) {
        const n = name.toLowerCase();
        if (n.includes('new')) return '#3b82f6'; // Blue
        if (n.includes('qualified')) return '#8b5cf6'; // Purple
        if (n.includes('proposition')) return '#f59e0b'; // Orange
        if (n.includes('won')) return '#10b981'; // Green
        if (n.includes('lost')) return '#ef4444'; // Red
        return '#6b7280'; // Gray default
    }

    /**
     * Returns a FontAwesome icon class based on stage name.
     */
    getStageIcon(name) {
        const n = name.toLowerCase();
        if (n.includes('new')) return 'fa fa-plus-circle';
        if (n.includes('qualified')) return 'fa fa-star';
        if (n.includes('proposition')) return 'fa fa-handshake-o';
        if (n.includes('won')) return 'fa fa-trophy';
        if (n.includes('lost')) return 'fa fa-times-circle';
        return 'fa fa-briefcase';
    }
}

CRMDashboard.template = 'crm_dashboard_extension.DashboardTemplate';
registry.category('actions').add('crm_dashboard_action_tag', CRMDashboard);