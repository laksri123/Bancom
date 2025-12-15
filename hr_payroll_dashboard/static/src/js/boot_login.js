/** @odoo-module **/
console.log("loaded weclient=========>")
import { WebClient } from "@web/webclient/webclient";
import { patch } from "@web/core/utils/patch";
import rpc from "web.rpc";

patch(WebClient.prototype, "instant_checkin_before_ui", {
    async start() {
        console.log("inside start===========>")

        // 🔥 CHECK-IN FIRST — UI NOT LOADED YET
        await rpc.query({
            model: "hr.employee",
            method: "auto_checkin_on_login",
        });

        // Continue Odoo normal loading
        const res = await super.start();

        return res;
    },
});
