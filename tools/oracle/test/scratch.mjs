// Copyright 2026 Jani Tarvainen
// SPDX-License-Identifier: Apache-2.0

// A scratch copy of the template with the kit vendored into it, as a
// repository takes it: tools/oracle/kit copied to prototype/oracle/kit. The
// template's node_modules (from `npm ci` in its oracle folder) is linked in,
// so nothing is fetched. The tests use it, and CI runs the template's
// scripts through it:
//
//   node tools/oracle/test/scratch.mjs test:both
//
// which runs that npm script in a fresh copy, with the kit checked against
// tools/oracle.sha256, and exits with its status.

import { spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

export const ORACLE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
export const HASHES = path.join(ORACLE, "..", "oracle.sha256");
const TEMPLATE = path.join(ORACLE, "template");
const MODULES = path.join(TEMPLATE, "prototype", "oracle", "node_modules");

/**
 * A fresh copy, and its oracle folder. Removed by `drop`.
 * @returns {{ root: string, oracle: string, drop: () => void }}
 */
export function scratchTemplate() {
  if (!fs.existsSync(MODULES)) throw new Error("no " + MODULES + "; run npm ci there first");
  const top = path.join(ORACLE, ".scratch");
  fs.mkdirSync(top, { recursive: true });
  const root = fs.mkdtempSync(path.join(top, "template-"));
  fs.cpSync(TEMPLATE, root, { recursive: true, filter: (src) => path.basename(src) !== "node_modules" });
  const oracle = path.join(root, "prototype", "oracle");
  fs.cpSync(path.join(ORACLE, "kit"), path.join(oracle, "kit"), { recursive: true });
  fs.symlinkSync(MODULES, path.join(oracle, "node_modules"), "dir");
  return { root, oracle, drop: () => fs.rmSync(root, { recursive: true, force: true }) };
}

/**
 * Runs npm script `script` in `oracle`, and gives its status and output.
 * @param {string} oracle @param {string} script @param {NodeJS.ProcessEnv} [env]
 */
export function npmRun(oracle, script, env = {}) {
  const r = spawnSync("npm", ["run", "--silent", script], { cwd: oracle, env: { ...process.env, ...env }, encoding: "utf8", timeout: 300000 });
  return { status: r.status, out: (r.stdout || "") + (r.stderr || "") };
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const script = process.argv[2];
  if (!script) { console.error("usage: node scratch.mjs <npm script>"); process.exit(2); }
  const s = scratchTemplate();
  let status = 1;
  try {
    const r = spawnSync("npm", ["run", "--silent", script], { cwd: s.oracle, env: { ...process.env, ORACLE_KIT_HASHES: HASHES }, stdio: "inherit" });
    status = r.status ?? 1;
  } finally { s.drop(); }
  process.exit(status);
}
