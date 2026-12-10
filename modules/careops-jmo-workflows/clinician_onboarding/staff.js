"use strict";

const $ = (selector) => document.querySelector(selector);
const persona = $("#persona");
const entry = $("#entry");
const form = $("#entry-form");
const fields = $("#entry-fields");
const save = $("#save-entry");
let activeSubmission;
let loadSequence = 0;

function node(tag, text = "", className = "") {
  const el = document.createElement(tag);
  el.textContent = text;
  if (className) el.className = className;
  return el;
}

function button(label, callback, secondary = false) {
  const el = node("button", label, secondary ? "secondary" : "");
  el.type = "button";
  el.addEventListener("click", callback);
  return el;
}

function feedback(message, error = false) {
  const el = $("#feedback");
  el.textContent = message;
  el.dataset.error = error;
}

function status(el, value) {
  el.textContent = value ?? "";
  el.hidden = !value;
  el.dataset.held = ["Follow-up required", "Evidence changed"].includes(value);
}

async function request(path, detail) {
  const opts = detail ? {
    method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(detail),
  } : {};
  const response = await fetch(path, opts);
  const body = await response.json();
  if (!response.ok) throw new Error(body.error);
  return body;
}

async function refresh() {
  const key = ++loadSequence;
  try {
    const state = await request("/api/case?" + new URLSearchParams({persona: persona.value}));
    if (key !== loadSequence) return false;
    render(state);
    return true;
  } catch (error) {
    if (key === loadSequence) {
      $("#case-board").hidden = true;
      feedback(error.message, true);
    }
    return false;
  }
}

function pdfLink(file) {
  const link = node("a", `Open PDF ${file.page}, v${file.version}`);
  link.href = "/evidence?" + new URLSearchParams({persona: persona.value, id: file.id, version: file.version});
  link.target = "_blank";
  link.rel = "noopener";
  return link;
}

const findings = {
  "verified-for-role": "Verified for the role",
  "follow-up": "Follow-up required",
  "unable-to-verify": "Unable to verify",
  "no-role-relevant-issue": "No role-relevant issue in the reviewed results",
  "refer": "Finding referred",
  "incomplete": "Incomplete",
};

function savedReceipt(check) {
  const receipt = check.reviewReceipt;
  const section = node("details");
  section.append(
    node("summary", "Review receipt " + check.receiptId),
    node("p", findings[receipt.outcome] ?? "Recorded finding"),
    node("p", receipt.reason ?? ""),
    node("p", [receipt.reviewer, receipt.checkedAt].filter(Boolean).join(" · "), "subtle"),
  );
  const links = node("ul", "", "files");
  for (const pdf of receipt.files) {
    const item = node("li");
    item.append(pdfLink({id: pdf.itemId, page: pdf.page, version: pdf.version}));
    links.append(item);
  }
  if (links.children.length) section.append(links);
  return section;
}

function render(state) {
  $("#case-board").hidden = false;
  $("#case-reference").textContent = state.case.reference;
  $("#case-role").textContent = "Proposed role " + state.case.roleRef;
  status($("#case-status"), state.status);
  const checks = $("#checks");
  checks.replaceChildren();

  for (const [kind, check] of Object.entries(state.checks)) {
    const row = node("article", "", "check");
    const info = node("div");
    info.append(node("h3", check.title));
    const tag = node("span", "", "status");
    status(tag, check.status);
    info.append(tag);
    const records = [`Evidence edition ${check.scope.evidenceEdition}`];
    if (check.taskId) records.push(`Task ${check.taskId}`);
    info.append(node("p", records.join(" · "), "subtle"));
    if (check.reviewReceipt) info.append(savedReceipt(check));
    if (check.files.length) {
      const list = node("ul", "", "files");
      for (const file of check.files) {
        const li = node("li");
        li.append(pdfLink(file));
        list.append(li);
      }
      const evidence = node("details");
      evidence.append(node("summary", "Evidence PDFs"), list);
      info.append(evidence);
    }
    const controls = node("div", "", "buttons");
    if (state.persona === "workforce" && !check.taskId) {
      controls.append(button("Open " + check.title + " task", () => openEntry(
        "Open " + check.title + " task",
        () => post("/api/request", {action: `onboarding-${kind}-start`, expected: check.scope}),
        node("p", "Assign the check for the current role and evidence edition."),
      )));
    }
    if (state.persona === kind && check.taskId && !check.receiptId) {
      controls.append(button("Record " + check.title + " review", () => reviewForm(kind, check)));
    }
    if (state.persona === "custodian" && check.evidenceChanged) {
      controls.append(button("Advance " + check.title + " evidence edition", () => openEntry(
        "Advance the evidence edition",
        () => post("/api/advance", {kind, expected: check.scope}),
        node("p", "Advance the edition so workforce can open a new task. The prior receipt stays in history."),
        "Advance edition",
      )));
    } else if (state.persona === "custodian" && check.receiptId && check.files.length) {
      controls.append(button("Simulate " + check.title + " PDF change", () => openEntry(
        "Simulate a PDF version change",
        () => post("/api/change", {kind}),
        node("p", "Save a new version of the fictional PDF to check how the workforce view responds."),
        "Change fictional PDF",
      ), true));
    }
    row.append(info, controls);
    checks.append(row);
  }

  $("#exception-section").hidden = state.persona !== "workforce";
  const exceptions = $("#exceptions");
  exceptions.replaceChildren();
  for (const issue of state.exceptions ?? []) {
    const row = node("article", "", "issue");
    const text = node("div");
    text.append(node("h3", issue.reason));
    text.append(node("p", `${issue.owner} · ${issue.edition} edition · Exception ${issue.id}`, "subtle"));
    row.append(text, button("Close exception " + issue.id, () => closureForm(issue), true));
    exceptions.append(row);
  }
  if (!exceptions.children.length) exceptions.append(node("p", "No open screening exceptions.", "empty"));

  const responsibilities = $("#ownership ul");
  responsibilities.replaceChildren();
  for (const [name, owner] of [
    ["Approve reviewer grants", state.owners.approveReviewerGrant],
    ["Maintain reviewer grants", state.owners.maintainReviewerGrant],
    ["Advance evidence edition", state.owners.advanceEvidenceEdition],
    ["Close exceptions", state.owners.closeException],
  ]) {
    responsibilities.append(node("li", `${name} · ${owner}`));
  }
}

function field(name, title, {type = "text", value = "", required = true, options = []} = {}) {
  const wrap = node("div", "", "field");
  const label = node("label", title);
  label.htmlFor = "entry-" + name;
  const input = node(options.length ? "select" : type === "textarea" ? "textarea" : "input");
  input.id = label.htmlFor;
  input.name = name;
  if (input.tagName === "INPUT") input.type = type;
  for (const [key, option] of options) input.add(new Option(option, key));
  if (value) input.value = value;
  input.required = required;
  wrap.append(label, input);
  return wrap;
}

function checkbox(name, title, value = name) {
  const row = node("div", "", "checkline");
  const label = node("label", title);
  const input = node("input");
  input.type = "checkbox";
  input.name = name;
  input.value = value;
  input.id = name + "-" + value;
  label.htmlFor = input.id;
  row.append(input, label);
  return row;
}

const registrationFields = {
  copyAuthority: "Authority to retain the PDF confirmed",
  identityMatched: "Practitioner identity matched",
  registrationCurrent: "Registration status is current",
  categoryMatches: "Registration category matches the claim",
  qualificationsMatch: "Qualifications match the claim",
  conditionsCompatible: "Conditions are compatible with the role",
};

function reviewForm(kind, check) {
  const input = node("div");
  const outcome = kind === "ahpra" ? [
    ["verified-for-role", "Verified for the role"], ["follow-up", "Follow-up required"],
    ["unable-to-verify", "Unable to verify"],
  ] : [
    ["no-role-relevant-issue", "No role-relevant issue in reviewed results"],
    ["refer", "Refer a finding"], ["incomplete", "Incomplete"],
  ];
  input.append(
    field("outcome", "Review finding", {options: outcome}),
    field("checkedAt", "Checked at in UTC", {value: "2026-11-26T23:30:00Z"}),
    field("captureRef", "Capture reference", {value: check.files[0]?.capture ?? ""}),
  );
  const evidence = node("fieldset");
  evidence.append(node("legend", "Evidence reviewed"));
  for (const file of check.files) {
    const row = checkbox("file", `Page ${file.page}, version ${file.version}`, String(file.id));
    row.append(pdfLink(file));
    evidence.append(row);
  }
  evidence.append(checkbox("reviewedAll", "I reviewed all selected evidence."));
  input.append(evidence);
  if (kind === "ahpra") {
    const group = node("fieldset");
    group.append(node("legend", "Registration checks"));
    for (const [name, label] of Object.entries(registrationFields)) group.append(checkbox(name, label));
    input.append(group);
  } else {
    input.append(
      field("query", "Exact Google query"),
      field("locale", "Locale", {value: "en-AU"}),
      field("captureState", "Capture completeness", {options: [
        ["five-pages", "Five pages"], ["natural-end", "Results ended early"], ["blocked-or-partial", "Blocked or partial"],
      ]}),
      field("shortfallReason", "Reason for a shorter or blocked capture", {required: false}),
    );
  }
  input.append(field("reason", "Reason for the finding", {type: "textarea"}));
  openEntry("Record " + check.title + " review", (formData) => {
    const review = Object.fromEntries(
      ["outcome", "checkedAt", "captureRef", "reason"].map((key) => [key, formData.get(key).trim()]),
    );
    review.reviewedAll = formData.has("reviewedAll");
    const selected = new Set(formData.getAll("file").map(Number));
    review.files = check.files.filter((file) => selected.has(file.id))
      .map(({page, id, version}) => ({page, itemId: id, version}));
    if (kind === "ahpra") {
      for (const fieldName of Object.keys(registrationFields)) review[fieldName] = formData.has(fieldName);
    } else {
      for (const name of ["query", "locale", "captureState", "shortfallReason"]) {
        review[name] = formData.get(name).trim();
      }
    }
    return post("/api/request", {action: `onboarding-${kind}-review`, expected: check.scope, review});
  }, input);
}

function closureForm(issue) {
  const input = node("div");
  input.append(
    node("p", issue.reason + " · Current saved version " + issue.version),
    field("reason", "Closure reason", {type: "textarea"}),
    field("policy", "Fictional SharePoint connector policy", {options: [
      ["allow", "Allow the HTTP action"], ["block", "Block the HTTP action"],
    ]}),
  );
  openEntry("Close screening exception", (data) => post("/api/close", {
    id: issue.id, version: issue.version, reason: data.get("reason").trim(), policy: data.get("policy"),
  }), input, "Submit closure");
}

function openEntry(title, submit, content, buttonText = "Save request") {
  $("#entry-title").textContent = title;
  $("#entry-error").textContent = "";
  fields.replaceChildren(content);
  save.textContent = buttonText;
  activeSubmission = submit;
  entry.showModal();
}

function post(path, detail) {
  return request(path, {persona: persona.value, ...detail});
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (save.disabled) return;
  save.disabled = true;
  $("#cancel-entry").disabled = true;
  $("#entry-error").textContent = "";
  try {
    const result = await activeSubmission(new FormData(form));
    entry.close();
    const label = result.requestId ? `Request ${result.requestId} · ` : "";
    if (await refresh()) feedback(label + result.status, result.status === "Closure unconfirmed");
  } catch (error) {
    $("#entry-error").textContent = error instanceof TypeError
      ? "Save could not be confirmed. Check the case before trying again." : error.message;
  } finally {
    save.disabled = false;
    $("#cancel-entry").disabled = false;
  }
});
entry.addEventListener("cancel", (event) => {
  if (save.disabled) event.preventDefault();
});
$("#cancel-entry").addEventListener("click", () => entry.close());
persona.addEventListener("change", async () => {
  $("#case-board").hidden = true;
  $("#checks").replaceChildren();
  $("#exceptions").replaceChildren();
  feedback("Loading the fictional case…");
  if (await refresh()) feedback("");
});
refresh().then((ok) => {
  if (ok) feedback("");
});
