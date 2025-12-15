/** @odoo-module **/

import Dialog from "web.Dialog";
import { _t } from "@web/core/l10n/translation";
import rpc from "web.rpc";
import session from "web.session";

const ONE_MINUTE = 72000;

/**
 * Force checkout + logout
 */
export async function forceCheckoutAndLogout() {
    try {
        await rpc.query({
            model: "hr.employee",
            method: "force_checkout_current_session",
            args: [],
        });
          console.log("Checkout RPC done");
    } catch (err) {
        console.warn("Force checkout failed or employee already checked out.");
    }

    // Correct logout endpoint
    window.location = "/web/session/logout";
}

/**
 * Main popup
 */
export function showStudyPopup(env) {

    
    rpc.query({
        model: "hr.employee",
        method: "get_user_employee_info",
        args: [],
    }).then((employeeData) => {


        if (
            !employeeData ||
            employeeData.attendance_state === "checked_out" ||
            employeeData[0].is_admin === true || employeeData[0].is_salesperson === true
        ) {
            
            return;
        }

        const autoTimer = setTimeout(() => {
            forceCheckoutAndLogout();
        }, ONE_MINUTE);

        const popup = new Dialog(null, {
            title: _t("Study Check"),
            size: "medium",
            buttons: [
                {
                    text: _t("Yes, I am"),
                    classes: "btn-primary",
                    click: () => {
                        clearTimeout(autoTimer);
                        popup.close();
                    },
                },
                {
                    text: _t("No, Log Me Out"),
                    classes: "btn-secondary",
                    click: async () => {
                        clearTimeout(autoTimer);
                        await forceCheckoutAndLogout();
                    },
                },
            ],
        });

        popup.open();
    });
}
