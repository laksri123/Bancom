/** @odoo-module **/
console.log("loaded========>")
import { registry } from "@web/core/registry";
import { showStudyPopup } from "./global_popup";

const CHECK_INTERVAL = 6000000 // 7200000; // 2 Hours

registry.category("services").add("study.popup.service", {
    start(env) {

        // First popup after 2 seconds
        // setTimeout(() => {
        //     showStudyPopup(env);
        // }, 2000);

        // Repeat every 2 hours
        setInterval(() => {
            showStudyPopup(env);
        }, CHECK_INTERVAL);
    },
});
