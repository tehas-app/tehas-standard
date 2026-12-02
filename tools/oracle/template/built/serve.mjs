// Copyright 2026 Jani Tarvainen
// SPDX-License-Identifier: Apache-2.0

// The template's fixture: serves the built page under /app on a free port of
// 127.0.0.1, and says where on stderr. A path under /app that names no file
// is a route of the page, so it gets the page's shell.

import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { fileURLToPath } from "node:url";

const APP = path.join(path.dirname(fileURLToPath(import.meta.url)), "app");
const TYPES = { ".html": "text/html", ".mjs": "text/javascript", ".css": "text/css", ".json": "application/json" };

const server = http.createServer((req, res) => {
  const { pathname } = new URL(req.url, "http://localhost");
  // A browser asks for an icon on its own; there is none.
  if (pathname === "/favicon.ico") {
    res.writeHead(204).end();
    return;
  }
  if (req.method !== "GET" || (pathname !== "/app" && !pathname.startsWith("/app/"))) {
    res.writeHead(404).end();
    return;
  }
  const name = pathname.slice("/app/".length);
  const file = /^[a-z]+\.[a-z]+$/.test(name) && fs.existsSync(path.join(APP, name)) ? name : "index.html";
  res.writeHead(200, {
    "content-type": TYPES[path.extname(file)] + "; charset=utf-8",
    "content-security-policy": "default-src 'self'",
  });
  res.end(fs.readFileSync(path.join(APP, file)));
});

server.listen(0, "127.0.0.1", () => {
  console.error("the fixture serves http://127.0.0.1:" + server.address().port + "/app/");
});
