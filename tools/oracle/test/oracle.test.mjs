// Copyright 2026 Jani Tarvainen
// SPDX-License-Identifier: Apache-2.0

// The kit's own tests, on scratch copies of the template with the kit
// vendored in. No browser and no network: the template's node_modules comes
// from `npm ci` in tools/oracle/template/prototype/oracle.
//
//   node --test tools/oracle/test/

import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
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

test("a built run whose config does not say which requests are live is stopped, and the prototype run is not", () => {
  const drop = (s) => edit(path.join(s.oracle, "oracle.config.js"), "    live: () => false,\n", "");
  const built = runChanged("test:built", drop);
  assert.equal(built.status, 1, built.out);
  assert.match(built.out, /built\.live is missing/);
  assert.doesNotMatch(built.out, /The oracle on/);
  const proto = runChanged("test", drop);
  assert.equal(proto.status, 0, proto.out);
});

test("a scenario that asks for a sample fails when the config names no sample address", () => {
  const r = runChanged("test", (s) => {
    edit(path.join(s.oracle, "oracle.config.js"), '  sample: (name) => "?sample=" + encodeURIComponent(name),\n', "");
    fs.appendFileSync(path.join(s.oracle, "scenarios.js"),
      'scenario("asks for a sample", async (p, check) => { await p.goto("/", "small"); check("drawn", true); });\n');
  });
  assert.equal(r.status, 1, r.out);
  assert.match(r.out, /FAIL asks for a sample[\s\S]*goto with a sample needs `sample` in oracle\.config\.js/);
});

test("with ORACLE_BROWSER named, a missing playwright-core fails the browser run; unnamed, it skips", () => {
  const s = scratchTemplate();
  try {
    // node_modules without playwright-core: every other package linked in.
    const nm = path.join(s.oracle, "node_modules");
    const from = fs.realpathSync(nm);
    fs.unlinkSync(nm);
    fs.mkdirSync(nm);
    for (const e of fs.readdirSync(from)) if (e !== "playwright-core") fs.symlinkSync(path.join(from, e), path.join(nm, e));
    const env = { ...process.env, ORACLE_KIT_HASHES: HASHES };
    delete env.ORACLE_BROWSER;
    const run = (extra) => spawnSync("npm", ["run", "--silent", "test:browser"], { cwd: s.oracle, env: { ...env, ...extra }, encoding: "utf8", timeout: 120000 });
    const named = run({ ORACLE_BROWSER: path.join(s.root, "no-such-browser") });
    assert.equal(named.status, 1, named.stdout + named.stderr);
    assert.match(named.stdout, /FAIL ORACLE_BROWSER is set, but the package playwright-core is not installed/);
    const unnamed = run({});
    assert.equal(unnamed.status, 0, unnamed.stdout + unnamed.stderr);
    assert.match(unnamed.stdout, /SKIPPED the browser check: playwright-core is not installed/);
  } finally { s.drop(); }
});

test("a kit vendored with its kit.sha256 checks itself with no setting, and refuses a changed file", () => {
  const vendored = (s) => fs.copyFileSync(HASHES, path.join(s.root, "prototype", "oracle", "kit.sha256"));
  const env = { ...process.env };
  delete env.ORACLE_KIT_HASHES;
  const s = scratchTemplate();
  try {
    vendored(s);
    const run = () => spawnSync("npm", ["run", "--silent", "test"], { cwd: s.oracle, env, encoding: "utf8", timeout: 300000 });
    const ok = run();
    assert.equal(ok.status, 0, ok.stdout + ok.stderr);
    fs.appendFileSync(path.join(s.oracle, "kit", "poll.js"), "// changed\n");
    const changed = run();
    assert.equal(changed.status, 1, changed.stdout + changed.stderr);
    assert.match(changed.stdout, /REFUSED kit\/poll\.js differs from its hash/);
  } finally { s.drop(); }
});
