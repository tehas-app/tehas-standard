// Copyright 2026 Jani Tarvainen
// SPDX-License-Identifier: Apache-2.0

// The kit's own tests, on scratch copies of the template with the kit
// vendored in. No browser and no network: the template's node_modules comes
// from `npm ci` in tools/oracle/template/prototype/oracle.
//
//   node --test tools/oracle/test/

import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { test } from "node:test";
import { HASHES, npmRun, scratchTemplate } from "./scratch.mjs";

/** Runs `script` in a fresh copy changed by `change`, with the kit checked against its hashes. */
function runChanged(script, change = () => {}) {
  const s = scratchTemplate();
  try {
    change(s);
    return npmRun(s.oracle, script, { ORACLE_KIT_HASHES: HASHES });
  } finally { s.drop(); }
}

/** Replaces `from` with `to` in `file`, which must hold it. */
function edit(file, from, to) {
  const text = fs.readFileSync(file, "utf8");
  assert.ok(text.includes(from), file + " holds " + from);
  fs.writeFileSync(file, text.replace(from, to));
}

test("test:both passes on the template", () => {
  const r = runChanged("test:both");
  assert.equal(r.status, 0, r.out);
  assert.match(r.out, /ok {3}a note typed and added shows in the list, and opens/);
  assert.match(r.out, /designed About lists the keys .*\n\s+not run on the built pages: the key list is designed/);
  assert.match(r.out, /all 3 scenarios pass; 1 designed in the prototype only/);
});

test("a text the built page changes fails test:both, naming the scenario and the target", () => {
  const r = runChanged("test:both", (s) => edit(path.join(s.root, "built", "app", "index.html"), ">Note</h2>", ">A note</h2>"));
  assert.equal(r.status, 1, r.out);
  assert.match(r.out, /FAIL a note typed and added shows in the list, and opens\n\s+on the built: the dialog is headed Note/);
  assert.match(r.out, /differs: ok on the prototype, fails on the built/);
  assert.match(r.out, /ok {3}About is an address of its own/);
  assert.match(r.out, /1 of 3 scenarios failed/);
});

test("a designed scenario with no reason fails", () => {
  const r = runChanged("test:both", (s) => fs.appendFileSync(path.join(s.oracle, "scenarios.js"),
    '\ndesigned("a design with no reason", "  ", async () => {});\n'));
  assert.equal(r.status, 1, r.out);
  assert.match(r.out, /FAIL a design with no reason\n\s+designed with no reason/);
});

test("a step a scenario did not wait for fails that scenario, by name", () => {
  const r = runChanged("test", (s) => edit(path.join(s.oracle, "scenarios.js"), 'from "./kit/scenario.js";\n',
    'from "./kit/scenario.js";\n\nscenario("leaves a step behind", async (p) => { p.wait(5).then(() => { throw new Error("late step"); }); });\n'));
  assert.equal(r.status, 1, r.out);
  assert.match(r.out, /FAIL leaves a step behind on the prototype, after it was counted\n\s+threw, unawaited: Error: late step/);
  assert.match(r.out, /ok {3}a note typed and added/);
  assert.match(r.out, /1 of 4 scenarios failed/);
});

test("a kit file that differs from the hash list is refused", () => {
  const r = runChanged("test:both", (s) => fs.appendFileSync(path.join(s.oracle, "kit", "poll.js"), "// changed\n"));
  assert.equal(r.status, 1, r.out);
  assert.match(r.out, /REFUSED kit\/poll\.js differs from its hash/);
  assert.doesNotMatch(r.out, /The oracle on/);
});

test("a kit file the hash list does not name is refused", () => {
  const r = runChanged("test", (s) => fs.writeFileSync(path.join(s.oracle, "kit", "extra.js"), "export {};\n"));
  assert.equal(r.status, 1, r.out);
  assert.match(r.out, /REFUSED kit\/extra\.js is not in/);
});

test("a malformed setting stops the run before it starts", () => {
  const r = runChanged("test:both", (s) => edit(path.join(s.oracle, "oracle.config.js"), 'export: "Page",', 'export: 3,'));
  assert.equal(r.status, 1, r.out);
  assert.match(r.out, /oracle: .*oracle\.config\.js: built\.page\.export must be a string/);
  assert.doesNotMatch(r.out, /The oracle on/);
});
