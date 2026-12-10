// SPDX-License-Identifier: Apache-2.0
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

test("only a successful explicit save sends the same draft ID to the app command", async () => {
    const requests = [];
    const notices = [];
    const Xrm = { WebApi: { online: { async execute(request) {
        requests.push(request);
        return { ok: true, json: async () => ({ Outcome: "replayed", ReceiptId: "fictional-receipt" }) };
    } } } };
    const sandbox = vm.createContext({ Xrm });
    vm.runInContext(readFileSync(new URL("../commands.js", import.meta.url), "utf8"), sandbox);
    let beforeSave;
    let afterSave;
    let directive = "submit";
    let prevented = false;
    const id = "e72f2b7d-91d1-44ad-aaa9-3ffc779a03fb";
    const entity = {
        getEntityName: () => "jmow_intake",
        getId: () => `{${id}}`,
        addOnSave: callback => { beforeSave = callback; },
        addOnPostSave: callback => { afterSave = callback; }
    };
    const form = {
        data: { entity },
        getAttribute: () => ({ getValue: () => directive }),
        ui: { clearFormNotification() {}, setFormNotification: notice => notices.push(notice) }
    };
    sandbox.JmoCommands.attach({ getFormContext: () => form });
    async function save(mode, success) {
        beforeSave({ getEventArgs: () => ({
            getSaveMode: () => mode,
            preventDefault: () => { prevented = true; }
        }) });
        await afterSave({ getEventArgs: () => ({ getIsSaveSuccess: () => success }) });
    }
    await save(70, true);
    await save(1, false);
    assert.equal(requests.length, 0);
    await save(1, true);
    await save(1, true);
    assert.deepEqual(requests.map(request => request.DraftId), [id, id]);
    assert.equal(requests[0].getMetadata().operationName, "jmow_SubmitIntake");
    assert.match(notices[0], /Already recorded.*fictional-receipt/);
    directive = "submit-cli";
    await save(70, false);
    assert.equal(prevented, true);
    assert.equal(requests.length, 2);
});
