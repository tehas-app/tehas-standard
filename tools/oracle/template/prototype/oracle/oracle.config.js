// Copyright 2026 Jani Tarvainen
// SPDX-License-Identifier: Apache-2.0

// The oracle's settings for this product. Paths are relative to this file.

export default {
  // The prototype, served without a build, and the scenarios run on it.
  prototype: "../index.html",
  scenarios: "./scenarios.js",
  // How the prototype's address names a sample world (`p.goto(route, name)`).
  sample: (name) => "?sample=" + encodeURIComponent(name),
  built: {
    // The built pages' address under the fixture's.
    base: "/app",
    // Starts the built pages on a free port; the first group of `ready` is
    // the address they are served at.
    fixture: {
      command: "node",
      args: ["../../built/serve.mjs"],
      ready: /the fixture serves (http:\/\/[^/\s]+)\//,
    },
    // The page's module, which the built driver imports, and its start.
    page: {
      module: "../../built/app/page.mjs",
      export: "Page",
      start: (Page, o) => Page.start(o),
    },
    // The built pages hold no live stream, so no request stays open.
    live: () => false,
  },
  browser: {
    routes: [["the notes", "/"], ["about", "/about"]],
    // What the screen shows, compared across a reload and back and forward.
    shown: (page) => page.evaluate(() => ({
      h1: document.querySelector("h1")?.textContent || "",
      open: [...document.querySelectorAll("dialog[open]")].map((d) => d.id),
    })),
  },
};
