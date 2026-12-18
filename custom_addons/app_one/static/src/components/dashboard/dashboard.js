/** @odoo-module **/

import { Component, onWillStart, proxy } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

class SupplementDashboard extends Component {
    static template = "app_one.SupplementDashboard";

    setup() {
        this.state = proxy({ total: 0, clicks: 0 });
        this.orm = useService("orm");

        onWillStart(async () => {
            this.state.total = await this.orm.searchCount("supplement", []);
        });
    }

    increment() {
        this.state.clicks++;
    }
}

registry.category("actions").add("app_one.supplement_dashboard", SupplementDashboard);
