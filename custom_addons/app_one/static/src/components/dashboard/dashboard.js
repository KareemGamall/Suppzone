/** @odoo-module **/

import { Component, onWillStart, proxy } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

class SupplementDashboard extends Component {
    static template = "app_one.SupplementDashboard";

    setup() {
        this.state = proxy({
            total: 0,
            clicks: 0,
            topProducts: [],
            abandonedCartCount: 0,
            metricsAvailable: true,
            loading: true,
        });
        this.orm = useService("orm");

        onWillStart(async () => {
            try {
                const metrics = await this.orm.call("supplement", "get_dashboard_metrics", []);
                this.state.total = metrics.supplement_count;
                this.state.topProducts = metrics.top_products;
                this.state.abandonedCartCount = metrics.abandoned_cart_count;
            } catch {
                this.state.metricsAvailable = false;
            } finally {
                this.state.loading = false;
            }
        });
    }

    increment() {
        this.state.clicks++;
    }
}

registry.category("actions").add("app_one.supplement_dashboard", SupplementDashboard);
