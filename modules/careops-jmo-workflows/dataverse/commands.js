// SPDX-License-Identifier: Apache-2.0
/* global Xrm */
var JmoCommands = (() => {
    "use strict";
    const commands = {
        jmow_intake: "jmow_SubmitIntake",
        jmow_batch: "jmow_ImportCampaign",
        jmow_request: "jmow_ApplyCaseAction"
    };
    const outcomes = {
        applied: "Recorded",
        replayed: "Already recorded",
        review: "Held for review"
    };
    const handlers = new WeakMap();

    function attach(executionContext) {
        const form = executionContext.getFormContext();
        const entity = form.data.entity;
        const name = commands[entity.getEntityName()];
        if (!name || handlers.has(entity)) return;
        let running = false;
        let requested = false;
        entity.addOnSave(context => {
            const args = context.getEventArgs();
            const directive = form.getAttribute("jmow_submit")?.getValue()?.trim().toLowerCase();
            const notice = "jmo-submit-directive";
            requested = args.getSaveMode() === 1 && directive === "submit";
            form.ui.clearFormNotification(notice);
            if (directive === "submit-cli") {
                args.preventDefault();
                form.ui.setFormNotification("Type submit, then choose Save.", "WARNING", notice);
            }
        });
        const afterSave = async context => {
            const submit = requested;
            requested = false;
            if (!submit || running || !context.getEventArgs().getIsSaveSuccess()) return;
            const id = entity.getId().replace(/[{}]/g, "");
            if (!id) return;
            running = true;
            const notice = "jmo-command-result";
            form.ui.clearFormNotification(notice);
            try {
                const response = await Xrm.WebApi.online.execute({
                    DraftId: id,
                    getMetadata: () => ({
                        boundParameter: null,
                        parameterTypes: { DraftId: { typeName: "Edm.Guid", structuralProperty: 1 } },
                        operationType: 0,
                        operationName: name
                    })
                });
                if (!response.ok) throw new Error("Response could not be verified");
                const data = await response.json();
                const status = outcomes[data.Outcome];
                if (!status || !data.ReceiptId) throw new Error("No receipt was returned");
                form.ui.setFormNotification(
                    `${status}. ${data.Reference || ""} Receipt ${data.ReceiptId}.`,
                    data.Outcome === "review" ? "WARNING" : "INFO", notice
                );
            } catch (error) {
                const message = /^[a-z][a-z0-9-]{2,79}$/.test(error.message || "")
                    ? error.message.replace(/-/g, " ") + ". " : "";
                form.ui.setFormNotification(
                    message + "Check the request and My request receipts. If the outcome is uncertain, save this same draft again.",
                    "ERROR", notice
                );
            } finally {
                running = false;
            }
        };
        entity.addOnPostSave(afterSave);
        handlers.set(entity, afterSave);
    }
    return { attach };
})();
